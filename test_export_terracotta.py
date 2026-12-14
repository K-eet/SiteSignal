import json
from pathlib import Path

import pytest

import config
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


@pytest.mark.parametrize(
    "destination", ["manifest", "mirror", "generation", "chart", "generation_chart", "new_file"]
)
@pytest.mark.parametrize("use_custom_csv", [False, True])
def test_export_cannot_overwrite_published_inputs(
    tmp_path, monkeypatch, capsys, destination, use_custom_csv
):
    monkeypatch.chdir(tmp_path)
    manifest = Path(config.MANIFEST_PATH)
    mirror = Path(config.TOP_CSV)
    generation = manifest.parent / "generations" / "test" / mirror.name
    chart = Path(config.CHART_PNG)
    generation_chart = generation.with_name(chart.name)
    generation.parent.mkdir(parents=True)
    manifest.write_text(
        json.dumps({"artifacts": {
            "top_csv": {"path": str(generation.relative_to(manifest.parent))},
            "chart_png": {"path": str(generation_chart.relative_to(manifest.parent))},
        }}),
        encoding="utf-8",
    )
    ranked_rows = HEADER + "00000012,Example Ltd,1,93.5,1\n"
    mirror.write_text(ranked_rows, encoding="utf-8")
    generation.write_text(ranked_rows, encoding="utf-8")
    chart.write_bytes(b"published chart")
    generation_chart.write_bytes(b"published generation chart")
    new_file = generation.parent / "new-export.json"
    published = {
        "manifest": manifest,
        "mirror": mirror,
        "generation": generation,
        "chart": chart,
        "generation_chart": generation_chart,
        "new_file": new_file,
    }
    originals = {path: path.read_bytes() for path in published.values() if path.exists()}
    args = [str(published[destination])]
    if use_custom_csv:
        alias = tmp_path / "output.json"
        alias.symlink_to(published[destination])
        custom = tmp_path / "custom.csv"
        custom.write_text(ranked_rows, encoding="utf-8")
        args = [str(alias), "--ranked-csv", str(custom)]

    with pytest.raises(SystemExit) as raised:
        main(args)
    assert raised.value.code == 1
    assert "output must not overwrite" in capsys.readouterr().err
    if use_custom_csv:
        assert alias.is_symlink()
    assert not new_file.exists()
    assert {path: path.read_bytes() for path in originals} == originals


@pytest.mark.parametrize(
    ("header", "row", "error"),
    [
        (HEADER, "00000012,Example Ltd,1,93.5,0,extra", "wrong number of cells"),
        (HEADER, '00000012,"Example"Ltd,1,93.5,0', "malformed ranked CSV"),
        (HEADER, '00000012,Ex"ample Ltd,1,93.5,0', "malformed ranked CSV"),
        (
            HEADER.rstrip() + ",CompanyName\n",
            "00000012,Example Ltd,1,93.5,0,Duplicate",
            "duplicate or blank column names",
        ),
        (HEADER.rstrip() + ",Notes\n", "00000012,Example Ltd,1,93.5,0", "wrong number of cells"),
    ],
    ids=["surplus-cell", "bad-quote", "bare-quote", "duplicate-header", "missing-cell"],
)
def test_export_rejects_malformed_csv_without_touching_destination(
    tmp_path, capsys, header, row, error
):
    ranked = tmp_path / "top.csv"
    ranked.write_text(header + row + "\n", encoding="utf-8")
    output = tmp_path / "export.json"
    output.write_bytes(b"original export")

    with pytest.raises(SystemExit) as raised:
        main([str(output), "--ranked-csv", str(ranked)])

    assert raised.value.code == 1
    assert error in capsys.readouterr().err
    assert output.read_bytes() == b"original export"


@pytest.mark.parametrize(
    "published_path",
    [config.TOP_CSV, config.CHART_PNG, config.SCORED_CSV, config.MANIFEST_PATH],
)
def test_export_cannot_overwrite_published_symlink_targets(
    tmp_path, monkeypatch, capsys, published_path
):
    monkeypatch.chdir(tmp_path)
    manifest = Path(config.MANIFEST_PATH)
    generation = manifest.parent / "generations" / "test"
    generation.mkdir(parents=True)
    artifacts = {
        key: {"path": str(generation.relative_to(manifest.parent) / Path(path).name)}
        for key, path in (
            ("top_csv", config.TOP_CSV),
            ("chart_png", config.CHART_PNG),
            ("scored_csv", config.SCORED_CSV),
        )
    }
    manifest.write_text(json.dumps({"artifacts": artifacts}), encoding="utf-8")
    (generation / Path(config.TOP_CSV).name).write_text(
        HEADER + "00000012,Example Ltd,1,93.5,1\n", encoding="utf-8"
    )
    published = Path(published_path)
    original = manifest.read_bytes() if published == manifest else b"published data"
    if published == manifest:
        manifest.unlink()
    target = tmp_path / "external-artifact"
    target.write_bytes(original)
    published.symlink_to(target)

    with pytest.raises(SystemExit) as raised:
        main([str(target)])

    assert raised.value.code == 1
    assert "output must not overwrite" in capsys.readouterr().err
    assert published.is_symlink()
    assert target.read_bytes() == original


def test_export_accepts_quoted_csv_fields_and_additional_named_columns(tmp_path):
    ranked = tmp_path / "top.csv"
    ranked.write_text(
        HEADER.rstrip() + ",Notes\n" + '00000012,"Example, Ltd",1,93.5,0,"a, b"\n',
        encoding="utf-8",
    )
    account, = build_export(ranked)["accounts"]
    assert account["company_name"] == "Example, Ltd"


def test_export_accepts_bom_blank_rows_and_multiline_escaped_quotes(tmp_path):
    ranked = tmp_path / "top.csv"
    header = HEADER.rstrip("\n") + "\r\n"
    ranked.write_bytes(
        (header + '\r\n00000012,"Example ""North""\r\nLtd",1,93.5,0').encode("utf-8-sig")
    )

    account, = build_export(ranked)["accounts"]
    assert account["company_name"] == 'Example "North"\r\nLtd'
