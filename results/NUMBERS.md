# Where each reported number comes from

One row per number, or small group of numbers, reported in the article *Record the Radio, Not Just the Street: A Datasheet for AI Beam Management Datasets*. A row names the quantity, gives the value as the article reports it, and points to the file and the row that hold it.

How to read a row:

- Paths are relative to the repository root.
- For the result tables the key lists `K / layout / arm / ref_arm / scene_group / metric`. A dash stands for an empty `ref_arm`. `receiver=`, `local_sweeps=`, and `note.<key>=` are added where the six fields do not single out one row.
- The value is in the column `point`, and its 95 percent interval in `lo` and `hi`. The article rounds `point`. Where the reported value is a word or a bound, the stored value follows in parentheses.
- A row with a `ref_arm` is a paired difference: `cost_db` is `arm` minus `ref_arm`, and `gain_db` is `ref_arm` minus `arm`.
- Entries of `results/DERIVED.json` are given by key.
- [`README.md`](README.md) explains the columns and the arm names.

## Abstract

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Reversed beam index, median over 12 receivers of the mean loss added | 1.5 dB | `results/G1.csv` | `4 / midpoint / REV@stat=median / LOCAL_TRUE / ALLRX / cost_db` |
| Two swapped probe readings, median over 12 receivers | 1.1 dB | `results/G1.csv` | `4 / midpoint / PROBE_SWAP@stat=median / LOCAL_TRUE / ALLRX / cost_db` |
| Record selector gain over the strongest probe, seven main scenes, no local sweeps | 1.08 dB | `results/A1.csv` | `4 / anchor / PUB / STRONG / DS7 / gain_db` |
| Same gain over all eleven scenes | 0.54 dB | `results/A1.csv` | `4 / anchor / PUB / STRONG / ALL11 / gain_db` |
| Gain over all eleven scenes with the noise floor fitted to 20 local sweeps per scene (the row stores selector minus probe rule, so the gain is the negative of `point`) | 0.73 dB | `results/B1.csv` | `4 / anchor / PUB_FIT / STRONG / ALL11 / cost_db · local_sweeps=20` |
| Share of draws of 20 sweeps at known positions in which a reversed index is flagged | twenty sweeps (flagged in 99.96 percent of draws) | `results/D3.csv` | `receiver=TB1 · 0 / scattered / REV / inconsistent / DS7 / share · local_sweeps=20` |
| Releases audited; none with all six items in full | 15; none | `audit/grades.csv` | 15 rows; no row has grade 3 in all six item columns |

## Audit and Table 1 matrix

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Releases and repositories in the audit | 15 in 13 | `audit/RUBRIC.md`, `audit/grades.csv` | "Scope" paragraph; 15 rows |
| Grades, each with a quotation, a URL, and a locator | 90 | `audit/evidence.csv` | 90 rows; `quotation`, `source_url`, `locator` filled in every row |
| Releases stating each item in full: index map, units, probe record, report format, scene-to-unit map, responses | 7, 5, 2, 0, 0, 3 | `audit/grades.csv` | count of grade 3 in columns `index_map`, `units_reference`, `probe_set_order_timing`, `report_format`, `scene_unit_map`, `responses` |
| Most items any release states in full | three | `audit/grades.csv` | row `mmwave_radio_slam` (three grades of 3); no row has more |
| Releases with measured responses in full | Testbed 1, Yokohama 60, Yokohama 24 | `audit/grades.csv` | rows with `responses` = 3 |
| Releases graded from public documentation only | FLASH, Beam map, Radio SLAM, USC IQ | `audit/grades.csv` | rows with `graded_from` = public documentation |
| Releases that name the unit behind each scene; releases that record its calibration state | 12 of 15; none | `audit/evidence.csv` | rows with `item` = scene_unit_map: `required_entries_stated` is 2 of 3 in 12 rows and 1 of 3 in `yokohama_60`, `yokohama_24`, `radio_vision_slam_isac`; `finding` names the entry left open |
| Grades that turn on how a rule is read; largest change of an in-full count under the other readings | six; at most one | `audit/RUBRIC.md` | section "Where a second reading is defensible" |
| Rubric exemptions met | none | `audit/RUBRIC.md` | sentence under the table "Required entries" |
| Marks of the Table 1 matrix | full, part, open circle | `audit/grades.csv` | grade 3, grade 2, grade 0 or 1 |
| Testbed 1: each sweep carries a time of capture; no capture date or calibration entry per scene | as stated | `audit/evidence.csv`, `results/S4_scenes.csv` | rows `deep_sense_tb1` / `probe_set_order_timing` and `scene_unit_map`; columns `date_first`, `date_last` (all "unknown") |

