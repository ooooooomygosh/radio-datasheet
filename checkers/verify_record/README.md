# Verify a beam record

Run with Python 3.9+ and NumPy 1.22+. All computations are local. The four measured checks cover coarse index registration, single-beam offset, response units and the differential feedback format. Every verdict includes the statistic, cutoff and number of observations used. Documentary items identify acquisition and provenance questions that require other evidence.

```sh
python3 verify_record.py --datasheet X.json --responses R.npz --sweeps sweeps.npy --bearings b.npy --report out.json
python3 -m unittest discover -s . -v
```

For a synthetic example, run `python3 example.py` in an empty working directory (pass the path to the script). Its ten lines generate tiny input files and print the JSON result. Omit `--report` for standard output. Input errors exit with code 2. A completed check writes its verdict to JSON, including a detected inconsistency.

## Input conventions

Supply one site, one receiver, one panel and complete native storage columns per run. Sweep entries must be finite positive **linear received power** after decoding and removing invalid frames. The `response_unit` declaration applies to the pattern file. The NPZ contains `samples` (one linear nonnegative pattern per file row) and strictly increasing `angles` (degrees along its columns). Array-relative bearings are clockwise from boresight, in degrees, one per sweep. Array pointing uses theta from right end-fire, such that bearing = 90 − theta.

Supply these fields at the top level of the datasheet or under an additional `verification` object. The small four-column example below specifies physical correspondence explicitly.

```json
{
  "receiver": "example-front",
  "site": "site-a",
  "column_to_row": [3, 2, 1, 0],
  "angle_sign": -1,
  "angle_offset": 172,
  "response_unit": "power",
  "report_encoding": "continuous"
}
```

`column_to_row[c]` is the zero-based file row assigned to stored sweep column c. `theta = angle_offset + angle_sign × file_angle`, with sign +1 or −1. Response units are `power` or `amplitude`. Encodings are `continuous` or `q2`; an unspecified format remains unresolved. A prose-only release datasheet can expose its explicit format claim. Add the numeric verification block to test a registration. Spectra and scans alone cannot authenticate a response file, probe dwell time or scene-to-device assignment.

## Commissioning a receiver

Use disjoint, known-good reference sweeps from the **same receiver, site, mounting, scene distribution and sampling design**. Supply aligned reference bearings for the geometric and neighbour-drop margins. A trusted reference datasheet is essential when the query declaration itself is under test. If omitted, the query datasheet is taken as the trusted commissioning record.

```sh
python3 verify_record.py --datasheet claim.json --responses R.npz --sweeps sweeps.npy --bearings b.npy \
  --calibrate ref_sweeps.npy --reference-bearings ref_b.npy --reference-datasheet trusted.json \
  --save-calibration margins.json --report out.json
python3 verify_record.py --datasheet claim.json --responses R.npz --sweeps sweeps.npy --bearings b.npy \
  --calibration margins.json
```

The reference must contain more than N rows. N is the number of query sweeps. Calibration draws 2,000 scattered size-N panels without replacement within each panel. Each statistical check receives an equal share of the 5% nominal error budget. A strict exceedance of its nonnegative upper empirical quantile rejects the item. New receivers and different panel sizes require their own reference. A **nominal** fit rate is a design parameter; held-out false alarms must be measured.

Bundled development profiles match the raw response digest, receiver, site, angle convention, width and exact N. For example, the studied TB1 S01 profile uses receiver `TB1`, site `S01`, the published 64-row linear samples in file-suffix order (first sample replaced by the second), `angles=linspace(-4,176,211)`, sign −1 and offset 172. The trusted mapping is 63−c. The profiles assume the original scattered within-scene draws, fit-registered bearing convention and same installation. Other uses should provide a commissioning reference. Without a matching calibration, statistical margins remain unavailable. The four-anchor grid test can still give a verdict.

## Reading the result

- **Coarse index map.** Compare stated, reversed and exchanged middle quarters (when the panel width is divisible by four). With at least three bearings, test the improvement in Spearman correlation of strongest-column pointing versus bearing. Independently compare relative 16-nearest-row distances between candidate renderings. The portable model generates 1,024 shared synthetic sweeps with five sub-rays, twelve possible secondary paths, isotropic floor and per-column jitter. Features are dB relative to the row peak with a −35 dB floor. A rejection by either calibrated test flags the coarse map. Candidate comparisons depend on the simulated propagation prior.
- **Offset.** A one-beam shift can be absorbed into a fitted heading. It remains `cannot_tell` at every N without independent heading information. With independently registered bearings, set `independent_heading: true` and provide a numeric `heading_error_deg` below half the typical adjacent pointing step. The calibrated median absolute angular-error advantage then tests endpoint-clipped ±1 shifts. Declare these fields for both the commissioning and query records. An alarm on a different item does not identify an offset.
- **Response units.** At the measured bearing, compare the observed strongest-to-adjacent drops with predictions under the two unit readings. The statistic is the difference between the two median absolute dB residuals; edge beams use their available neighbour.
- **Feedback format.** On a native 64-column sweep, check differential powers on columns 8, 24, 40 and 56 against a 2 dB grid within 0.0001 dB. Any off-grid difference contradicts a grid declaration. All-flat anchors are ambiguous. This tests the stored anchor report, so a downstream feedback encoder must be evaluated on its encoded values. The grid carries no evidence for presence of a strongest-beam side channel.
- **Whole-record verdict.** An inconsistency on any of these four items gives `inconsistent`. Otherwise unresolved items give `cannot_tell`; all four checked and consistent gives `consistent`. A compatible item means the tested alternatives failed to clear the margin. Documentary and optional monitoring evidence are reported separately.

Absolute two-sample rejection is unsuitable here. On DS7, the unadjusted absolute permutation check rejected the correct table on every N=50 evaluation draw. Differences between two plausible candidate renderings can still be informative. This tool uses only relative candidate fit, neighbour-drop residuals and explicit grid evidence.

## Optional online telemetry

Pass `--monitor telemetry.npz` to add a K+1 subcheck to the JSON. Provide one-dimensional `lift` and `predicted_lift` arrays and aligned known-good `reference_lift` and `reference_prediction` arrays for the same receiver. Lift is the measured dB advantage of the recommended beam over the strongest probe. Predicted lift is the record's predicted advantage over that same probe. The monitor checks mean measured-minus-predicted lift and raw mean lift against two lower 5% reference quantiles. For the raw-lift guard, centre the reference-window means by their overall reference mean. Either low-tail event raises the advisory flag. The telemetry calculation uses zero full sweeps; the enclosing command also runs the requested full-sweep checks.
