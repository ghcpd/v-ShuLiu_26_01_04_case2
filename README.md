# Analytics Report Generator

This is a refactored version of a small analytics utility that loads event data from JSON files and generates reports in JSON or text format.

## Original Design Problems

The original implementation had several issues:

- **Code duplication**: The core aggregation logic (calculating total events, events by type/user, duration statistics) was duplicated between `generate_json_report` and `generate_text_report` functions.
- **Mixed responsibilities**: Data loading, aggregation, and presentation were all tangled in the main script, making it hard to maintain and test.
- **Lack of modularity**: No clear separation of concerns, which would make extending the tool (e.g., adding new metrics or formats) difficult.
- **No automated tests**: Changes risked breaking functionality without a safety net.

## Refactor Improvements

The refactor addresses these problems by:

- **Extracting aggregation core**: Moved all business logic into `analytics_core.py` with a pure `aggregate_events` function that returns a well-typed data structure.
- **Separating presentation**: Created `formatters.py` with thin rendering layers (`render_text_report`) that operate on the aggregated data.
- **Maintaining CLI compatibility**: The public interface (`report_generator.py`) remains unchanged, ensuring no breaking changes.
- **Adding type hints**: Improved code readability and maintainability with proper typing.
- **Modular structure**: Clear separation between I/O (`load_events`), business logic (`aggregate_events`), and presentation (`render_text_report`).

## Usage

### Running the Report Generator

To generate a JSON report:
```bash
python report_generator.py data/events.json json
```

To generate a text report:
```bash
python report_generator.py data/events.json text
```

### Running Tests

Execute all tests with:
```bash
python run_tests.py
```

The test runner will print PASS/FAIL information and exit with a non-zero code on failure.

## Project Structure

- `report_generator.py`: Main CLI entry point, handles I/O and delegates to core modules.
- `analytics_core.py`: Pure aggregation logic for computing statistics from event data.
- `formatters.py`: Functions for rendering aggregated data into different output formats.
- `test_report_generator.py`: Unit tests covering functionality, error handling, and CLI behavior.
- `run_tests.py`: Test runner script.
- `data/events.json`: Sample input data.
- `README.md`: This documentation.