## Table 1, cost column

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Reversed index: median and range over 12 receivers, four probes | 1.49 (0.19 to 6.16) dB | `results/G1.csv` | `4 / midpoint / REV@stat=median, @stat=min, @stat=max / LOCAL_TRUE / ALLRX / cost_db` |
| Power read as amplitude (training values squared): median and range over 12 receivers, four probes | 0.45 (0.03 to 1.14) dB | `results/G1.csv` | `4 / midpoint / SQUARE@stat=median, @stat=min, @stat=max / LOCAL_TRUE / ALLRX / cost_db` |
| Two swapped probe readings: median and range over 12 receivers, four probes | 1.09 (0.37 to 1.91) dB | `results/G1.csv` | `4 / midpoint / PROBE_SWAP@stat=median, @stat=min, @stat=max / LOCAL_TRUE / ALLRX / cost_db` |
| 2 dB report steps without the identity of the strongest beam: median and range over 12 receivers, four probes | 0.25 (−0.23 to 0.98) dB | `results/G1.csv` | `4 / midpoint / Q2_NOID@stat=median, @stat=min, @stat=max / LOCAL_TRUE / ALLRX / cost_db` |
| Idealized array in place of the measured responses, Testbed 1, seven main scenes, default noise floor | 1.68 dB | `results/A1.csv` | `4 / anchor / NOM45 / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |

## Case study setup

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Measurement points per band in the Yokohama sets | 92 | `results/S3.csv` | `note.points_in_release_band` in every row (receivers `Y60-rx-ring`, `Y24-rx-ring`) |
| Directions per beam in the Testbed 1 response file | 211 | `audit/evidence.csv` | row `deep_sense_tb1` / `responses`, column `quotation` |
| Array elements and codebook size of the Testbed 1 receiver | 16; 64 | `datasheets/deep_sense_tb1.json` | fields `elements`, `n_beams` |
| Main scenes and the four other scenes | Scenarios 1 to 5, 8, 9; 6, 7, 12, 15 | `results/S4_scenes.csv` | column `group` (DS7, NEW4) |
| Evaluation frames in the main scenes and in the other four | 4,290; 620 | `results/S4_scenes.csv` | sum of `n_frame_eval` by `group`; also `n_frame` of DS7 and NEW4 rows in `results/A1.csv` |
| Peak of the published response of edge beam 63 and of edge beam 0, relative to the highest peak in the file | 9 and 11 dB lower | `results/DERIVED.json` | `p0_edge63_peak_db_re_file_max`, `p0_edge0_peak_db_re_file_max` |
| Share of evaluation frames whose best beam is an edge beam | never (0) | `results/A1.csv` | `4 / anchor / EDGE_ANY_POOLED / – / DS7, NEW4, ALL11 / share` |
| Synthetic sweeps in the lookup table; neighbors per decision | 2 million; 256 | `bench/configs/anchor.json` | fields `table_rows`, `neighbors` |
| Generator and lookup settings changed one at a time and alternative values tried | six; 19 | `results/X02.csv` | `4 / anchor / PUB@<setting>=<value> / STRONG / DS7 / gain_db · note.endpoint=mean_loss_db` with setting in `floor_mean_db`, `floor_spread_db`, `jitter_db`, `neighbors`, `table_rows`, `actions` |
| Smallest and largest gain over the probe rule among those 19 runs, main scenes | 0.52 to 1.15 dB | `results/DERIVED.json` | `x02_ds7_gain_one_at_a_time_min_db`, `x02_ds7_gain_one_at_a_time_max_db` |

## Bookkeeping errors on Testbed 1 (four probes, seven main scenes)

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Two blocks of 16 beams swapped | 1.90 dB | `results/A1.csv` | `4 / anchor / PUB_SWAP16 / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Beam order reversed | 0.90 dB | `results/A1.csv` | `4 / anchor / PUB_REV / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Index offset of plus one beam | 0.33 dB | `results/A1.csv` | `4 / anchor / PUB_PLUS1 / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Index offset of minus one beam | 0.53 dB | `results/A1.csv` | `4 / anchor / PUB_MINUS1 / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Response values squared | 0.28 dB | `results/A1.csv` | `4 / anchor / PUB_SQUARE / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| 2 dB differential report that keeps the identity of the strongest probe | 0.36 dB | `results/A1.csv` | `4 / anchor / PUB_Q2_ID / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Two middle probe readings swapped | 1.82 dB | `results/X04.csv` | `receiver=TB1 · 4 / anchor / PUB_PROBE_SWAP / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Probe readings one frame old | 0.44 dB | `results/X04.csv` | `receiver=TB1 · 4 / anchor / PUB@delay_frames=1 / PUB@delay_frames=0 / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Nominal interval between frames in the seven main scenes | about an eighth of a second (111 to 142 ms) | `results/X04.csv` | `receiver=TB1 · 4 / anchor / PAIR_RULE@delay_frames=1 / – / S01 … S09 / share`, `note.nominal_interval_ms` |
| Idealized array in place of the measured responses, default noise floor | 1.68 dB | `results/A1.csv` | `4 / anchor / NOM45 / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Same comparison with both noise floors fitted to 100 local sweeps per scene | 0.88 dB | `results/A1.csv` | `4 / anchor / NOM45_FIT / PUB_FIT / DS7 / cost_db · local_sweeps=100 · note.endpoint=mean_loss_db` |
| Costs on the held-out passes: reversed order; idealized array with fitted floors (`point` is arm minus `ref_arm`) | confirmed (0.91 dB; 0.87 dB) | `results/earlier/E9.csv` | `4 / anchor / PUB_REV / PUB / <the file's only scene group> / mean_loss_db`; `4 / anchor / NOM45_FIT / PUB_FIT / … / mean_loss_db · local_sweeps=100` |

