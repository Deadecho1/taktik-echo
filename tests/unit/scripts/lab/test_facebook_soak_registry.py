"""Worker ownership remains exclusive across races, failures and restarts."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.lab.facebook_soak_registry import CASES, CaseRegistry


def test_candidates_remain_unvalidated_and_evidence_is_deduplicated(tmp_path):
    registry = CaseRegistry(tmp_path)
    assert tuple(registry.snapshot()) == CASES
    assert all(item["status"] == "not_found" for item in registry.snapshot().values())
    assert not registry.all_validated()
    evidence = {
        "source_key": "source-one",
        "native_result": {"status": "success", "complete": True},
    }
    assert registry.offer("long_caption", evidence)
    assert not registry.offer(
        "long_caption",
        {
            "native_result": {"complete": True, "status": "success"},
            "source_key": "source-one",
        },
    )
    assert not registry.offer("long_caption", {"source_key": "source-two"})
    case = registry.snapshot()["long_caption"]
    assert case["status"] == "found"
    assert case["owner"] is None
    assert case["report"] is None
    assert case["evidence"] == [evidence, {"source_key": "source-two"}]
    assert not registry.all_validated()
    assert json.loads((tmp_path / "cases.json").read_text()) == registry.snapshot()


@pytest.mark.parametrize("status", ["needs_evidence", "failed", "validated"])
def test_restart_and_more_evidence_preserve_owner_and_result(tmp_path, status):
    registry = CaseRegistry(tmp_path)
    assert registry.offer("shared_post", {"xml_path": "first.xml"})
    assert registry.claim("shared_post", "worker-one")
    report = {"reason": "Initial validation result", "source": "first.xml"}
    assert registry.finish("shared_post", "worker-one", status, report)

    restarted = CaseRegistry(tmp_path)
    assert not restarted.offer("shared_post", {"xml_path": "second.xml"})
    assert not restarted.claim("shared_post", "worker-two")
    assert not restarted.claim("shared_post", "worker-one")
    assert not restarted.release_claim("shared_post", "worker-one")
    case = restarted.snapshot()["shared_post"]
    assert case["status"] == status
    assert case["owner"] == "worker-one"
    assert case["report"] == report
    assert len(case["evidence"]) == 2
    assert case["report_history"] == [{"status": status, "report": report}]

    completed = {"native_evidence": "second.xml", "predicate_checks": "passed"}
    assert restarted.finish("shared_post", "worker-one", "validated", completed)
    assert restarted.finish("shared_post", "worker-one", "validated", completed)
    final = CaseRegistry(tmp_path).snapshot()["shared_post"]
    assert final["status"] == "validated"
    assert final["owner"] == "worker-one"
    assert final["report"] == completed
    assert final["report_history"] == [
        {"status": status, "report": report},
        {"status": "validated", "report": completed},
    ]
    assert not restarted.finish("shared_post", "worker-one", "failed", {})
    assert restarted.snapshot()["shared_post"] == final


def test_only_exact_owner_can_finish_or_release_and_absent_case_cannot_be_claimed(
    tmp_path,
):
    registry = CaseRegistry(tmp_path)
    assert not registry.claim("gallery", "worker-one")
    assert not registry.finish("gallery", "worker-one", "validated", {})
    registry.offer("gallery", {"xml_path": "gallery.xml"})
    assert not registry.finish("gallery", "worker-one", "validated", {})
    assert registry.claim("gallery", "worker-one")
    before = registry.snapshot()
    assert not registry.finish("gallery", "worker-two", "validated", {})
    assert not registry.release_claim("gallery", "worker-two")
    assert registry.snapshot() == before

    assert registry.release_claim("gallery", "worker-one")
    released = registry.snapshot()["gallery"]
    assert released["status"] == "found"
    assert released["owner"] is None
    assert released["evidence"] == [{"xml_path": "gallery.xml"}]
    assert not registry.release_claim("gallery", "worker-one")
    assert registry.claim("gallery", "worker-two")
    assert not registry.finish("gallery", "worker-one", "validated", {})


def test_all_seven_cases_require_owned_validated_results(tmp_path):
    registry = CaseRegistry(tmp_path)
    for case in CASES:
        registry.offer(case, {"native_result": "success", "validated": True})
    assert not registry.all_validated()
    for case in CASES:
        assert registry.claim(case, case + "-worker")
    assert not registry.all_validated()
    for case in CASES[:-1]:
        registry.finish(case, case + "-worker", "validated", {"predicate": "passed"})
        assert not registry.all_validated()
    for status in ("failed", "needs_evidence"):
        registry.finish("sponsored", "sponsored-worker", status, {"missing": "return"})
        assert not registry.all_validated()
    registry.finish(
        "sponsored", "sponsored-worker", "validated", {"return": "verified"}
    )
    assert registry.all_validated()
    assert CaseRegistry(tmp_path).all_validated()


RACE_PROGRAM = """
import json
import sys
from scripts.lab.facebook_soak_registry import CaseRegistry

