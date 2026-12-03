"""Single-error adapter examples and their independently specified witnesses."""
from copy import deepcopy
from reference_loader import decode_id, load_frame

# (fault, encoding, first frame, first mismatching field)
WITNESSES = [
    ("column_direction", "permuted_global_power", "p0-unique", "power"),
    ("amplitude_as_power", "permuted_local_amplitude_one_based", "p0-unique", "power"),
    ("omit_panel_offset", "permuted_local_amplitude_one_based", "p1-unique", "physical_ids"),
    ("one_based_id", "permuted_global_power_db_one_based", "p0-unique", "physical_ids"),
    ("keep_invalid_code", "global_power", "p0-invalid_last", "valid_mask"),
    ("sort_probe_order", "global_power", "p0-unique", "probe_ids"),
    ("file_order_tie", "permuted_global_power", "p0-tie", "selected_id"),
]


def faulty_frame(fault, sheet, encoding, frame, responses):
    sheet, encoding = deepcopy((sheet, encoding))
    panel = frame["panel"]
    columns = encoding["column_to_beam"][panel]
    if fault == "column_direction":
        # Treat the column-to-beam list as a beam-to-column list.
        start = min(columns)
        encoding["column_to_beam"][panel] = [start + columns.index(i) for i in sorted(columns)]
    elif fault == "amplitude_as_power":
        encoding["quantity"] = "received power"
    elif fault == "omit_panel_offset":
        sheet["index_map"]["panel_offsets"][panel] = 0
    elif fault == "keep_invalid_code":
        sheet["units_reference"]["invalid_value_codes"] = [None]
    elif fault == "sort_probe_order":
        encoding["probe_ids"][panel].sort()

    result = load_frame(sheet, encoding, frame, responses)
    if fault == "one_based_id":
        # Adapter exports one-based labels to a consumer expecting physical zero-based IDs.
        for key in ("physical_ids", "probe_ids"):
            result[key] = [i + 1 for i in result[key]]
        for key in ("selected_id", "oracle_id"):
            if result[key] is not None:
                result[key] += 1
    elif fault == "file_order_tie" and result["frame_valid"]:
        powers = dict(zip(result["probe_ids"], result["probe_power"]))
        ids = [decode_id(i, panel, encoding, sheet) for i in columns]
        available = [i for i in ids if powers.get(i) is not None]
        result["selected_id"] = max(available, key=powers.get)
    return result
