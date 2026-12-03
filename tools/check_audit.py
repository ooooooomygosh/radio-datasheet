#!/usr/bin/env python3
"""Check that the audit tables, the source cards and the datasheets agree.

Run from the repository root:  python3 tools/check_audit.py
Standard library only.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ["index_map", "units_reference", "probe_set_order_timing", "report_format", "scene_unit_map", "responses"]
STRICT = {"index_map": 7, "units_reference": 5, "probe_set_order_timing": 2, "report_format": 0,
          "scene_unit_map": 0, "responses": 3}
INCLUSIVE = {"index_map": 15, "units_reference": 15, "probe_set_order_timing": 15, "report_format": 7,
             "scene_unit_map": 15, "responses": 11}


def main() -> int:
    spec = importlib.util.spec_from_file_location("check_datasheet", ROOT / "datasheet" / "check_datasheet.py")
    chk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chk)

    grades = list(csv.DictReader(open(ROOT / "audit" / "grades.csv", encoding="utf-8")))
    evidence = list(csv.DictReader(open(ROOT / "audit" / "evidence.csv", encoding="utf-8")))
    assert len(grades) == 15, len(grades)
    assert len(evidence) == 90, len(evidence)
    cell = {(r["release"], r["item"]): r for r in evidence}
    assert len(cell) == 90

    for row in grades:
        rel = row["release"]
        sheet = json.loads((ROOT / "datasheets" / f"{rel}.json").read_text(encoding="utf-8"))
        computed = chk.grade(sheet)
        assert (ROOT / "datasheets" / "pdf" / f"{rel}.pdf").exists(), rel
        for item in ITEMS:
            g = int(row[item])
            e = cell[(rel, item)]
            assert g in (0, 1, 2, 3), (rel, item, g)
            assert int(e["grade"]) == g, (rel, item, "evidence table and grade matrix differ")
            assert computed[item][0] == g, (rel, item, "checker and grade matrix differ", computed[item])
            assert e["quotation"].strip(), (rel, item, "no quotation")
            assert e["source_url"].startswith("https://"), (rel, item, "no public source")
            assert e["locator"].strip(), (rel, item, "no locator")
            assert 0 <= int(e["required_entries_stated"]) <= int(e["required_entries_total"]), (rel, item)
            if g == 3:
                assert e["required_entries_stated"] == e["required_entries_total"], (rel, item)
            card = json.loads((ROOT / e["source_card"]).read_text(encoding="utf-8"))
            assert card["release"] == rel and card["item"] == item
            assert any(x["quotation"].strip() == e["quotation"].strip() for x in card["excerpts"]), (rel, item)

    for item in ITEMS:
        strict = sum(int(r[item]) == 3 for r in grades)
        inclusive = sum(int(r[item]) >= 2 for r in grades)
        assert strict == STRICT[item], (item, strict)
        assert inclusive == INCLUSIVE[item], (item, inclusive)
    full_per_release = [sum(int(r[i]) == 3 for i in ITEMS) for r in grades]
    assert max(full_per_release) == 3, full_per_release
    print("AUDIT OK: 15 releases, 90 grades; matrix, evidence table, source cards and checker agree.")
    print("In full, of 15: " + ", ".join(f"{i} {STRICT[i]}" for i in ITEMS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
