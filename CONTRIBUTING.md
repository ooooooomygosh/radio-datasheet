# Contributing

## Correct a datasheet or contest a grade

Open a "Correct a datasheet" issue and give the release, the item, and the place where the entry is documented (URL and page, section, line or file field). A correction changes three files together: `datasheets/<release>.json`, the row of `audit/evidence.csv`, and the card in `audit/source_cards/`; `audit/grades.csv` follows from the checker. `python3 tools/check_audit.py` must pass, and the change is recorded in `CHANGELOG.md` with its date and source.

## Add a release

Fill `datasheet/radio_datasheet.template.json`, run `python3 datasheet/check_datasheet.py your_release.json`, and open a "Submit a datasheet" issue with the JSON attached. A sheet written by the release's own maintainers is listed as such.

## Change a checker

Keep the standard-library-only rule for `datasheet/check_datasheet.py` and `checkers/loader_test_vectors/`. Run the commands under "Run the checks" in the README before opening a pull request.
