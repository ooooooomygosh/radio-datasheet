"""Scene-equal mean selection loss relative to all 64 measured columns."""
import argparse
import json
from pathlib import Path
import numpy as np
from bench.config import CONFIG
from bench.data import measured


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("predictions", type=Path)
    p.add_argument("--check-anchor", action="store_true")
    a = p.parse_args()
    power, scenes = measured(a.cache)
    result = {}
    with np.load(a.predictions) as archive:
        for name in ("STRONG", "PUB"):
            beam = archive[name]
            if (beam.shape != (len(power),) or beam.dtype.kind not in "iu" or
                    not np.isin(beam, CONFIG["actions"]).all()):
                raise ValueError(f"{name}: expected a legal integer beam per frame")
            loss = 10 * np.log10(power.max(axis=1)/power[np.arange(len(power)), beam])
            per_scene = {s: float(loss[scenes==s].mean()) for s in CONFIG["scene_order"]}
            result[name] = dict(scene_equal_mean_db=float(np.mean(list(per_scene.values()))), per_scene_db=per_scene)
    diff = max(abs(result[k]["scene_equal_mean_db"]-v) for k,v in CONFIG["reference_db"].items())
    print(json.dumps(dict(n_frame=len(power), arms=result, max_absolute_difference_db=diff), indent=2))
    if a.check_anchor and diff > CONFIG["tolerance_db"]:
        raise SystemExit("Anchor reproduction exceeds tolerance")

if __name__ == "__main__":
    main()
