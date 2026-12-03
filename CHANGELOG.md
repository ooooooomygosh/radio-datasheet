# Changelog

## 1.1.0 (2026-12-03)

Second pass over all 90 grades. Every source was reread, and the 15 datasheets, the grade matrix, and the evidence tables were rebuilt from the second pass. Ten marks of the matrix changed:

| Release | Item | 1.0.0 | 1.1.0 | Reason |
|---|---|---|---|---|
| DeepSense Scenario 41 | Measured responses | in part | not found | The linked pattern archive identifies itself as Testbed 1 |
| DeepSense-V2V | Measured responses | in part | not found | Same archive; no pattern is attributed to the four V2V arrays |
| DeepSense-V2V | Beam index map | in full | in part | The order is stated; pointing is given as an approximate sector |
| Yokohama 60 GHz | Measured responses | in full | in part | The arrays of transmit panels 1 and 4, and of 2 and 3, are identical; which panels were measured is open |
| Indoor 60 GHz Channel Map | Probe set, order, and timing | in full | in part | The record page describes simultaneous transmission, the paper a cyclic sweep |
| Indoor 60 GHz Channel Map | Report format | in part | inferred | A window of delay taps is not a reading's encoding |
| Radio SLAM | Beam index map | in full | in part | The exact angle vectors sit in a parameter file behind the login |
| Radio SLAM | Report format | in part | inferred | A reader's data type is not a reading's encoding |
| USC beam-pair I/Q | Probe set, order, and timing | in part | in full | Set, order, and dwell of the attempted sweep are documented |
| Radio-Vision SLAM | Report format | in part | inferred | The documented empty files are pose and depth files, not radio readings |

In full, of 15: index map 5 (was 7), units 5, probe record 2, report format 0, scene-to-unit map 0, measured responses 2 (was 3). No release states more than two items in full.

Other changes:

- The rubric now grades the units item on quantity, scale, and reference; invalid-value codes belong to the report format. A full statement of the report format requires that the beam strongest before encoding can still be identified.
- `audit/evidence.csv` gives, for each grade, what is documented and what remains open; `audit/sources.csv` lists every cited source with its locator. The per-grade source cards of 1.0.0 remain available under the tag `v1.0.0`.
- Each datasheet carries its findings in a `maintainer_review` block, and the one-page PDFs are laid out for review by the release's maintainers.
- `NOTICE.md` lists the citations and the acknowledgment that the audited releases ask of their users.

Maintainer review of the 15 sheets: pending. Corrections will be listed here with their date and source.

## 1.0.0 (2026-12-03)

- Radio datasheet template 1.1 and completeness checker.
- Filled datasheets for 15 public measured millimeter-wave beam-sweep releases, read from public material on 1 December 2026, with a grade matrix, an evidence table of 90 rows, and one source card per grade.
- Record check against measured sweeps and loader test vectors.
- Reproduction package for the seven-scene DeepSense 6G Testbed 1 result.
- Result tables, including the cost of six bookkeeping errors on 12 receivers from five public collections.
