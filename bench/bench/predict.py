import argparse
from pathlib import Path
import numpy as np
from .config import CONFIG
from .lookup import Lookup


def main():
    p = argparse.ArgumentParser(description="Select native beams given four positive linear readings per frame.")
    p.add_argument("table", type=Path)
    p.add_argument("probes", type=Path, help="N by 4 probe powers in configured order (.npy)")
    p.add_argument("output", type=Path, help="selected framewise actions (.npz)")
    a = p.parse_args()
    lookup = Lookup(*(np.load(a.table/(name+".npy"), mmap_mode="r") for name in ("features", "loss")))
    q = np.load(a.probes)
    pub = lookup.predict(q)
    np.savez(a.output, PUB=pub, STRONG=np.array(CONFIG["probes"])[q.argmax(1)])
