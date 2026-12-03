# Result tables

Aggregate beam-selection results on public measured beam sweeps: the rows behind the figures and the reported numbers of the article. The tables hold means, paired differences with 95 percent intervals, detection rates, and counts, and no third-party measurement data. [`NUMBERS.md`](NUMBERS.md) names the row behind each reported number.

## Files

| File | Rows | What it holds | Backs |
|---|---:|---|---|
| `A1.csv` | 59 | Testbed 1: probe rule, record selector, idealized array, and injected record errors, at 2 to 16 probes | Headline gain; cost of errors; Table 1 (responses); Figs. 3(a), 4, 5 |
| `A2.csv` | 10 | Testbed 1: one more beam measured after the first choice, with and without the record | Probe-budget paragraph |
| `B1.csv` | 23 | Testbed 1: record selector with its noise floor fitted to local sweeps; learners trained on local sweeps only | Local-sweeps paragraph; Figs. 4(a), 5(a) |
| `B2.csv` | 2 | Testbed 1: lookups trained on the unit's measured sweeps from other scenes | Fig. 5(a), dotted line; lesson 5 |
| `D1.csv` | 2 | Sweeps at known positions needed to flag a reversed index and squared values | Checks paragraph; Fig. 2 |
| `D2.csv` | 4 | Detection from 10 sweeps without positions: a 2 dB report grid; the idealized array | Checks paragraph; Fig. 2 |
| `D3.csv` | 3 | Verdicts of the record check in `checkers/verify_record` at 20 sweeps | Checks paragraph; abstract; open challenges |
| `G1.csv` | 120 | Six injected errors on 12 receivers at four probes: losses and costs per receiver, summaries across receivers | Table 1 cost column; Fig. 3(b); 12-receiver paragraphs; lesson 1; abstract |
| `G1_per_receiver_wide.csv` | 13 | The four-probe points and intervals of `G1.csv`, one row per receiver (own header) | Fig. 3(b) |
| `G1x.csv` | 41 | Same receivers: counts by collection, the lookup with an error against the probe rule, choice among five conventions from 20 sweeps | 12-receiver paragraphs; open challenges |
| `S2.csv` | 2 | Agreement of the column-to-sector maps inferred for three access points | Lesson 4 |
| `S4.csv` | 2 | Correlation between the sweep shape predicted from the response file and the measured shape | Lesson 5 |
| `S4_scenes.csv` | 11 | The eleven Testbed 1 scenes: group, site, frame counts (own header) | Setup |
| `S5.csv` | 1 | Lookup trained on the pooled sweeps of eight other receivers, scored on Testbed 1 | Local-sweeps paragraph |
| `T1.csv` | 1 | Textbook lobes with each beam's published peak angle, gain, and width | Beam-shape paragraph |
| `T2.csv` | 1 | Responses stored in 1 dB steps: gain kept and record size | Precision paragraph; lesson 2; abstract |
| `T3.csv` | 10 | Random gain and pointing errors per beam in the responses | Precision paragraph; Fig. 4(b) |
| `T4.csv` | 14 | Changes to the street model: arrival prior, blockage, clutter | Cost paragraph; Figs. 3(a), 4(b) |
| `V42.csv` | 8 | Gain errors of 0.05 to 1 dB per beam | Precision paragraph; Fig. 4(b) |
| `V46.csv` | 1 | Mean step in pointing angle between neighboring beams | Checks paragraph |
| `X01.csv` | 249 | Four-probe layouts: 14 evenly spaced placements, 200 random layouts, named layouts | Probe-budget paragraph; Fig. 5(b) |
| `X02.csv` | 19 | Generator and lookup settings changed one at a time | Robustness paragraph |
| `X04.csv` | 17 | Probe record on Testbed 1: swapped or old readings, shifted probe set, scoring on the next frame | Cost paragraph; robustness paragraph; Fig. 3(a) |
| `earlier/E3.csv` | 6 | Probe spacing in beamwidths; headroom and gain of a local learner at Scenario 35 | Probe-budget paragraph; Fig. 5(b), top axis; lesson 3 |
| `earlier/E9.csv` | 3 | Held-out passes over the main scenes: gain and two costs | Robustness paragraph; Fig. 3(a), circles |
| `DERIVED.json` | 5 | Values that are not one row of a table | Setup; precision paragraph |
| `../bench/results/X6.csv` | 20 | Probe rule and record selector from 2 to 16 probes | Fig. 5(b) |

## Columns

`S4_scenes.csv` and `G1_per_receiver_wide.csv` have their own headers. `../bench/results/X6.csv` has a shorter header without `dataset`, band, support, and `note` columns. All other tables share these columns:

