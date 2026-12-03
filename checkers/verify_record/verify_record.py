"""Check a machine-readable beam record against measured native sweep columns."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from checks import Record, calibrate, checked_profile, decisions, power_matrix
import unlabeled as un


def monitor(path):
    with np.load(path,allow_pickle=False) as d:
        fields = [np.asarray(d[k],float) for k in ("lift","predicted_lift","reference_lift","reference_prediction")]
    lift,pred,ref,expect = fields
    n = len(lift)
    if (not n or lift.ndim != 1 or pred.shape != lift.shape or ref.ndim != 1 or expect.shape != ref.shape
        or not all(np.isfinite(x).all() for x in fields) or len(ref)<=n):
        raise ValueError("invalid telemetry or insufficient reference windows")
    rng = np.random.default_rng(28028)
    idx = np.stack([rng.choice(len(ref),n,replace=False) for _ in range(2000)])
    reference_mean = ref.mean()
    cuts = np.quantile(np.stack([(ref-expect)[idx].mean(1),ref[idx].mean(1)-reference_mean]),
                       .05,axis=1,method="lower")
    stats = np.array([(lift-pred).mean(),lift.mean()])
    return dict(verdict="inconsistent" if (stats<cuts).any() else "consistent",
                test="K+1 residual or raw lift below the site-centred reference lift guard",
                statistic=stats.tolist(),threshold=cuts.tolist(),n=n,n_reference=len(ref),full_sweeps_used=0)


def report(record,power,bearings,profile):
    n = len(power)
    checked_profile(profile,record,n)
    f = record.features(power,bearings)
    ix = np.arange(n)[None,:]
    stats = record.statistics(f,ix)
    items, overall = decisions(record,f,ix,stats,profile)
    tests = {}
    for k in ("relative_16nn","geometry_rank","neighbour_drop_db","offset_mae_deg"):
        t = float(stats[k][0]) if k in stats else None
        cut = profile["cut"].get(k) if profile else None
        tests[k] = dict(statistic=t,threshold=cut,n=n if t is not None else 0,
                        verdict="cannot_tell" if t is None or cut is None else
                        ("inconsistent" if t>cut else "consistent"))
    ev = f.get("grid")
    tests["FORMAT_GRID"] = dict(statistic=None if ev is None else dict(off_grid=int((ev<0).sum()),
                                nonflat_on_grid=int((ev>0).sum())), threshold={"step_db":2,"tolerance_db":1e-4},
                                n=n if ev is not None else 0,verdict=str(items["report_encoding"][0]))
    by_item = dict(index_map=["geometry_rank","relative_16nn"],index_offset=["offset_mae_deg"],
                   response_unit=["neighbour_drop_db"],report_encoding=["FORMAT_GRID"])
    out = {k:dict(verdict=str(v[0]),evidence={t:tests[t] for t in by_item[k]}) for k,v in items.items()}
    if not record.independent:
        out["index_offset"]["reason"] = "A one-beam shift is confounded with heading; an independent heading with sub-half-step error is required."
    if bearings is None:
        out["response_unit"]["reason"] = "Neighbour-drop predictions require array-relative bearings."
    if ev is None:
        out["report_encoding"]["reason"] = "Requires a continuous or q2 claim and the four native anchors of a 64-column sweep."
    return dict(verdict=str(overall[0]),receiver=record.receiver,site=record.site,n=n,items=out,
                reference_sweeps=profile["n_reference"] if profile else 0,
                calibration="same-receiver reference" if profile else "absent")


def documentary_items():
    reasons = {
        "responses": "No independent measurement identifies the physical response file or its provenance.",
        "probe_set_order_timing": "A complete sweep supplies no independent probe timing or acquisition-order trace.",
        "scene_unit_map": "Testing scene and receiver identity requires an independent deployment log.",
    }
    return {k:dict(verdict="cannot_tell",test="independent documentation",statistic=None,
                   threshold=None,n=0,reason=v) for k,v in reasons.items()}


def prose_sheet(sheet, power):
    """Only interpret explicit, unambiguous format claims in a documentary datasheet."""
    if power.ndim != 2:
        raise ValueError("expected a matrix of full sweeps")
    power_matrix(power,power.shape[1])
    fmt = sheet.get("report_format",{})
    encoding = str(fmt.get("encoding","")).strip().lower()
    q = True if fmt.get("quantization_step_db")==2 else (
        False if encoding in ("unquantized","continuous") else None)
    unknown = dict(verdict="cannot_tell",test="machine-readable registration",
                   statistic=None,threshold=None,n=0,
                   reason="Supply the verification block documented in the README.")
    items = {k:dict(unknown) for k in ("index_map","index_offset","response_unit","report_encoding")}
    items["index_offset"]["reason"] = "A calibrated independent heading is required to identify a one-beam offset."
    if power.shape[1]==64 and q is not None:
        g = un.grid_evidence(power)
        items["report_encoding"] = dict(verdict=un.format_grid(g,q),test="FORMAT_GRID",
            statistic=dict(off_grid=int((g<0).sum()),nonflat_on_grid=int((g>0).sum())),
            threshold=dict(step_db=2,tolerance_db=1e-4),n=len(power))
    verdict = "inconsistent" if items["report_encoding"]["verdict"]=="inconsistent" else "cannot_tell"
    return dict(verdict=verdict,n=len(power),items=items,reference_sweeps=0,calibration="absent")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path,data):
    Path(path).write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf-8")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("datasheet","responses","sweeps"):
        cli.add_argument("--"+key,required=True)
    for key in ("bearings","report","reference-bearings","reference-datasheet","save-calibration","monitor"):
        cli.add_argument("--"+key)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--calibrate",metavar="REFERENCE_SWEEPS")
    group.add_argument("--calibration",metavar="PROFILE_JSON")
    a = cli.parse_args(argv)
    if any([a.reference_bearings,a.reference_datasheet,a.save_calibration]) and not a.calibrate:
        cli.error("reference options require --calibrate")
    try:
        load = lambda path: np.load(path,allow_pickle=False)
        sheet = read_json(a.datasheet)
        if "datasheet_version" in sheet and "verification" not in sheet and "column_to_row" not in sheet:
            if a.calibrate or a.calibration:
                raise ValueError("a verification block is required for receiver calibration")
            with load(a.responses) as archive:
                if not {"angles","samples"}.issubset(archive.files):
                    raise ValueError("response archive must contain angles and samples")
            result = prose_sheet(sheet,load(a.sweeps))
            result["documentary_items"] = documentary_items()
            if a.monitor:
                result["optional_monitor"] = monitor(a.monitor)
            if a.report:
                dump(a.report,result)
            else:
                print(json.dumps(result,indent=2,allow_nan=False))
            return
        with load(a.responses) as archive:
            rec = Record(sheet,archive)
            ref = Record(read_json(a.reference_datasheet),archive) if a.reference_datasheet else rec
        power = load(a.sweeps)
        b = load(a.bearings) if a.bearings else None
        profile = read_json(a.calibration) if a.calibration else None
        if not a.calibration and not a.calibrate:
            catalogue = Path(__file__).with_name("reference_profiles.json")
            if catalogue.exists():
                profile = next((v for v in read_json(catalogue)
                                if v["signature"] == rec.signature and v["n"] == len(power)),None)
        if a.calibrate:
            ref_b = load(a.reference_bearings) if a.reference_bearings else None
            f = ref.features(load(a.calibrate),ref_b)
            profile = calibrate(ref,f,len(power))
            checked_profile(profile,rec,len(power))
            if a.save_calibration:
                dump(a.save_calibration,profile)
        result = report(rec,power,b,profile)
        result["documentary_items"] = documentary_items()
        if a.monitor:
            result["optional_monitor"] = monitor(a.monitor)
        if a.report:
            dump(a.report,result)
        else:
            print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError, KeyError, OSError, TypeError, IndexError) as e:
        cli.exit(2, f"Input error: {e}\n")

if __name__ == "__main__":
    main()
