# Identity-only labelling instructions

Use only your assigned identity-only CSV slice and this prompt. You may use public
web sources under the rubric. Do not open the repository, scored snapshot, arm
key, other slices or other labeller sessions. Do not share results between
sessions or seek ranks, scores or selection arms.

The pilot rubric and substitutions below are reproduced verbatim. The locked
V2 instructions that follow set the precise substitute order, effort limits,
and exceptional stop procedure for this run.

## Labelling instructions

Use this fixed list for every account, recording what was actually checked. Search the registered legal name first; use a documented trading name or spelling variant only if tied to that legal entity.

1. **`web_planning`:** Search the quoted company name plus `"planning application"`. Use the results to identify possible schemes, authority names and application references.
2. **`council_portals`:** Search the local planning authority for the registered address and any different authority identified for a candidate scheme. Use the name or, when known, the application reference. The registered address is not assumed to be a development site.
3. **`construction_index`:** Search [The Construction Index](https://www.theconstructionindex.co.uk/) for the company name or candidate scheme.
4. **`company_website`:** Find the company's official project or news pages; check dates, development role, and whether the named company is the registered entity.
5. **`companies_house_officers`:** Use the [Companies House register](https://find-and-update.company-information.service.gov.uk/) and its officers page to help resolve identity, not as activity evidence. A shared officer or address alone does not establish a match.

Use the same rubric regardless of source or candidate:

- **Positive:** Dated public evidence from **2025-12-14 through 2026-12-13 inclusive** identifies the company (or a clearly established same legal entity) acting as developer or applicant on a UK planning application, permission, or development project start. Use evidence available by the cutoff and record the qualifying event date, source URL, and role. Exclude agents submitting for a client, advisers, contractors acting only as contractors, and evidence about a different group company. If the name is not unique, corroborate the match with a company number, address, or other documented link.
- **Negative:** The protocol searches, including substitutes for unavailable sources as described below, were performed and found no qualifying evidence. This is absence of evidence, not evidence of inactivity.
- **Unknown:** The public evidence leaves identity ambiguous, e.g. a brand or same-name applicant cannot be tied to the legal entity. Record what was ambiguous and the candidate source if available; do not resolve it using a group heuristic.

Return exactly one row per packet ID and retain company numbers as strings. Use the fixed CSV header:

```csv
packet_id,company_number,label,evidence_url,evidence_date,role,rationale,searched_sources
```

Use lowercase `positive`, `negative`, or `unknown`; dates are ISO `YYYY-MM-DD`. Include the primary citation for positives and where available for unknowns; put any corroborating URL and the identity or exclusion reasoning in `rationale`. Record checked source IDs, lookup terms or references, and outcomes (including inaccessible sources) in the semicolon-separated `searched_sources` field. Do not include personal officer details in the output. Labels are AI-made, blind to scores and selection arms; they are not independent human adjudications. Freeze the returned labels before joining the key and disclose method, discrepancies, and limits with the results.

### Pre-unblinding amendment (2026-12-14)

Council portals often blocked requests (HTTP 403 or 406, or timeouts) or lacked applicant search. The Construction Index returned HTTP 403 to direct requests. When a source is inaccessible, record it as unavailable in `searched_sources` and complete the step with accessible substitutes: the GLA Planning London Datahub, a domain-restricted web search of the council's site or `site:theconstructionindex.co.uk`, or public planning-register mirrors. Record the substitutes and their outcomes, then assign `positive` or `negative` from the completed searches. Use `unknown` only for identity ambiguity, never for an unfinished search.

The reported procedure issued this amendment to all labellers mid-labelling, before any join to the arm key. It replaces the earlier rule to leave an account pending when a source was inaccessible.

## Labelling, freeze, and limits

Reuse the pilot [rubric and fixed searches](../PROTOCOL.md#labelling-instructions),
including its [accessible substitutes](../PROTOCOL.md#pre-unblinding-amendment-2026-12-14),
evidence window (2025-12-14 through 2026-12-13), and CSV schema. Require a dated
qualifying event and a defensible exact-entity developer/applicant match; an
expected start or an in-window notice for an out-of-window event is not itself a
qualifying event. A negative means no qualifying evidence was found in completed
protocol searches, not inactivity. Unknown means unresolved identity, not an
unfinished search.

### Locked search effort and stop rules

Follow all five pilot search steps for each account, even if a positive is found
early. For each required lookup, inspect at most the first ten returned matches
and open at most the first three relevant records, in returned order. Per lookup,
allow one retry only on transport error, timeout (30 seconds per request), HTTP
block, or missing search capability; do not retry an accessible no-match result.
For an unavailable lookup after that retry, record both attempts and proceed to
the first applicable and accessible substitute in the order below, with the same limits:

| Unavailable step | Substitute order |
|---|---|
| Legal-name web planning search | Alternate public web search using the same query |
| Council portal | Official-domain search, GLA Planning London Datahub, public planning-register mirror |
| Construction Index | `site:theconstructionindex.co.uk` search |
| Direct company website search | Public web search restricted to the identified official domain, or legal-name official-project search if the domain is unknown |
| Companies House officers | Public Companies House company overview for identity only |

An accessible search with zero relevant matches completes its lookup. Stop when
all required steps are completed or the applicable sources and retries are
exhausted. If a required step cannot be completed, do not assign a placeholder
negative or unknown; tell only the label custodian and classify the study
inconclusive if the full locked packet cannot be completed. Stop on a failed
session or suspected unblinding and report inconclusive; do not reassign, replace
or drop accounts, restart with a different sample, or run a partial join.
The label custodian records the reason for every account affected by a failure
or stop before any key join, even if no join ultimately takes place.

After dispatch, only label-neutral logistics amendments (for example a return
file transfer location) are allowed. Date, justify, commit separately, and issue
them to all affected sessions before any join. Never alter sources, effort,
rubric, sample, endpoints or decision rules in response to labels or access
problems. Report all amendments and any deviations.

### Return files

Send only to the separate label custodian identified in the dispatch, not to
the coordinating session. Keep the fixed CSV header above unchanged and
preserve each packet ID and company number as supplied. Report any failure or
stop privately and separately, identifying each affected packet ID and the
reason (including the required step and attempts or substitutes if applicable).
Do not put a failure or unfinished search in the labels CSV as a placeholder.
Do not send interim labels, coverage notes or counts to the key custodian.
