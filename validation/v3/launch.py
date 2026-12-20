"""Fail-closed checks for a reviewed, digest-pinned launch bundle."""

import json
from pathlib import Path

from .recorder import digest


ROOT = Path(__file__).resolve().parent
PINNED = frozenset({
    "__init__.py", "PREREGISTRATION.md", "PROMPT.md", "source_profiles.json",
    "recorder.py", "reconcile.py", "seal.py", "broker.py", "launch.py",
    "launch_fixtures.json", "test_launch_artifact.py", "LAUNCH_MANIFEST.md", "STATUS.md",
    "check_fixture_mutations.py",
})
ROLES = frozenset({"key_custodian", "label_custodian", "trace_reviewer", "archive_holder",
                   "original_labellers", "repair_labellers", "handoffs", "gateway_operator"})


def manifest(root=ROOT):
    return json.loads((root / "launch_manifest.json").read_text(encoding="utf-8"))


def verified_bundle(lock, root=ROOT):
    """Return the exact checked bytes for loading, not just path names."""
    pins = dict(lock["pins"])
    if set(pins) != PINNED:
        raise PermissionError("missing or unexpected launch pin")
    files = {name: (root / name).read_bytes() for name in sorted(PINNED)}
    if {name: digest(data) for name, data in files.items()} != pins:
        raise PermissionError("launch bundle digest mismatch")
    return files


def require_launch(lock, loaded, reviewed_manifest_digest, committed_bytes):
    """The closed V3 project cannot authorize launch, regardless of input."""
    raise PermissionError("fixture only: V3 launch is disabled")


def check_manifest_evidence(lock, loaded, reviewed_manifest_digest, committed_bytes):
    """Check synthetic evidence shape and matching bytes, not provenance or approval."""
    if not reviewed_manifest_digest or digest(committed_bytes) != reviewed_manifest_digest:
        raise PermissionError("committed manifest is not pinned")
    committed = json.loads(committed_bytes)
    if committed != lock:
        raise PermissionError("committed manifest is not pinned")
    lock = committed
    if not all(lock["approvals"].get(name) for name in ("preregistration", "launch_artifact")):
        raise PermissionError("independent approvals missing")
    if set(loaded) != PINNED or {name: digest(data) for name, data in loaded.items()} != lock["pins"]:
        raise PermissionError("loaded versions do not match pins")
    checks = lock["checks"]
    if any(
        not isinstance(checks.get(name), dict) or checks[name].get("status") != "passed"
        for name in ("fixture_run", "deployed_boundary_run")
    ):
        raise PermissionError("required fixtures or deployed boundary checks missing")
    if checks.get("deployed_loaded_versions") != lock["pins"]:
        raise PermissionError("verified loaded versions are not recorded")
    if set(lock["roles"]) != ROLES or any(
        not clearance or not all(clearance.get(field) for field in
                                 ("assignment", "context_provenance", "historical_access_evidence",
                                  "attestation", "allow_deny_test"))
        for clearance in lock["roles"].values()
    ):
        raise PermissionError("role or handoff clearance missing")
    if lock.get("state") != "ready":
        raise PermissionError("manifest does not declare readiness")