registry = CaseRegistry(sys.argv[1])
print('ready', flush=True)
sys.stdin.readline()
found = registry.offer('gallery', {'xml_path': 'same.xml', 'source_key': 'same'})
claimed = registry.claim('gallery', sys.argv[2])
print(json.dumps({'owner': sys.argv[2], 'found': found, 'claimed': claimed}))
"""


def test_concurrent_processes_find_and_claim_a_case_exactly_once(tmp_path):
    root = Path(__file__).resolve().parents[4]
    workers = [
        subprocess.Popen(
            [sys.executable, "-c", RACE_PROGRAM, str(tmp_path), f"worker-{index}"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=root,
        )
        for index in range(6)
    ]
    try:
        for worker in workers:
            assert worker.stdout.readline().strip() == "ready"
        for worker in workers:
            worker.stdin.write("go\n")
            worker.stdin.flush()
        results = []
        for worker in workers:
            stdout, stderr = worker.communicate(timeout=30)
            assert worker.returncode == 0, stderr
            results.append(json.loads(stdout))
    finally:
        for worker in workers:
            if worker.poll() is None:
                worker.kill()
            worker.communicate(timeout=10)

    assert sum(result["found"] for result in results) == 1
    winners = [result["owner"] for result in results if result["claimed"]]
    assert len(winners) == 1
    exported = json.loads((tmp_path / "cases.json").read_text())
    registry = CaseRegistry(tmp_path)
    assert exported == registry.snapshot()
    assert exported["gallery"]["owner"] == winners[0]
    assert exported["gallery"]["status"] == "in_progress"
    assert exported["gallery"]["evidence"] == [
        {"xml_path": "same.xml", "source_key": "same"}
    ]
    assert not registry.claim("gallery", "late-worker")


def test_failed_export_keeps_committed_ownership_and_previous_json(
    tmp_path, monkeypatch
):
    registry = CaseRegistry(tmp_path)
    registry.offer("reels_photo", {"xml_path": "photo.xml"})
    before = (tmp_path / "cases.json").read_bytes()

    def interrupted_replace(*_):
        raise OSError("Simulated export interruption")

    with monkeypatch.context() as patch:
        patch.setattr(
            "scripts.lab.facebook_soak_registry.os.replace", interrupted_replace
        )
        with pytest.raises(OSError, match="export interruption"):
            registry.claim("reels_photo", "worker-one")
        assert (tmp_path / "cases.json").read_bytes() == before
        assert registry.snapshot()["reels_photo"]["owner"] == "worker-one"
        assert not list(tmp_path.glob(".cases-*.json"))

    restarted = CaseRegistry(tmp_path)
    assert not restarted.claim("reels_photo", "worker-two")
    assert json.loads((tmp_path / "cases.json").read_text()) == restarted.snapshot()


@pytest.mark.parametrize(
    "method,args",
    [
        ("offer", ("feedback_undo", {})),
        ("claim", ("unknown", "worker")),
        ("finish", ("unknown", "worker", "validated", {})),
        ("release_claim", ("unknown", "worker")),
        ("claim", ("gallery", " ")),
        ("finish", ("gallery", None, "validated", {})),
        ("release_claim", ("gallery", "")),
        ("finish", ("gallery", "worker", "success", {})),
        ("offer", ("gallery", {"invalid": float("nan")})),
    ],
)
def test_invalid_requests_cannot_mutate_the_registry(tmp_path, method, args):
    registry = CaseRegistry(tmp_path)
    before = registry.snapshot()
    with pytest.raises(ValueError):
        getattr(registry, method)(*args)
    assert registry.snapshot() == before


@pytest.mark.parametrize(
    "method,args",
    [
        ("offer", ("gallery", [])),
        ("finish", ("gallery", "worker", "validated", "approved")),
        ("offer", ("gallery", {"invalid": object()})),
    ],
)
def test_non_json_records_do_not_find_or_validate_cases(tmp_path, method, args):
    registry = CaseRegistry(tmp_path)
    with pytest.raises(TypeError):
        getattr(registry, method)(*args)
    assert registry.snapshot()["gallery"]["status"] == "not_found"