## Imprecision in the responses and in the street model (four probes, seven main scenes)

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Random gain error of 0.15 dB per beam | 0.06 dB | `results/V42.csv` | `4 / anchor / PUB@gain_sigma_db=0.15 / PUB / DS7 / cost_db` |
| Per-beam gain error at which nine tenths of the gain over the probe rule remain | about 0.2 dB | `results/DERIVED.json` | `v42_gain_sigma_90pct_strong_ref_DS7_db` |
| Per-beam gain error at which half of that gain remains | 0.55 dB | `results/DERIVED.json` | `v42_gain_sigma_50pct_strong_ref_DS7_db` |
| Gain error of 1 dB per beam: cost, and gain left over the probe rule (interval −0.05 to 0.06) | the gain is gone (cost 1.07 dB; 0.01 dB left) | `results/T3.csv` | `4 / anchor / PUB@gain_sigma_db=1 / PUB / DS7 / cost_db`; `4 / anchor / PUB@gain_sigma_db=1 / STRONG / DS7 / gain_db` |
| Random pointing error of 0.5 degree per beam | 0.09 dB | `results/T3.csv` | `4 / anchor / PUB@point_sigma_deg=0.5 / PUB / DS7 / cost_db` |
| Arrival prior turned by 10 degrees, the costlier direction | at most 0.21 dB | `results/T4.csv` | `4 / anchor / PUB@prior_rot_deg=-10 / PUB / DS7 / cost_db` |
| Direct path removed in 30 percent of synthetic frames | 0.05 dB or less (0.01) | `results/T4.csv` | `4 / anchor / PUB@blocked_share=0.30 / PUB / DS7 / cost_db` |
| Clutter power 6 dB below or above the default | 0.05 dB or less (0.05; 0.02) | `results/T4.csv` | `4 / anchor / PUB@clutter_db=-6, PUB@clutter_db=6 / PUB / DS7 / cost_db` |
| Network in place of the lookup | 0.05 dB or less (0.04) | `results/A1.csv` | `4 / anchor / PUB_TF / PUB / DS7 / cost_db · note.endpoint=mean_loss_db` |
| Arrival prior squeezed into 15 percent of its width | 2.88 dB | `results/T4.csv` | `4 / anchor / PUB@prior_narrow=0.15 / PUB / DS7 / cost_db` |

