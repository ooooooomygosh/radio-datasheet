# Radio datasheets for beam-sweep datasets

A beam-sweep dataset records two things: the propagation scene, and the radio that measured it. Learned beam selection is trained and scored on such sweeps, and a model trained on one release and used on another radio depends on conventions of the recording radio: which column holds which beam, what the stored numbers mean, which beams were probed and when, how readings were reported, which unit took which scene, and what each beam looks like over angle.

This repository defines a **radio datasheet** that states those six items, ships a template and two checkers, and holds filled datasheets for 15 public measured millimeter-wave releases with the evidence behind every entry.

Browse the datasheets: <https://wireless-dataset-atlas.vercel.app/en/radio/>

## The radio record

| Tier | Item | A full statement gives |
|---|---|---|
| 0 | Beam index map | which file column holds which beam, the index base, where each beam points |
| 0 | Value units and reference | quantity, linear or dB scale, reference level |
| 0 | Probe set, order, and timing | beams measured per sample, their order, dwell or time stamps |
| 0 | Report format | quantization or encoding, clipping, invalid-value codes, whether the beam strongest before encoding stays identifiable |
| 0 | Scene-to-unit map | the radio unit behind each scene and its calibration state |
| 1 | Measured per-beam responses | every swept beam's response over angle, from the unit that took the sweeps |

Tier 0 holds conventions that are known when the data are recorded and take no new measurement to state. Tier 1 is the response layer, which a publisher attaches where confidentiality allows.

## What 15 public releases state

<!-- MATRIX:BEGIN -->
| Item | [TB1](datasheets/deep_sense_tb1.json) | [3-panel](datasheets/deep_sense_s41.json) | [V2V](datasheets/deep_sense_v2v.json) | [FLASH](datasheets/flash.json) | [Yokohama 60](datasheets/yokohama_60.json) | [Yokohama 24](datasheets/yokohama_24.json) | [MERL](datasheets/merl_mmbsf.json) | [Beam map](datasheets/indoor_60ghz_beam_map.json) | [Radio SLAM](datasheets/mmwave_radio_slam.json) | [USC IQ](datasheets/usc_beam_pair_iq_60.json) | [Radio-vision](datasheets/radio_vision_slam_isac.json) | [KU Leuven](datasheets/ku_leuven_26.json) | [WiCON 28](datasheets/wicon_28ghz.json) | [WiCON 29](datasheets/wicon_29ghz.json) | [mMobile](datasheets/mmobile_28.json) | In full |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|--:|
| Beam index map | ◐ | ◐ | ◐ | ◐ | ● | ● | ◐ | ● | ◐ | ◐ | ◐ | ◐ | ● | ● | ◐ | 5 |
| Value units and reference | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ◐ | ● | ● | ◐ | ◐ | ● | ● | ◐ | 5 |
| Probe set, order, and timing | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ● | ◐ | ◐ | ◐ | ◐ | ◐ | 2 |
| Report format | ◐ | ○ | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ◐ | ○ | ◐ | ○ | ○ | ○ | 0 |
| Scene-to-unit map | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | 0 |
| Measured per-beam responses | ● | ○ | ○ | ○ | ◐ | ● | ◐ | ○ | ◐ | ○ | ○ | ◐ | ◐ | ◐ | ◐ | 2 |
<!-- MATRIX:END -->

● stated in full · ◐ stated in part · ○ not stated, or inferred by the auditors. Read from public material in December 2026. Beam map, USC IQ, Radio SLAM, and FLASH were graded from documentation, papers, and public code; their data files sit behind a subscription, a login, or a link that refused access.

Every one of the 90 grades cites its sources, each with a URL and the place inside it (page, section, code lines, or archive member), in [`audit/evidence.csv`](audit/evidence.csv) and [`audit/sources.csv`](audit/sources.csv); the rules are in [`audit/RUBRIC.md`](audit/RUBRIC.md). The grades were assigned in two passes over the sources, and the second pass changed ten of the 90 marks ([`CHANGELOG.md`](CHANGELOG.md)). No release states all six items in full, and none states more than two. The sheets await review by the releases' maintainers: if a grade misreads your release, or the item is documented where we did not look, [open an issue](../../issues/new/choose) and the sheet will be corrected.

