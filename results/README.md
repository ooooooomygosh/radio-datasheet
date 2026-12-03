# Result tables

The CSV files in this folder hold aggregate beam-selection results computed on public measured beam sweeps: mean losses, paired differences with 95 percent intervals, detection rates, and counts. They contain no sweep and no other third-party measurement data. [`NUMBERS.md`](NUMBERS.md) lists the file and the row behind the numbers reported in the article.

## Columns

All CSV files in this folder and in `earlier/`, except `S4_scenes.csv` and `G1_per_receiver_wide.csv`, share one header. Each row is one value.

| Column | Meaning |
|---|---|
| `experiment` | Table identifier. It equals the file name, except that `G1x.csv` carries `G1` and the three `T2*.csv` files carry `T2`. |
| `dataset` | Source collection: `deepsense`, `deepsense-v2v`, `merl`, `yokohama`, `talon_chamber`, and others. The summary rows of `G1.csv`, `G1x.csv`, and `V49.csv` carry `audit`. |
| `receiver` | Receiver the row was computed on, for example `TB1` (DeepSense 6G Testbed 1), `TB4` (Scenario 23), `S41-left`, `V2V-front`, `MERL-AP1`. Summary rows carry `all_receivers` or `all_releases`. |
| `band_ghz`, `n_beams` | Carrier frequency and number of stored beams. Empty on summary rows. |
| `K` | Number of probes read before the decision. 0 on rows that involve no probes. |
| `layout` | Probe layout. `anchor` is beams 8, 24, 40, 56 of 64. `center` is the evenly spaced layout at other probe counts. `midpoint` (in `G1.csv`) puts probe j of K at column floor((j + 0.5) n_beams / K): at four probes, beams 8, 24, 40, 56 of 64 and columns 4, 13, 22, 31 of 36. `X01.csv` adds `offset_01` to `offset_14`, `random_NNN`, and named layouts; the probes are in `note.probe_ids`. In `D1.csv`, `D2.csv`, and `D3.csv` the column says how sweeps were drawn: `scattered` across passes or `contiguous` within one pass. |
| `arm` | Selector, injected error, or tested state. A swept parameter is written `BASE@name=value`. See the glossary below. |
| `ref_arm` | Empty on absolute rows. Otherwise the row is a paired difference against this arm, computed on the same frames, with a 95 percent interval. Summary rows across receivers carry no interval. Three files use the column differently: in `D2.csv` it names the detector, in `D3.csv` the verdict, and in `bench/results/E3.csv` it is `ORACLE` (the loss is measured against the best beam). |
| `scene_group` | Scenes behind the row. `DS7`: the seven main scenes of Testbed 1 (Scenarios 1 to 5, 8, 9). `NEW4`: four other scenes (6, 7, 12, 15). `ALL11`: all eleven. `ALL10`: all eleven without Scenario 12. `S01` to `S15`: one scene. Other receivers use `S23`, `S41`, `S36_S39` (Scenarios 36 to 39), and `day2`. `ALLRX` marks a summary across receivers. Suffixes select a subset, for example `DS7@dr=low` (a tercile of sweep dynamic range) or `DS7@fold=0` (the fitting split); `S01~S06` is a pair of scenes. |
| `metric` | Quantity in `point`. See the list below. |
| `point`, `lo`, `hi` | Value and 95 percent interval. For losses and their differences the interval comes from paired resampling of capture segments within scenes. `lo` and `hi` are empty where no interval was computed. |
| `n_scene`, `n_frame`, `n_segment` | Scenes, evaluation frames, and capture segments behind the row. |
| `local_sweeps` | Local full sweeps used by the arm; 0 means none. Budgets such as 20 or 100 are per scene. Other values are totals, for example 2000 in `G1.csv` (the size of a receiver's training table). In `D1.csv`, `D2.csv`, and `D3.csv` it is the number of sweeps drawn for the check. |
| `note` | JSON object with further fields. See below. |
| `protocol_sha` | SHA-256 digest of the experiment's protocol file. |

Scores are means over frames within a scene, then averaged over scenes with equal weight.

### Metrics

| Metric | Meaning |
|---|---|
| `mean_loss_db`, `q95_loss_db` | Mean and 95th-percentile selection loss in dB. The loss is the power of the best beam of the full sweep minus the power of the chosen beam. |
| `cost_db` | Loss of `arm` minus loss of `ref_arm`. Positive when `arm` is worse. |
| `gain_db` | Loss of `ref_arm` minus loss of `arm`. Positive when `arm` is better. |
| `headroom_db` | Mean loss of `STRONG`. |
| `within1db_acc`, `top1_acc`, `p_loss_gt3db` | Shares of frames with loss at most 1 dB, with the best beam chosen, and with loss above 3 dB. |
| `gain_kept` | Share of the gain of `PUB` over `NOM45` that the arm keeps. |
| `gain_ratio` | Gain over `STRONG` at a delay, divided by the gain at no delay (`X04.csv`). |
| `equiv_local_sweeps`, `crossing_sweeps` | Number of measured sweeps at which the learner named in `ref_arm` (or in `arm`, for `crossing_sweeps`) reaches the loss of the other arm. |
| `sweeps_for_95_power`, `detect_power` | Smallest tested number of sweeps that detects an error in 95 percent of draws; share of draws that detect it. |
| `share`, `count`, `n_receivers_clear` | A share in [0, 1]; a count; the number of receivers whose interval lies above 0.15 dB. |
| `correlation`, `energy_distance` | Pearson correlation; energy distance between two sets of sweeps. |

Files with further metrics name them in the `metric` column, and several explain them in `note.definition`.

### Keys of the `note` object

| Key | Meaning |
|---|---|
| `status` | `ok`; `blocked` or `unsupported_budget` (the value could not be computed, `point` is empty, and `note.reason` says why); `censored` (the answer lies outside the tested range). `V47.csv` also uses `descriptive`. |
| `endpoint` | `mean_loss_db` or `q95_loss_db`. In `A1.csv`, `X02.csv`, and `X04.csv`, some difference rows come in pairs that differ only in this key: the difference of the mean loss and the difference of the 95th-percentile loss. |
| `exposure` | How the scored data had been used. `development_scored`: the row is scored on the evaluation split used throughout the study. `document_only`: computed from published documents or chamber patterns, with no measured sweeps. `development_metadata_only`: computed from positions and other metadata. One further value, in `S5.csv` only, marks rows scored a single time on a part of the data held back until then. |
| `param` | `{"name", "value"}` of a swept parameter. It repeats the `@name=value` part of the arm, for example the shift in `PUB_SETB_SHIFT@shift=2` (`X04.csv`). |
| `censored` | `left`, `right`, or `none`: whether a crossing lies below or above the tested range. |
| `support` | Segments per scene and flags on the interval, for example a scene with a single evaluation segment. |
| `collection`, `in_primary_cohort`, `probe_ids`, `beams_not_in_angular_order` | In `G1.csv` and `G1x.csv`: the public collection of the receiver; whether the row belongs to the 12 receivers of the summary; the probes; a flag for receivers whose column order does not follow angle. |
| `numbers_per_beam`, `bytes` | In `T1.csv`, `T2*.csv`, and `X18.csv`: size of the response description. |

## Arm names

The list covers the files behind the numbers in the article.

Selectors on Testbed 1:

| Arm | Meaning |
|---|---|
| `STRONG` | Keeps the strongest probe. The article calls it the probe rule. |
| `PUB` | Record selector. A lookup compares the probe readings with 2 million synthetic sweeps rendered from the published responses at the default noise floor and takes the beam with the lowest mean loss among the 256 nearest. It uses no local sweeps. |
| `PUB_FIT` | `PUB` with the noise floor fitted to `local_sweeps` local sweeps per scene. At `local_sweeps` = 0 it equals `PUB`. |
| `PUB_TF`; `NET-50000`, `PUB-50000` | A network trained on synthetic sweeps in place of the lookup; the network and the lookup at 50,000 synthetic sweeps each. |
| `NOM45`, `NOM45_FIT` | The same pipeline with an idealized array (textbook pattern of 16 half-wavelength elements, 45 to 135 degree sector) in place of the published responses; with fitted noise floor. |
| `PEAK`, `PEAK_GAIN`, `PEAK_GAIN_W` | Textbook lobes at each beam's published peak angle; with its published peak gain; with its published half-power width (`T1.csv`). |
| `LOCAL_TF`, `M1_KNN`, `LOCAL_KNN` | Learners trained on local measured sweeps only: a network; a lookup whose neighbor count is chosen on the fitting split; a lookup with min(32, `local_sweeps`) neighbors. |
| `LOSO_KNN` | Lookup trained on the measured sweeps of the other six main scenes (`B2.csv`). |

Errors injected on Testbed 1. Each enters the synthetic sweeps of `PUB` unless stated:

| Arm | Meaning |
|---|---|
| `PUB_REV` | Beam order reversed. |
| `PUB_PLUS1`, `PUB_MINUS1` | Index offset of one beam in either direction. |
| `PUB_SWAP16` | Two blocks of 16 beams swapped. |
| `PUB_SQUARE` | Response values squared. |
| `PUB_Q2_ID`, `PUB_Q2_NOID` | Probe readings in a 2 dB differential format, applied to the synthetic and to the measured readings, with or without the identity of the strongest probe. |
| `PUB_PROBE_SWAP` | Measured readings of probes 24 and 40 exchanged (`X04.csv`). |
| `PUB@delay_frames=d` | The choice made from the readings of one frame is scored on the full sweep d frames later (`X04.csv`). |
| `PUB_SETB_SHIFT@shift=s`, `PUB_SETB_DOC@shift=s` | Probes read s beams away from the recorded set; the same probes with a record that states them (`X04.csv`). |
| `PUB@gain_sigma_db=`, `PUB@point_sigma_deg=`, `PUB@quant_db=` | Random gain error per beam, random pointing error per beam, responses rounded to a step (`T2.csv`, `T3.csv`, `V42.csv`). |
| `PUB@prior_rot_deg=`, `PUB@blocked_share=`, `PUB@clutter_db=`, `PUB@prior_narrow=` | Street-model changes: arrival prior turned, direct path removed in a share of frames, clutter power changed, prior squeezed to a fraction of its width (`T4.csv`). |

Arms of `G1.csv`, `G1x.csv`, and `V49.csv` (12 receivers):

| Arm | Meaning |
|---|---|
| `LOCAL_TRUE` | Lookup trained on up to 2,000 of the receiver's own measured sweeps with the correct record. Reference of every cost except `PROBE_SHIFT2`. |
| `REV`, `PLUS1`, `MINUS1`, `SQUARE` | Training table with the beam order reversed, with the index shifted by one, or with the power values squared (a power file read as amplitude). |
| `SWAPQ` | Training table with the two middle quarter-blocks of columns swapped: 16 beams each on 64-beam receivers, 9 columns each on 36-column receivers. |
| `PROBE_SWAP` | The two middle probe readings exchanged at evaluation. |
| `PROBE_SHIFT2`, `LOCAL_SHIFT2_TRUE` | Probes read two beams away from the recorded set; its reference, a table built at the shifted probes. |
| `Q2_ID`, `Q2_NOID` | Readings in 2 dB differential steps, with or without the identity of the strongest probe. |
| `STALE1` | Probe readings of the previous frame. |
| `@stat=median`, `min`, `max`, `clear` | Summary over the receivers with a result (`scene_group` = `ALLRX`); `clear` counts receivers whose interval lies above 0.15 dB. |
| `@stat=all_in_collection`, `any_in_collection`, `worse_than_strong` | In `G1x.csv`: collections in which every receiver, or at least one, clears 0.15 dB; receivers on which the arm is worse than `STRONG`. |
| `@cfg=` | In `G1x.csv`: training tables of 200, 500, 2,000, or all sweeps (`size200` to `sizeAll`); the setting of an earlier run, with all sweeps in the table (`x2`, `historical_replay`); probes shifted by half a spacing (`half`); the difference to `STRONG` (`worse_than_strong`). |
| `@check_n=N` | In `G1x.csv`: share of 200 draws of N check sweeps in which the arm has the lowest loss among five candidate conventions (correct, `REV`, `SWAPQ`, `PLUS1`, `MINUS1`). The sweeps are drawn with replacement from the fitting split. |

Arms of the checks and of the remaining files:

| Arm | Meaning |
|---|---|
| `TRUE`, `REV`, `PLUS1`, `MINUS1`, `SWAP16`, `SQUARE`, `NOM45`, `Q2_ID`, `Q2_NOID` | In `D1.csv`, `D2.csv`, `D3.csv`: the true state of the record under test. `TRUE` is a correct record, so its rows are false-alarm rates. |
| `@test=units` | In `D1.csv`: the test that compares the drop between neighboring beams under the amplitude and the power reading. |
| `FORMAT_GRID` | In `D2.csv`: check of the spacing of stored values against a 2 dB grid. On these rows `ref_arm` holds the true state. |
| `ENERGY_*`, `MODEL_SELECTION_*` | Detector names in `ref_arm` of `D2.csv`: a two-sample test and a comparison of candidate tables. `DEFAULT` and `FIT20` mean the default noise floor and a floor fitted to 20 local sweeps. |
| `STATED`, `VERDICT_CONSISTENT`, `VERDICT_CANNOT_TELL` | In `X10.csv`: the stored beam order tested against the transmitter's bearing (`verdict` 1 agrees, 0 no verdict, −1 contradicts); counts of units by verdict. |
| `FILE_MEAS`, `MEAS_MEAS` | In `S4.csv`: correlation of the average sweep shape predicted from the response file with the measured shape; correlation between measured shapes. |
| `MAP_AGREEMENT`, `MAP_AGREEMENT_OVERLAP` | In `S2.csv`: share of the 36 columns on which the maps inferred for the three access points agree, for two inference methods. |
| `SHARED_ORACLE`, `INFORMED_LEGAL` | In `X08.csv`: the best single beam when two numbering conventions are equally likely; the best beam when the convention is known. |
| `MEDIAN` | In `X05.csv`: median over sectors of a comparison between two published pattern sets, named in `scene_group`. |
| `EDGE_*` | In `A1.csv`: share of frames whose best beam is beam 0 or beam 63. |

## Files

| File | What was varied or measured | Receivers | Use in the article |
|---|---|---|---|
| `A1.csv` | Selectors and injected record errors on all scene groups and single scenes; probe counts 2, 4, 8, 16 | Testbed 1 | Headline gains; cost of errors; Table 1 (responses); Figs. 3(a), 4(a), 5(a) |
| `A2.csv` | Accuracy metrics; extra measurements after the first decision; 5, 6, 8 probes | Testbed 1 | Probe-budget paragraph (extra measurements) |
| `A3.csv` | Gain by tercile of sweep dynamic range; loss against a smoothed reference | Testbed 1 | Not used in the article |
| `B1.csv` | Record selector with 0 to 800 local sweeps per scene against learners trained on local sweeps only | Testbed 1 | Local-sweeps paragraph; Fig. 4; lesson 4 |
| `B2.csv` | Learners trained on measured sweeps of other scenes of the same unit | Testbed 1 | Loss of the lookup trained on other scenes; Fig. 4(b), dotted line; lesson 4 |
| `B3.csv` | Interpolation selectors that use no record | Testbed 1 | Not used in the article |
| `COMMON.csv` | `STRONG`, `PUB`, `NOM45` at four probes, five metrics | Testbed 1 | Same values as the headline rows of `A1.csv` |
| `D1.csv` | Detection of index and unit errors with the transmitter's bearing known, by number of sweeps | Testbed 1; V2V front panel; Scenario 41 panels | Sweeps that reveal errors; Fig. 2 |
| `D2.csv` | Detection without positions: candidate tables against measured sweeps; 2 dB grid check | Testbed 1 | Sweeps that reveal errors; Fig. 2 |
| `D3.csv` | Verdicts of the record check in `checkers/verify_record` by true state and number of sweeps | Testbed 1; V2V front panel; Scenario 41 panels | Twenty-sweep results; one-sided check |
| `G1.csv` | Ten injected errors at 2, 4, 8 probes; per-receiver losses and costs; summaries across receivers | 12 receivers of five collections, plus Testbed 1 on all eleven scenes | Table 1 cost column; Fig. 5(b); 12-receiver section; lesson 1; abstract |
| `G1_per_receiver_wide.csv` | One row per receiver with the four-probe points and intervals of `G1.csv` (own header) | Same | Fig. 5(b) |
| `G1x.csv` | Further rows of the same experiment: table sizes, shifted probes, differences to `STRONG`, counts by collection, choice among five candidate conventions | Same 12 receivers | Counts by collection; receivers where an error puts the lookup behind the probe rule |
| `S2.csv` | Column-to-sector maps inferred from local sweeps; selectors rendered from public chamber patterns of the router model | Three MERL access points | Lesson 3 |
| `S3.csv` | Record selector, idealized array, and reversed order on all points and by route | Yokohama receive rings, 58.32 and 24.15 GHz | Open challenges (Yokohama receive ring) |
| `S4.csv` | Correlations between average sweep shapes: file against measured, scene against scene, panel against panel | Testbed 1 and other DeepSense receivers | Lesson 4 |
| `S4_scenes.csv` | Per-scene table of the eleven Testbed 1 scenes (own header) | Testbed 1 | Setup |
| `S5.csv` | Selectors trained on pooled measured sweeps of other receivers, with stored, mapped, or scrambled column order | Nine DeepSense receivers | Local-sweeps paragraph (pooled sweeps of other receivers) |
| `T1.csv` | Response descriptions from the idealized array up to the full published responses | Testbed 1 | Beam-shape paragraph |
| `T2.csv` | Coarser forms of the responses: angular step, clipping, rounding, rank, lobes (five table seeds) | Testbed 1 | 1 dB steps and record size |
| `T2_absolute_db.csv`, `T2_three_seed.csv` | Mean loss of the `T2.csv` arms; the same analysis with three table seeds | Testbed 1 | Not used in the article |
| `T3.csv` | Errors in the responses: pointing shift, pointing and gain error per beam, lobe width, floor, index shift | Testbed 1 | Pointing error; gain error of 1 dB; Fig. 3(b) |
| `T4.csv` | Errors in the street model: prior rotation, blocked share, clutter, path count, narrowed prior | Testbed 1 | Street-model costs; Fig. 3 |
| `V42.csv` | Independent recomputation of `T1.csv`, `T2.csv`, `T3.csv`, with a finer grid of gain errors | Testbed 1 | Gain error of 0.15 dB; Fig. 3(b) |
| `V45.csv` | Independent recomputation of values from `A1.csv`, `S4.csv`, `D2.csv`, `S2.csv`, `X09.csv`, `X01.csv`; `note.delivered` holds the original value | Testbed 1; MERL | Not used in the article |
| `V46.csv` | Independent recomputation of values from `D1.csv`, `D3.csv`, `T4.csv`, `A3.csv`, `B3.csv`, `X04.csv`, `X02.csv` | Testbed 1 | Mean pointing step between beams |
| `V47.csv` | Independent recomputation of `B1.csv`, with per-scene rows | Testbed 1 | Not used in the article |
| `V48.csv` | Independent recomputation of `B2.csv`, with learners that leave out a whole site | Testbed 1 | Not used in the article |
| `V49.csv` | Independent recomputation of `G1.csv` at four probes, with six resampling seeds | Same 12 receivers | Not used in the article |
| `X01.csv` | Four-probe layouts: 14 evenly spaced offsets, 200 random, named layouts; layout ranking; random-probe reference | Testbed 1 and other receivers | Median gain over the 14 placements; Fig. 5(a) |
| `X02.csv` | Generator and lookup settings changed one at a time and together; replay on the fitting split | Testbed 1 | Setup (19 alternative values; two combined runs; edge beams admitted) |
| `X03.csv` | Responses estimated from sweeps with positions; comparison of scene groups | Testbed 1; V2V front panel | Not used in the article |
| `X04.csv` | Probe timing and probe record: scoring on the next frame, delayed decisions, shifted or reordered probes | Testbed 1; Scenario 41 front panel; V2V front panel | Swapped and stale probe readings; next-frame share; Fig. 3(a) |
| `X05.csv` | Public chamber pattern sets of one router model compared sector by sector | Talon AD7200 patterns; MERL | Not used in the article |
| `X06.csv` | Denser probe layouts, floor removal, spectral-efficiency conversion, report-format variants | Testbed 1 | Not used in the article |
| `X07.csv` | Detection of a wrong record from the probe readings and the chosen beam alone | DeepSense receivers | Not used in the article |
| `X08.csv` | Visibility of errors under other priors and distances; loss floor with two equally likely numbering conventions | Testbed 1 | Not used in the article |
| `X09.csv` | Randomized textbook arrays against the published responses | Testbed 1 | Not used in the article |
| `X10.csv` | Beam order checked against the transmitter's bearing on 39 receiver-and-scene units | DeepSense receivers | 12-receiver section (20 units) |
| `X11.csv` | Yokohama additions: synthetic mirror test, noise-floor source, transmit ring, sample-size planning | Yokohama rings | Not used in the article |
| `X13.csv` | Readings of the response file (as stored, squared, fitted exponent); jitter and training length chosen on the fitting split | Testbed 1 | Not used in the article |
| `X14.csv` | Where to spend extra measurements after the first decision | Testbed 1 | Not used in the article |
| `X15.csv` | Screening from 20 local sweeps whether a response file helps | DeepSense receivers | Not used in the article |
| `X16.csv` | Errors of documented size, additivity of errors, joint fit of floor and jitter | Testbed 1 | Not used in the article |
| `X18.csv` | Records with measured responses for the probe beams only | Testbed 1 | Not used in the article |

The folder `earlier/` holds two tables of an earlier run under their original names. In `earlier/E9.csv` a row with a `ref_arm` is a difference (`arm` minus `ref_arm`) although its metric reads `mean_loss_db` or `q95_loss_db`.

| File | What was measured | Receivers | Use in the article |
|---|---|---|---|
| `earlier/E3.csv` | Loss of the probe rule, gain of a lookup trained on local sweeps, and probe spacing in beamwidths, at 1 to 16 probes | 26 receivers at 24 to 63 GHz | Probe spacing; Fig. 5(a) top axis; lesson 2 |
| `earlier/E9.csv` | Five paired differences on passes over the seven main scenes that were held out and scored once | Testbed 1 | Held-out gain and costs; Fig. 3(a), circles |

The six files in [`../bench/results/`](../bench/results/) are older aggregate tables with a shorter header of 14 columns. They have no `dataset`, band, support, `note`, or digest columns, and `endpoint` and `energy_distance` are columns of their own.

| File | What was measured | Receivers | Use in the article |
|---|---|---|---|
| `A1.csv` | Subset of the four-probe rows of `A1.csv` above | Testbed 1 | Same values |
| `B3.csv` | Guarded interpolation, mean and 95th-percentile loss | Testbed 1 | Not used in the article |
| `E3.csv` | Loss of the probe rule at four probes | 13 receivers | Lesson 2 headroom (the same row is in `earlier/E3.csv`) |
| `E6.csv` | Mean loss against local sweeps per scene, learners and record selectors; every row is also in `B1.csv` above | Testbed 1 | Same values |
| `X4.csv` | Record errors and street-model changes against the default table (`ref_arm` = `PUB_UNIFORM`; `point` is the difference in mean loss), with energy distance | Testbed 1 | Not used in the article |
| `X6.csv` | `STRONG` and `PUB` from 2 to 16 probes | Testbed 1 | Fig. 5(a) |

## DERIVED.json

`DERIVED.json` holds six named values that are not read from one row by its key alone: two thresholds interpolated between rows of `V42.csv`, the smallest and the largest gain among the 19 one-at-a-time runs of `X02.csv`, and the peak levels of the two edge beams in the published response file. Each entry has `value`, `lo`, `hi`, and pointers to its source in `rows` and `csv_lines` (file and line, with the header as line 1). A pointer written `results_extra/NAME.csv` refers to `NAME.csv` in this folder. The two `p0_` entries point to files that are not in this repository; their value is in the entry itself.
