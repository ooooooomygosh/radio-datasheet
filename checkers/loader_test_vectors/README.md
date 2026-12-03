# Known-answer vectors for a beam-sweep loader

Run the self-test from this directory with Python 3.8 or later. It uses the standard library and the files in this directory. All scans and response curves are invented.

```sh
python3 run_vectors.py
python3 run_vectors.py --adapter reference_loader.py
python3 run_vectors.py --adapter my_adapter.py
```

The first two commands exercise the example loader. For the third, provide a Python file exporting the function below. All arguments are ordinary Python objects. A wrapper for an existing file-based loader can locate this bundle using the script location or its own configuration. Each call receives fresh copies of the inputs.

```python
def load_frame(sheet, encoding, frame, responses):
    # sheet is datasheet.json. encoding is the selected entry in sheet["encodings"].
    # frame is one JSON record with frame ID, panel (string), and samples in storage order.
    # responses is a list of {"physical_id": int, "power": [float, ...]} in file order.
    ...
```

Return a dictionary of Python lists, numbers, booleans and None. The checker compares fields in the following order. See `expected.json` for complete hand answers.

| Field | Meaning |
|---|---|
| physical_ids | All four zero-based global beam IDs of this panel, in increasing order |
| valid_mask, power | Boolean validity and linear power per physical ID, with None at each invalid reading |
| peak_angle_deg | Azimuth of peak response per physical ID, in degrees |
| probe_ids, probe_power | Global IDs in declared probe acquisition order, followed in the second list by their linear powers in that same order |
| selected_id, oracle_id | Strongest valid probe and strongest valid full-sweep beam, respectively. Ties go to the smallest global ID. Each field is None if its own candidate set is empty |
| frame_valid, loss_db | Whether a valid decision exists, and ten times the base-ten logarithm of oracle power divided by selected power. An invalid decision has a None loss |

Exit code 0 means all adapter records agreed with the answers and the built-in fault examples gave their specified first mismatches. Exit code 1 includes a JSON report of the first failure. An adapter can raise `NotImplementedError("unsupported ...")` for a declaration it cannot interpret. This yields status `unsupported` and exit code 1. ID, mask and missingness checks are exact. Absolute tolerance is 1e-10 for powers and angles, and 1e-6 dB for loss. The same 1e-6 dB gate applies to the largest pairwise loss difference among the equivalent encodings.

## Reading the fixture

The four input JSON files named in `datasheet.json` store the same twelve panel-specific records. Read `column_to_beam[panel][j]` as the stored ID for column j. Remove the declared ID base. For panel-local IDs, then add the offset for this panel. Apply the same ID conversion to the ordered probe list. Global IDs already identify the panel. The reordered storage columns correspond to panel-local beams [2, 0, 3, 1], whose inverse differs from the forward map.

Remove JSON null and numeric 999 in the stored domain before squaring a linear amplitude or converting power dB to linear power. The four sweep files cover ordinary power, permuted power, one-based panel-local amplitude, and one-based global power dB. The response table always uses zero-based physical IDs and linear relative power. Look up its rows by ID and its columns by their azimuth headings. Each synthetic curve has one peak. Scoring uses the sweep values.

The table gives the first panel's hand calculation. The second panel uses the same values and adds four to every physical ID. In both panels the local probe sequence is [2, 0]. A dash denotes no reading or no decision.

| Frame | Linear power in local ID order | Selected | Oracle | Loss (dB) |
|---|---|---:|---:|---:|
| unique | 1, 4, 2, 8 | 2 | 3 | 10 log10(8/2) |
| tie | 4, 1, 4, 8 | 0 | 3 | 10 log10(8/4) |
| invalid_last | 2, 8, 4, — | 2 | 1 | 10 log10(8/4) |
| missing_probe | 1, 4, —, 2 | 0 | 1 | 10 log10(4/1) |
| no_probes | —, 8, —, 4 | — | 1 | — |
| no_sweep | —, —, —, — | — | — | — |

## Locating a fault

Each counterexample in `fault_examples.py` introduces one adapter error. The harness checks the first failing frame and field for each. To see one through the third-party interface, copy the following to `my_adapter.py` beside the runner and run the third command above.

```python
from reference_loader import load_frame as reference

def load_frame(sheet, encoding, frame, responses):
    encoding["probe_ids"][frame["panel"]].sort()
    return reference(sheet, encoding, frame, responses)
```

| Error | First frame | First field |
|---|---|---|
| Invert the column permutation | p0-unique | power |
| Read linear amplitude as power | p0-unique | power |
| Omit the second panel's offset | p1-unique | physical_ids |
| Export one-based IDs | p0-unique | physical_ids |
| Retain the invalid code 999 | p0-invalid_last | valid_mask |
| Sort the probe sequence | p0-unique | probe_ids |
| Break a physical tie by storage order | p0-tie | selected_id |

The ordered probe fields expose an error even when sorting preserves the strongest beam. The tied-frame ID exposes a different error even when both tied decisions incur exactly the same loss. These checks cover the listed encodings and faults. See D3 for consistency checks on a record whose physical truth is unknown.