| Column | Meaning |
|---|---|
| `experiment` | Table identifier |
| `dataset`, `receiver` | Source collection and receiver, for example `TB1` (DeepSense 6G Testbed 1), `TB4` (Scenario 23), `S41-left`, `V2V-front`, `MERL-AP1`, `S35` (Scenario 35). Summary rows carry `all_receivers`. |
| `band_ghz`, `n_beams` | Carrier frequency and number of stored beams |
| `K` | Number of probes read before the decision; 0 where no probes are involved |
| `layout` | Probe layout. `anchor` is beams 8, 24, 40, 56 of 64; `center` is the evenly spaced layout at other probe counts; `midpoint` is beams 8, 24, 40, 56 of 64 and columns 4, 13, 22, 31 of 36. In `X01.csv` the probes of each layout are in `note.probe_ids`. In `D1.csv`, `D2.csv`, `D3.csv`, `scattered` means sweeps drawn across passes. `mapping` and `full_sweep` mark rows that involve no probes. |
| `arm` | Selector, injected error, or tested state; a parameter is written `BASE@name=value` |
| `ref_arm` | Empty on absolute rows. Otherwise the row is a paired difference against this arm on the same frames. In `D2.csv` it names the detector or the true state, in `D3.csv` the verdict; `ORACLE` means the loss is measured against the best beam. |
| `scene_group` | `DS7`: the seven main scenes of Testbed 1 (Scenarios 1 to 5, 8, 9). `NEW4`: the four other scenes (6, 7, 12, 15). `ALL11`: all eleven. `S01` to `S09`: one scene. Other receivers: `S23`, `S35`, `S41`, `S36_S39`, `day2`. `ALLRX`: summary across receivers. `eval` and `fit`: a receiver's evaluation and fitting split. `earlier/E9.csv` has one group of its own, the held-out passes over the main scenes. |
| `metric` | `mean_loss_db`: mean selection loss. `cost_db`: loss of `arm` minus loss of `ref_arm`. `gain_db`: loss of `ref_arm` minus loss of `arm`. `headroom_db`: loss of the probe rule. `within1db_acc`: share of choices within 1 dB of the best beam. `gain_kept`: share of the gain of `PUB` over `NOM45` that the arm keeps. `gain_ratio`: gain at a delay over gain at no delay. `equiv_local_sweeps`: local sweeps per scene at which the learner in `ref_arm` matches the arm. `sweeps_for_95_power`: smallest tested number of sweeps that detects in 95 percent of draws. `detect_power`, `share`: shares in [0, 1]. `count`, `n_receivers_clear`: counts. `correlation`. `spacing_beamwidths`: probe spacing. `mean_gain_median_db`: median over layouts of the mean gain. |
| `point`, `lo`, `hi` | Value and 95 percent interval, from paired resampling of capture segments within scenes. In `earlier/E9.csv` a row with a `ref_arm` stores `arm` minus `ref_arm` under `mean_loss_db`. |
| `n_scene`, `n_frame`, `n_segment` | Scenes, evaluation frames, and capture segments behind the row |
| `local_sweeps` | Local full sweeps used by the arm; budgets such as 20 or 100 are per scene, 2000 in `G1.csv` is a receiver's training table. In `D1.csv` to `D3.csv`, the number of sweeps drawn. |
| `note` | JSON object. `status` is `ok` where the row holds a value. `endpoint` separates the mean loss from the 95th-percentile loss where both exist. Further keys: `collection`, `in_primary_cohort` (the 12 receivers of the summary), `beams_not_in_angular_order`, `n_receivers_scored` in `G1.csv`; `draws` in `G1x.csv`; `table_seeds` in `V42.csv`; `nominal_interval_ms` in `X04.csv`; `bytes` in `T2.csv`; `reference_sweeps_by_scene` in `D3.csv`; `adjacent_steps_deg` in `V46.csv`. |
| `protocol_sha` | SHA-256 digest of the experiment's protocol file |

Scores are means over frames within a scene, averaged over scenes with equal weight.

## Arm names

