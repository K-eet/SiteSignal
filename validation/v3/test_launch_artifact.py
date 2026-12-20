import csv
import io
import json
import socket
from pathlib import Path
from threading import Thread

import pytest

from . import broker as broker_module
from .broker import Broker, BrokerServer, read_request
from .launch import PINNED, ROLES, check_manifest_evidence, require_launch, verified_bundle
from .reconcile import COLUMNS, coverage, fixture_disposition
from .recorder import PROFILES, SOURCES, Lookup, Recorder, Response, digest
from .seal import FixtureSeal


ROOT = Path(__file__).parent
FIXTURES = json.loads((ROOT / "launch_fixtures.json").read_text())
ID = "TEST-001"
COMPANY = "ZZ900001"
PROMPT = digest((ROOT / "PROMPT.md").read_bytes())
PROFILES_DIGEST = digest(PROFILES.read_bytes())
HOSTS = {(ID, "council"): {"register.example"}, (ID, "official"): {"developer.example"}}


def body_fixture(name):
    source, url, body = FIXTURES["bodies"][name]
    return source, url, body.encode()


@pytest.mark.parametrize("case", FIXTURES["acquisition"], ids=lambda case: case["case"])
def test_acquisition(case):
    expected_capture = case.get("second", case["first"])
    source, url, expected_body = body_fixture(expected_capture)
    step = next(step for step, sources in SOURCES.items() if sources[0] == source)
    lookup = Lookup(ID, step, source, "search", url)
    attempts, captures = [], []

    def fetch(actual, timeout):
        assert actual == url and timeout == 30
        assert len(captures) == len(attempts)
        if captures:
            assert captures[0][0]["retry"]
        attempts.append(actual)
        name = case["first"] if len(attempts) == 1 else case["second"]
        if name == "timeout":
            raise TimeoutError
        if name == "transport":
            raise socket.gaierror
        return Response(200, "text/html", body_fixture(name)[2])

    recorder = Recorder(fetch, lambda event, body: captures.append((event, body)), HOSTS)
    result, body = recorder.acquire(lookup, "fixture-session", PROMPT)
    assert result == case["result"]
    assert len(attempts) == case["requests"]
    assert all(event["key"] == lookup.key for event, _ in captures)
    assert captures[-1][1] == expected_body
    assert body == (expected_body if result != "unrecognized" else None)
    if case["case"] == "local parser error":
        with pytest.raises(ValueError):
            json.loads(body)
        with pytest.raises(ValueError, match="already acquired"):
            recorder.acquire(lookup, "fixture-session", PROMPT)
        assert len(attempts) == 1


@pytest.fixture
def make_seal(tmp_path):
    tmp_path.chmod(0o700)
    return lambda assignments: FixtureSeal(tmp_path / "seal.sqlite", assignments, PROMPT, PROFILES_DIGEST)


def fixture_assignments():
    return {ID: {"company_number": COMPANY, "session": "original-fixture",
                 "required_chains": [[step, "primary"] for step in SOURCES]}}


@pytest.fixture
def seal(make_seal):
    return make_seal(fixture_assignments())


def capture(seal, stage="original", missing=False, extra=False, undelivered=None):
    session = f"{stage}-fixture"
    for step, fixture in zip(SOURCES, ("web", "council", "index", "official", "officers")):
        if missing and fixture == "officers":
            continue
        source, url, body = body_fixture(fixture)
        lookup = Lookup(ID, step, source, "search", url)
        sink = seal.sink(stage, "primary")
        recorder = Recorder(lambda *_args, **_kw: Response(200, "text/html", body),
                            sink, HOSTS)
        recorder.acquire(lookup, session, PROMPT)
        if extra and fixture == "officers":
            _, event, original_body = seal._records("attempt", stage)[-1]
            sink(dict(event, attempt=2), original_body)
            with pytest.raises(PermissionError):
                seal.use_body(stage, session, lookup.key, 2)
        if fixture != undelivered:
            assert seal.use_body(stage, session, lookup.key, 1) == body


def submit(seal, stage="original", label="negative", malformed=False):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(COLUMNS)
    writer.writerow([ID, "WRONG" if malformed else COMPANY, label,
                     "https://synthetic.example/evidence" if label == "positive" else "",
                     "2026-01-02" if label == "positive" else "",
                     "developer" if label == "positive" else "",
                     "private outcome text", "fixture sources"])
    seal.submit(stage, f"{stage}-fixture", buffer.getvalue())


