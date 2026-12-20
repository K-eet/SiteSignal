"""Value-blind checks for synthetic fixtures, not a return approval validator."""

import csv
import io
from datetime import date
from urllib.parse import urlsplit

from .recorder import ELIGIBLE, SOURCES


COLUMNS = ("packet_id", "company_number", "label", "evidence_url",
           "evidence_date", "role", "rationale", "searched_sources")
USABLE = {"usable", "empty"}
RESULTS = ELIGIBLE | USABLE | {"unrecognized"}
FIXTURE_RETAINED = {"fixture-clean", "fixture-tier1"}


def sealed_rows(csv_text, expected):
    """Return only uniquely matched, structurally valid rows to the seal."""
    try:
        header, *rows = csv.reader(io.StringIO(csv_text, newline=""), strict=True)
    except (csv.Error, ValueError):
        return {}
    if tuple(header) != COLUMNS:
        return {}
    valid = {}
    seen = set()
    for row in rows:
        if not row or row[0] not in expected:
            return {}
        packet_id = row[0]
        if packet_id in seen:
            valid.pop(packet_id, None)
            continue
        seen.add(packet_id)
        if len(row) != len(COLUMNS):
            continue
        _, company, label, url, event_date, role, rationale, searched = row
        if company != expected[packet_id] or label not in {"positive", "negative", "unknown"}:
            continue
        try:
            valid_url = not url or (urlsplit(url).scheme in {"http", "https"} and urlsplit(url).hostname)
            parsed = date.fromisoformat(event_date) if event_date else None
        except ValueError:
            continue
        if not valid_url or (parsed and event_date != parsed.isoformat()) or not rationale or not searched:
            continue
        if label == "positive" and (
            not url or not role or not parsed or not date(2025, 12, 14) <= parsed <= date(2026, 12, 13)
        ):
            continue
        valid[packet_id] = dict(zip(COLUMNS, row))
    return valid


def fixture_disposition(view):
    if not view["row_ok"]:
        return "tier2", "row missing or malformed"
    groups = view["groups"]
    if not groups or not view["coverage_ok"]:
        return "tier2", "missing required lookup or invalid search order/effort"
    harmless = False
    for group in groups:
        attempts = group["attempts"]
        if not attempts or any(not a["intact"] or a["result"] not in RESULTS for a in attempts):
            return "tier2", "missing or inconsistent attempt"
        first = attempts[0]
        if first["result"] in ELIGIBLE:
            if (
                len(attempts) < 2 or not first["retry"] or attempts[1]["retry"]
                or first["exposed"] or attempts[1]["attempt"] != 2
            ):
                return "tier2", "missing or nonconforming retry"
            used = attempts[1]
            extras = attempts[2:]
        else:
            used = first
            if first["retry"]:
                return "tier2", "ineligible retry authorization"
            extras = attempts[1:]
        if extras:
            if (
                len(extras) != 1 or used["result"] not in USABLE
                or extras[0]["exposed"] or extras[0]["used"] or extras[0]["retry"]
            ):
                return "tier2", "extra evidence or nonconforming attempt"
            harmless = True
        if used["result"] in ELIGIBLE and not group["has_substitute"]:
            return "tier2", "exhausted source without completed substitute"
        if used["result"] == "unrecognized":
            return "tier2", "unrecognized response"
        if used["result"] in USABLE and not (used["exposed"] and used["used"]):
            return "tier2", "missing first usable body consumption"
    return ("fixture-tier1", "unused redundant response") if harmless else ("fixture-clean", "fixture checks pass")


def coverage(groups):
    """Check synthetic chains; no model of live source applicability is provided."""
    completed = set()
    for (step, chain), lookups in groups.items():
        if step not in SOURCES or not chain or not lookups:
            return False
        sources = SOURCES[step]
        positions = [sources.index(g["source"]) for g in lookups]
        if step in {"web_planning", "council_portals"} and positions != list(range(len(positions))):
            return False
        if positions != sorted(set(positions)) or not lookups[-1]["attempts"]:
            return False
        for item in lookups[:-1]:
            attempts = item["attempts"]
            if len(attempts) != 2 or attempts[-1]["result"] not in ELIGIBLE:
                return False
            item["has_substitute"] = True
        if any(not 0 <= item["matches"] <= 10 or not 0 <= item["opened"] <= 3 for item in lookups):
            return False
        completed.add(step)
    return completed == set(SOURCES)
