"""Generate linear-power sweeps from recorded beam responses."""
import hashlib
import struct
import zipfile
import numpy as np

from .config import CONFIG


def mat_vector(data):
    # The publisher's archive uses uncompressed little-endian MAT v5 single or double vectors.
    if data[126:128] != b'IM' or struct.unpack_from('<I', data, 128)[0] != 14:
        raise ValueError("Expected little-endian MAT v5 matrix")
    fields = []
    offset = 136
    while offset < len(data):
        kind, size = struct.unpack_from('<II', data, offset)
        fields.append((kind, data[offset + 8:offset + 8 + size]))
        offset += 8 + ((size + 7) // 8) * 8
    if (len(fields) != 4 or fields[2] != (1, b'beam_pattern') or fields[3][0] not in (7, 9)
            or len(fields[3][1]) != 211 * {7: 4, 9: 8}[fields[3][0]]):
        raise ValueError("Unexpected beam_pattern vector")
    return np.frombuffer(fields[3][1], {7: '<f4', 9: '<f8'}[fields[3][0]])


def response(sheet, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sheet["zip_sha256"]:
        raise ValueError("Response archive digest differs from the datasheet")
    with zipfile.ZipFile(path) as z:
        raw = np.stack([mat_vector(z.read(
            f"DeepSense_beam_codebook/codebook_beams/built_in_beam_pattern_{i}.mat"))
            for i in sheet["column_to_row"]]).astype(float)
    if sheet["first_angle_sample"] == "copy_second":
        raw[:, 0] = raw[:, 1]
    if sheet["response_unit"] == "amplitude":
        raw **= 2
    elif sheet["response_unit"] != "power":
        raise ValueError("Unsupported response unit")
    if sorted(sheet["column_to_row"]) != list(range(64)) or sheet["angle_sign"] not in (-1, 1):
        raise ValueError("Invalid registration")
    file_grid = np.linspace(*sheet["file_angles_deg"])

    def interpolate(triple):
        lo, hi, step = triple
        angle = np.arange(lo, hi + 1e-9, step)
        x = (angle - sheet["angle_offset"]) / sheet["angle_sign"]
        return angle, np.stack([np.interp(x, file_grid, row, left=0, right=0)
                                for row in raw], axis=1)

    angles, fine = interpolate(CONFIG["peak_grid_deg"])
    peaks = angles[fine.argmax(axis=0)]
    return interpolate(CONFIG["grid_deg"])[1], (peaks.min(), peaks.max())


def sweeps(sheet, path, count):
    cfg = CONFIG
    table, sector = response(sheet, path)
    rng = np.random.default_rng(cfg["seed"])
    chunk = cfg["chunk_rows"]
    lo, _, step = cfg["grid_deg"]
    sub, extra = cfg["main_subrays"], cfg["clutter_candidates"]

    def gain(angle):
        indices = np.rint((angle-lo)/step).astype(np.int64)
        return table[np.clip(indices, 0, len(table)-1)]

    for start in range(0, count, chunk):
        theta = rng.uniform(*sector, chunk)
        sub_offsets = rng.standard_normal((chunk, sub))
        present = rng.uniform(size=(chunk, extra)) < cfg["clutter_mean_count"] / extra
        clutter_angle = rng.uniform(*cfg["clutter_sector_deg"], (chunk, extra))
        clutter_strength = rng.standard_normal((chunk, extra))
        floor_noise = rng.standard_normal(chunk)
        jitter = rng.standard_normal((chunk, 64))
        power = np.zeros((chunk, 64))
        for j in range(sub):
            power += gain(theta + cfg["spread_deg"] * sub_offsets[:, j]) / sub
        for j in range(extra):
            on = present[:, j]
            db = np.minimum(cfg["clutter_db"] + cfg["clutter_sd_db"] * clutter_strength[on, j],
                            cfg["clutter_cap_db"])
            power[on] += (10 ** (db / 10))[:, None] * gain(clutter_angle[on, j])
        floor = 10 ** ((cfg["floor_db"] + cfg["floor_sd_db"] * floor_noise) / 10)
        power += floor[:, None] * power.max(axis=1, keepdims=True)
        power *= 10 ** (cfg["jitter_sd_db"] * jitter / 10)
        yield np.maximum(power[:min(count-start, chunk)], cfg["floor_linear"])