def test_broker_denies_grant_without_calling_backend():
    class Backend:
        def grant(self):
            pytest.fail("broker called backend grant")

    broker = Broker(Backend(), {"trace_reviewer": 12345, "label_custodian": 12346})
    with pytest.raises(PermissionError, match="label release is disabled"):
        broker.dispatch(12346, "grant", [])


def test_broker_snapshots_role_assignments(seal):
    accounts = {"trace_reviewer": 12345, "label_custodian": 12346}
    broker = Broker(seal, accounts)
    accounts["trace_reviewer"] = 12347
    assert broker.dispatch(12345, "view", ["original"]) == seal.view("original")
    with pytest.raises(PermissionError, match="operation denied"):
        broker.dispatch(12347, "view", ["original"])


def test_fixture_simulation_uses_only_frozen_assignments(make_seal):
    assignments = fixture_assignments()
    seal = make_seal(assignments)
    assignments[ID]["company_number"] = "NOT-A-FIXTURE"
    assignments[ID]["session"] = "different-fixture"
    assignments[ID]["required_chains"][0][1] = "different-chain"
    assignments["TEST-002"] = assignments.pop(ID)
    capture(seal)
    submit(seal)
    proposal = seal.proposal("original")
    assert proposal["outcomes"][ID][0] == "fixture-clean"
    seal.freeze("original", proposal)
    proposal["outcomes"][ID][0] = "tier2"
    seal.freeze("repair", seal.proposal("repair"))
    assert [(row["packet_id"], row["company_number"]) for row in seal.simulate_release()["rows"]] == [
        (ID, COMPANY),
    ]


def test_recorder_snapshots_dynamic_hosts():
    source, url, body = body_fixture("council")
    allowed = {"register.example"}
    hosts = {(ID, source): allowed}
    recorder = Recorder(lambda *_args, **_kw: Response(200, "text/html", body),
                        lambda *_args: None, hosts)
    allowed.clear()
    allowed.add("other.example")
    hosts.clear()
    lookup = Lookup(ID, "council_portals", source, "search", url)
    assert recorder.acquire(lookup, "fixture-session", PROMPT) == ("usable", body)
    other = Lookup(ID, "council_portals", source, "search", url.replace("register.example", "other.example"))
    with pytest.raises(PermissionError, match="outside locked research surface"):
        recorder.acquire(other, "fixture-session", PROMPT)


@pytest.mark.parametrize("case", ("clean", "unseen_extra", "missing_trace", "malformed_row"))
def test_trace_matrix_and_no_early_release(seal, case):
    capture(seal, missing=case == "missing_trace", extra=case == "unseen_extra")
    submit(seal, malformed=case == "malformed_row")
    broker = Broker(seal, {"trace_reviewer": 12345, "label_custodian": 12346})
    view = broker.dispatch(12345, "view", ["original"])
    assert "private outcome text" not in json.dumps(view)
    assert "https:" not in json.dumps(view)
    proposal = broker.dispatch(12345, "proposal", ["original"])
    assert proposal["outcomes"][ID][0] == FIXTURES["study"][case]
    for uid, op, args in [(12345, "grant", []), (12346, "view", ["original"]),
                          (12347, "grant", []), (12346, "grant", [])]:
        with pytest.raises(PermissionError):
            broker.dispatch(uid, op, args)
    with pytest.raises(PermissionError):
        broker.dispatch(12345, "freeze", ["original", dict(proposal, outcomes={})])
    original = broker.dispatch(12345, "freeze", ["original", proposal])
    with pytest.raises(PermissionError):
        broker.dispatch(12346, "grant", [])
    with pytest.raises(PermissionError, match="pending valid dispositions"):
        seal.simulate_release()
    if case in {"clean", "unseen_extra"}:
        final = seal.proposal("repair")
        assert final["no_repairs"]
        repair = broker.dispatch(12345, "freeze", ["repair", final])
        with pytest.raises(PermissionError, match="label release is disabled"):
            broker.dispatch(12346, "grant", [])
        released = seal.simulate_release()
        assert released["rows"][0]["label"] == "negative"
        assert original["seq"] < repair["seq"] < released["receipt"]["seq"]
        assert original["stamp"] <= repair["stamp"] <= released["receipt"]["stamp"]
        assert seal._records("fixture-grant", "study")[0][1] == {"original": original, "repair": repair}