## Errors that measured sweeps reveal (Testbed 1, main scenes)

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Sweeps that tell a 2 dB report from a finer one (detection 1.0 at 10 sweeps, the smallest number tried; 0 on a correct record) | ten | `results/D2.csv` | `0 / scattered / FORMAT_GRID / Q2_ID, Q2_NOID, TRUE / DS7 / detect_power · local_sweeps=10` |
| Sweeps for the neighbor-drop test to tell amplitude from power in 95 percent of draws | two | `results/D1.csv` | `receiver=TB1 · 0 / scattered / SQUARE@test=units / – / DS7 / sweeps_for_95_power` |
| Sweeps at known positions that flag a reversed index in 95 percent of draws | five | `results/D1.csv` | `receiver=TB1 · 0 / scattered / REV / – / DS7 / sweeps_for_95_power` |
| Share of draws of 20 sweeps that flag a reversed index | 99.96 percent | `results/D3.csv` | `receiver=TB1 · 0 / scattered / REV / inconsistent / DS7 / share · local_sweeps=20` |
| Share of draws of 20 sweeps that flag two swapped blocks | every draw | `results/D3.csv` | `receiver=TB1 · 0 / scattered / SWAP16 / inconsistent / DS7 / share · local_sweeps=20` |
| Share of draws of 20 sweeps that flag a correct record | 1.1 percent | `results/D3.csv` | `receiver=TB1 · 0 / scattered / TRUE / inconsistent / DS7 / share · local_sweeps=20` |
| Share of draws in which a correct record is returned as consistent, at 5 to 100 sweeps; share returned as undecided at 20 sweeps | does not certify (0; 0.989) | `results/D3.csv` | `receiver=TB1 · 0 / scattered / TRUE / consistent / DS7 / share · local_sweeps=5 … 100`; `TRUE / cannot_tell` with `local_sweeps=20` |
| Share of draws of 10 sweeps in which the idealized array is told from the measured responses, default noise floor (10 is the smallest number tried) | ten sweeps (1.0) | `results/D2.csv` | `0 / scattered / NOM45 / ENERGY_DEFAULT / DS7 / detect_power · local_sweeps=10` |
| Mean step in pointing angle between neighboring interior beams | 1.4 degrees | `results/V46.csv` | `0 / scattered / D1_UNIT_READING / – / DS7 / share`, `note.adjacent_steps_deg.mean_interior` |

