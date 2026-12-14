import json
import re
import subprocess
import sys

import pytest

from validation import benchmark
from validation.sample import write_csv


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    monkeypatch.setattr(benchmark, "BOOTSTRAP_REPLICATES", 150)
    ids = [f"P{i:03}" for i in range(1, 27)]
    numbers = {packet_id: f"{i:08}" for i, packet_id in enumerate(ids, 1)}
    write_csv(
        tmp_path / "packet.csv", ("packet_id", *benchmark.PACKET_FIELDS),
        [(packet_id, numbers[packet_id], f"Company {packet_id}", "", "", "") for packet_id in ids],
    )
    key_rows = []
    for arm in benchmark.ARMS:
        shortlist = ids[1:] if arm == "random" else ids[:25]
        key_rows.extend((arm, rank, packet_id) for rank, packet_id in enumerate(shortlist, 1))
    write_csv(tmp_path / "arm_key.csv", ("arm", "rank", "packet_id"), reversed(key_rows))
    statuses = {"P001": "positive", "P010": "unknown", "P025": "positive"}
    labels = [
        (packet_id, numbers[packet_id], statuses.get(packet_id, "negative"), "", "", "", "", "")
        for packet_id in ids
    ]
    write_csv(tmp_path / "labels.csv", benchmark.LABEL_FIELDS, labels)
    return tmp_path, labels, key_rows


def test_benchmark_counts_unknown_bounds_and_respects_rank(inputs):
    directory, _, _ = inputs
    result = benchmark.benchmark(directory)
    assert result == benchmark.benchmark(directory)
    assert result["pool_size"] == 26
    assert result["label_counts"] == {"positive": 2, "negative": 23, "unknown": 1}
    score = result["methods"]["score"]
    assert score["p_at_25"]["unknown"] == 1
    assert score["p_at_25"]["unknown_as_negative"]["hits"] == 2
    assert score["p_at_25"]["unknown_as_positive"]["hits"] == 3
    assert score["p_at_10"]["unknown_as_negative"]["hits"] == 1
    assert score["p_at_10"]["unknown_as_positive"]["hits"] == 2
    assert result["methods"]["random"]["p_at_10"]["unknown_as_negative"]["hits"] == 0

    bootstrap = result["bootstrap"]
    assert bootstrap["replicates"] == 150
    assert bootstrap["seed"] == benchmark.BOOTSTRAP_SEED
    comparisons = bootstrap["score_minus_baseline"]
    assert comparisons["commercial_substance"]["unknown_as_negative"] == {
        "difference": 0.0, "valid_replicates": 150, "bootstrap_95": [0.0, 0.0],
    }
    random = comparisons["random"]["unknown_as_positive"]
    assert random["difference"] == pytest.approx(1 / 25)
    assert random["bootstrap_95"][0] <= random["difference"] <= random["bootstrap_95"][1]


def test_timing_sensitivity_keeps_slots_and_frozen_labels(inputs):
    directory, _, _ = inputs
    labels_path = directory / "labels.csv"
    frozen = labels_path.read_bytes()
    result = benchmark.benchmark(directory, timing_flags={"P001": "00000001", "P025": "00000025"})
    sensitivity = result["timing_sensitivity"]

    assert sensitivity["recoded_as_negative"] == ["P001", "P025"]
    assert sensitivity["pool_size"] == result["pool_size"]
    assert sensitivity["label_counts"] == {"negative": 25, "unknown": 1}
    primary = result["methods"]["score"]["p_at_25"]
    recoded = sensitivity["methods"]["score"]["p_at_25"]
    assert primary["total"] == recoded["total"] == 25
    assert primary["unknown_as_negative"]["hits"] == 2
    assert recoded["unknown_as_negative"]["hits"] == 0
    assert recoded["unknown_as_positive"]["hits"] == 1
    assert labels_path.read_bytes() == frozen
    assert "## Timing sensitivity" in benchmark.render_markdown(result)


@pytest.mark.parametrize("flag", [
    {"P001": "99999999"},
    {"P010": "00000010"},
    {"P999": "99999999"},
])
def test_unmatched_timing_flags_do_not_change_primary_report(inputs, flag):
    directory, _, _ = inputs
    result = benchmark.benchmark(directory, timing_flags={"P025": "00000025", **flag})

    assert result == benchmark.benchmark(directory)
    assert "timing_sensitivity" not in result


