"""Render synthetic linear sweeps or the sufficient arrays for lookup."""
import argparse
from pathlib import Path
import numpy as np
from bench.config import CONFIG, ROOT, read_json
from bench.synthesis import sweeps
from bench.lookup import features


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("responses", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--datasheet", type=Path, default=ROOT/"configs/tb1.json")
    p.add_argument("--rows", type=int, default=CONFIG["table_rows"])
    p.add_argument("--table", action="store_true", help="write relative features and 64 losses for lookup")
    a = p.parse_args()
    if a.rows <= 0:
        p.error("rows must be positive")
    a.output.mkdir(exist_ok=True, parents=True)
    def create(name, width, dtype):
        return np.lib.format.open_memmap(a.output/(name+".npy"), mode="w+", dtype=dtype, shape=(a.rows, width))
    if a.table:
        x, y = create("features", len(CONFIG["probes"]), "f4"), create("loss", 64, "f4")
    else:
        linear = create("power", 64, "f8")
    pos = 0
    for power in sweeps(read_json(a.datasheet), a.responses, a.rows):
        sl = slice(pos, pos + len(power))
        if a.table:
            x[sl] = features(power[:, CONFIG["probes"]])
            y[sl] = 10 * np.log10(power.max(axis=1, keepdims=True) / power)
        else:
            linear[sl] = power
        pos += len(power)

if __name__ == "__main__":
    main()