## Value of a correct record (Testbed 1, four probes)

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Mean loss of the probe rule, main scenes | 2.77 dB | `results/A1.csv` | `4 / anchor / STRONG / – / DS7 / mean_loss_db` |
| Mean loss of the record selector, main scenes, no local sweeps | 1.69 dB | `results/A1.csv` | `4 / anchor / PUB / – / DS7 / mean_loss_db` |
| Gain and its 95 percent interval, main scenes | 1.08 dB (0.95 to 1.21) | `results/A1.csv` | `4 / anchor / PUB / STRONG / DS7 / gain_db` |
| Gain on passes over the main scenes that were held out and scored once (the row stores selector minus probe rule; the gain is the negative of `point`) | 1.03 dB | `results/earlier/E9.csv` | `4 / anchor / PUB / STRONG / <the file's only scene group> / mean_loss_db` |
| Share of the gain that remains when each choice is scored on the next frame | 87 percent | `results/X04.csv` | `receiver=TB1 · 4 / anchor / PUB@delay_frames=1 / STRONG / DS7 / gain_ratio` |
| Share of choices within 1 dB of the best beam, probe rule | 27 percent | `results/A1.csv` | `4 / anchor / STRONG / – / DS7 / within1db_acc` |
| Share of choices within 1 dB of the best beam, record selector | 50 percent | `results/A1.csv` | `4 / anchor / PUB / – / DS7 / within1db_acc` |
| Gain and its interval over all eleven scenes | 0.54 dB (0.45 to 0.63) | `results/A1.csv` | `4 / anchor / PUB / STRONG / ALL11 / gain_db` |
| Gain with the noise floor fitted to 20 local sweeps per scene, main scenes (negative of `point`) | 1.19 dB | `results/B1.csv` | `4 / anchor / PUB_FIT / STRONG / DS7 / cost_db · local_sweeps=20` |
| Same, all eleven scenes (negative of `point`) | 0.73 dB | `results/B1.csv` | `4 / anchor / PUB_FIT / STRONG / ALL11 / cost_db · local_sweeps=20` |
| Local sweeps per scene a network needs to match the record selector without local sweeps | 127 | `results/B1.csv` | `4 / anchor / PUB_FIT / LOCAL_TF / DS7 / equiv_local_sweeps · local_sweeps=0` |
| Same for a lookup | 155 | `results/B1.csv` | `4 / anchor / PUB_FIT / M1_KNN / DS7 / equiv_local_sweeps · local_sweeps=0` |
| Local sweeps per scene a network needs to match the record selector with 20 local sweeps | 171 | `results/B1.csv` | `4 / anchor / PUB_FIT / LOCAL_TF / DS7 / equiv_local_sweeps · local_sweeps=20` |
| Same for a lookup | 220 | `results/B1.csv` | `4 / anchor / PUB_FIT / M1_KNN / DS7 / equiv_local_sweeps · local_sweeps=20` |
| Mean loss of a lookup trained on the measured sweeps of the six other main scenes | 1.45 dB | `results/B2.csv` | `4 / anchor / LOSO_KNN / – / DS7 / mean_loss_db` |
| Textbook lobes with each beam's published peak angle, gain, and width against the probe rule, no local sweeps (the gain is negative) | 0.91 dB behind | `results/T1.csv` | `4 / anchor / PEAK_GAIN_W / STRONG / DS7 / gain_db` |

## Where the record pays (Testbed 1)

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Spacing of four evenly spaced probes in beamwidths | more than two (2.27) | `results/earlier/E3.csv` | `receiver=TB1 · 4 / anchor / STRONG / – / DS7 / spacing_beamwidths` |
| Spacing of 16 probes in beamwidths | half a beamwidth (0.51) | `results/earlier/E3.csv` | `receiver=TB1 · 16 / center / STRONG / – / DS7 / spacing_beamwidths` |
| Four probes with the record against six probes with the probe rule, main scenes | equal within the 0.15 dB band (difference −0.00 dB, interval −0.11 to 0.11) | `results/A2.csv` | `4 / anchor / PUB / STRONG@K=6 / DS7 / gain_db` |
| Loss of the probe rule at 16 probes, main scenes | 0.31 dB | `results/A1.csv` | `16 / center / STRONG / – / DS7 / mean_loss_db` |
| Gain of the record selector at 16 probes | 0.07 dB | `results/A1.csv` | `16 / center / PUB / STRONG / DS7 / gain_db` |
| Four-probe layouts tried (220 rows; `anchor` and `offset_08` are the same probes) and layouts whose interval lies above 0.15 dB | 219; all | `results/X01.csv` | `receiver=TB1 · 4 / <layout> / PUB / STRONG / DS7 / gain_db`, column `lo` |
| Median gain over the 14 evenly spaced placements of four probes, main scenes | 0.72 dB | `results/X01.csv` | `receiver=TB1 · 4 / offset / PUB / STRONG / DS7 / mean_gain_median_db` |
| Placement with the largest gain among the 14 | the one used in the article (probes 8, 24, 40, 56) | `results/X01.csv` | `receiver=TB1 · 4 / offset_01 … offset_14 / PUB / STRONG / DS7 / gain_db`; largest is `offset_08` |

