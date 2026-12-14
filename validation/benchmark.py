"""Evaluate the frozen SiteSignal shortlists against blinded evidence labels."""

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path

from validation.sample import DATA_DIR, PACKET_FIELDS, TOP_K


RESULTS_DIR = DATA_DIR.parent
ARMS = ("score", "industry_fit", "accounts_size", "outstanding_charges",
        "commercial_substance", "random")
LABEL_FIELDS = (
    "packet_id", "company_number", "label", "evidence_url", "evidence_date",
    "role", "rationale", "searched_sources",
)
CODINGS = ("unknown_as_negative", "unknown_as_positive")
BOOTSTRAP_SEED = 20261220
BOOTSTRAP_REPLICATES = 10_000
Z_95 = 1.959963984540054
TIMING_FLAGS = {"P113": "00596137", "P135": "10990162"}
FROZEN_INPUT_SHA256 = {
    "packet.csv": "387a3493b9d326bdfb560e5842078cb41d56309846b37b6fd6c2327521c21e05",
    "arm_key.csv": "e12eea937fbd03e82a2998f3e20b13adae104f9097c8816c44cc9bc7ae9a4b20",
    "labels.csv": "de0e3888937b628a3c6169f675956d0945b3e419e35f15e1c0f2d8217517f700",
}
INTERPRETATION = (
    "Hit counts are exact for the fixed lists under each label coding. Wilson intervals are "
    "nominal under a binomial model; paired percentile bootstrap intervals resample only the "
    "observed pool. Neither accounts for new snapshots, new tie or random draws, or search and "
    "label errors. Random and tied baselines are single seeded realizations. In a zero-hit arm, "
    "every nonempty bootstrap resample still has zero hits."
)


def read_rows(path, *schemas):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if tuple(reader.fieldnames or ()) not in schemas:
            raise ValueError(f"{path.name}: unexpected CSV header")
        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}:{reader.line_num}: wrong number of fields")
            rows.append(row)
        return rows


def read_labels(path):
    return read_rows(path, LABEL_FIELDS)


def index_by_packet(rows, source):
    indexed = {}
    for row in rows:
        packet_id = row["packet_id"]
        if not packet_id or packet_id in indexed:
            raise ValueError(f"{source}: blank or duplicate packet_id {packet_id!r}")
        indexed[packet_id] = row
    return indexed


def load_labels(path, packet):
    rows = index_by_packet(read_labels(path), path.name)
    unexpected = sorted(rows.keys() - packet.keys())
    missing = sorted(packet.keys() - rows.keys())
    if unexpected:
        raise ValueError(f"{path.name}: unexpected packet IDs: {', '.join(unexpected[:5])}")
    if missing:
        raise ValueError(
            f"{path.name}: labels incomplete; missing {len(missing)} of {len(packet)} "
            f"packet IDs (e.g. {', '.join(missing[:5])})"
        )
    labels = {}
    for packet_id, row in rows.items():
        if row["company_number"] != packet[packet_id]["company_number"]:
            raise ValueError(f"{path.name}: company_number mismatch for {packet_id}")
        label = row["label"]
        if label not in ("positive", "negative", "unknown"):
            raise ValueError(f"{path.name}: invalid label {label!r} for {packet_id}")
        labels[packet_id] = label
    return labels


def load_shortlists(path, packet):
    rows = read_rows(path, ("arm", "rank", "packet_id"), ("arm", "packet_id"))
    entries_by_arm = {arm: [] for arm in ARMS}
    ranked = bool(rows and "rank" in rows[0])
    expected_ranks = list(range(1, TOP_K + 1))
    rank_numbers = {str(rank): rank for rank in expected_ranks}
    for row in rows:
        arm, packet_id = row["arm"], row["packet_id"]
        if arm not in entries_by_arm or packet_id not in packet:
            raise ValueError(f"{path.name}: unexpected arm or packet ID: {arm!r}, {packet_id!r}")
        rank = rank_numbers.get(row.get("rank"))
        if ranked and rank is None:
            raise ValueError(f"{path.name}: invalid rank {row['rank']!r} for {arm} / {packet_id}")
        entries_by_arm[arm].append((rank, packet_id))
    shortlists = {}
    covered = set()
    for arm, entries in entries_by_arm.items():
        if ranked:
            entries.sort()
            if [rank for rank, _ in entries] != expected_ranks:
                raise ValueError(f"{path.name}: {arm} must have each rank 1–{TOP_K} once")
        ids = [packet_id for _, packet_id in entries]
        if len(ids) != TOP_K or len(set(ids)) != TOP_K:
            raise ValueError(f"{path.name}: {arm} must contain {TOP_K} distinct packet IDs")
        shortlists[arm] = ids
        covered.update(ids)
    if covered != packet.keys():
        raise ValueError(f"{path.name}: shortlisted packet IDs do not cover packet.csv")
    return shortlists, ranked


