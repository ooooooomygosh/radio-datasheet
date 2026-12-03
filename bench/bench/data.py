"""Read only per-scene, evaluation-only files pinned to the public row allowlist."""
import hashlib
import numpy as np
from .config import ROOT, CONFIG, read_json, eval_rows


def measured(cache):
    parts, scenes = [], []
    hashes = read_json(ROOT/"configs/cache_sha256.json")
    for scene in CONFIG["scene_order"]:
        # Even before opening the power member, verify the independent identity list.
        with np.load(cache/(scene+".npz"), allow_pickle=False) as z:
            if not np.array_equal(z["csv_row"], eval_rows(scene)):
                raise ValueError(f"{scene}: cache must contain exactly the listed development evaluation rows in order")
            power = z["power"]
        if power.shape != (len(eval_rows(scene)),64) or power.dtype != np.dtype("<f4"):
            raise ValueError(f"{scene}: expected a float32 native scan matrix")
        if hashlib.sha256(power.tobytes()).hexdigest() != hashes[scene]:
            raise ValueError(f"{scene}: development scan digest differs; check release, split and units")
        parts.append(power)
        scenes.extend([scene]*len(power))
    return np.vstack(parts).astype(float),np.array(scenes)


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser(description="Extract purchased probes from the development cache.")
    p.add_argument("cache", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    power, _ = measured(a.cache)
    np.save(a.output, power[:, CONFIG["probes"]])
