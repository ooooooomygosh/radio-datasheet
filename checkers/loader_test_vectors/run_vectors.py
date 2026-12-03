"""Run the public known-answer vectors with the reference or an external adapter."""
import argparse
import csv
from copy import deepcopy
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from fault_examples import WITNESSES, faulty_frame
from reference_loader import load_frame

ROOT = Path(__file__).resolve().parent
DB_TOL = 1e-6
POWER_TOL = 1e-10


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def adapter_at(path):
    if path is None:
        return load_frame
    spec = importlib.util.spec_from_file_location("vector_adapter", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(Path(path).resolve().parent))
    spec.loader.exec_module(module)
    return module.load_frame


def compatible(field, expected, actual):
    if isinstance(expected, list):
        return (isinstance(actual, list) and len(actual) == len(expected)
                and all(compatible(field, x, y) for x, y in zip(expected, actual)))
    if expected is None or isinstance(expected, bool):
        return actual is expected
    if field in ("power", "probe_power", "loss_db", "peak_angle_deg"):
        tol = DB_TOL if field == "loss_db" else POWER_TOL
        return (type(actual) in (int, float) and math.isfinite(actual)
                and abs(actual - expected) <= tol)
    return type(actual) is int and actual == expected


def first_difference(expected, actual):
    if not isinstance(actual, dict):
        return {"field": "record", "error": "expected a dictionary"}
    for key, answer in expected.items():
        if key not in actual or not compatible(key, answer, actual[key]):
            return {"field": key, "expected": answer, "actual": repr(actual.get(key, "<missing>"))}
    return None


def run(adapter):
    sheet = read_json("datasheet.json")
    expected = read_json("expected.json")
    with (ROOT / sheet["responses"]["file"]).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        angles = sheet["responses"]["angular_grid_deg"]
        if reader.fieldnames != ["physical_id", *map(str, angles)]:
            raise ValueError("response angle columns do not match datasheet")
        responses = [{"physical_id": int(r["physical_id"]), "power": [float(r[str(a)]) for a in angles]}
                     for r in reader]
    cases = {name: read_json(enc["file"]) for name, enc in sheet["encodings"].items()}
    if set(cases) != {w[1] for w in WITNESSES} or len(expected) != 12:
        raise ValueError("incomplete vector inventory")
    checks = 0
    losses = {f: [] for f in expected}
    for name, frames in cases.items():
        if len(frames) != len(expected) or {f["frame"] for f in frames} != set(expected):
            raise ValueError("missing or repeated frame in " + name)
        for frame in frames:
            fid = frame["frame"]
            try:
                actual = adapter(*deepcopy((sheet, sheet["encodings"][name], frame, responses)))
            except Exception as error:
                status = "unsupported" if isinstance(error, NotImplementedError) else "failed"
                return dict(status=status, encoding=name, frame=fid, field="adapter", error=str(error))
            difference = first_difference(expected[fid], actual)
            if difference:
                return dict(status="failed", encoding=name, frame=fid, **difference)
            if actual["loss_db"] is not None:
                losses[fid].append(actual["loss_db"])
            checks += 1

    max_pairwise = max(max(values) - min(values) for values in losses.values() if values)
    max_oracle = max(abs(x - expected[f]["loss_db"]) for f, values in losses.items() for x in values)
    witnesses = []
    for fault, name, target_frame, target_field in WITNESSES:
        found = None
        for frame in cases[name]:
            fid = frame["frame"]
            actual = faulty_frame(fault, sheet, sheet["encodings"][name], frame, responses)
            difference = first_difference(expected[fid], actual)
            if difference:
                found = dict(fault=fault, encoding=name, frame=fid, **difference)
                break
        if not found or (found["frame"], found["field"]) != (target_frame, target_field):
            return dict(status="failed", fault=fault, expected_witness=[target_frame, target_field], actual=found)
        witnesses.append(found)
    return dict(status="passed" if max_pairwise <= DB_TOL else "failed", positive_records=checks,
                scored_records=sum(map(len, losses.values())), max_pairwise_loss_db=max_pairwise,
                max_hand_answer_error_db=max_oracle, loss_tolerance_db=DB_TOL,
                required_faults_detected=len(witnesses)-1, extra_tie_fault_detected=True, witnesses=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", metavar="FILE.py", help="Python module exporting load_frame")
    args = parser.parse_args()
    try:
        report = run(adapter_at(args.adapter))
    except Exception as error:
        report = dict(status="failed", error=str(error))
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