def test_cli_custom_evidence_does_not_get_frozen_timing_flags(inputs):
    directory, labels, _ = inputs
    for name in ("packet.csv", "arm_key.csv"):
        path = directory / name
        custom = path.read_text(encoding="utf-8").replace("P001", "P113").replace("P025", "P135")
        if name == "packet.csv":
            custom = custom.replace("00000001", "00596137").replace("00000025", "10990162")
        path.write_text(custom, encoding="utf-8")
    replacements = {"P001": ("P113", "00596137"), "P025": ("P135", "10990162")}
    write_csv(directory / "labels.csv", benchmark.LABEL_FIELDS, [
        (*replacements[row[0]], "positive", "https://example.org/new-evidence", "2026-06-01",
         "developer", "Custom evidence", "fixture") if row[0] in replacements else row
        for row in labels
    ])

    subprocess.run(
        [sys.executable, "-m", "validation.benchmark", "--data-dir", str(directory),
         "--output-dir", str(directory)],
        check=True, capture_output=True, text=True,
    )

    result = json.loads((directory / "results.json").read_text(encoding="utf-8"))
    assert result["methods"]["score"]["p_at_25"]["unknown_as_negative"]["hits"] == 2
    assert "timing_sensitivity" not in result
    assert "## Timing sensitivity" not in (directory / "results.md").read_text(encoding="utf-8")


def test_bootstrap_summary_uses_percentiles_not_extremes():
    summary = benchmark.summarize_bootstrap(list(range(100)))
    assert summary["bootstrap_95"] == pytest.approx([2.475, 96.525])


def test_wilson_interval():
    assert benchmark.wilson_interval(5, 25) == pytest.approx((0.088606, 0.391310), abs=1e-6)
    assert benchmark.wilson_interval(0, 25)[0] == 0
    assert benchmark.wilson_interval(25, 25)[1] == 1


def test_key_without_rank_omits_p_at_10(inputs):
    directory, _, key_rows = inputs
    write_csv(directory / "arm_key.csv", ("arm", "packet_id"),
              [(arm, packet_id) for arm, _, packet_id in key_rows])

    result = benchmark.benchmark(directory)

    assert all(set(method) == {"p_at_25"} for method in result["methods"].values())
    assert "P@10" not in benchmark.render_markdown(result)


@pytest.mark.parametrize(("change", "error"), [
    ("incomplete", "labels incomplete; missing 1 of 26"),
    ("duplicate", "duplicate packet_id 'P001'"),
    ("wrong_company", "company_number mismatch for P001"),
    ("invalid_label", "invalid label 'maybe'"),
    ("unexpected", "unexpected packet IDs: P999"),
])
def test_reject_invalid_labels(inputs, change, error):
    directory, labels, _ = inputs
    first = labels[0]
    if change == "incomplete":
        labels.pop()
    elif change == "duplicate":
        labels.append(first)
    elif change == "wrong_company":
        labels[0] = (first[0], "00000002", *first[2:])
    elif change == "invalid_label":
        labels[0] = (*first[:2], "maybe", *first[3:])
    elif change == "unexpected":
        labels.append(("P999", *first[1:]))
    write_csv(directory / "labels.csv", benchmark.LABEL_FIELDS, labels)

    with pytest.raises(ValueError, match=error):
        benchmark.benchmark(directory)


def test_header_only_labels_are_incomplete_for_benchmark(inputs):
    directory, _, _ = inputs
    labels_file = directory / "labels.csv"
    write_csv(labels_file, benchmark.LABEL_FIELDS, [])

    assert benchmark.read_labels(labels_file) == []
    with pytest.raises(ValueError, match="labels incomplete; missing 26 of 26"):
        benchmark.benchmark(directory)
    labels_file.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="unexpected CSV header"):
        benchmark.read_labels(labels_file)


def test_check_compares_both_files_without_writing(inputs):
    directory, _, _ = inputs
    result = benchmark.benchmark(directory)
    with pytest.raises(ValueError, match="Missing or stale results: results.md, results.json"):
        benchmark.publish_results(result, directory, check=True)
    assert not (directory / "results.json").exists()

    benchmark.publish_results(result, directory, check=False)
    benchmark.publish_results(result, directory, check=True)

    for filename in ("results.md", "results.json"):
        path = directory / filename
        original = path.read_bytes()
        path.write_bytes(b"stale")
        with pytest.raises(ValueError, match=rf"Missing or stale results: {re.escape(filename)};"):
            benchmark.publish_results(result, directory, check=True)
        assert path.read_bytes() == b"stale"
        path.write_bytes(original)
