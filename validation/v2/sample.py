"""Generate the preregistered fresh-account packet and separate arm key."""

import argparse
import csv
from pathlib import Path

from validation.sample import (
    DATA_DIR,
    PACKET_FIELDS,
    SNAPSHOT,
    build_packet,
    read_snapshot,
    shuffled,
    write_csv,
)


TOP_K = 165
FALLBACK_K = 150
COMMERCIAL_SEED = 20261217
RANDOM_SEED = 20261221


def select_shortlists(rows, excluded, top_k):
    eligible = [row for row in rows if row["CompanyNumber"] not in excluded]
    if len(eligible) < top_k:
        raise ValueError(f"Need {top_k} eligible accounts, found {len(eligible)}")
    commercial_order = sorted(
        shuffled(rows, COMMERCIAL_SEED),
        key=lambda row: float(row["CommercialSubstance"]),
        reverse=True,
    )
    return {
        "score": sorted(eligible, key=lambda row: int(row["Rank"]))[:top_k],
        "commercial_substance": [
            row for row in commercial_order if row["CompanyNumber"] not in excluded
        ][:top_k],
        "random": shuffled(eligible, RANDOM_SEED)[:top_k],
    }


def generate(snapshot, output_dir, top_k=TOP_K):
    with (DATA_DIR / "packet.csv").open(encoding="utf-8", newline="") as stream:
        excluded = {row["company_number"] for row in csv.DictReader(stream)}
    rows = read_snapshot(snapshot)
    if len(excluded) != 149 or not excluded <= {row["CompanyNumber"] for row in rows}:
        raise ValueError("Expected all 149 pilot companies in the frozen snapshot")

    packet, arm_key = build_packet(select_shortlists(rows, excluded, top_k))
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "packet.csv", ("packet_id", *PACKET_FIELDS), packet)
    write_csv(output_dir / "arm_key.csv", ("arm", "rank", "packet_id"), arm_key)
    return len(packet)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--top-k", type=int, choices=(TOP_K, FALLBACK_K), default=TOP_K)
    args = parser.parse_args()
    count = generate(args.snapshot, args.output_dir, args.top_k)
    print(f"Wrote K={args.top_k} packet ({count} unique accounts) and separate arm key.")


if __name__ == "__main__":
    main()
