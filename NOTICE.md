# Sources and third-party material

The datasheets, the evidence table, and the source cards quote short passages from the public documentation of the audited releases. Each passage is given with its URL and locator, and remains the work of its authors. The release behind each datasheet is named in the datasheet's `release` block.

No measurement data of any release are redistributed here.

- `bench/splits/` lists public row identifiers of DeepSense 6G scenarios. The scenario archives and the beam codebook are downloaded from the publisher (<https://www.deepsense6g.net>) and stay under the publisher's terms. Please cite A. Alkhateeb et al., "DeepSense 6G: A large-scale real-world multi-modal sensing and communication dataset," *IEEE Communications Magazine*, 2023.
- `results/` holds aggregate statistics computed from DeepSense 6G scenarios (Testbed 1, Scenario 23, Scenario 41, Scenarios 36 to 39) and from the MERL mmBSF release (<https://www.merl.com/demos/mmBSF>). Rows are means and intervals over frames; no sweep is reproduced.
- `checkers/loader_test_vectors/` and the example in `checkers/verify_record/` use invented values.
