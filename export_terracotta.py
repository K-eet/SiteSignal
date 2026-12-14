import argparse
import csv
import json
import re
from decimal import Decimal, InvalidOperation
from io import StringIO
from pathlib import Path

import config
from manifest import atomic_output_path, load_published_generation
from outreach import first_outreach

SCHEMA_VERSION = 1
RANKED_FIELDS = {"CompanyNumber", "CompanyName", "Rank", "Score", "MortgagesOutstanding"}
CSV_FIELD = r'(?:"(?:[^"]|"")*"|[^",\r\n]*)'
CSV_RECORD = re.compile(rf"{CSV_FIELD}(?:,{CSV_FIELD})*(?:\r\n?|\n|\Z)")


def read_ranked_csv(ranked_csv):
    with ranked_csv.open(encoding="utf-8-sig", newline="") as stream:
        content = stream.read()
    offset = 0
    while offset < len(content):
        record = CSV_RECORD.match(content, offset)
        if record is None:
            raise csv.Error("incorrectly quoted field")
        offset = record.end()
    return StringIO(content, newline="")


def parse_outstanding(value):
    if not value.strip():
        return None
    count = Decimal(value)
    if not count.is_finite() or count < 0 or count != count.to_integral_value():
        raise ValueError("outstanding charges must be a non-negative integer")
    return int(count)


def build_export(ranked_csv):
    accounts = []
    seen = set()
    with read_ranked_csv(ranked_csv) as stream:
        rows = csv.DictReader(stream, strict=True)
        fields = rows.fieldnames or []
        if len(fields) != len(set(fields)) or any(not field.strip() for field in fields):
            raise ValueError("the ranked CSV has duplicate or blank column names")
        if not RANKED_FIELDS.issubset(fields):
            raise ValueError("the ranked CSV is missing required columns")
        for rank, row in enumerate(rows, start=1):
            try:
                if None in row or None in row.values():
                    raise ValueError("wrong number of cells for the header")
                number = row["CompanyNumber"].strip().upper()
                name = row["CompanyName"].strip()
                score = float(row["Score"])
                if not re.fullmatch(r"[A-Z0-9]{8}", number) or number in seen:
                    raise ValueError("invalid or duplicate company number")
                if not name or int(row["Rank"]) != rank or not 0 <= score <= 100:
                    raise ValueError("invalid company name, rank, or score")
                outstanding = parse_outstanding(row["MortgagesOutstanding"])
            except (ValueError, InvalidOperation) as error:
                raise ValueError(f"CSV row {rows.line_num}: {error}") from error

            account_id = f"companies-house:{number}"
            subject, body = first_outreach(name, number, outstanding)
            accounts.append({
                "id": account_id,
                "company_number": number,
                "company_name": name,
                "rank": rank,
                "score": score,
                "draft": {
                    "id": f"{account_id}:first-outreach",
                    "status": "draft",
                    "subject": subject,
                    "body": body,
                },
            })
            seen.add(number)
    return {"schema_version": SCHEMA_VERSION, "accounts": accounts}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Export ranked SiteSignal accounts and unsent drafts")
    parser.add_argument("output", type=Path, help="destination JSON file outside the published output directory")
    parser.add_argument("--ranked-csv", type=Path, help="use this ranked CSV instead of the published generation")
    args = parser.parse_args(argv)
    try:
        manifest_path = Path(config.MANIFEST_PATH)
        _, paths = load_published_generation(manifest_path=manifest_path)
        published_csv = Path(paths["top_csv"])
        ranked_csv = args.ranked_csv or published_csv
        output_dir = Path(config.OUTPUT_DIR).resolve()
        destination = args.output.resolve()
        inputs = (
            manifest_path, ranked_csv, Path(config.TOP_CSV), Path(config.CHART_PNG),
            Path(config.SCORED_CSV), *(Path(path) for path in paths.values()),
        )
        if (
            destination.is_relative_to(output_dir)
            or args.output.parent.resolve().is_relative_to(output_dir)
            or destination in {path.resolve() for path in inputs}
        ):
            raise ValueError("output must not overwrite an input or be inside the published output directory")
        payload = build_export(ranked_csv)
        with atomic_output_path(args.output) as path:
            Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except csv.Error as error:
        parser.exit(1, f"Export failed: malformed ranked CSV: {error}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Export failed: {error}\n")


if __name__ == "__main__":
    main()
