# Rubric of the audit

The unit of the audit is one release entry and one item of the radio record. A grade says what the release's own public material lets a reader establish.

## Scope

- **Release entries.** Public measured millimeter-wave releases that store a reading for every swept beam or beam pair, or raw I/Q records indexed by beam. Fifteen entries meet this rule. The Yokohama release counts once per band and the WiCON traces once per archive; the two carriers of the USC recordings share one record and one entry.
- **Material.** First-hand material only: release pages, bundled documentation and code, file fields where the files are open, and the publishers' own papers and repositories. Read in December 2026.
- **Access.** Eleven entries were graded with their files open. Four were graded from documentation, papers, and public code: the data files of the Indoor 60 GHz Channel Map and of the USC recordings need an IEEE DataPort subscription, those of the Radio SLAM set need a free DataPort login, and both archive links of FLASH returned HTTP 403 to an anonymous request. Each datasheet states in its first line what was read.
- **Two passes.** Every cell was graded twice. The second pass reread each source, changed ten of the 90 marks of the published matrix, and is the version shown here. [`CHANGELOG.md`](../CHANGELOG.md) lists the ten cells.

## Required entries

| Item | Entries a full statement gives |
|---|---|
| Beam index map | Column-to-beam rule; index base; pointing of every beam, as a table or as a rule that reproduces it |
| Value units and reference | Quantity; scale; reference. dBm states a 1 mW reference; SNR states noise as the reference when the release says so. The grade applies to the product named in the datasheet |
| Probe set, order, and timing | Set or number of beams; order of the attempted acquisition; a time field, or an explicit dwell or sweep duration |
| Report format | The reading's quantization or transform, with clipping and invalid-value codes; whether the beam that was strongest before encoding can still be identified |
| Scene-to-unit map | Scene or session identifier; unit assignment; beam or gain calibration state or date; each covering all listed scenes |
| Measured per-beam responses | Response form; an identifiable file or figure; the unit it was measured on; coverage of every swept beam; angular grid |

No release in the audit states that its readings are neither quantized nor clipped, and none states that all its scenes belong to one session without recalibration; either statement would settle the item concerned.

## Grades

| Grade | Shown as | Meaning |
|---|---|---|
| 3 | Full, ● | Every required entry is stated, and a public source is cited |
| 2 | Partial, ◐ | At least one required entry is stated explicitly |
| 1 | Inferred, ○ | No entry is stated; the auditors could infer one, for example from a storage type |
| 0 | Not found, ○ | No entry was found in the material read |

The matrix shows grades 0 and 1 with one symbol. A grade of 0 describes the material read and does not assert that the information does not exist.

## Rules of evidence

1. Code that explicitly implements a convention counts as a statement about that processing step.
2. A numeric storage type, a file syntax, or a reader's data type supports an inference about storage. It does not state how readings were acquired or reported.
3. A stated gain or beamwidth of the measuring antenna, or a pattern printed in the release's own material, is a partial statement of the responses. An element count or an array geometry alone is not, because it gives no beam's response. A pattern measured on another unit of the same model, or linked from another testbed's page, does not identify the measured unit.
4. The order of columns in a file does not establish the order of acquisition. A frame rate or a frame time stamp does not give the timing of the beams inside the frame.
5. An explicit invalid-value convention alone is a partial statement of the report format, with the scenes it covers recorded.
6. A best-beam label defined as the maximum of the stored vector describes that vector. It does not state that the beam strongest before encoding can still be identified.
7. A public scalar, table, or formula must itself give the entry. Naming a gated parameter file in public code does not disclose its content.
8. Where two public sources give incompatible accounts of one entry, for example simultaneous against sequential transmission, the entry is open and the datasheet records both. An offset applied by a plotting script is recorded in the datasheet and does not by itself open the entry.
9. Each required entry is counted once, and only with direct support. Inferred entries, unresolved links, and examples that do not cover the release are not counted.
10. For an entry that was not found, the evidence table names the nearest relevant public source and the entry left open. Maintainers know their releases best, and a grade changes as soon as a maintainer points to the statement.

## Counts

Counts are reported for grade 3 ("in full") and for grades 2 or 3 ("at least in part"), over the 15 entries. They describe this finite set and carry no intervals.

| Item | In full | At least in part | In full, with the Yokohama bands and the WiCON archives merged (of 13) |
|---|---:|---:|---:|
| Beam index map | 5 | 15 | 3 |
| Value units and reference | 5 | 15 | 4 |
| Probe set, order, and timing | 2 | 15 | 2 |
| Report format | 0 | 4 | 0 |
| Scene-to-unit map | 0 | 15 | 0 |
| Measured per-beam responses | 2 | 9 | 1 |

No entry states all six items in full, and none states more than two. In the merged count a pair counts only when both members state the item in full.

## Where a second reading is defensible

| Entry, item | Published | Other reading | What decides it |
|---|---:|---:|---|
| DeepSense-V2V, beam index map | 2 | 3 | Whether a stated left-to-right order over an approximate sector stands in for a pointing angle per beam |
| DeepSense-V2V, value units and reference | 2 | 3 | Whether "squared baseband amplitude, not calibrated to watts" states a reference |
| DeepSense Testbed 1 and Yokohama 24 GHz, measured responses | 3 | 2 | Whether naming the testbed or the sounder identifies the unit, or a serial identity and calibration per scene are required. For Testbed 1 also whether the readme's grid of 0 to 180 degrees stands when the release's plotting script shifts it by 4 degrees (rule 8) |

Under any combination of these readings, five or six entries state the index map in full, five or six the units, and between none and two the measured responses; no entry states the report format or the scene-to-unit map in full, and none states all six items.
