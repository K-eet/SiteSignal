"""From the repo root, run `python -m validation.v3.check_fixture_mutations`."""

import importlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TESTS = "validation/v3/test_launch_artifact.py"
DID_NOT_RAISE = "DID NOT RAISE"
ASSERTION = "AssertionError"
MUTATIONS = (
    ("manifest digest", "launch", "digest(committed_bytes) != reviewed_manifest_digest",
     "False", "candidate_checks_manifest_digest", DID_NOT_RAISE),
    ("loaded bytes", "launch",
     'set(loaded) != PINNED or {name: digest(data) for name, data in loaded.items()} != lock["pins"]',
     "False", "candidate_checks_loaded_bytes", DID_NOT_RAISE),
    ("fixture evidence", "launch", 'for name in ("fixture_run", "deployed_boundary_run")',
     'for name in ("deployed_boundary_run",)', "candidate_requires_passing_evidence", DID_NOT_RAISE),
    ("deployed evidence", "launch", 'for name in ("fixture_run", "deployed_boundary_run")',
     'for name in ("fixture_run",)', "candidate_requires_passing_evidence", DID_NOT_RAISE),
    ("ready state", "launch", 'if lock.get("state") != "ready":', "if False:",
     "candidate_checks_ready_state", DID_NOT_RAISE),
    ("required chains", "seal", "set(groups) == set(assignment.required_chains)", "True",
     "five_steps_do_not_make", ASSERTION),
    ("repair tolerance", "seal", ") > 50:", ") > 51:", "original_repair_tolerance_boundary", ASSERTION),
    ("authorization denial", "launch", 'raise PermissionError("fixture only: V3 launch is disabled")',
     "return None", "failed_evidence_and_placeholder", DID_NOT_RAISE),
    ("skipped council sources", "reconcile", '{"web_planning", "council_portals"}', '{"web_planning"}',
     "fixture_council_chain", ASSERTION),
    ("earlier source effort", "reconcile", "for item in lookups):", "for item in lookups[-1:]):",
     "fixture_rejects_excess_effort", ASSERTION),
    ("unknown result", "reconcile", ' or a["result"] not in RESULTS', "",
     "fixture_rejects_unknown_final_result", ASSERTION),
    ("seal release denial", "seal", 'raise PermissionError("fixture only: label release is disabled")',
     "return None", "fixture_seal_denies_direct_grant", DID_NOT_RAISE),
)


def run_case(module_name, old, new, selector):
    import pytest

    module = importlib.import_module(f"validation.v3.{module_name}")
    path = Path(module.__file__)
    source = path.read_text()
    if source.count(old) != 1:
        raise ValueError(f"Expected exactly one mutation site in {module_name}: {old}")
    exec(compile(source.replace(old, new, 1), str(path), "exec"), vars(module))
    return pytest.main(["-q", TESTS, "-k", selector])


def detect(case):
    label, module, old, new, selector, expected = case
    result = subprocess.run(
        [sys.executable, "-m", "validation.v3.check_fixture_mutations", module, old, new, selector],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    caught = result.returncode == 1 and expected in result.stdout
    print(f"{label}: {'detected' if caught else 'NOT DETECTED'}", flush=True)
    if not caught:
        print(result.stdout, result.stderr, flush=True)
    return caught


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        count = sum(pool.map(detect, MUTATIONS))
    print(f"{count}/{len(MUTATIONS)} in-memory mutations detected")
    return int(count != len(MUTATIONS))


if __name__ == "__main__":
    sys.exit(run_case(*sys.argv[1:]) if len(sys.argv) > 1 else main())