## What errors in the record cost

Each error below was injected alone on 12 receivers from five public collections (60 to 63 GHz). A lookup selector reads four probes and picks a beam; the cost is the mean beam-selection loss the error adds, with a paired 95% interval per receiver.

| Error | Median over 12 receivers | Range | Receivers with interval above 0.15 dB |
|---|---:|---:|---:|
| Beam order reversed | 1.49 dB | 0.19 to 6.16 dB | 11 of 12 |
| Two blocks of beams swapped | 3.07 dB | 0.13 to 6.07 dB | 9 of 12 |
| Two probe readings swapped | 1.09 dB | 0.37 to 1.91 dB | 11 of 12 |
| Probe set two beams off the record | 0.50 dB | 0.18 to 4.11 dB | 8 of 12 |
| Power read as amplitude | 0.45 dB | 0.03 to 1.14 dB | 7 of 12 |
| 2 dB report steps, strongest beam unnamed | 0.25 dB | −0.23 to 0.98 dB | 6 of 12 |

Source: [`results/G1.csv`](results/G1.csv), one row per receiver in [`results/G1_per_receiver_wide.csv`](results/G1_per_receiver_wide.csv). The receivers are those on which four probes leave more than 1 dB of headroom; panels of one collection share an environment.

On DeepSense 6G Testbed 1, the one audited release that pairs measured responses with thousands of full sweeps, a selector built from a correct record and no local sweeps gains 1.08 dB over the strongest probe on the seven main scenes and 0.54 dB over all eleven ([`bench/`](bench/) reproduces the seven-scene result from the public release).

## For publishers

1. Copy [`datasheet/radio_datasheet.template.json`](datasheet/radio_datasheet.template.json) and fill it in. Each block cites its source.
2. Run the completeness checker:

   ```sh
   python3 datasheet/check_datasheet.py my_release.json
   ```

3. Ship the JSON with the data. To list the release here and on the website, open a [datasheet submission](../../issues/new/choose).

## For developers

- [`checkers/loader_test_vectors/`](checkers/loader_test_vectors/) are small files with known answers. They confirm that a loader applies an index map, an index base, units, invalid-value codes, and a probe order the way a datasheet states them.
- [`checkers/verify_record/`](checkers/verify_record/) tests a record against measured sweeps: beam order against the transmitter's bearing, amplitude against power, and a 2 dB differential report against a finer one. On Testbed 1, about 20 sweeps at known positions expose a reversed or block-swapped order.

## Contents

| Path | What it holds |
|---|---|
| [`datasheet/`](datasheet/) | Template (version 1.1) and the completeness checker |
| [`datasheets/`](datasheets/) | 15 filled datasheets (JSON) and a one-page PDF of each |
| [`audit/`](audit/) | Rubric, the grade matrix, the evidence table, the cited sources |
| [`checkers/`](checkers/) | Record check against measured sweeps; loader test vectors |
| [`bench/`](bench/) | Reproduces the seven-scene Testbed 1 result from the public DeepSense files |
| [`results/`](results/) | Long-form result tables behind every reported number |
| [`figures/`](figures/) | Scripts that draw the result figures from `results/` |

## Run the checks

```sh
python3 datasheet/check_datasheet.py --selftest
python3 datasheet/check_datasheet.py datasheets/*.json
python3 tools/check_audit.py
(cd checkers/loader_test_vectors && python3 run_vectors.py)
(cd checkers/verify_record && python3 -m unittest discover -s . -v)   # needs NumPy
```

## Cite

See [`CITATION.cff`](CITATION.cff). The accompanying article, *Record the Radio, Not Just the Street: A Datasheet for AI Beam Management Datasets*, is in preparation.

## License

Code is under the [MIT License](LICENSE). Datasheets, audit tables, and result tables are under [CC BY 4.0](LICENSE-DATA.md). The cited sources remain the work of their authors, and no third-party measurement data are redistributed here; see [`NOTICE.md`](NOTICE.md).