## The same errors on 12 receivers (four probes)

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Receivers, collections, and carrier frequencies | 12; five; 60 to 63 GHz | `results/G1.csv` | rows with `note.in_primary_cohort` true: distinct `receiver`, `note.collection`, `band_ghz` (60 and 62.64) |
| Loss of the probe rule at four probes on each of the 12 (smallest 1.61 dB) | more than 1 dB | `results/G1.csv` | `receiver=<each> · 4 / midpoint / STRONG / – / <scene_group> / mean_loss_db` |
| Receivers with 64 beams from DeepSense collections; receivers with 36 beams | nine; three | `results/G1.csv` | columns `dataset` and `n_beams` of the same rows |
| Measured sweeps in each receiver's training table | up to 2,000 (2,000 on all 12) | `results/G1.csv` | column `local_sweeps` of `LOCAL_TRUE` rows |
| Reversed index: median, range, and receivers whose interval lies above 0.15 dB | 1.49 dB; 0.19 to 6.16 dB; 11 of 12 | `results/G1.csv` | `4 / midpoint / REV@stat=median, min, max / LOCAL_TRUE / ALLRX / cost_db`; `REV@stat=clear / – / ALLRX / n_receivers_clear` |
| Two swapped blocks: median and receivers whose interval lies above 0.15 dB | 3.07 dB; 9 of 12 | `results/G1.csv` | `4 / midpoint / SWAPQ@stat=median / LOCAL_TRUE / ALLRX / cost_db`; `SWAPQ@stat=clear / – / ALLRX / n_receivers_clear` |
| Two swapped probe readings: median and receivers whose interval lies above 0.15 dB | 1.09 dB; 11 of 12 | `results/G1.csv` | `4 / midpoint / PROBE_SWAP@stat=median / LOCAL_TRUE / ALLRX / cost_db`; `PROBE_SWAP@stat=clear / – / ALLRX / n_receivers_clear` |
| Probe set two beams off the recorded one: median and receivers whose interval lies above 0.15 dB | 0.50 dB; 8 of 12 | `results/G1.csv` | `4 / midpoint / PROBE_SHIFT2@stat=median / LOCAL_SHIFT2_TRUE / ALLRX / cost_db`; `PROBE_SHIFT2@stat=clear / – / ALLRX / n_receivers_clear` |
| Power read as amplitude: median and receivers whose interval lies above 0.15 dB | 0.45 dB; 7 of 12 | `results/G1.csv` | `4 / midpoint / SQUARE@stat=median / LOCAL_TRUE / ALLRX / cost_db`; `SQUARE@stat=clear / – / ALLRX / n_receivers_clear` |
| 2 dB steps without the identity of the strongest beam: median and receivers whose interval lies above 0.15 dB | 0.25 dB; 6 of 12 | `results/G1.csv` | `4 / midpoint / Q2_NOID@stat=median / LOCAL_TRUE / ALLRX / cost_db`; `Q2_NOID@stat=clear / – / ALLRX / n_receivers_clear` |
| Receivers on which the correct lookup has a lower mean loss than the probe rule (all but `V2V-right` and `V2V-left`) | 10 of 12 | `results/G1.csv` | `receiver=<each> · 4 / midpoint / LOCAL_TRUE, STRONG / – / <scene_group> / mean_loss_db`, column `point` |
| Of those 10, receivers on which a reversed index puts the lookup behind the probe rule: the interval of lookup minus probe rule lies above zero (7 over all 12) | 5 | `results/G1x.csv` | `receiver=<each> · 4 / midpoint / REV@cfg=worse_than_strong / STRONG / <scene_group> / cost_db`, column `lo`; over all 12: `4 / midpoint / REV@stat=worse_than_strong / – / ALLRX / count` |
| Same for two swapped blocks (10 over all 12) | 8 | `results/G1x.csv` | `receiver=<each> · 4 / midpoint / SWAPQ@cfg=worse_than_strong / STRONG / <scene_group> / cost_db`, column `lo`; over all 12: `4 / midpoint / SWAPQ@stat=worse_than_strong / – / ALLRX / count` |
| Collections in which every receiver clears 0.15 dB, reversed index | four of five | `results/G1x.csv` | `4 / midpoint / REV@stat=all_in_collection / – / ALLRX / count` |
| Same, swapped probe readings | four of five | `results/G1x.csv` | `4 / midpoint / PROBE_SWAP@stat=all_in_collection / – / ALLRX / count` |
| Same, swapped blocks | three of five | `results/G1x.csv` | `4 / midpoint / SWAPQ@stat=all_in_collection / – / ALLRX / count` |
| Receiver-and-scene units in which the beam-order check against the bearing reaches a verdict, of the units examined; collections with a verdict; units that agree with the stored order | 20 of 39; four of six; all 20 | `results/X10.csv` | `receiver=all_releases · 0 / audit / VERDICT_CONSISTENT, VERDICT_CANNOT_TELL / – / all_units / count`; per unit: `0 / full_fold / STATED / – / <scene> / verdict` (1 agrees, 0 no verdict), grouped by `receiver` |