@pytest.mark.parametrize("case", ("repaired", "failed_repair"))
def test_one_repair_never_reinstates_original(seal, case):
    capture(seal, missing=True)
    submit(seal)
    seal.freeze("original", seal.proposal("original"))
    with pytest.raises(PermissionError):
        seal.assign_repairs({ID: "original-fixture"})
    roster = {ID: "repair-fixture"}
    seal.assign_repairs(roster)
    roster[ID] = "different-fixture"
    with pytest.raises(PermissionError):
        seal.assign_repairs({ID: "second-repair"})
    capture(seal, "repair", missing=case == "failed_repair")
    submit(seal, "repair", label="positive")
    seal.freeze("repair", seal.proposal("repair"))
    row = seal.simulate_release()["rows"][0]
    assert row["label"] == FIXTURES["study"][case]
    if case == "failed_repair":
        assert row["rationale"] == "unresolved protocol deviation"


def test_systemic_stop(seal):
    seal.stop("unbounded access")
    proposal = seal.proposal("original")
    assert proposal["stop"] == "unbounded access"
    seal.freeze("original", proposal)
    with pytest.raises(PermissionError):
        seal.simulate_release()


def test_return_cannot_credit_a_body_first_delivered_later(seal):
    capture(seal, undelivered="officers")
    submit(seal)
    _, event, _ = seal._records("attempt", "original")[-1]
    with pytest.raises(PermissionError, match="already submitted"):
        seal.use_body("original", "original-fixture", event["key"], 1)
    seal._record("use", "original", {"key": event["key"], "attempt": 1})
    assert seal.proposal("original")["outcomes"][ID] == [
        "tier2", "missing first usable body consumption",
    ]


def primary_groups():
    return {(step, "primary"): [
        {"source": sources[0], "attempts": [{"result": "usable"}], "matches": 0, "opened": 0},
    ] for step, sources in SOURCES.items()}


def test_web_substitute_requires_exhausted_primary_search():
    groups = primary_groups()
    web = groups[("web_planning", "primary")]
    web[0]["source"] = "web_alt"
    assert not coverage(groups)
    web.insert(0, {"source": "web", "attempts": [{"result": "timeout"}, {"result": "block"}],
                   "matches": 0, "opened": 0})
    assert coverage(groups)


def test_fixture_council_chain_rejects_skipped_sources():
    groups = primary_groups()
    groups[("council_portals", "primary")][0]["source"] = "gla"
    assert not coverage(groups)


def test_fixture_rejects_excess_effort_on_an_earlier_source():
    groups = primary_groups()
    web = groups[("web_planning", "primary")]
    web[0]["source"] = "web_alt"
    web.insert(0, {"source": "web", "attempts": [{"result": "timeout"}, {"result": "block"}],
                   "matches": 11, "opened": 0})
    assert not coverage(groups)


def test_fixture_rejects_unknown_final_result():
    attempts = [{"attempt": 1, "result": "invalid", "intact": True,
                 "retry": False, "exposed": True, "used": True}]
    outcome = fixture_disposition({"row_ok": True, "coverage_ok": True, "groups": [{"attempts": attempts}]})
    assert outcome[0] == "tier2"


def test_five_steps_do_not_make_an_incomplete_required_chain_set_pass(make_seal):
    assignments = fixture_assignments()
    assignments[ID]["required_chains"].append(("council_portals", "detail"))
    seal = make_seal(assignments)
    capture(seal)
    submit(seal)
    assert seal.proposal("original")["outcomes"][ID] == [
        "tier2", "missing required lookup or invalid search order/effort",
    ]


@pytest.mark.parametrize(("count", "expected"), [(50, ""), (51, "repair tolerance exceeded")])
def test_original_repair_tolerance_boundary(tmp_path, count, expected):
    tmp_path.chmod(0o700)
    assignments = {f"TEST-{n:03}": {"company_number": f"ZZ9{n:05}", "session": "fixture",
                                   "required_chains": []} for n in range(count)}
    seal = FixtureSeal(tmp_path / "seal.sqlite", assignments, PROMPT, PROFILES_DIGEST)
    proposal = seal.proposal("original")
    assert len(proposal["outcomes"]) == count
    assert {result[0] for result in proposal["outcomes"].values()} == {"tier2"}
    assert proposal["stop"] == expected


@pytest.mark.parametrize(("html", "expected"), [
    (b'<main id="searchresults"></main>', "unrecognized"),
    (b"<main>Your search returned no results</main>", "unrecognized"),
    (b'<main id="applicationDetails"></main>', "usable"),
])
def test_council_detail_requires_record_structure(html, expected):
    lookup = Lookup(ID, "council_portals", "council", "detail",
                    "https://register.example/online-applications/applicationDetails.do")
    attempts = []
    recorder = Recorder(lambda *_args, **_kw: Response(200, "text/html", html),
                        lambda event, _body: attempts.append(event), HOSTS)
    assert recorder.acquire(lookup, "fixture-session", PROMPT)[0] == expected
    assert len(attempts) == 1


