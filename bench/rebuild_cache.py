"""Recover only DS7 evaluation sweeps from the publisher's individual scan members."""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import tempfile
import zipfile
import numpy as np
from bench.config import CONFIG, ROOT, eval_rows, read_json


def row_members(archive, scene, rows):
    """Read the publisher's file-name index; parse only allowlisted metadata records."""
    name = f"scenario{int(scene[1:])}.csv"
    matches = [i for i in archive.infolist() if PurePosixPath(i.filename).name.lower() == name
               and "__MACOSX" not in PurePosixPath(i.filename).parts]
    if len(matches) != 1:
        raise ValueError(f"{scene}: expected exactly one scenario CSV")
    info = matches[0]
    identity = read_json(ROOT/"configs/public_index.json")[scene]
    if (info.CRC, info.file_size) != (identity["csv_crc32"], identity["csv_bytes"]):
        raise ValueError(f"{scene}: publisher metadata index differs from the registered release")
    base = PurePosixPath(info.filename).parent
    wanted = set(rows)
    paths = {}
    with archive.open(info) as index:
        columns = next(csv.reader([index.readline().decode("utf-8-sig")]))
        col = columns.index("unit1_pwr_60ghz")
        # These releases have one physical line per metadata record. Unlisted
        # records are skipped before decoding; the measurements live in separate TXT members.
        for ordinal, line in enumerate(index):
            if ordinal in wanted:
                record = next(csv.reader([line.decode("utf-8")]))
                path = PurePosixPath(record[col].strip())
                if (path.is_absolute() or path.parent.parts != ("unit1", "mmWave_data")
                        or path.suffix != ".txt"):
                    raise ValueError(f"{scene}: unexpected measurement path at CSV row {ordinal}")
                paths[ordinal] = str(base / path)
                if len(paths) == len(wanted):
                    break
    if set(paths) != wanted:
        raise ValueError(f"{scene}: scenario index omits a development row")
    return paths


def rebuild(source, output):
    output.mkdir(parents=True, exist_ok=True)
    digests = read_json(ROOT/"configs/cache_sha256.json")
    for scene in CONFIG["scene_order"]:
        rows = eval_rows(scene)
        with zipfile.ZipFile(source/f"scenario{int(scene[1:])}.zip") as archive:
            paths = row_members(archive, scene, rows)
            values = np.empty((len(rows), 64), "<f4")
            for i, row in enumerate(rows):
                data = np.loadtxt(io.BytesIO(archive.read(paths[row])), dtype=float)
                if data.size != 64:
                    raise ValueError(f"{scene}: expected 64 values in CSV row {row}")
                values[i] = data.ravel()
        if hashlib.sha256(values.tobytes()).hexdigest() != digests[scene]:
            raise ValueError(f"{scene}: public powers differ from the development reference")
        with tempfile.NamedTemporaryFile(dir=output, delete=False) as tmp:
            try:
                np.savez(tmp, csv_row=rows, power=values)
                tmp.close()
                os.replace(tmp.name, output/(scene+".npz"))
            finally:
                Path(tmp.name).unlink(missing_ok=True)
        print(f"{scene}: verified {len(rows)} evaluation sweeps")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archives", type=Path)
    p.add_argument("cache", type=Path)
    a = p.parse_args()
    rebuild(a.archives, a.cache)
