Key refactors applied:

- Extracted aggregation logic into `analytics_core.aggregate_events` to remove duplication and make the aggregation pure and testable.
- Introduced `formatters.format_json` and `formatters.format_text` as thin presentation layers over the aggregated data.
- Left `report_generator.py` as the CLI entry point (keeps public behavior and exit codes unchanged) and added backward-compatible wrappers `generate_json_report` and `generate_text_report`.
- Added `tests/test_report.py` using `unittest` to cover JSON structure, text sections, and error handling.
- Added `run_tests` script to run the test suite and report `PASS` / `FAIL`.

Why this is better:
- Clear separation of concerns (I/O, business logic, presentation).
- Easier to extend and add new metrics or formatters.
- Deterministic, automated tests reduce regression risk.

