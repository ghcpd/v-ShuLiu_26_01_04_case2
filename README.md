# Analytics Report Generator — Refactor

## What I changed (short)
- Extracted a pure aggregation core into `analytics_core.py`.
- Moved text rendering to `formatters.py` (thin presentation layer).
- Kept the CLI entry point in `report_generator.py` unchanged so
  existing usage remains compatible.
- Added deterministic unit tests and a one-command test runner.

## Design problems in the original code
- Duplication: aggregation logic was repeated across JSON and text
  rendering paths.
- Mixed responsibilities: file I/O, aggregation, and presentation were
  implemented in the same module/function which made testing hard.
- No automated tests: changes were risky and error-prone.

## How the refactor addresses these problems
- Single source of truth: `summarize_events()` performs aggregation
  once and returns a plain `dict` used by all formatters.
- Clear separation of concerns: I/O (CLI) is in `report_generator.py`,
  business logic is in `analytics_core.py`, and presentation is in
  `formatters.py`.
- Tests: deterministic unit tests cover JSON structure, textual
  output, and error handling.

## Files of interest
- `analytics_core.py` — pure aggregation core (unit-testable)
- `formatters.py` — text renderer (thin view layer)
- `report_generator.py` — CLI entry and I/O (unchanged interface)
- `tests/test_report.py` — unit tests using the included sample data
- `run_tests` — one-command test runner

## Usage
Generate a JSON summary:

    python report_generator.py data/events.json json

Generate a human-readable text report:

    python report_generator.py data/events.json text

## Run tests

    python run_tests

The script will print `PASS` on success and exit with a non-zero
status on failure.
