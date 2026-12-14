import csv
from collections import Counter
from pathlib import Path

import pytest

from validation import sample


def test_wrong_snapshot_is_rejected_before_decompression(tmp_path):
    snapshot = tmp_path / "scored.csv.gz"
    snapshot.write_bytes(b"not gzip")

    with pytest.raises(ValueError, match="Snapshot SHA-256 mismatch"):
        sample.read_snapshot(snapshot)


def test_each_ranker_uses_only_its_own_ordering(monkeypatch):
    monkeypatch.setattr(sample, "TOP_K", 1)
    fields = (
        "CompanyNumber", "Rank", "IndustryFit", "AccountsCategory",
        "MortgagesOutstanding", "CommercialSubstance",
    )
    rows = [
        dict(zip(fields, values, strict=True))
        for values in [
            ("00000001", "1", ".55", "SMALL", "2", ".5"),
            ("00000002", "2", "1", "SMALL", "2", ".4"),
            ("00000003", "3", ".55", " group ", "", ".4"),
            ("00000004", "4", ".55", "SMALL", "10", ".4"),
            ("00000005", "5", ".55", "unmapped", "2", ".8"),
        ]
    ]

    arms = sample.top_lists(rows[::-1])

    assert {arm: result[0]["CompanyNumber"] for arm, result in arms.items() if arm != "random"} == {
        "score": "00000001",
        "industry_fit": "00000002",
        "accounts_size": "00000003",
        "outstanding_charges": "00000004",
        "commercial_substance": "00000005",
    }


def test_committed_packet_and_key_reproduce_from_pinned_snapshot(tmp_path):
    if not sample.SNAPSHOT.is_file():
        pytest.skip("Pinned generation no longer retained; see validation/PROTOCOL.md")
    labels = tmp_path / "labels.csv"
    labels.write_text("do not overwrite\n", encoding="utf-8")
    size = sample.generate(sample.SNAPSHOT, tmp_path)

    for name in ("packet.csv", "arm_key.csv"):
        assert (tmp_path / name).read_bytes() == (sample.DATA_DIR / name).read_bytes()
    assert labels.read_text(encoding="utf-8") == "do not overwrite\n"

    packet = read_rows(tmp_path / "packet.csv")
    arm_key = read_rows(tmp_path / "arm_key.csv")
    assert list(packet[0]) == [
        "packet_id", "company_number", "registered_name", "registered_postcode",
        "registered_address", "incorporation_date",
    ]
    assert len({row["company_number"] for row in packet}) == size == len(packet)
    assert {row["packet_id"] for row in packet} == {row["packet_id"] for row in arm_key}
    assert Counter(row["arm"] for row in arm_key) == {
        "score": 25,
        "industry_fit": 25,
        "accounts_size": 25,
        "outstanding_charges": 25,
        "commercial_substance": 25,
        "random": 25,
    }
    for arm in {row["arm"] for row in arm_key}:
        shortlist = [row for row in arm_key if row["arm"] == arm]
        assert [int(row["rank"]) for row in shortlist] == list(range(1, 26))
        assert len({row["packet_id"] for row in shortlist}) == 25


def read_rows(path: Path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))