@pytest.mark.parametrize(("html", "expected"), [
    (b'<script type="application/ld+json">{"@type":"SearchResultsPage"}</script>', "unrecognized"),
    (b'<script type="application/ld+json">{"@type":"SearchResultsPage"}</script>'
     b'<!-- <section id="planning-application-results"></section> -->', "unrecognized"),
    (b'<script id="planning-application-results" type="application/ld+json">'
     b'{"@type":"SearchResultsPage"}</script>', "unrecognized"),
    (b'<template><section id="planning-application-results"></section></template>', "unrecognized"),
    (b'<template><template></template><section id="planning-application-results"></section></template>',
     "unrecognized"),
    (b'<template/><section id="planning-application-results"></section>', "unrecognized"),
    (b'<template><template></template></template><section id="planning-application-results"></section>',
     "usable"),
    (b'<section id="planning-application-results"></section>', "usable"),
    (b'<section id="planning-application-results">No planning applications found</section>', "empty"),
])
def test_planning_mirror_requires_planning_result_structure(html, expected):
    lookup = Lookup(ID, "council_portals", "planning_mirror", "search",
                    "https://www.planningportal.co.uk/planning/search")
    attempts = []
    recorder = Recorder(lambda *_args, **_kw: Response(200, "text/html", html),
                        lambda event, _body: attempts.append(event))
    assert recorder.acquire(lookup, "fixture-session", PROMPT)[0] == expected
    assert len(attempts) == 1


@pytest.mark.parametrize(("extra_exposed", "expected"), [(False, "fixture-tier1"), (True, "tier2")])
def test_redundant_response_after_first_usable_retry(extra_exposed, expected):
    attempts = [
        {"attempt": 1, "result": "timeout", "retry": True, "exposed": False, "used": False},
        {"attempt": 2, "result": "usable", "retry": False, "exposed": True, "used": True},
        {"attempt": 3, "result": "usable", "retry": False, "exposed": extra_exposed, "used": False},
    ]
    for attempt in attempts:
        attempt["intact"] = True
    assert fixture_disposition(
        {"row_ok": True, "coverage_ok": True, "groups": [{"attempts": attempts}]}
    )[0] == expected


def test_peer_identity_cannot_be_supplied_in_request(tmp_path, seal):
    path = str(tmp_path / "broker.sock")
    broker = Broker(seal, {"trace_reviewer": 12345, "label_custodian": 12346})
    with BrokerServer(path, broker) as server:
        worker = Thread(target=server.handle_request)
        worker.start()
        try:
            with socket.socket(socket.AF_UNIX) as client:
                client.connect(path)
                client.sendall(b'{"operation":"grant","args":[]}\n')
                assert json.loads(client.makefile("rb").readline()) == {"ok": False}
        finally:
            worker.join(timeout=10)


@pytest.mark.parametrize(("payload", "expected"), [
    (b'{"operation":"view","args":["original"]}', {"ok": True, "result": ["view", ["original"]]}),
    (b'{"operation":"view"', {"ok": False}),
    (b'{"operation":"grant","args":[]}', {"ok": False}),
])
def test_broker_accepts_complete_json_at_write_side_eof(tmp_path, seal, monkeypatch, payload, expected):
    path = str(tmp_path / "broker.sock")
    broker = Broker(seal, {"trace_reviewer": 12345, "label_custodian": 12346})
    monkeypatch.setattr(broker, "dispatch", lambda _uid, operation, args: [operation, args])
    with BrokerServer(path, broker) as server, socket.socket(socket.AF_UNIX) as client:
        client.settimeout(2)
        worker = Thread(target=server.handle_request)
        worker.start()
        try:
            client.connect(path)
            client.sendall(payload)
            client.shutdown(socket.SHUT_WR)
            with client.makefile("rb") as response:
                assert json.loads(response.readline()) == expected
        finally:
            worker.join(timeout=10)


def test_broker_request_deadline_does_not_reset_between_reads(monkeypatch):
    times = iter((0, 0, 6, 11))
    monkeypatch.setattr(broker_module, "monotonic", lambda: next(times))
    timeouts = []

    class PartialRequest:
        def settimeout(self, timeout):
            timeouts.append(timeout)

        def recv(self, _size):
            return b"x"

    with pytest.raises(TimeoutError, match="deadline"):
        read_request(PartialRequest())
    assert timeouts == [10, 4]


