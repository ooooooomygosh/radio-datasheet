# The audit

Fifteen public measured millimeter-wave beam-sweep releases, graded on the six items of the radio record from their own public material as read in December 2026. [`RUBRIC.md`](RUBRIC.md) gives the scope, the required entries of each item, the grades, and the rules of evidence.

| File | Content |
|---|---|
| [`grades.csv`](grades.csv) | One row per release: the six grades (3 in full, 2 in part, 1 inferred by the auditors, 0 not found) |
| [`evidence.csv`](evidence.csv) | One row per grade: what the public material documents, what remains open, and the sources |
| [`sources.csv`](sources.csv) | One row per cited source: its URL and the place inside it (page, section, code lines, or archive member) |
| [`../datasheets/`](../datasheets/) | The filled datasheet of each release, with the same findings in its `maintainer_review` block; `datasheet/check_datasheet.py` recomputes the grades from these files |

`python3 tools/check_audit.py` confirms that the matrix, the evidence tables, the datasheets, and the checker's output agree.

## Checking a grade

Open the rows of `sources.csv` for the release and item. `url` leads to the public page, paper, or file, and `locator` gives the place inside it.

- **Archives.** For a ZIP, the locator names the member and, for code, the lines.
- **DeepSense pages.** The scenario pages render fields of the public scenario catalogue; the locator names the page section.
- **IEEE DataPort.** The URL points at the public record. Two records need a subscription for the data files and one a free login; documentation and scripts are open on the record page.
- **MAT files.** Dimensions and class of a variable come from the file's directory listing or from a representative member named in the locator.

For an entry that was not found, the row names the nearest relevant source, and `open` names the entry left open.

## Contesting a grade

Maintainers know their releases best. If an entry is stated somewhere we did not look, or a source was misread, [open an issue](../../../issues/new/choose) with the place where it is documented. The datasheet, the grade, and the evidence rows are then corrected, and the change is recorded in [`CHANGELOG.md`](../CHANGELOG.md).
