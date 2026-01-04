#!/usr/bin/env python
"""
Test runner script for the analytics report generator.

This script runs all automated tests and reports results.
Exit code: 0 on all tests passing, non-zero on failure.
"""

import sys
import unittest


def main() -> int:
    """Run all tests and return exit code."""
    # Discover and run all tests in files matching test_*.py
    loader = unittest.TestLoader()
    suite = loader.discover(".", pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return 0 if all tests passed, 1 otherwise
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
