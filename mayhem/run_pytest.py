#!/usr/bin/env python3
"""Run upstream's offline pytest suite (tests/test_ocr_reader.py) and print a RUNTESTS summary for mayhem/test.sh.

Excluded, because they need things the image does not (and must not) have:
  tests/test_web_driver.py             selenium + chrome/chromedriver (test_singleton builds a real Chrome driver;
                                       test_readme_file also needs network)
  tests/test_end_to_end.py             downloads transformers models from the Hugging Face hub
  tests/test_classification_end_to_end.py   same
"""
import os
import sys

sys.path.insert(0, "/mayhem/src")

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Counter:
    def __init__(self):
        self.passed = self.failed = self.skipped = 0

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            if report.passed:
                self.passed += 1
            elif report.failed:
                self.failed += 1
        if report.skipped:
            self.skipped += 1
        elif report.failed and report.when != "call":
            self.failed += 1  # setup/teardown error


def main():
    c = Counter()
    os.chdir(ROOT)
    rc = pytest.main(["-q", "-p", "no:cacheprovider", "tests/test_ocr_reader.py"], plugins=[c])
    print(f"RUNTESTS tests={c.passed + c.failed + c.skipped} passed={c.passed} failed={c.failed} skipped={c.skipped}")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