## Lessons

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Smallest cost of a reversed index over 2, 4, 8, and 16 probes, main scenes | at least 0.17 dB | `results/A1.csv` | `K / center (anchor at K=4) / PUB_REV / PUB / DS7 / cost_db · note.endpoint=mean_loss_db`, K = 2, 4, 8, 16 |
| Loss floor when two numbering conventions are equally likely and one beam must serve both, all eleven scenes | at least 1.5 dB | `results/X08.csv` | `4 / anchor / SHARED_ORACLE / INFORMED_LEGAL / ALL11 / cost_db` |
| Loss of the probe rule at four probes at a second site of the Testbed 1 unit (receiver `S35`, Scenario 35) | 0.55 dB | `results/earlier/E3.csv` | `receiver=S35 · 4 / anchor / STRONG / ORACLE / S35 / headroom_db` |
| Gain of a lookup trained on local sweeps over the probe rule on that receiver | 0.23 dB | `results/earlier/E3.csv` | `receiver=S35 · 4 / anchor / LOCAL_KNN / STRONG / S35 / gain_db` |
| Columns per indoor access point; column order does not follow angle | 36 | `results/G1.csv` | `n_beams` and `note.beams_not_in_angular_order` of the `MERL-AP*` rows |
| Local sweeps used to infer the column-to-sector maps | about ten thousand (9,874) | `results/S2.csv` | column `local_sweeps` of the `MAP_*` rows |
| Share of the 36 columns on which the three inferred maps agree, two inference methods | at most one of 36 (1/36; 0) | `results/S2.csv` | `receiver=MERL-AP-macro · 0 / mapping / MAP_AGREEMENT, MAP_AGREEMENT_OVERLAP / – / fit / share` |
| Median correlation between published pattern sets of the router model, matched by sector number, three pairs of sets | 0.13 or less (0.13, 0.02, 0.04) | `results/X05.csv` | `receiver=Talon-AD7200 · 0 / audit / MEDIAN / – / AP_to_STA, AP_to_PRECISE, STA_to_PRECISE / correlation` |
| Correlation between the sweep shape the response file predicts and the measured shape, main scenes | 0.62 | `results/S4.csv` | `receiver=TB1 · 0 / full_sweep / FILE_MEAS / – / DS7 / correlation` |
| Same, four other scenes | zero (−0.00) | `results/S4.csv` | `receiver=TB1 · 0 / full_sweep / FILE_MEAS / – / NEW4 / correlation` |
| Record selector against the probe rule on the four other scenes, default noise floor (negative gain: behind) | 0.40 dB short | `results/A1.csv` | `4 / anchor / PUB / STRONG / NEW4 / gain_db` |
| Lookup trained on the unit's measured sweeps from the other ten scenes against the probe rule on the four other scenes (negative gain: behind) | a similar margin (0.47 dB short) | `results/B2.csv` | `4 / anchor / LOSO11_KNN / STRONG / NEW4 / gain_db` |
| Record selector with the noise floor fitted to 20 local sweeps per scene, four other scenes (selector minus probe rule) | within about 0.1 dB (+0.08 dB) | `results/B1.csv` | `4 / anchor / PUB_FIT / STRONG / NEW4 / cost_db · local_sweeps=20` |

