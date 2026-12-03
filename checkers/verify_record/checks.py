"""Shared batch and single-panel implementation. Positive margins favour an alternative."""
import hashlib
import numpy as np

import geometry as geo
import unlabeled as un


def power_matrix(power, width):
    x = np.asarray(power, dtype=float)
    if x.ndim != 2 or x.shape[1] != width or not len(x) or not np.all(np.isfinite(x) & (x > 0)):
        raise ValueError("expected a nonempty matrix of finite positive linear sweep powers")
    return x


def vectors(x):
    return (10*np.log10(np.maximum(x/x.max(1, keepdims=True), 10**-3.5))).astype(np.float32)


class Record:
    def __init__(self, sheet, archive):
        sheet = sheet.get("verification", sheet)
        self.receiver = sheet["receiver"]
        self.site = sheet.get("site", "")
        self.raw = np.asarray(archive["samples"], float)
        self.angles = np.asarray(archive["angles"], float)
        self.rows = np.asarray(sheet["column_to_row"])
        self.sign = sheet["angle_sign"]
        self.offset = sheet["angle_offset"]
        self.unit = sheet["response_unit"]
        self.encoding = sheet.get("report_encoding")
        if (self.raw.ndim != 2 or self.angles.ndim != 1 or len(self.angles) < 2
            or self.raw.shape[1] != len(self.angles) or not np.isfinite(self.raw).all()
            or np.any(self.raw < 0) or np.any(self.raw.max(1) <= 0)
            or not np.isfinite(self.angles).all() or np.any(np.diff(self.angles) <= 0)
            or self.rows.ndim != 1 or len(self.rows) < 2 or self.rows.dtype.kind not in 'ui'
            or np.min(self.rows) < 0 or np.max(self.rows) >= len(self.raw)
            or self.sign not in (-1,1) or not np.isfinite(self.offset)
            or self.unit not in ("power","amplitude") or not isinstance(self.receiver,str) or not self.receiver):
            raise ValueError("invalid response table, column mapping, receiver, units or angle transform")
        self.rho = 90-geo.record_pointing(self.raw,self.angles,self.rows,self.sign,self.offset)
        steps = np.abs(np.diff(self.rho))
        typical = np.median(steps)
        error = sheet.get("heading_error_deg")
        self.independent = bool(sheet.get("independent_heading") is True and error is not None
                                and np.isfinite(error) and 0 <= error < typical/2)
        b = np.arange(len(self.rows))
        self.maps = [b,b[::-1]]
        if len(b)%4 == 0:
            a,c,d,e = np.split(b,4)
            self.maps.append(np.r_[a,d,c,e])
        self.coarse = np.stack([self.rho[m] for m in self.maps])
        self.fine = np.stack([self.rho,self.rho[np.minimum(b+1,b[-1])],self.rho[np.maximum(b-1,0)]])
        h = hashlib.sha256()
        for arr in (self.raw,self.angles):
            h.update(str(arr.shape).encode())
            h.update(arr.astype("<f8").tobytes())
        self.signature = [self.receiver,self.site,len(b),self.sign,self.offset,h.hexdigest()]

    def bank(self):
        """Default multipath/floor simulation, with common latent draws for all relative mappings."""
        rng = np.random.default_rng(28028)
        n, m = 1024, len(self.rows)
        theta = rng.uniform(90-self.rho.max(),90-self.rho.min(),n)
        exponent = 1 if self.unit == "power" else 2

        def gains(t):
            angles = (t-self.offset)/self.sign
            return np.stack([np.interp(angles,self.angles,self.raw[i],left=0,right=0)**exponent
                             for i in self.rows],axis=1)
        signal = sum(gains(theta+rng.normal(size=n)) for _ in range(5))/5
        for _ in range(12):
            use = rng.random(n)<0.25
            extra = gains(rng.uniform(0,180,n))
            strength = 10**(np.minimum(-14+6*rng.normal(size=n),-.5)/10)
            signal += (use*strength)[:,None]*extra
        floor = 10**((-20+5.8*rng.normal(size=n))/10)
        signal += floor[:,None]*signal.max(1,keepdims=True)
        signal *= 10**(.05*rng.normal(size=(n,m)))
        return vectors(np.maximum(signal,1e-30))

    def features(self, power, bearings=None):
        x = power_matrix(power,len(self.rows))
        q = vectors(x)
        y = self.bank()
        f = {"near":np.stack([un.score_rows(q,y[:,m].copy())[0] for m in self.maps],axis=1)}
        if x.shape[1] == 64 and self.encoding in ("continuous","q2"):
            f["grid"] = un.grid_evidence(x)
        if bearings is None:
            return f
        b = np.asarray(bearings,float)
        if b.shape != (len(x),) or not np.isfinite(b).all():
            raise ValueError("expected one finite array-relative bearing per sweep")
        col = x.argmax(1)
        adj = np.column_stack((col-1,col+1))
        keep = (adj>=0)&(adj<x.shape[1])
        adj = adj.clip(0,x.shape[1]-1)
        i = np.arange(len(b))
        gain = geo.record_gain_db(self.raw,self.angles,self.rows,90-b,self.sign,self.offset)
        drop = np.where(keep,10*np.log10(x[i,col,None]/x[i[:,None],adj]),np.nan)
        pred = gain[i,col,None]-gain[i[:,None],adj]
        r1,r2 = np.abs(drop-pred),np.abs(drop-2*pred)
        if self.unit == "amplitude":
            r1,r2 = r2,r1
        f.update(b=b,col=col,r1=r1,r2=r2)
        return f

    def statistics(self,f,ix):
        mean = f["near"][ix].mean(1)
        out = {"relative_16nn":mean[:,0]-mean[:,1:].min(1)}
        if "b" in f:
            b,col = f["b"][ix],f["col"][ix]
            if ix.shape[1] >= 3:
                s = geo.index_statistics(b,col,self.coarse,"spearman")
                out["geometry_rank"] = s[:,1:].max(1)-s[:,0]
            out["neighbour_drop_db"] = geo.units_test_statistic(f["r1"][ix],f["r2"][ix])
            if self.independent:
                s = geo.index_statistics(b,col,self.fine,"mae")
                out["offset_mae_deg"] = s[:,0]-s[:,1:].min(1)
        return out