| Arm | Meaning |
|---|---|
| `STRONG` | Keeps the strongest probe: the probe rule |
| `PUB` | Record selector: a lookup over 2 million synthetic sweeps rendered from the published responses at the default noise floor, 256 nearest neighbors, no local sweeps |
| `PUB_FIT` | `PUB` with the noise floor fitted to `local_sweeps` local sweeps per scene; equal to `PUB` at 0 |
| `PUB_TF`; `NET-50000`, `PUB-50000` | A network in place of the lookup; network and lookup at 50,000 synthetic sweeps each |
| `PUB_FULL_ACTION`, `PUB@actions=0-63` | `PUB` allowed to pick the two edge beams as well |
| `NOM45`, `NOM45_FIT` | The same pipeline with an idealized array of 16 half-wavelength elements; with fitted noise floor |
| `PEAK_GAIN_W` | Textbook lobes with each beam's published peak angle, peak gain, and half-power width |
| `PUB_REV`, `PUB_PLUS1`, `PUB_MINUS1`, `PUB_SWAP16`, `PUB_SQUARE` | Synthetic sweeps with the beam order reversed, the index shifted by one, two blocks of 16 beams swapped, or the response values squared |
| `PUB_Q2_ID`, `PUB_Q2_NOID` | Readings in a 2 dB differential format, with or without the identity of the strongest probe |
| `PUB_PROBE_SWAP` | Measured readings of probes 24 and 40 exchanged |
| `PUB@delay_frames=1`; `PAIR_RULE@delay_frames=1` | The choice from one frame scored on the next frame; share of frames with a verified next frame, with the frame interval in the note |
| `PUB_SETB_SHIFT@shift=2`, `PUB_SETB_DOC@shift=2` | Probes read two beams away from the recorded set; the same probes with a record that states them |
| `PUB@gain_sigma_db=`, `PUB@point_sigma_deg=`, `PUB@quant_db=` | Random gain error per beam, random pointing error per beam, responses rounded to a step |
| `PUB@prior_rot_deg=`, `PUB@blocked_share=`, `PUB@clutter_db=`, `PUB@prior_narrow=`, `PUB_NLOS` | Street model with the arrival prior turned, the direct path removed in a share of frames, the clutter power changed, the prior squeezed to a fraction of its width, or ray-traced paths without a direct path |
| `PUB@floor_mean_db=`, `@floor_spread_db=`, `@jitter_db=`, `@neighbors=`, `@table_rows=` | One generator or lookup setting changed |
| `PUB_TOP@r=1` | Record selector that also measures its best predicted beam and keeps the best measured beam |
| `STRONG_DIR@r=1`, `STRONG_MID@r=1`, `STRONG_NB@r=1`, `INTERP_GUARD_TOP@r=1` | Probe rule with one more beam measured: toward the second-strongest probe, at the midpoint of a gap beside the strongest probe, next to the strongest probe, or at the vertex of a parabola through the probes |
| `LOCAL_TF`, `M1_KNN`, `LOCAL_KNN` | Learners trained on local measured sweeps only: a network and two lookups |
| `LOSO_KNN`, `LOSO11_KNN` | Lookup trained on the measured sweeps of the other six main scenes, or of the other ten scenes |
| `POOL_MAP` | Lookup trained on the pooled sweeps of the eight other 64-beam DeepSense receivers, none from the target |
| `LOCAL_TRUE` | In `G1.csv`: lookup trained on up to 2,000 of the receiver's own sweeps with the correct record; reference of the costs |
| `REV`, `SWAPQ`, `SQUARE` | In `G1.csv`: training table with the beam order reversed, the two middle quarter-blocks swapped, or the power values squared |
| `PROBE_SWAP`, `PROBE_SHIFT2`, `Q2_NOID` | In `G1.csv`: the two middle probe readings exchanged; probes read two beams away from the recorded set (reference `LOCAL_SHIFT2_TRUE`, a table built at those probes); 2 dB differential readings without the identity of the strongest probe |
| `@stat=median`, `min`, `max`, `clear` | Summary over the 12 receivers; `clear` counts receivers whose interval lies above 0.15 dB |
| `@stat=all_in_collection`, `@stat=worse_than_strong`, `@cfg=worse_than_strong` | In `G1x.csv`: collections in which every receiver clears 0.15 dB; receivers on which the arm is worse than `STRONG`; the difference to `STRONG` per receiver |
| `LOCAL_TRUE@check_n=20` | In `G1x.csv`: share of draws of 20 sweeps, with replacement, in which the stated convention has the lowest loss among five candidates |
| `TRUE`, `REV`, `SWAP16`, `SQUARE@test=units`, `NOM45`, `FORMAT_GRID` | In `D1.csv`, `D2.csv`, `D3.csv`: the state of the record under test (`TRUE` is a correct record); the neighbor-drop test of amplitude against power; the check of stored values against a 2 dB grid |
| `D1_UNIT_READING` | In `V46.csv`: share of sweeps whose neighbor drop fits the power reading; the note holds the mean pointing step |
| `FILE_MEAS` | Correlation of the sweep shape predicted from the response file with the measured shape |
| `MAP_AGREEMENT`, `MAP_AGREEMENT_OVERLAP` | Share of the 36 columns on which the maps inferred for the three access points agree, for two inference methods |

## DERIVED.json

Five named values. One is a threshold interpolated between rows of `V42.csv`, two are the smallest and the largest gain among the 19 rows of `X02.csv`, and two are the peak levels of the edge beams in the published response file of Testbed 1. Each entry has `value`, `lo`, `hi`, and either pointers to its rows (`rows`, and `csv_lines` with file and line, the header being line 1) or a `source`.
