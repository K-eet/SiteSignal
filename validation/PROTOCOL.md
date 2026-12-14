# Independent shortlist validation

**Question:** Which ranking puts more companies with publicly evidenced UK development activity in a 25-account call list? This tests an activity proxy, not software buying intent, budget, conversion, or creditworthiness. Planning and project evidence are not inputs to the SiteSignal score.

## Freeze and sample

Use the 2026-12-13 Companies House snapshot published as generation `2026-12-13-02c12b60`. Its scored export contains 137,334 account representatives, not 157,249 individual segment entities. Hold these representatives fixed for all methods, including those selected by SiteSignal's heuristic group collapse. This evaluates ranking on that common candidate universe, not the segment filter or group selection.

From the repository root with Python 3.12:

```sh
python -m validation.sample
```

The sampler verifies the compressed artifact's SHA-256 (`a1c87a3b320aa02567822253035a6dd05f34b0b1dbea046789c9773f9ad7ab8f`) before parsing it. If output retention removes the generation, recover the same file from Git commit `6fb72293b03fac612b200feaea9b4bc31e450ef7` and pass its local path with `--snapshot`. Use `--output-dir` to regenerate the packet and key elsewhere; the sampler never writes labels.

| Method | Top-25 order | Shuffle seed |
|---|---|---:|
| `score` | Published `Rank`, unchanged | — |
| `industry_fit` | Highest exported `IndustryFit` first | 20261214 |
| `accounts_size` | Highest accounts-category size value from `config.ACCOUNT_SIZE_SCORE` first; unmapped = 0 | 20261215 |
| `outstanding_charges` | Most `MortgagesOutstanding` first; missing = 0 | 20261216 |
| `commercial_substance` | Highest exported `CommercialSubstance` first | 20261217 |
| `random` | First 25 of a uniform shuffle of the accounts | 20261218 |

Each non-SiteSignal method starts from company-number order and shuffles with its fixed seed. Stable sorting then retains that random order within each baseline tie. This avoids giving earlier registration identifiers priority when the baseline has no preference; the random baseline uses the same mechanism without sorting by a value. Neither seeds nor rankings may be changed after review starts.

Pool the six lists by company number; each unique account is labelled once. Shuffle this pool independently (seed `20261219`) before assigning opaque packet IDs. Give the separate AI labeller **only** `data/packet.csv` and the labelling instructions below, without repo access or the unblinding key. The packet contains packet ID, company number, registered name, registered postcode, registered address line and incorporation date, for identity only. Keep `data/arm_key.csv` with the evaluation operator until labels are frozen. The files are public in the repo, so blinding depends on this handoff, not secrecy of the repository.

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

This amendment was issued to all labellers mid-labelling, before any join to the arm key. It replaces the earlier rule to leave an account pending when a source was inaccessible.

## Planned reporting and limits

Once labels are frozen, run `python -m validation.benchmark` from the repo root to write `validation/results.md` and `validation/results.json` offline. Commit both files with the labels. CI runs the validation tests and uses `python -m validation.benchmark --check` to verify the committed files byte for byte. CI skips the result check only while `labels.csv` contains the expected header and no rows; a partially labelled pool fails.

The primary measure is hits/25 for each published shortlist. Report the observed-evidence rate with unknowns counted as negative and the upper bound with unknowns counted as positive; report unknown counts and 95% Wilson intervals for the two codings. Report paired 95% bootstrap intervals for score-minus-baseline differences over labelled pool accounts: resample accounts jointly, carrying all their arm memberships, and recompute each arm's share within each replicate under both unknown codings. Record the bootstrap seed and replicate count. These intervals are conditional on this small pool and label process; the frozen lists' bounds are descriptive and do not imply generalization.

The pool is top-list selected; it is not a random sample for estimating segment-wide performance. No matched case/control panel is included, so we cannot estimate discriminatory power on comparable cases across the segment. Search indexing, geography, company naming, publicity and portal access make some developers easier to find than others. Even a verified project does not show that a company needs or will buy the software. Publish the results even if a baseline beats SiteSignal or uncertainty prevents a conclusion.
