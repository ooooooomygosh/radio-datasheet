import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

CONFIG = read_json(ROOT / "configs/anchor.json")

def eval_rows(scene):
    path = ROOT / "splits" / (scene + ".csv")
    expected = read_json(ROOT/"configs/public_index.json")[scene]["split_sha256"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"{scene}: split key digest mismatch")
    with path.open(newline="") as stream:
        return [int(r["csv_row"]) for r in csv.DictReader(stream) if r["fold"] == "1"]
