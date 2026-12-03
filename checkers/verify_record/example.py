import json, subprocess, sys
from pathlib import Path
import numpy as np
rng = np.random.default_rng(11)
a = np.linspace(0, 180, 181)
samples = np.exp(-((a - np.linspace(45, 135, 64)[:, None]) / 6)**2) + .001
np.savez("R.npz", angles=a, samples=samples)
Path("X.json").write_text(json.dumps(dict(receiver="demo", column_to_row=list(range(64)), angle_sign=1, angle_offset=0, response_unit="power", report_encoding="continuous")))
for name, n in [("ref", 200), ("query", 20)]: np.save(name + ".npy", samples[:, rng.integers(45, 136, n)].T)
subprocess.run([sys.executable, str(Path(__file__).with_name("verify_record.py")), "--datasheet", "X.json", "--responses", "R.npz", "--sweeps", "query.npy", "--calibrate", "ref.npy"], check=True)
