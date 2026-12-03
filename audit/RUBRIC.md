# Rubric of the audit

The unit of the audit is one release and one item of the radio record. A grade says what the release's own public material lets a reader establish.

## Scope

- **Releases.** Public measured millimeter-wave releases that store a value for every swept beam. Fifteen releases in 13 repositories meet this rule; the two Yokohama bands share one repository, and so do the two WiCON sets.
- **Material.** First-hand material only: release pages, bundled documentation and code, file fields (names, dimensions, classes), and the publishers' own papers. Read on 1 December 2026.
- **Gated data.** Where the data files sit behind an access gate (FLASH, Beam map, Radio SLAM, USC IQ), the release is graded from its public documentation.

## Required entries

| Item | Entries a full statement gives | Exemption |
|---|---|---|
| Beam index map | Column-to-beam rule; index base; beam-to-pointing rule | None |
| Value units and reference | Quantity; scale; reference. dBm states a 1 mW reference; SNR states noise as the reference when the release says so | None |
| Probe set, order, and timing | Set or number of beams; order within the sweep; a time field, or an explicit dwell or sweep duration | None |
| Report format | Encoding; whether the strongest beam's identity survives it | An explicit statement that the delivered readings are neither quantized nor clipped |
| Scene-to-unit map | Scene or session identifier; unit assignment; calibration identifier or date; each covering all listed scenes | An explicit statement that all scenes belong to one session without recalibration, with the unit assignment |
| Measured per-beam responses | Response form; an identifiable file or figure; the unit it was measured on; coverage of every swept beam; angular cut or grid | None |

No release in the audit meets either exemption.

## Grades

| Grade | Meaning |
|---|---|
| 3 | Stated in full: every required entry is stated and a public source is cited |
| 2 | Stated in part: at least one required entry is stated explicitly |
| 1 | Not stated; the auditors could infer an entry, for example from a storage type |
| 0 | Not stated |

The published matrix shows grades 0 and 1 with one symbol.

## Rules of evidence

1. Code that explicitly implements a convention counts as a statement about that processing step.
2. A numeric storage type supports an inference about storage. It does not state how readings were acquired or reported.
3. A scalar antenna specification, such as a gain, a beamwidth, or an array geometry, is a partial statement of the responses. A matching antenna model does not identify the measured unit.
4. The order of columns in a file does not establish the order of acquisition.
5. An explicit invalid-value convention alone is a partial statement of the report format.
6. A best-beam label defined as the maximum of the stored vector describes that vector. It does not state that the strongest beam's identity survives the report encoding, so it is not counted toward the report format.
7. Each required entry is counted once, and only with direct support. Inferred entries, unresolved links, and examples that do not cover the release are not counted.
8. For an entry that was not found, the evidence table quotes the nearest relevant public passage and names the entry left open. The passage shows where the documentation stops. Maintainers know their releases best, and a grade changes as soon as a maintainer points to the statement.

## Counts

Counts are reported for grade 3 ("in full") and for grades 2 or 3 ("at least in part"), over the 15 releases. They describe this finite set of releases and carry no intervals.

| Item | In full | At least in part | In full, by repository (of 13) |
|---|---:|---:|---:|
| Beam index map | 7 | 15 | 5 |
| Value units and reference | 5 | 15 | 4 |
| Probe set, order, and timing | 2 | 15 | 2 |
| Report format | 0 | 7 | 0 |
| Scene-to-unit map | 0 | 15 | 0 |
| Measured per-beam responses | 3 | 11 | 2 |

## Where a second reading is defensible

Six cells turn on how a rule is read. The table gives each cell, the published grade, and the grade under the other reading.

| Release, item | Published | Other reading | What decides it |
|---|---:|---:|---|
| DeepSense Scenario 41 and DeepSense-V2V, report format | 0 | 2 | Whether a best-beam label computed from the stored vector counts as keeping the strongest beam's identity (rule 6). `check_datasheet.py --count-delivered-identity` applies the other reading |
| Beam map, report format | 2 | 0 | Whether a documented window of channel-impulse-response taps describes an encoding |
| Radio SLAM, report format | 2 | 1 | Whether a reader script that requests double-precision values states an encoding |
| USC IQ, probe set, order, and timing | 2 | 3 | Whether the documented transmit order and dwell settle the order of the beam pairs that were decoded and stored |
| Radio SLAM, beam index map | 3 | 2 | Whether public beam identifiers and an angular step suffice when the exact angle vectors sit in a gated file |

Under any combination of these readings, the count of releases stating an item in full moves by at most one (index map 7 or 6; probe record 2 or 3), the report format is stated at least in part by between 5 and 9 releases, no release states the report format or the scene-to-unit map in full, and no release states more than three items in full.
