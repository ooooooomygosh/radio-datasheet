# Radio datasheet 1.1

A radio datasheet is a JSON file with one block per item of the radio record. Each block cites its source in the `sources` block.

| Block | States |
|---|---|
| `release`, `radio_units` | The release and the radio units behind it: role, carrier, array, codebook |
| `index_map` | Which file column or array index holds which beam; the index base; where each beam points; offsets between panels or bands |
| `units_reference` | Quantity, scale, and reference of the stored values; the convention of the response file. The block also holds the invalid-value codes, which the audit grades with the report format |
| `probe_set_order_timing` | Beams measured per sample, their order, dwell or sweep duration, the time field |
| `report_format` | Quantization step, range or clipping, encoding, whether the strongest beam stays identifiable |
| `scene_unit_map` | For each scene, scenario or session: the unit, its calibration identifier or date, its firmware or configuration |
| `responses` | Tier 1. The measured response of every swept beam over angle, from the unit that took the sweeps; where the full pattern is confidential, a parametric form (peak angle, half-power widths, peak gain, lobe shape) |
| `sources` | Where each block is documented |
| `inferred` | Set an item to `true` when its content was inferred by an auditor and is not stated by the release |

## Fill and check

```sh
cp radio_datasheet.template.json my_release.json      # then replace every TODO
python3 check_datasheet.py my_release.json
python3 check_datasheet.py --csv my_release.json       # one row per item
python3 check_datasheet.py --selftest
```

The checker prints a grade and a reason for each item: 3 when every required entry is filled and a source is given, 2 when some are, 0 when none is. An item marked in `inferred` is capped at 1. The required entries are listed in [`../audit/RUBRIC.md`](../audit/RUBRIC.md).

Two items can be marked not applicable by setting `applicability` to `not_applicable` with an `na_reason` and a source: `report_format`, when the release states that its readings are neither quantized nor clipped, and `scene_unit_map`, when it states that all scenes belong to one session without recalibration.

## Precision of the response layer

On DeepSense 6G Testbed 1, responses kept nine tenths of their value for beam selection when accurate to about 0.2 dB per beam, or when stored in 1 dB steps, which take 3.9 kB for 64 beams. The tables are indexed in [`../results/README.md`](../results/README.md).

## Sheets filled by an auditor

The 15 sheets in [`../datasheets/`](../datasheets/) were filled from public material by readers of the releases, and each carries one more block, `maintainer_review`: a line on what was read and, for every item, the rating, what the material documents, what remains open, and the sources with their locators. The checker ignores this block; a publisher who fills a sheet for their own release does not need it.
