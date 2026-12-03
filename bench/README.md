# Radio Record Bench

Reproduce the seven-scene DeepSense Testbed 1 development result with four probes, a published beam response and zero local training sweeps. The reference reads native beams 8, 24, 40 and 56; loss uses all 64 measured beams. The two reported losses are means within each scene, averaged equally over seven scenes.

## Install

Use Python 3.10 and NumPy 2.2.6 for the tested environment. The plot command additionally uses Matplotlib 3.10.3. Allow 1 GiB of temporary storage for the lookup table and approximately 1 GiB of free memory. The synthetic table is regenerated on each run.

```sh
python3.10 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.2.6
```

## Obtain the public inputs

1. Download the unmodified [DeepSense beam codebook ZIP](https://www.deepsense6g.net/assets/data-collection/DeepSense_beam_codebook.zip) to the package directory. The expected SHA-256 is in `configs/tb1.json`.
2. Open the [DeepSense scenarios catalogue](https://www.deepsense6g.net/scenarios) and select scenarios **1, 2, 3, 4, 5, 8 and 9** on Testbed 1. On each scenario page use its development-dataset download and save the original publisher ZIP in `archives/` as `scenario1.zip`, `scenario2.zip`, and so on. Use the full scenario release that contains the scenario CSV and the individual files under `unit1/mmWave_data/`. Downloads and their terms are controlled by the publisher.
3. From the package directory rebuild the evaluation-only scan cache. This step runs once per copy of the data.

```sh
python rebuild_cache.py archives eval-cache
```

The public row key is (scenario, zero-based **data-record ordinal** in the scenario CSV), excluding the header. The filename suffix and the CSV's `index` field are separate identifiers. The reconstruction verifies the public index identity and split digest, then joins only listed fold-1 row keys to `unit1_pwr_60ghz`. The scenario CSV is a file index. Unlisted metadata lines are skipped before parsing. Each selected pointer opens one individual TXT measurement. No full scenario power matrix is ever loaded. Scan values are real positive linear powers rounded to little-endian float32 in native file order. Per-scene SHA-256 checks verify both ordering and values.

## Reproduce in one command

```sh
./reproduce.sh eval-cache DeepSense_beam_codebook.zip
```

If a copy of the evaluation-only cache already exists, use its directory as the first argument. Each file, e.g. `S01.npz`, must contain exactly the corresponding fold-1 `csv_row` integer keys in split-file order and a float32 `power` array of shape (rows, 64). The seven expected digests are in `configs/cache_sha256.json`. The program prints both scene-equal means, the seven means per arm, and the maximum absolute difference from the six-decimal references. The acceptance tolerance is 0.005 dB.

## Components

| Item | Use |
|---|---|
| `render.py` | Reads the datasheet and response archive and renders synthetic linear sweeps. `--table` writes their four probe features and 64 beam losses directly. |
| `select.py` | Takes the four measured readings per frame. Returns the strongest probe and the minimum-expected-loss action over the 256 nearest synthetic sweeps. |
| `score.py` | Scores those native integer actions against the best of all 64 measured columns. |
| `configs/` | Renderer, lookup, reference, response registration, release identity and cache defaults. Native actions are 1–62 inclusive. |
| `splits/` | Public row IDs, roles (0 fit, 1 evaluation) and capture-segment labels for all eleven study scenes. The headline uses seven evaluation splits. |
| `results/` | Aggregate results of earlier runs that the figure scripts in `../figures/` read. |
| `layout_reference/`, `monitor/` | Exact random-layout reference and online monitoring. Each directory has a README. |
| `../checkers/` | Record check against measured sweeps and loader test vectors. |

Individual stage commands for the same operating point:

```sh
python render.py DeepSense_beam_codebook.zip table --table
python -m bench.data eval-cache probes.npy
python select.py table probes.npy actions.npz
python score.py eval-cache actions.npz --check-anchor
```

For inspection of the renderer, `python render.py DeepSense_beam_codebook.zip example --rows 100` writes the first 100 synthetic full sweeps to `example/power.npy`. Drawing always uses the fixed 100,000-row stream blocks. The response file contains one curve per suffix. The datasheet registers suffix 63−c with native beam c, and file angle 172−θ with geometric angle θ. The renderer uses the published samples as linear power and replaces the first angular sample by its neighbour before interpolation. Exact Euclidean distances on clipped relative-dB probes determine the neighbours. Equal distances are ordered by synthetic row ID, and equal action scores by native ID.
