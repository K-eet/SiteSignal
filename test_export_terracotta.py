from pathlib import Path

from export_terracotta import build_export, main

FIXTURE = Path(__file__).with_name("sitesignal-handoff-v1.json")
HEADER = "CompanyNumber,CompanyName,Rank,Score,MortgagesOutstanding\n"


def test_export_matches_handoff_fixture(tmp_path):
    ranked = tmp_path / "top.csv"
    ranked.write_text(
        HEADER
        + "00000012,Example Site Prospect Ltd,1,93.5,1.0\n"
        + "SC000023,Example North Prospect Ltd,2,81.0,\n",
        encoding="utf-8",
    )
    output = tmp_path / "export.json"
    main([str(output), "--ranked-csv", str(ranked)])
    assert output.read_bytes() == FIXTURE.read_bytes()


def test_ids_survive_changes_in_rank_score_and_name(tmp_path):
    ranked = tmp_path / "top.csv"
    ranked.write_text(HEADER + "00000012,Initial Name Ltd,1,93.5,1\n", encoding="utf-8")
    original, = build_export(ranked)["accounts"]
    ranked.write_text(
        HEADER + "SC000023,Other Ltd,1,94.0,0\n" + "00000012,New Name Ltd,2,82.0,\n",
        encoding="utf-8",
    )
    _, updated = build_export(ranked)["accounts"]
    assert updated["id"] == original["id"]
    assert updated["draft"]["id"] == original["draft"]["id"]