## Datasheet section and open challenges

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Share of the gain over the idealized array kept by responses stored in 1 dB steps | nine tenths or more (0.99) | `results/T2.csv` | `4 / anchor / PUB@quant_db=1 / NOM45 / DS7 / gain_kept` |
| Size of the 64-beam response record in 1 dB steps | 3.9 kB (3,893 bytes) | `results/T2.csv` | `note.bytes` of the same row |
| Per-beam accuracy at which nine tenths of the gain remain | about 0.2 dB | `results/DERIVED.json` | `v42_gain_sigma_90pct_strong_ref_DS7_db` |
| Filled datasheets | 15 | `datasheets/` | 15 JSON files |
| Share of 200 draws of 20 local sweeps, drawn with replacement, in which the stated convention has the lowest loss among five candidates: three indoor access points; other nine receivers | every draw; 28 to 82 percent (27.5 to 81.5) | `results/G1x.csv` | `receiver=<each> · 4 / midpoint / LOCAL_TRUE@check_n=20 / – / <scene_group> / share` |
| Of those nine, receivers on which an offset of one beam is the most frequent wrong pick (the exception is `S41-front`) | eight | `results/G1x.csv` | `receiver=<each> · 4 / midpoint / PLUS1@check_n=20, MINUS1@check_n=20, REV@check_n=20, SWAPQ@check_n=20 / – / <scene_group> / share` |

## Figures

| Quantity | Value as reported | File | Row key or DERIVED key |
|---|---|---|---|
| Fig. 2, sweeps that expose each error: idealized array, squared values, reversed index, 2 dB steps | 10; 2; 5; 10 | `results/D2.csv`, `results/D1.csv` | rows listed under "Errors that measured sweeps reveal" |
| Fig. 3(a), bars (main scenes), diamonds (all eleven scenes), and circles (held-out passes) | plotted | `results/A1.csv`, `results/X04.csv`, `results/T4.csv`, `results/earlier/E9.csv` | `4 / anchor / <arm> / <ref_arm> / DS7, ALL11 / cost_db · note.endpoint=mean_loss_db` for the arms listed above, `PUB_Q2_NOID`, `PUB_SETB_SHIFT@shift=2` against `PUB_SETB_DOC@shift=2`, `PUB_NLOS`, and `NET-50000` against `PUB-50000` |
| Fig. 3(b), cost against the size of the error | plotted | `results/T3.csv`, `results/V42.csv`, `results/T4.csv` | `4 / anchor / PUB@gain_sigma_db=…, PUB@point_sigma_deg=…, PUB@prior_rot_deg=… / PUB / DS7 / cost_db` |
| Fig. 4(a), mean loss of four selectors by scene group | plotted | `results/A1.csv`, `results/B1.csv` | `4 / anchor / STRONG, NOM45, PUB / – / DS7, NEW4, ALL11 / mean_loss_db`; `PUB_FIT` with `local_sweeps=20` in `results/B1.csv` |
| Fig. 4(b), learners on local sweeps and the lookup trained on the six other scenes | plotted | `results/B1.csv`, `results/B2.csv` | `4 / anchor / LOCAL_TF, M1_KNN / – / DS7 / mean_loss_db` by `local_sweeps`; `4 / anchor / LOSO_KNN / – / DS7 / mean_loss_db` |
| Fig. 5(a), loss from 2 to 16 probes, the 14 placements of four probes, and the probe spacing on the top axis | plotted | `bench/results/X6.csv`, `results/A1.csv`, `results/X01.csv`, `results/earlier/E3.csv` | `K / center (anchor at K=4) / STRONG, PUB / – / DS7 / mean_loss_db`; ALL11 at K = 2, 8, 16 in `results/A1.csv`; `receiver=TB1 · 4 / offset_01 … offset_14 / STRONG, PUB / – / DS7 / mean_loss_db`; `receiver=TB1 · K / center (anchor at K=4) / STRONG / – / DS7 / spacing_beamwidths` |
| Fig. 5(b), points, intervals, and the counts at the right | 11, 9, 11, 8, 7, 6 | `results/G1_per_receiver_wide.csv`, `results/G1.csv` | first 12 rows of the wide file; `4 / midpoint / <arm>@stat=clear / – / ALLRX / n_receivers_clear` |
