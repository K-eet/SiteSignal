"""Single-request acquisition and private, append-before-retry evidence."""

import hashlib
import json
import re
import socket
import ssl
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


PROFILES = Path(__file__).with_name("source_profiles.json")
BLOCKED = {401, 403, 406, 429}
ELIGIBLE = {"timeout", "transport", "block", "missing"}
SOURCES = {
    "web_planning": ("web", "web_alt"),
    "council_portals": ("council", "web", "gla", "planning_mirror"),
    "construction_index": ("index", "web"),
    "company_website": ("official", "web"),
    "companies_house_officers": ("officers", "overview"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


@dataclass(frozen=True)
class Lookup:
    packet_id: str
    step: str
    source: str
    kind: str
    url: str

    def __post_init__(self):
        parsed = urlsplit(self.url)
        if (
            parsed.scheme != "https" or not parsed.hostname or parsed.fragment
            or parsed.netloc.lower() != parsed.hostname or parsed.username
            or self.source not in SOURCES.get(self.step, ())
            or self.kind not in {"search", "detail"}
        ):
            raise ValueError("invalid lookup")
        canonical = urlunsplit(("https", parsed.hostname, parsed.path or "/",
                                urlencode(sorted(parse_qsl(parsed.query, keep_blank_values=True))), ""))
        object.__setattr__(self, "url", canonical)

    @property
    def key(self):
        return digest(json.dumps(asdict(self), sort_keys=True).encode())


@dataclass(frozen=True)
class Response:
    status: int
    content_type: str
    body: bytes


class ElementId(HTMLParser):
    def __init__(self, marker):
        super().__init__()
        self.marker = marker
        self.found = False
        self.template_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.template_depth += 1
        elif not self.template_depth and tag not in {"script", "style"} and ("id", self.marker) in attrs:
            self.found = True

    def handle_endtag(self, tag):
        if tag == "template" and self.template_depth:
            self.template_depth -= 1

    def handle_startendtag(self, tag, attrs):
        # A trailing slash does not close a non-void HTML template.
        self.handle_starttag(tag, attrs)


def classify(profile, response, kind):
    if response.status in BLOCKED:
        return "block"
    if response.status != 200 or response.content_type.split(";")[0].strip().lower() != "text/html":
        return "unrecognized"
    try:
        body = response.body.decode("utf-8")
    except UnicodeDecodeError:
        return "unrecognized"
    if profile["block"] and all(marker in body for marker in profile["block"]):
        return "block"
    if kind == "detail" and "detail_expected" in profile:
        return "usable" if any(marker in body for marker in profile["detail_expected"]) else "unrecognized"
    if profile["missing"] and all(marker in body for marker in profile["missing"]):
        return "missing"
    required_id = profile.get("required_element_id")
    if required_id:
        parser = ElementId(required_id)
        try:
            parser.feed(body)
            parser.close()
        except (AssertionError, ValueError):
            return "unrecognized"
        if not parser.found:
            return "unrecognized"
    if profile["empty"] and all(marker in body for marker in profile["empty"]):
        return "empty"
    if required_id or any(marker in body for marker in profile["expected"]):
        return "usable"
    return "unrecognized"


class Recorder:
    """The trusted gateway supplies a single-shot transport and a durable sink.

    The transport must enforce the deadline and must not follow redirects,
    retry, or give the labeller any alternate channel to response contents.
    """

    def __init__(self, fetch, append, dynamic_hosts=None, profile_path=PROFILES):
        self.fetch = fetch
        self.append = append
        self._dynamic_hosts = {key: frozenset(hosts) for key, hosts in (dynamic_hosts or {}).items()}
        raw = profile_path.read_bytes()
        self._profiles = json.loads(raw)
        self.loaded_digest = digest(raw)
        self.seen = set()

    def acquire(self, lookup, session, prompt_digest):
        profile = self._profiles[lookup.source]
        url = urlsplit(lookup.url)
        hosts = profile["hosts"] or self._dynamic_hosts.get((lookup.packet_id, lookup.source), ())
        path = profile.get("detail_path", profile["path"]) if lookup.kind == "detail" else profile["path"]
        if url.hostname not in hosts or not re.fullmatch(path, url.path):
            raise PermissionError("lookup outside locked research surface")
        if lookup.key in self.seen:
            raise ValueError("lookup already acquired")
        self.seen.add(lookup.key)
        for number in (1, 2):
            started = now()
            response = None
            try:
                response = self.fetch(lookup.url, timeout=30)
                result = classify(profile, response, lookup.kind)
            except TimeoutError:
                result = "timeout"
            except (socket.gaierror, ConnectionError, ssl.SSLError):
                result = "transport"
            retry = number == 1 and result in ELIGIBLE
            self.append({
                "lookup": asdict(lookup), "key": lookup.key, "attempt": number,
                "session": session, "prompt_digest": prompt_digest,
                "started": started, "ended": now(), "result": result, "retry": retry,
                "profile_digest": self.loaded_digest,
                "status": response.status if response else None,
                "body_digest": digest(response.body) if response else None,
            }, response.body if response else None)
            if not retry:
                return result, response.body if result in {"usable", "empty"} else None