def wilson_interval(hits, total):
    rate = hits / total
    z2 = Z_95 ** 2
    scale = 1 + z2 / total
    center = (rate + z2 / (2 * total)) / scale
    margin = Z_95 * math.sqrt(rate * (1 - rate) / total + z2 / (4 * total ** 2)) / scale
    return [0.0 if hits == 0 else center - margin,
            1.0 if hits == total else center + margin]


def precision(ids, labels):
    counts = Counter(labels[packet_id] for packet_id in ids)
    total = len(ids)
    lower = counts["positive"]
    upper = lower + counts["unknown"]
    return {
        "total": total,
        "unknown": counts["unknown"],
        **{
            coding: {"hits": hits, "precision": hits / total, "wilson_95": wilson_interval(hits, total)}
            for coding, hits in zip(CODINGS, (lower, upper), strict=True)
        },
    }


def percentile(sorted_values, probability):
    position = (len(sorted_values) - 1) * probability
    lower = int(position)
    fraction = position - lower
    upper = min(lower + 1, len(sorted_values) - 1)
    return sorted_values[lower] + fraction * (sorted_values[upper] - sorted_values[lower])


def weighted_rates(ids, labels, weights):
    counts = Counter()
    for packet_id in ids:
        counts[labels[packet_id]] += weights[packet_id]
    total = counts.total()
    if total:
        return counts["positive"] / total, (counts["positive"] + counts["unknown"]) / total
    return None


def bootstrap_differences(shortlists, labels, *, seed, replicates):
    rng = random.Random(seed)
    pool = sorted(labels)
    differences = {arm: {coding: [] for coding in CODINGS} for arm in shortlists if arm != "score"}
    for _ in range(replicates):
        weights = Counter(rng.choices(pool, k=len(pool)))
        score_rates = weighted_rates(shortlists["score"], labels, weights)
        if score_rates is None:
            continue
        for arm, samples in differences.items():
            baseline_rates = weighted_rates(shortlists[arm], labels, weights)
            if baseline_rates is None:
                continue
            for coding, score, baseline in zip(CODINGS, score_rates, baseline_rates, strict=True):
                samples[coding].append(score - baseline)
    return {
        arm: {coding: summarize_bootstrap(values) for coding, values in samples.items()}
        for arm, samples in differences.items()
    }


def summarize_bootstrap(values):
    ordered = sorted(values)
    return {
        "valid_replicates": len(ordered),
        "bootstrap_95": [percentile(ordered, p) for p in (0.025, 0.975)] if ordered else None,
    }


def summarize_shortlists(shortlists, labels, *, ranked):
    methods = {arm: {"p_at_25": precision(ids, labels)} for arm, ids in shortlists.items()}
    if ranked:
        for arm, ids in shortlists.items():
            methods[arm]["p_at_10"] = precision(ids[:10], labels)

    differences = bootstrap_differences(
        shortlists, labels, seed=BOOTSTRAP_SEED, replicates=BOOTSTRAP_REPLICATES
    )
    for arm, estimates in differences.items():
        for coding, estimate in estimates.items():
            estimate["difference"] = (
                methods["score"]["p_at_25"][coding]["precision"]
                - methods[arm]["p_at_25"][coding]["precision"]
            )
    return {
        "pool_size": len(labels),
        "label_counts": dict(Counter(labels.values())),
        "methods": methods,
        "bootstrap": {"seed": BOOTSTRAP_SEED, "replicates": BOOTSTRAP_REPLICATES,
                      "score_minus_baseline": differences},
    }


