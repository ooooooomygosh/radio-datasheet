# Sources and third-party material

The datasheets and the evidence tables describe the public documentation of the audited releases and cite each source with its URL and locator. The cited material remains the work of its authors. The release behind each datasheet is named in the datasheet's `release` block.

No measurement data of any release are redistributed here.

- `bench/splits/` lists public row identifiers of DeepSense 6G scenarios. The scenario archives and the beam codebook are downloaded from the publisher (<https://www.deepsense6g.net>) and stay under the publisher's terms. Please cite A. Alkhateeb et al., "DeepSense 6G: A large-scale real-world multi-modal sensing and communication dataset," *IEEE Communications Magazine*, 2023.
- `results/` holds aggregate statistics computed from DeepSense 6G scenarios (Testbed 1 including Scenario 35, Scenario 23, Scenario 41, Scenarios 36 to 39) and from the MERL mmBSF release (<https://www.merl.com/demos/mmBSF>). Rows are means and intervals over frames; no sweep is reproduced.
- `checkers/loader_test_vectors/` and the example in `checkers/verify_record/` use invented values.

## Citing the audited releases

The datasheets name every release they describe. Users of those releases should cite them as their publishers ask:

- **WiCON 28 GHz and 29 GHz channel traces.** "The millimeter-wave datasets were provided by the WiCON research group at the University of Arizona, Department of Electrical and Computer Engineering." The 28 GHz archive asks for a citation of the MAMBA paper (<https://doi.org/10.1109/INFOCOM41043.2020.9155408>) and the 29 GHz archive for the FastLink paper (<https://doi.org/10.1145/3242102.3242105>); see <https://wicon.arizona.edu/software>.
- **Yokohama dual-band channel sounding.** Dataset: <https://doi.org/10.5281/zenodo.21109349>. The laboratory asks for a citation of H. Tsukada, N. Suzuki, B. Bag, R. Takahashi, and M. Kim, "Millimeter-wave urban cellular channel characterization and recipe for high-precision site-specific channel simulation," *IEEE Transactions on Vehicular Technology*, vol. 74, no. 3, 2025 (<https://doi.org/10.1109/TVT.2024.3492719>).
- **MERL mmBSF.** T. Koike-Akino et al., "Fingerprinting-based indoor localization with commercial MMWave WiFi: A deep learning approach," *IEEE Access*, 2020.
- **Indoor 60 GHz Radio Channel Map, Radio SLAM, USC beam-pair I/Q, Radio-Vision SLAM, KU Leuven 26 GHz, FLASH, mMobile.** Cite the record or paper linked in the `release` block and in the sources of each datasheet.
