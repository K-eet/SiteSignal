import csv
import hashlib
from collections import Counter
from pathlib import Path

import pytest

from validation.sample import DATA_DIR, PACKET_FIELDS, SNAPSHOT
from validation.v2 import sample


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def test_select_shortlists_preserves_full_tie_order_then_excludes():
    rows = [
        {"CompanyNumber": str(number), "Rank": str(number), "CommercialSubstance": value}
        for number, value in enumerate((".8", ".6", ".6", ".6", ".6", ".1"), 1)
    ]
    original = sample.select_shortlists(rows, set(), 6)
    arms = sample.select_shortlists(rows[::-1], {"1", "3"}, 3)

    assert [row["CompanyNumber"] for row in arms["score"]] == ["2", "4", "5"]
    assert arms["commercial_substance"] == [
        row for row in original["commercial_substance"] if row["CompanyNumber"] not in {"1", "3"}
    ][:3]
    assert {row["CompanyNumber"] for row in arms["random"]} <= {"2", "4", "5", "6"}
    assert arms == sample.select_shortlists(rows, {"1", "3"}, 3)


def test_frozen_snapshot_generates_the_preregistered_pool(tmp_path):
    if not SNAPSHOT.is_file():
        pytest.skip("Pinned generation no longer retained; see validation/PROTOCOL.md")

    top_k, unique_count = 165, 491
    assert sample.generate(SNAPSHOT, tmp_path) == unique_count
    packet = read_rows(tmp_path / "packet.csv")
    arm_key = read_rows(tmp_path / "arm_key.csv")
    pilot = {row["company_number"] for row in read_rows(DATA_DIR / "packet.csv")}

    assert list(packet[0]) == ["packet_id", *PACKET_FIELDS]
    assert len(packet) == len({row["company_number"] for row in packet}) == unique_count
    assert pilot.isdisjoint(row["company_number"] for row in packet)
    assert {row["packet_id"] for row in packet} == {row["packet_id"] for row in arm_key}
    arms = ("score", "commercial_substance", "random")
    assert Counter(row["arm"] for row in arm_key) == dict.fromkeys(arms, top_k)
    for arm in arms:
        entries = [row for row in arm_key if row["arm"] == arm]
        assert [int(row["rank"]) for row in entries] == list(range(1, top_k + 1))
        assert len({row["packet_id"] for row in entries}) == top_k
    assert not (tmp_path / "labels.csv").exists()
    preregistration = Path(sample.__file__).with_name("PREREGISTRATION.md").read_text(encoding="utf-8")
    pilot_bytes = (DATA_DIR / "packet.csv").read_bytes().replace(b"\r\n", b"\n")
    payloads = (pilot_bytes, (tmp_path / "packet.csv").read_bytes(), (tmp_path / "arm_key.csv").read_bytes())
    for payload in payloads:
        assert hashlib.sha256(payload).hexdigest() in preregistration


def test_pilot_exclusion_accepts_checkout_line_endings(tmp_path):
    reviewed = DATA_DIR / "packet.csv"
    crlf = tmp_path / "packet.csv"
    payload = reviewed.read_bytes().replace(b"\r\n", b"\n")
    crlf.write_bytes(payload.replace(b"\n", b"\r\n"))

    assert sample.pilot_exclusions(crlf) == {row["company_number"] for row in read_rows(reviewed)}


def test_pilot_exclusion_rejects_one_account_swap(tmp_path, monkeypatch):
    if not SNAPSHOT.is_file():
        pytest.skip("Pinned generation no longer retained; see validation/PROTOCOL.md")
    reviewed = DATA_DIR / "packet.csv"
    pilot = read_rows(reviewed)
    excluded = {row["company_number"] for row in pilot}
    replacement = next(
        row["CompanyNumber"] for row in sample.read_snapshot(SNAPSHOT)
        if row["CompanyNumber"] not in excluded
    )
    changed = tmp_path / "packet.csv"
    changed.write_bytes(reviewed.read_bytes().replace(
        pilot[0]["company_number"].encode(), replacement.encode(), 1
    ))
    assert len({row["company_number"] for row in read_rows(changed)}) == 149
    monkeypatch.setattr(sample, "DATA_DIR", tmp_path)

    with pytest.raises(ValueError, match="Pilot packet: SHA-256 mismatch"):
        sample.generate(SNAPSHOT, tmp_path / "output")
    assert not (tmp_path / "output").exists()