def is_frozen_input(data_dir):
    return all(
        hashlib.sha256((data_dir / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
        for name, digest in FROZEN_INPUT_SHA256.items()
    )


def benchmark(data_dir, *, timing_flags=None):
    packet = index_by_packet(
        read_rows(data_dir / "packet.csv", ("packet_id", *PACKET_FIELDS)), "packet.csv"
    )
    shortlists, ranked = load_shortlists(data_dir / "arm_key.csv", packet)
    labels = load_labels(data_dir / "labels.csv", packet)
    result = summarize_shortlists(shortlists, labels, ranked=ranked)
    result["interpretation"] = INTERPRETATION

    if timing_flags is None and is_frozen_input(data_dir):
        timing_flags = TIMING_FLAGS
    if timing_flags and all(
        labels.get(packet_id) == "positive" and packet[packet_id]["company_number"] == company_number
        for packet_id, company_number in timing_flags.items()
    ):
        no_credit = labels | dict.fromkeys(timing_flags, "negative")
        result["timing_sensitivity"] = {
            "recoded_as_negative": list(timing_flags),
            **summarize_shortlists(shortlists, no_credit, ranked=ranked),
        }
    return result


def interval_text(interval):
    return "n/a" if interval is None else f"[{interval[0]:.1%}, {interval[1]:.1%}]"


def precision_cells(metrics, *, include_interval):
    for coding in CODINGS:
        estimate = metrics[coding]
        text = f"{estimate['hits']}/{metrics['total']} ({estimate['precision']:.1%})"
        yield f"{text} {interval_text(estimate['wilson_95'])}" if include_interval else text


def table_row(*cells):
    return "| " + " | ".join(map(str, cells)) + " |"


def render_tables(result):
    methods = result["methods"]
    bootstrap = result["bootstrap"]
    ranked = "p_at_10" in methods["score"]
    headings = [
        "Method", "Unknown in top 25",
        "P@25 lower (nominal Wilson 95%)", "P@25 upper (nominal Wilson 95%)",
    ]
    if ranked:
        headings.extend(("P@10 lower", "P@10 upper"))
    lines = [
        table_row(*headings), table_row(*(["---"] * len(headings))),
    ]
    for arm, metrics in methods.items():
        p25 = metrics["p_at_25"]
        cells = [arm, p25["unknown"], *precision_cells(p25, include_interval=True)]
        if ranked:
            cells.extend(precision_cells(metrics["p_at_10"], include_interval=False))
        lines.append(table_row(*cells))
    lines.extend([
        "", "### P@25 differences (SiteSignal minus baseline)", "",
        f"Paired percentile bootstrap: {bootstrap['replicates']:,} replicates "
        f"(seed {bootstrap['seed']}). Resampling accounts preserves shortlist overlap.", "",
        table_row("Baseline", "Lower difference (nominal 95% CI)", "Upper difference (nominal 95% CI)"),
        table_row("---", "---", "---"),
    ])
    for arm, estimates in bootstrap["score_minus_baseline"].items():
        cells = [
            f"{item['difference']:+.1%} {interval_text(item['bootstrap_95'])}"
            for item in (estimates[coding] for coding in CODINGS)
        ]
        lines.append(table_row(arm, *cells))
    return lines


def render_markdown(result):
    lines = [
        "# SiteSignal shortlist benchmark", "",
        f"Unique labelled accounts: **{result['pool_size']}**. Lower treats unknowns as negative; "
        "upper treats them as positive.", "",
        result["interpretation"], "",
        "The AI-made labels measure publicly evidenced activity, not purchase intent. "
        "See the [protocol](PROTOCOL.md) and [labelling notes](LABELLING.md) for the reported "
        "blinding procedure and its verification limits.", "",
        "## As-returned labels", "",
        *render_tables(result),
    ]
    if "timing_sensitivity" in result:
        sensitivity = result["timing_sensitivity"]
        packet_ids = ", ".join(sensitivity["recoded_as_negative"])
        lines.extend([
            "", "## Timing sensitivity", "",
            f"Give no credit to {packet_ids} by treating them as negative in this analysis only. "
            "Ranks, all shortlist slots, and the frozen CSV are unchanged. No credit is not a "
            "finding of inactivity; see the [evidence flags](LABELLING.md#sanity-check-and-limitations).",
            "", *render_tables(sensitivity),
        ])
    lines.append("")
    return "\n".join(lines)


def publish_results(result, output_dir, *, check):
    files = {
        "results.md": render_markdown(result),
        "results.json": json.dumps(result, indent=2, sort_keys=True) + "\n",
    }
    if check:
        mismatches = [
            name for name, content in files.items()
            if not (output_dir / name).is_file()
            or (output_dir / name).read_bytes() != content.encode("utf-8")
        ]
        if mismatches:
            raise ValueError(f"Missing or stale results: {', '.join(mismatches)}; rerun without --check")
        return
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (output_dir / name).write_bytes(content.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--output-dir", type=Path, default=RESULTS_DIR)
    parser.add_argument("--check", action="store_true", help="compare to committed results without writing")
    args = parser.parse_args()
    try:
        publish_results(benchmark(args.data_dir), args.output_dir, check=args.check)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Benchmark error: {error}\n")
    print("Benchmark results match." if args.check else f"Wrote benchmark results to {args.output_dir}.")


if __name__ == "__main__":
    main()
