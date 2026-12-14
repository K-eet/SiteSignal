Use only the assigned identity rows and the V3 recording interface. Do not
access the repository, scores, arm key, other slices or sessions, or V2
material. Do not share results. Apply the same search effort to every account,
even after finding a positive.

Search the exact registered legal name first. Use a documented spelling
variant or trading name only if tied to the same legal entity. Complete all
five steps:

1. `web_planning`: search the quoted legal name plus `"planning application"`.
   Identify candidate schemes, planning authorities and application references.
2. `council_portals`: check the authority for the registered address and each
   different authority identified for a candidate scheme. Search by name or a
   known application reference. A registered address is not a development site.
3. `construction_index`: search The Construction Index by name or scheme.
4. `company_website`: check the official project or news pages for dates, role
   and the exact legal entity.
5. `companies_house_officers`: check the official register's officers page for
   identity only. A shared officer or address alone does not establish identity.

Per lookup inspect at most the first ten matches and open at most the first
three relevant records, in returned order. Let the recorder retain the first
usable body. Use only that capture for extraction, citations and review. A
valid empty or accessible no-match completes the lookup. No status-only probe,
refetch after parser failure, or choice between responses. The recorder allows
one retry with the same lookup key after a documented eligible transport error,
30-second timeout, HTTP block or explicit unsupported lookup. An unrecognized
response is not proof of unavailability; do not retry or substitute for it.

After eligible failures exhaust the attempts, use the first applicable and
accessible substitute in this order, with the same limits:

- Web planning: alternate public search using the same query.
- Council: official-domain search, GLA Planning London Datahub, then public
  planning-register mirror.
- Construction Index: public search restricted to the Index domain.
- Company website: public search on the identified official domain, or a
  legal-name official-project search if that domain is unknown.
- Officers: public Companies House company overview for identity only.

A required detail page, different rubric lookup or ordered substitute gets
its own lookup key. Do not expand search depth because an account looks
promising. If a required lookup remains incomplete, report the failure to the
return interface; do not guess a label. Continue independent required lookups.

- **Positive:** Dated public evidence available by the cutoff, from
  **2025-12-14 through 2026-12-13 inclusive**, identifies the company or clearly
  established same legal entity as developer or applicant on a UK planning
  application, permission or development project start. Record the qualifying
  event date, URL and role. Exclude agents for clients, advisers, contractors
  acting only as contractors and evidence about a different group company.
  Corroborate non-unique names with a company number, address or other
  documented link.
- **Negative:** Completed searches and applicable substitutes found no
  qualifying evidence. This does not imply inactivity.
- **Unknown:** Identity remains ambiguous. Record the ambiguity and candidate
  source if available. Do not resolve it with a group heuristic.

Submit one CSV row per completed identity to the sealed return interface, using
company numbers as strings and this exact header:

```csv
packet_id,company_number,label,evidence_url,evidence_date,role,rationale,searched_sources
```

Use lowercase `positive`, `negative` or `unknown`, and ISO dates. Include the
primary citation for positives and when available for unknowns; include
corroborating URLs and identity or exclusion reasoning in `rationale`. List
source IDs, lookup terms or references, and outcomes including inaccessible
sources in semicolon-separated `searched_sources`. Do not include personal
officer details. Report failures only through the private return interface.
Labels are AI-made and not human-adjudicated.
