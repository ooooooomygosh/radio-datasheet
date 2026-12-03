# The audit

Fifteen public measured millimeter-wave beam-sweep releases, graded on the six items of the radio record from their own public material as read on 1 December 2026. [`RUBRIC.md`](RUBRIC.md) gives the scope, the required entries of each item, the grades, and the rules of evidence.

| File | Content |
|---|---|
| [`grades.csv`](grades.csv) | One row per release: the six grades (3 in full, 2 in part, 1 inferred by the auditors, 0 not stated) |
| [`evidence.csv`](evidence.csv) | One row per grade: required entries, entries stated, the finding, a verbatim quotation, its URL and locator |
| [`source_cards/`](source_cards/) | One card per grade with every supporting excerpt, its URL and its locator |
| [`../datasheets/`](../datasheets/) | The filled datasheet of each release; `datasheet/check_datasheet.py` recomputes the grades from these files |

`python3 tools/check_audit.py` confirms that the matrix, the evidence table, the source cards, and the checker's output agree.

## Checking a grade

Open the row of `evidence.csv` for the release and item. `source_url` leads to the public page or file, and `locator` gives the place inside it; search there for the quotation.

- **Archives.** For a ZIP, the locator names the member with its directory prefix and gives the byte offset of its local header and the compressed length, so the member can be found without unpacking measurement files.
- **DeepSense pages.** The scenario pages render fields of the public scenario catalogue. The locator names the scenario and the field; the URL opens the same passage on the rendered page.
- **IEEE DataPort.** Attachment links carry signatures that expire, so the URL points at the attachment on the public page. Full measurement archives need a DataPort login.
- **MAT files.** Dimensions and class of a variable come from the file's directory listing. No grade required loading a measurement array.
- **PDFs.** Quotations keep the wording of the text layer and may contain layout spaces.

For an entry that was not found, the row quotes the nearest relevant passage and the finding names the entry left open.

## Contesting a grade

Maintainers know their releases best. If an entry is stated somewhere we did not look, or a passage was misread, [open an issue](../../../issues/new/choose) with the place where it is documented. The datasheet, the grade, and the evidence row are then corrected, and the change is recorded in [`CHANGELOG.md`](../CHANGELOG.md).
