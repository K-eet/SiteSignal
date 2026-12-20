"""Synthetic seal and audit simulation; it cannot grant release."""

import json
import os
import re
import sqlite3
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType

from .reconcile import COLUMNS, FIXTURE_RETAINED, coverage, fixture_disposition, sealed_rows
from .recorder import digest, now


@dataclass(frozen=True)
class Assignment:
    company_number: str
    session: str
    required_chains: tuple[tuple[str, str], ...]


class FixtureSeal:
    def __init__(self, path, original, prompt_digest, profile_digest):
        assignments = {
            key: Assignment(item["company_number"], item["session"],
                            tuple((step, chain) for step, chain in item["required_chains"]))
            for key, item in original.items()
        }
        if any(
            not re.fullmatch(r"TEST-[0-9]+", key)
            or not re.fullmatch(r"ZZ9[0-9]{5}", item.company_number)
            for key, item in assignments.items()
        ):
            raise ValueError("only synthetic fixture identities are supported")
        if any(
            not isinstance(item.session, str)
            or any(not isinstance(part, str) for pair in item.required_chains for part in pair)
            for item in assignments.values()
        ):
            raise ValueError("invalid fixture assignment")
        self._original = MappingProxyType(assignments)
        self.prompt_digest = prompt_digest
        self.profile_digest = profile_digest
        path = Path(path)
        if path.parent.stat().st_mode & 0o077:
            raise PermissionError("seal parent must be private")
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE audit (
                seq INTEGER PRIMARY KEY, stamp TEXT NOT NULL, event TEXT NOT NULL,
                stage TEXT NOT NULL, payload TEXT NOT NULL, digest TEXT NOT NULL,
                body BLOB
            );
            CREATE TRIGGER no_edit BEFORE UPDATE ON audit BEGIN
                SELECT RAISE(ABORT, 'append only');
            END;
            CREATE TRIGGER no_delete BEFORE DELETE ON audit BEGIN
                SELECT RAISE(ABORT, 'append only');
            END;
        """)

    def _record(self, event, stage, value, body=None):
        payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
        stamp = now()
        sha = digest(payload.encode())
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO audit(stamp,event,stage,payload,digest,body) VALUES(?,?,?,?,?,?)",
                (stamp, event, stage, payload, sha, body),
            )
        return {"seq": cursor.lastrowid, "stamp": stamp, "sha256": sha}

    def _records(self, event, stage):
        rows = self.db.execute(
            "SELECT seq,stamp,payload,digest,body FROM audit WHERE event=? AND stage=? ORDER BY seq",
            (event, stage),
        )
        return [(dict(seq=seq, stamp=stamp, sha256=sha), json.loads(payload), body)
                for seq, stamp, payload, sha, body in rows]

    def _open(self, stage):
        if stage not in {"original", "repair"} or self._records("freeze", stage):
            raise PermissionError("stage is not writable")
        if self._records("stop", "study"):
            raise PermissionError("study stopped")
        if stage == "repair" and not self._records("freeze", "original"):
            raise PermissionError("original disposition not frozen")

    def sink(self, stage, chain, matches=0, opened=0):
        """Attach trusted capture metadata, not labeller-supplied claims."""
        def append(event, body):
            self._open(stage)
            packet_id = event["lookup"]["packet_id"]
            assignment = self._assignments(stage).get(packet_id)
            if not assignment or assignment.session != event["session"]:
                raise PermissionError("wrong assignment")
            self._record("attempt", stage, dict(event, chain=chain, matches=matches, opened=opened), body)
        return append

    def use_body(self, stage, session, key, number):
        """Deliver the first usable body to its assigned session, audibly."""
        self._open(stage)
        if any(value["session"] == session for _, value, _ in self._records("return", stage)):
            raise PermissionError("session has already submitted")
        attempts = [(event, body) for _, event, body in self._records("attempt", stage)
                    if event["key"] == key and event["result"] in {"usable", "empty"}]
        if not attempts:
            raise PermissionError("no usable response")
        event, body = attempts[0]
        if event["attempt"] != number or event["session"] != session or body is None:
            raise PermissionError("body is not the selected capture")
        self._record("use", stage, {"key": key, "attempt": number})
        return body

    def submit(self, stage, session, csv_text):
        self._open(stage)
        expected = {key: v.company_number for key, v in self._assignments(stage).items()
                    if v.session == session}
        if not expected:
            raise PermissionError("wrong session")
        if any(value["session"] == session for _, value, _ in self._records("return", stage)):
            raise PermissionError("duplicate return")
        rows = sealed_rows(csv_text, expected)
        self._record("return", stage, {"session": session, "rows": rows})

    def stop(self, reason):
        if not self._records("stop", "study"):
            self._record("stop", "study", {"reason": reason})

    def _repair_ids(self):
        original = self._records("freeze", "original")
        if not original or original[0][1]["stop"]:
            return []
        return [key for key in self._original if original[0][1]["outcomes"][key][0] == "tier2"]

    def assign_repairs(self, assignments):
        assignments = dict(assignments)
        self._open("repair")
        if self._records("assign", "repair") or list(assignments) != self._repair_ids():
            raise PermissionError("not the frozen repair roster")
        original_sessions = {item.session for item in self._original.values()}
        if any(not isinstance(session, str) or not session or session in original_sessions
               for session in assignments.values()):
            raise PermissionError("repair sessions must be fresh")
        self._record("assign", "repair", assignments)

    def _assignments(self, stage):
        if stage == "original":
            return self._original
        records = self._records("assign", "repair")
        return {key: replace(self._original[key], session=session)
                for key, session in records[0][1].items()} if records else {}

    def _labels(self, stage):
        return {key: row for _, value, _ in self._records("return", stage)
                for key, row in value["rows"].items()}

    def view(self, stage):
        if stage not in {"original", "repair"}:
            raise ValueError("invalid stage")
        labels = self._labels(stage)
        attempts = self._records("attempt", stage)
        submitted = {value["session"]: receipt["seq"]
                     for receipt, value, _ in self._records("return", stage)}
        uses = {}
        for receipt, event, _ in self._records("use", stage):
            uses.setdefault((event["key"], event["attempt"]), receipt["seq"])
        result = {}
        for packet_id, assignment in self._assignments(stage).items():
            groups = {}
            by_key = {}
            for receipt, event, body in attempts:
                lookup = event["lookup"]
                if lookup["packet_id"] != packet_id:
                    continue
                key = event["key"]
                if key not in by_key:
                    group = dict(source=lookup["source"], matches=event["matches"],
                                 opened=event["opened"], attempts=[], has_substitute=False)
                    groups.setdefault((lookup["step"], event["chain"]), []).append(group)
                    by_key[key] = group
                group = by_key[key]
                used = uses.get((key, event["attempt"]))
                returned = submitted.get(event["session"])
                group["attempts"].append({
                    "attempt": event["attempt"], "exposed": used is not None,
                    "used": used is not None and returned is not None and used < returned,
                    "result": event["result"], "retry": event["retry"], "receipt": receipt["seq"],
                    "intact": (
                        event["attempt"] == len(group["attempts"]) + 1
                        and event["session"] == assignment.session
                        and event["prompt_digest"] == self.prompt_digest
                        and event["profile_digest"] == self.profile_digest
                        and event["body_digest"] == (digest(body) if body is not None else None)
                        and event["started"] <= event["ended"] <= receipt["stamp"]
                        and (used is None or used > receipt["seq"])
                    ),
                })
            coverage_ok = (
                set(groups) == set(assignment.required_chains)
                and coverage(groups)
            )
            result[packet_id] = {
                "row_ok": packet_id in labels, "coverage_ok": coverage_ok,
                "groups": [item for chain in groups.values() for item in chain],
            }
        return result

    def proposal(self, stage):
        view = self.view(stage)
        outcomes = {key: list(fixture_disposition(row)) for key, row in view.items()}
        alerts = self._records("stop", "study")
        stop = alerts[0][1]["reason"] if alerts else ""
        if stage == "original" and sum(code == "tier2" for code, _ in outcomes.values()) > 50:
            stop = stop or "repair tolerance exceeded"
        return {"outcomes": outcomes, "stop": stop,
                "no_repairs": stage == "repair" and not self._repair_ids(),
                "trace_sha256": digest(json.dumps(view, sort_keys=True).encode())}

    def freeze(self, stage, submitted):
        if stage not in {"original", "repair"} or self._records("freeze", stage):
            raise PermissionError("invalid or already frozen stage")
        if stage == "repair" and (
            not self._records("freeze", "original") or set(self._assignments(stage)) != set(self._repair_ids())
        ):
            raise PermissionError("repair roster mismatch")
        expected = self.proposal(stage)
        if submitted != expected:
            raise PermissionError("incomplete or mismatched dispositions")
        receipt = self._record("freeze", stage, expected)
        if expected["stop"]:
            self.stop(expected["stop"])
        return receipt

    def grant(self):
        raise PermissionError("fixture only: label release is disabled")

    def simulate_release(self):
        """Exercise receipt ordering with synthetic rows, outside the broker API."""
        original, final = [self._records("freeze", stage) for stage in ("original", "repair")]
        if not original or not final or self._records("stop", "study"):
            raise PermissionError("sealed pending valid dispositions")
        initial_receipt, initial, _ = original[0]
        final_receipt, repair, _ = final[0]
        if initial_receipt["seq"] >= final_receipt["seq"] or initial["stop"] or repair["stop"]:
            raise PermissionError("invalid disposition order or stop")
        if self._records("fixture-grant", "study"):
            raise PermissionError("release already recorded")
        rows = []
        initial_rows, repair_rows = self._labels("original"), self._labels("repair")
        for key, assignment in self._original.items():
            if initial["outcomes"][key][0] in FIXTURE_RETAINED:
                rows.append(initial_rows[key])
            elif repair["outcomes"][key][0] in FIXTURE_RETAINED:
                rows.append(repair_rows[key])
            else:
                row = dict.fromkeys(COLUMNS, "")
                row.update(packet_id=key, company_number=assignment.company_number,
                           label="unknown", rationale="unresolved protocol deviation")
                rows.append(row)
        receipt = self._record("fixture-grant", "study", {"original": initial_receipt, "repair": final_receipt})
        return {"receipt": receipt, "rows": rows}
