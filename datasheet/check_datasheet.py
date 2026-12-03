#!/usr/bin/env python3
"""Grade a filled radio datasheet (JSON) on the six items of the radio record.

Grades: 3 = stated in full, 2 = stated in part, 1 = inferred by the auditor,
0 = not found in the material read. "In full" means every required entry of the item is filled and
a source is given; "in part" means at least one required entry is filled. An
item marked in the `inferred` block is capped at 1. An item may be marked not
applicable (NA) under the two exemptions of audit/RUBRIC.md.

Usage:
    python3 check_datasheet.py datasheet.json [more.json ...]
    python3 check_datasheet.py --csv datasheets/*.json
    python3 check_datasheet.py --selftest

A best-beam label defined as the maximum of the stored vector does not show
that the strongest beam's identity survives the report encoding, so it is not
counted (RUBRIC.md, report format). --count-delivered-identity counts it.
Standard library only.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

# Required entries per item. An entry is a dotted path inside the item's block.
REQUIRED = {
    "responses": ["form", "file", "measured_on_unit_id", "covers_all_swept_beams", "angular_cut"],
    "index_map": ["column_to_beam", "index_base", "beam_to_pointing"],
    "units_reference": ["quantity", "scale", "reference"],
    "probe_set_order_timing": ["beams_per_sample", "beam_order", "timestamp_field"],
    "report_format": ["encoding", "strongest_beam_identity_kept"],
    "scene_unit_map": ["scenes"],
}
ITEMS = list(REQUIRED)
SCENE_FIELDS = ("scene_id", "unit_id", "calibration_id_or_date")  # each scene must name its unit and calibration
PLACEHOLDER_PREFIX = "TODO"  # template instructions are not answers


def filled(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        v = value.strip()
        return bool(v) and not v.upper().startswith(PLACEHOLDER_PREFIX)
    if isinstance(value, list):
        return any(filled(x) for x in value)
    if isinstance(value, dict):
        return any(filled(v) for k, v in value.items() if not k.startswith("_"))
    return True


def get(block: dict, dotted: str):
    cur = block
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def grade_entries(sheet: dict) -> dict[str, tuple[int, str]]:
    out = {}
    for item in ITEMS:
        block = sheet.get(item, {})
        need = REQUIRED[item]
        have = [e for e in need if filled(get(block, e))]
        partial_only = False
        if item == "report_format" and not have and filled(get(sheet.get("units_reference", {}), "invalid_value_codes")):
            have = ["invalid_value_codes"]   # a stated invalid-value convention is part of how readings are reported
            partial_only = True
        if item == "scene_unit_map" and have:
            scenes = block.get("scenes")
            complete = isinstance(scenes, list) and scenes and all(
                isinstance(sc, dict) and all(filled(sc.get(f)) for f in SCENE_FIELDS) for sc in scenes)
            partial_only = not complete
        if item == "responses" and str(get(block, "form") or "").strip() == "none":
            have = []
        if item == "responses" and filled(get(block, "covers_all_swept_beams")) and \
                str(get(block, "covers_all_swept_beams")).strip().lower() != "yes":
            have = [e for e in have if e != "covers_all_swept_beams"]
        source = filled(sheet.get("sources", {}).get(item))
        if partial_only and item == "report_format":
            g, why = 2, "only the invalid-value convention is stated"
        elif partial_only:
            g, why = 2, "missing: unit or calibration for at least one scene" + ("" if source else ", source")
        elif len(have) == len(need) and source:
            g, why = 3, "all required entries filled, source given"
        elif have:
            missing = [e for e in need if e not in have]
            g, why = 2, "missing: " + ", ".join(missing + ([] if source else ["source"]))
        else:
            g, why = 0, "no required entry filled"
        if g > 0 and sheet.get("inferred", {}).get(item) is True:
            g, why = 1, "inferred by the auditor; " + why
        out[item] = (g, why)
    return out


def grade(sheet, count_delivered_identity=False):
    """Grade the six items of one sheet. Returns {item: (grade or "NA", reason)}."""
    import copy
    view = copy.deepcopy(sheet)
    fmt = view.get("report_format", {})
    if not count_delivered_identity and fmt.get("strongest_beam_identity_basis") == "maximum_of_reported_vector":
        fmt["strongest_beam_identity_kept"] = ""
    probe = view.get("probe_set_order_timing", {})
    if not filled(probe.get("timestamp_field")):
        for key in ("dwell_per_beam_s", "sweep_duration_s"):
            if filled(probe.get(key)):
                probe["timestamp_field"] = probe[key]
                break
    grades = grade_entries(view)
    for item in ITEMS:
        block = view.get(item, {})
        val = block.get("applicability", "applicable")
        if val == "not_applicable":
            reason = block.get("na_reason")
            if (item not in ("report_format", "scene_unit_map") or
                not isinstance(reason, str) or not filled(reason) or
                not filled(view.get("sources", {}).get(item)) or
                view.get("inferred", {}).get(item)):
                raise ValueError(f"{item}: NA requires an eligible item, explicit reason and stated source")
            if item == "scene_unit_map" and not (isinstance(block.get("scenes"), list)
                    and block["scenes"] and all(isinstance(sc, dict) and filled(sc.get("scene_id"))
                    and filled(sc.get("unit_id")) for sc in block["scenes"])):
                raise ValueError("scene_unit_map: identify the scene and unit for the exemption")
            grades[item] = ("NA", reason)
        elif val != "applicable":
            raise ValueError(f"{item}: unknown applicability {val!r}")
        elif filled(block.get("na_reason")):
            raise ValueError(f"{item}: reason supplied for applicable item")
    return grades


def report(path: Path, count_delivered_identity=False):
    sheet = json.loads(path.read_text(encoding="utf-8"))
    return grade(sheet, count_delivered_identity)


def selftest() -> int:
    template = json.loads((Path(__file__).with_name("radio_datasheet.template.json")).read_text(encoding="utf-8"))
    g = grade(template)
    assert all(v[0] == 0 for v in g.values()), g

    full = json.loads(json.dumps(template))
    full["index_map"].update(column_to_beam="map.csv", index_base="0", beam_to_pointing="map.csv")
    full["units_reference"].update(quantity="received power", scale="linear", reference="uncalibrated ADC units")
    full["probe_set_order_timing"].update(beams_per_sample=64, beam_order="ascending index", timestamp_field="t_us")
    full["report_format"].update(encoding="unquantized", strongest_beam_identity_kept="not applicable")
    full["scene_unit_map"]["scenes"] = [{"scene_id": "s1", "unit_id": "u1", "calibration_id_or_date": "2026-01-01"}]
    full["responses"].update(form="full", file="patterns.mat", measured_on_unit_id="u1",
                             covers_all_swept_beams="yes", angular_cut="azimuth")
    for k in ITEMS:
        full["sources"][k] = "README section 2"
    g = grade(full)
    assert all(v[0] == 3 for v in g.values()), g

    part = json.loads(json.dumps(full))
    part["units_reference"]["reference"] = ""          # units without a reference: partial
    part["inferred"]["index_map"] = True               # auditor's inference: capped at 1
    part["responses"]["form"] = "none"                 # no responses shipped
    part["scene_unit_map"]["scenes"][0]["calibration_id_or_date"] = ""   # unit named, calibration not: partial
    g = grade(part)
    assert (g["units_reference"][0], g["index_map"][0], g["responses"][0], g["scene_unit_map"][0]) == (2, 1, 0, 2), g

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "x.json"
        p.write_text(json.dumps(full), encoding="utf-8")
        assert all(v[0] == 3 for v in report(p).values())
    print("SELFTEST PASS: empty template grades 0, a full sheet grades 3, partial / inferred / none grade 2 / 1 / 0.")
    return 0


def main(argv):
    import argparse
    import csv
    parser = argparse.ArgumentParser(description="Grade radio datasheets.")
    parser.add_argument("--count-delivered-identity", action="store_true",
                        help="Count a best-beam label computed from the stored vector as a statement "
                             "that the strongest beam's identity is kept.")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--csv", action="store_true")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.paths:
        parser.error("supply at least one JSON datasheet")
    counts = {i: [0, 0, 0] for i in ITEMS}
    writer = csv.writer(sys.stdout)
    if args.csv:
        writer.writerow(["release", "item", "grade", "reason"])
    for path in args.paths:
        for item, (score, why) in report(path, args.count_delivered_identity).items():
            if args.csv:
                writer.writerow([path.stem, item, score, why])
            else:
                print(f"{path.stem:28} {item:26} {score}  {why}")
            counts[item][0] += score == 3
            counts[item][1] += score in (2, 3)
            counts[item][2] += score == "NA"
    if not args.csv:
        print("item | stated in full | at least in part | NA | releases")
        for item, values in counts.items():
            print(item, *values, len(args.paths), sep=" | ")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
