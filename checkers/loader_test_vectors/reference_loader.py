"""Example adapter for the synthetic two-panel receiver."""
import math


def decode_id(raw, panel, encoding, sheet):
    base = encoding["index_base"]
    if base not in (0, 1):
        raise NotImplementedError("unsupported index_base")
    if encoding["id_scope"] == "global":
        return raw - base
    if encoding["id_scope"] == "panel-local":
        return raw - base + sheet["index_map"]["panel_offsets"][panel]
    raise NotImplementedError("unsupported id_scope")


def linear_power(value, encoding, invalid):
    if value in invalid:
        return None
    representation = (encoding["quantity"], encoding["scale"])
    if representation == ("received power", "linear"):
        power = value
    elif representation == ("amplitude", "linear"):
        power = value ** 2
    elif representation == ("received power", "dB"):
        power = 10 ** (value / 10)
    else:
        raise NotImplementedError("unsupported quantity/scale")
    if not math.isfinite(power) or power <= 0:
        raise ValueError("expected positive finite linear power")
    return power


def strongest(ids, powers):
    valid = [i for i in ids if powers[i] is not None]
    return min(valid, key=lambda i: (-powers[i], i)) if valid else None


def load_frame(sheet, encoding, frame, responses):
    """Return one diagnostic record in the physical-ID coordinate system."""
    panel = frame["panel"]
    labels = encoding["column_to_beam"][panel]
    if len(labels) != len(frame["samples"]) or len(set(labels)) != len(labels):
        raise ValueError("column map and samples must be one-to-one")
    columns = [decode_id(i, panel, encoding, sheet) for i in labels]
    probes = [decode_id(i, panel, encoding, sheet) for i in encoding["probe_ids"][panel]]
    invalid = sheet["units_reference"]["invalid_value_codes"]
    powers = {i: linear_power(v, encoding, invalid) for i, v in zip(columns, frame["samples"])}
    ids = sorted(powers)
    patterns = {row["physical_id"]: row["power"] for row in responses}
    angles = sheet["responses"]["angular_grid_deg"]
    peaks = [angles[patterns[i].index(max(patterns[i]))] for i in ids]
    selected = strongest(probes, powers)
    oracle = strongest(ids, powers)
    return dict(physical_ids=ids, valid_mask=[powers[i] is not None for i in ids],
                power=[powers[i] for i in ids], peak_angle_deg=peaks,
                probe_ids=probes, probe_power=[powers[i] for i in probes],
                selected_id=selected, oracle_id=oracle, frame_valid=selected is not None,
                loss_db=None if selected is None else 10 * math.log10(powers[oracle] / powers[selected]))
