#!/usr/bin/env python3
"""Check that the grade matrix, the evidence tables, the datasheets and the checker agree.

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
STRICT = {"index_map": 5, "units_reference": 5, "probe_set_order_timing": 2, "report_format": 0,
          "scene_unit_map": 0, "responses": 2}
INCLUSIVE = {"index_map": 15, "units_reference": 15, "probe_set_order_timing": 15, "report_format": 4,
             "scene_unit_map": 15, "responses": 9}
RATING = {3: "Full", 2: "Partial", 1: "Inferred", 0: "Not found"}


def main() -> int:
    spec = importlib.util.spec_from_file_location("check_datasheet", ROOT / "datasheet" / "check_datasheet.py")
    chk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chk)

    grades = list(csv.DictReader(open(ROOT / "audit" / "grades.csv", encoding="utf-8")))
    evidence = list(csv.DictReader(open(ROOT / "audit" / "evidence.csv", encoding="utf-8")))
    sources = list(csv.DictReader(open(ROOT / "audit" / "sources.csv", encoding="utf-8")))
    assert len(grades) == 15, len(grades)
    assert len(evidence) == 90, len(evidence)
    cell = {(r["release"], r["item"]): r for r in evidence}
    assert len(cell) == 90
    cited = {}
    for r in sources:
        assert r["url"].startswith("https://"), (r["release"], r["item"], "source without a public URL")
        assert r["label"].strip() and r["locator"].strip(), (r["release"], r["item"], "source without a locator")
        cited[(r["release"], r["item"])] = cited.get((r["release"], r["item"]), 0) + 1

    for row in grades:
        rel = row["release"]
        sheet = json.loads((ROOT / "datasheets" / f"{rel}.json").read_text(encoding="utf-8"))
        computed = chk.grade(sheet)
        review = sheet["maintainer_review"]["grades"]
        assert (ROOT / "datasheets" / "pdf" / f"{rel}.pdf").exists(), rel
        assert row["release_page"].startswith("https://"), rel
        for item in ITEMS:
            g = int(row[item])
            e = cell[(rel, item)]
            assert g in (0, 1, 2, 3), (rel, item, g)
            assert int(e["grade"]) == g, (rel, item, "evidence table and grade matrix differ")
            assert e["rating"] == RATING[g], (rel, item, "rating and grade differ")
            assert int(review[item]["grade"]) == g, (rel, item, "datasheet and grade matrix differ")
            assert computed[item][0] == g, (rel, item, "checker and grade matrix differ", computed[item])
            assert e["documented"].strip() and e["open"].strip(), (rel, item, "empty finding")
            assert cited.get((rel, item), 0) >= 1, (rel, item, "no source")
            assert cited[(rel, item)] == len(review[item]["evidence"]), (rel, item, "source rows and datasheet differ")

    for item in ITEMS:
        strict = sum(int(r[item]) == 3 for r in grades)
        inclusive = sum(int(r[item]) >= 2 for r in grades)
        assert strict == STRICT[item], (item, strict)
        assert inclusive == INCLUSIVE[item], (item, inclusive)
    full_per_release = [sum(int(r[i]) == 3 for i in ITEMS) for r in grades]
    assert max(full_per_release) == 2, full_per_release
    print("AUDIT OK: 15 releases, 90 grades, %d cited sources; matrix, evidence tables, datasheets and checker agree."
          % len(sources))
    print("In full, of 15: " + ", ".join(f"{i} {STRICT[i]}" for i in ITEMS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
