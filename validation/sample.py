"""Build the frozen shortlist pool and the score-blind labelling packet."""

import argparse
import csv
import gzip
import hashlib
import io
import random
from pathlib import Path

from config import ACCOUNT_SIZE_SCORE
from scoring import normalize_accounts_category


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "outputs/generations/2026-12-13-02c12b60/scored_segment.csv.gz"
SNAPSHOT_SHA256 = "a1c87a3b320aa02567822253035a6dd05f34b0b1dbea046789c9773f9ad7ab8f"
DATA_DIR = Path(__file__).resolve().parent / "data"
TOP_K = 25
PACKET_SEED = 20261219
PACKET_FIELDS = {
    "company_number": "CompanyNumber",
    "registered_name": "CompanyName",
    "registered_postcode": "Postcode",
    "registered_address": "AddressLine1",
    "incorporation_date": "Incorporated",
}


def read_snapshot(path):
    compressed = path.read_bytes()
    actual_hash = hashlib.sha256(compressed).hexdigest()
    if actual_hash != SNAPSHOT_SHA256:
        raise ValueError(
            f"Snapshot SHA-256 mismatch for {path}: expected {SNAPSHOT_SHA256}, got {actual_hash}"
        )
    with gzip.open(io.BytesIO(compressed), "rt", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def accounts_size(row):
    return ACCOUNT_SIZE_SCORE.get(normalize_accounts_category(row["AccountsCategory"]), 0)


def shuffled(rows, seed):
    ordered = sorted(rows, key=lambda row: row["CompanyNumber"])
    random.Random(seed).shuffle(ordered)
    return ordered


def top_lists(rows):
    arms = {"score": sorted(rows, key=lambda row: int(row["Rank"]))[:TOP_K]}
    baselines = (
        ("industry_fit", 20261214, lambda row: float(row["IndustryFit"])),
        ("accounts_size", 20261215, accounts_size),
        ("outstanding_charges", 20261216, lambda row: float(row["MortgagesOutstanding"] or 0)),
        ("commercial_substance", 20261217, lambda row: float(row["CommercialSubstance"])),
    )
    for arm, seed, value in baselines:
        arms[arm] = sorted(shuffled(rows, seed), key=value, reverse=True)[:TOP_K]
    arms["random"] = shuffled(rows, 20261218)[:TOP_K]
    return arms


def build_packet(arms):
    pool = {row["CompanyNumber"]: row for rows in arms.values() for row in rows}
    packet_ids = {}
    packet = []
    for index, row in enumerate(shuffled(pool.values(), PACKET_SEED), 1):
        packet_id = f"P{index:03}"
        packet_ids[row["CompanyNumber"]] = packet_id
        packet.append((packet_id, *(row[source] for source in PACKET_FIELDS.values())))

    arm_key = [
        (arm, rank, packet_ids[row["CompanyNumber"]])
        for arm, rows in arms.items()
        for rank, row in enumerate(rows, 1)
    ]
    return packet, arm_key


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def generate(snapshot, output_dir):
    packet, arm_key = build_packet(top_lists(read_snapshot(snapshot)))
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "packet.csv", ("packet_id", *PACKET_FIELDS), packet)
    write_csv(output_dir / "arm_key.csv", ("arm", "rank", "packet_id"), arm_key)
    return len(packet)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()
    print(f"Generated a blinded packet for {generate(args.snapshot, args.output_dir)} accounts.")


if __name__ == "__main__":
    main()
