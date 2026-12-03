#!/usr/bin/env python3
"""Rewrite the grade matrix in README.md from audit/grades.csv."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = [("index_map", "Beam index map"), ("units_reference", "Value units and reference"),
         ("probe_set_order_timing", "Probe set, order, and timing"), ("report_format", "Report format"),
         ("scene_unit_map", "Scene-to-unit map"), ("responses", "Measured per-beam responses")]
SYM = {3: "●", 2: "◐", 1: "○", 0: "○"}
rows = list(csv.DictReader(open(ROOT / "audit" / "grades.csv", encoding="utf-8")))
head = "| Item | " + " | ".join(f"[{r['short_name']}](datasheets/{r['release']}.json)" for r in rows) + " | In full |"
sep = "|---|" + ":-:|" * len(rows) + "--:|"
lines = [head, sep]
for key, label in ITEMS:
    cells = [SYM[int(r[key])] for r in rows]
    lines.append(f"| {label} | " + " | ".join(cells) + f" | {sum(int(r[key]) == 3 for r in rows)} |")
p = ROOT / "README.md"
s = p.read_text(encoding="utf-8")
a, b = "<!-- MATRIX:BEGIN -->", "<!-- MATRIX:END -->"
i, j = s.index(a) + len(a), s.index(b)
p.write_text(s[:i] + "\n" + "\n".join(lines) + "\n" + s[j:], encoding="utf-8")
print("\n".join(lines))
