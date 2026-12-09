"""The browsing workflow runs the Reddit tests and lints the Reddit code on every pull request."""

import pytest
import yaml
from unit.paths import CORE

WORKFLOW = CORE / ".github/workflows/browsing.yml"
#: Each Reddit test path, and the job and step whose pytest run covers it.
TESTS = {
    "tests/unit/social_media/reddit": (
        "browsing",
        "Check shared and platform browsing",
        "tests/unit/social_media/reddit",
    ),
    "tests/unit/scripts/lab/test_reddit_capture.py": (
        "audits",
        "Check scripts and audits",
        "tests/unit/scripts",
    ),
    "tests/unit/scripts/eval/test_reddit_validation.py": (
        "audits",
        "Check scripts and audits",
        "tests/unit/scripts",
    ),
    "tests/unit/scripts/eval/test_device_run.py": (
        "audits",
        "Check scripts and audits",
        "tests/unit/scripts",
    ),
}
LINTED = [
    "taktik/core/social_media/reddit",
    "scripts/lab/reddit_capture.py",
    "tests/unit/social_media/reddit",
    "tests/unit/scripts/lab/test_reddit_capture.py",
    "tests/unit/shared/rescaled_screens.py",
    "scripts/eval/reddit_validation.py",
    "scripts/eval/device_run.py",
    "tests/unit/scripts/eval/test_reddit_validation.py",
    "tests/unit/scripts/eval/test_device_run.py",
]


def job(name):
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"][name]


def step(job_name, name):
    (found,) = [s for s in job(job_name)["steps"] if s.get("name") == name]
    return found["run"]


@pytest.mark.parametrize("test_path", sorted(TESTS))
def test_the_reddit_tests_run_on_both_python_versions(test_path):
    job_name, step_name, covering = TESTS[test_path]
    assert job(job_name)["strategy"]["matrix"]["python"] == ["3.10", "3.14"]
    assert test_path.startswith(covering)
    assert covering in step(job_name, step_name).split()


@pytest.mark.parametrize(
    "command", ["ruff check --isolated", "ruff format --isolated --check"]
)
def test_ruff_checks_and_formats_the_reddit_code(command):
    (line,) = [
        line
        for line in step("browsing", "Check formatting and lint").splitlines()
        if line.startswith(command)
    ]
    assert set(LINTED) <= set(line.split())
