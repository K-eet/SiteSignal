"""Generate the preregistered fresh-account packet and separate arm key."""

import argparse
import csv
import hashlib
import io
from pathlib import Path

from validation.sample import (
    DATA_DIR,
    PACKET_FIELDS,
    SNAPSHOT,
    build_packet,
    read_snapshot,
    shuffled,
)


TOP_K = 165
COMMERCIAL_SEED = 20261217
RANDOM_SEED = 20261221
PILOT_PACKET_SHA256 = "387a3493b9d326bdfb560e5842078cb41d56309846b37b6fd6c2327521c21e05"
PACKET_SHA256 = "a681fbc3384e8f216a186d18a27c663b50015739247adcf67ea13041319a4710"
ARM_KEY_SHA256 = "bb3ed1863fed36d9b12490ce79a7c981b8c511b56da29c430f9580f0c6bdb0cc"


def verify_digest(name, payload, expected):
    actual = hashlib.sha256(payload).hexdigest()
    if actual != expected:
        raise ValueError(f"{name}: SHA-256 mismatch (expected {expected}, got {actual})")
    return payload


def pilot_exclusions(path):
    payload = path.read_bytes().replace(b"\r\n", b"\n")
    verify_digest("Pilot packet", payload, PILOT_PACKET_SHA256)
    return {row["company_number"] for row in csv.DictReader(io.StringIO(payload.decode("utf-8"), newline=""))}


def render_csv(fields, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(fields)
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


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


def generate(snapshot, output_dir):
    excluded = pilot_exclusions(DATA_DIR / "packet.csv")
    rows = read_snapshot(snapshot)
    if len(excluded) != 149 or not excluded <= {row["CompanyNumber"] for row in rows}:
        raise ValueError("Expected all 149 pilot companies in the frozen snapshot")

    packet, arm_key = build_packet(select_shortlists(rows, excluded, TOP_K))
    files = {
        "packet.csv": verify_digest(
            "V2 packet", render_csv(("packet_id", *PACKET_FIELDS), packet), PACKET_SHA256
        ),
        "arm_key.csv": verify_digest(
            "V2 arm key", render_csv(("arm", "rank", "packet_id"), arm_key), ARM_KEY_SHA256
        ),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, payload in files.items():
        (output_dir / name).write_bytes(payload)
    return len(packet)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        count = generate(args.snapshot, args.output_dir)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Sampler error: {error}\n")
    print(f"Wrote K={TOP_K} packet ({count} unique accounts) and separate arm key.")


if __name__ == "__main__":
    main()
