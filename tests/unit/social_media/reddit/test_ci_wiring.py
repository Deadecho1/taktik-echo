"""The browsing workflow runs the Reddit tests and lints the Reddit code on every pull request."""

import pytest
import yaml
from unit.paths import CORE

WORKFLOW = CORE / ".github/workflows/browsing.yml"
TESTS = [
    "tests/unit/social_media/reddit",
    "tests/unit/scripts/lab/test_reddit_capture.py",
    "tests/unit/scripts/eval",
]
LINTED = [
    "taktik/core/social_media/reddit",
    "scripts/lab/reddit_capture.py",
    "tests/unit/social_media/reddit",
    "tests/unit/scripts/lab/test_reddit_capture.py",
    "tests/unit/shared/rescaled_screens.py",
    "scripts/eval/reddit_validation.py",
    "tests/unit/scripts/eval/test_reddit_validation.py",
]


def job():
    (browsing,) = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"].values()
    return browsing


def step(name):
    (found,) = [s for s in job()["steps"] if s.get("name") == name]
    return found["run"]


def test_the_reddit_tests_run_on_both_python_versions():
    assert job()["strategy"]["matrix"]["python"] == ["3.10", "3.14"]
    paths = step("Check shared and platform browsing").split()
    assert set(TESTS) <= set(paths)


@pytest.mark.parametrize(
    "command", ["ruff check --isolated", "ruff format --isolated --check"]
)
def test_ruff_checks_and_formats_the_reddit_code(command):
    (line,) = [
        line
        for line in step("Check formatting and lint").splitlines()
        if line.startswith(command)
    ]
    assert set(LINTED) <= set(line.split())