@pytest.fixture
def candidate_manifest():
    loaded = {name: (ROOT / name).read_bytes() for name in PINNED}
    lock = {"pins": {name: digest(data) for name, data in loaded.items()},
            "state": "ready",
            "approvals": dict.fromkeys(("preregistration", "launch_artifact"), "fixture reference"),
            "roles": {role: dict.fromkeys(("assignment", "context_provenance",
                                         "historical_access_evidence", "attestation", "allow_deny_test"),
                                        "fixture reference") for role in ROLES},
            "checks": {"fixture_run": {"status": "passed"}, "deployed_boundary_run": {"status": "passed"}}}
    lock["checks"]["deployed_loaded_versions"] = dict(lock["pins"])
    return lock, loaded


def test_bundle_pins_and_fail_closed_launch(candidate_manifest):
    lock, loaded = candidate_manifest
    assert verified_bundle(lock) == loaded
    assert digest(loaded["source_profiles.json"]) == Recorder(None, None).loaded_digest
    with pytest.raises(PermissionError, match="digest mismatch"):
        verified_bundle(dict(lock, pins=dict(lock["pins"], **{"PROMPT.md": "wrong"})))
    committed = json.dumps(lock).encode()
    check_manifest_evidence(lock, loaded, digest(committed), committed)
    with pytest.raises(PermissionError, match="launch is disabled"):
        require_launch(lock, loaded, digest(committed), committed)


def test_failed_evidence_and_placeholder_approvals_cannot_authorize(candidate_manifest):
    lock, loaded = candidate_manifest
    lock["checks"].update(fixture_run={"status": "failed"}, deployed_boundary_run={"status": "failed"})
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="launch is disabled"):
        require_launch(lock, loaded, digest(committed), committed)


def test_candidate_missing_approval_or_clearance(candidate_manifest):
    lock, loaded = candidate_manifest
    lock["approvals"]["launch_artifact"] = None
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="approvals"):
        check_manifest_evidence(lock, loaded, digest(committed), committed)
    lock["approvals"]["launch_artifact"] = "fixture review"
    lock["checks"]["deployed_loaded_versions"] = None
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="not recorded"):
        check_manifest_evidence(lock, loaded, digest(committed), committed)
    lock["checks"]["deployed_loaded_versions"] = lock["pins"]
    lock["roles"]["handoffs"] = None
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="clearance"):
        check_manifest_evidence(lock, loaded, digest(committed), committed)


def test_candidate_checks_manifest_digest(candidate_manifest):
    lock, loaded = candidate_manifest
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="manifest is not pinned"):
        check_manifest_evidence(lock, loaded, digest(b"different bytes"), committed)


def test_candidate_checks_loaded_bytes(candidate_manifest):
    lock, loaded = candidate_manifest
    committed = json.dumps(lock).encode()
    loaded["PROMPT.md"] += b"changed"
    with pytest.raises(PermissionError, match="loaded versions"):
        check_manifest_evidence(lock, loaded, digest(committed), committed)


@pytest.mark.parametrize("name", ("fixture_run", "deployed_boundary_run"))
@pytest.mark.parametrize("evidence", (None, {"status": "failed"}))
def test_candidate_requires_passing_evidence(candidate_manifest, name, evidence):
    lock, loaded = candidate_manifest
    lock["checks"][name] = evidence
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="checks missing"):
        check_manifest_evidence(lock, loaded, digest(committed), committed)


def test_candidate_checks_ready_state(candidate_manifest):
    lock, loaded = candidate_manifest
    lock["state"] = "blocked"
    committed = json.dumps(lock).encode()
    with pytest.raises(PermissionError, match="does not declare readiness"):
        check_manifest_evidence(lock, loaded, digest(committed), committed)


def test_bundle_fails_when_a_pinned_file_cannot_be_loaded(tmp_path, candidate_manifest):
    lock, _ = candidate_manifest
    with pytest.raises(FileNotFoundError):
        verified_bundle(lock, tmp_path)


def test_bundle_checks_a_snapshot_of_the_pins(candidate_manifest, monkeypatch):
    lock, loaded = candidate_manifest

    def read_bytes(path):
        lock["pins"]["PROMPT.md"] = digest(b"changed")
        return loaded[path.name]

    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    assert verified_bundle(lock) == loaded


def test_fixture_seal_rejects_non_fixture_identity(tmp_path):
    with pytest.raises(ValueError, match="only synthetic"):
        FixtureSeal(tmp_path / "seal.sqlite", {"NONFIXTURE": dict(fixture_assignments()[ID],
                                                               company_number="NOT-A-FIXTURE")},
                    PROMPT, PROFILES_DIGEST)


def test_fixture_seal_denies_direct_grant(seal):
    with pytest.raises(PermissionError, match="label release is disabled"):
        seal.grant()