def draws(pool,n,count,rng):
    if len(pool)<n:
        raise ValueError("reference or sample pool shorter than the panel size")
    return np.stack([rng.choice(pool,n,replace=False) for _ in range(count)])


def calibrate(record,features,n):
    rng = np.random.default_rng(28028)
    pool = np.arange(len(features["near"]))
    if len(pool) <= n:
        raise ValueError("reference calibration needs more than N distinct rows")
    chunks = [record.statistics(features,draws(pool,n,100,rng)) for _ in range(20)]
    values = {k:np.concatenate([c[k] for c in chunks]) for k in chunks[0]}
    return dict(version=1,signature=record.signature,n=n,n_reference=len(pool),
                cut={k:geo.null_threshold(v,.05/len(values)) for k,v in values.items()},
                stand={k:geo.null_threshold(v,.05) for k,v in values.items()})


def decisions(record, f, ix, stats, profile):
    """Each vector has one verdict per panel. Optional telemetry stays outside this family."""
    unknown = np.full(len(ix),"cannot_tell",dtype="<U12")
    cuts = {} if profile is None else profile["cut"]
    def item(k):
        if k not in cuts or k not in stats:
            return unknown.copy()
        return np.where(stats[k]>cuts[k],"inconsistent","consistent")
    parts = {k:item(k) for k in ("geometry_rank","relative_16nn","neighbour_drop_db","offset_mae_deg")}
    joint = np.stack([parts["geometry_rank"],parts["relative_16nn"]])
    index = np.where((joint=="inconsistent").any(0),"inconsistent",
                     np.where((joint=="consistent").any(0),"consistent","cannot_tell"))
    grid = unknown.copy()
    if "grid" in f:
        g = f["grid"][ix]
        off,distinct = (g<0).any(1),(g>0).any(1)
        q = record.encoding == "q2"
        grid = np.where(off,"inconsistent" if q else "consistent",
                        np.where(distinct,"consistent" if q else "inconsistent","cannot_tell"))
    items = dict(index_map=index,index_offset=parts["offset_mae_deg"],
                 response_unit=parts["neighbour_drop_db"],report_encoding=grid)
    all_items = np.stack(list(items.values()))
    overall = np.where((all_items=="inconsistent").any(0),"inconsistent",
                       np.where((all_items=="cannot_tell").any(0),"cannot_tell","consistent"))
    return items,overall


def checked_profile(profile,record,n):
    if profile is None:
        return
    if (profile["version"] != 1 or profile["n"] != n or profile["signature"] != record.signature
        or any(not np.isfinite(x) or x<0 for x in profile["cut"].values())):
        raise ValueError("calibration mismatch in receiver, site, responses, registration or panel size")
