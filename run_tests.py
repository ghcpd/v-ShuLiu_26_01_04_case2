#!/usr/bin/env python
"""
Test runner script.
"""

import sys
import unittest

if __name__ == '__main__':
    # Discover and run tests
    loader = unittest.TestLoader()
    suite = loader.discover('.', pattern='test_*.py')
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Exit with non-zero if any tests failed
    if not result.wasSuccessful():
        sys.exit(1)