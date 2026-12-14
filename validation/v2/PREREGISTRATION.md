# SiteSignal fresh-account validation: preregistration

Do not dispatch packets or collect labels until an independent reviewer has approved this plan. No
scoring changes are part of this study.

## Question and frozen sample

**Hypotheses:** Commercial substance alone may identify more accounts with public
evidence of UK development activity than SiteSignal, and SiteSignal may identify more
than uniform random. Test equality of evidenced-hit rates in two two-sided
confirmatory contrasts: **H1, commercial substance minus SiteSignal** (the
scoring-change question), and **H2, SiteSignal minus random** (family-wise α=.05,
Bonferroni α=.025 each). Only positive differences support lift.
**Commercial substance minus random** is exploratory and cannot trigger a scoring change.

Use the same [SHA-256-pinned 2026-12-13 scored snapshot](../PROTOCOL.md#freeze-and-sample)
and its account representatives. Remove every company number in the
[149-account pilot packet](../data/packet.csv), irrespective of its label, leaving
137,185 eligible accounts. Take the first **165 eligible accounts** from each
ranked order and 165 from the seeded uniform draw without replacement. **K=165 is
fixed**, with no fallback, rerolls, interim switching, or account replacements.
If capacity is insufficient, do not dispatch.

| Arm or step | Locked rule | Seed |
|---|---|---:|
| SiteSignal | Published `Rank` ascending, then remove pilot companies | — |
| Commercial substance | Company-number order, shuffle the full snapshot, stable sort by exported `CommercialSubstance` descending, then remove pilot companies | 20261217 |
| Uniform random | Shuffle eligible accounts from company-number order, take the first K | 20261221 |
| Packet | Union by company number, shuffle from company-number order, then assign opaque packet IDs | 20261219 |

The commercial-substance K=165 cutoff lies in a **317-account tie** in the
eligible frame (value 0.935). The fixed shuffle, not company number or SiteSignal
rank, breaks it; results are for this one tie draw. At K=165 the ranked arms share
three companies and SiteSignal shares one with random; commercial substance and
random do not overlap. Label once per company: **491** unique accounts, assigned
to ten sessions at roughly the pilot throughput of 50 per session.

The pilot exclusion packet is pinned to its LF-normalized bytes at the
[pilot merge commit](https://github.com/K-eet/SiteSignal/blob/74bb851e3d7cd2f1d08b6d3ec993a9e5a4ddb547/validation/data/packet.csv).
The sampler verifies the four SHA-256 digests below before writing either output.
Use Python 3.12 and the reviewed commit to generate the packet and key:

```sh
python -m validation.v2.sample --output-dir /path/to/operator-only-directory
```

| Frozen artifact | SHA-256 |
|---|---|
| Scored snapshot (compressed) | `a1c87a3b320aa02567822253035a6dd05f34b0b1dbea046789c9773f9ad7ab8f` |
| Pilot exclusion packet (CRLF treated as LF) | `387a3493b9d326bdfb560e5842078cb41d56309846b37b6fd6c2327521c21e05` |
| V2 packet | `a681fbc3384e8f216a186d18a27c663b50015739247adcf67ea13041319a4710` |
| V2 arm key | `bb3ed1863fed36d9b12490ce79a7c981b8c511b56da29c430f9580f0c6bdb0cc` |

## Endpoint and analysis

Primary metric: **verified publicly evidenced hits ÷ 165 per arm**,
with unknowns counted as no verified hit. Report the label
counts, the lower and upper observed precision bounds (unknown-as-no-hit and
unknown-as-hit), and differences in percentage points. For each contrast also
report label-ambiguity bounds: cancel shared accounts and allocate unknowns in the
exclusive sets against and in favor of the first arm, respectively.

For each primary contrast, cancel shared accounts from both numerators. On the
two equal-sized exclusive sets, apply a two-sided Fisher exact test to the
hit/no-hit counts under the primary coding. Report per-contrast 97.5% conservative
intervals: take 98.75% two-sided Clopper–Pearson intervals for each exclusive-set
rate, subtract opposing endpoints, then scale by the fraction of the original
arm that is exclusive. Bonferroni yields at least nominal 95% simultaneous
coverage for the two primary differences under the binomial model, without
requiring independence between contrasts. Report commercial substance minus
random descriptively with the same shared-account cancellation and
label-ambiguity bounds. Inference assumes independent account outcomes within
the distinct exclusive sets and is model-based; the realized hit counts for these
fixed lists and labels are exact. Neither accounts for search or label errors.

## Power and feasibility

These are planning scenarios, not prior estimates to carry into the analysis. The
pilot contains eight observed positives across 149 companies, with **25 slots per
arm**. On the original lists SiteSignal, SIC, charges, and random each had 4%;
accounts size had 0–8%, and commercial substance had 16–20% (12–16% when the two
timing-flagged positives received no credit). Rates deeper in the rankings and on
the fresh random draw are unknown.

| Contrast | Assumed rates | Approx. n/arm at α=.05 | Approx. n/arm at α=.025 |
|---|---:|---:|---:|
| SiteSignal vs random | 8% vs 4% | 553 | 669 |
| SiteSignal vs random | 12% vs 4% | 180 | 218 |
| Commercial substance vs random (exploratory) | 12% vs 4% | 180 | 218 |
| Commercial substance vs random (exploratory) | 16% vs 4% | 97 | 118 |
| Commercial substance vs random (exploratory) | 20% vs 4% | 64 | 78 |
| Commercial substance vs SiteSignal | 16% vs 4% | 97 | 117 |
| Commercial substance vs SiteSignal | 16% vs 8% | 256 | 310 |

The table uses the two-proportion normal approximation for 80% power and rounds
up. The head-to-head illustration conditions on the observed 3/165 overlap
fraction and assumes a 4% hit rate among shared accounts: translate projected
arm rates to exclusive-set rates and convert the required exclusive sample back
to total list size. The random comparisons have at most one shared account and
are approximated as disjoint for planning. A two-sided exact Fisher calculation
under independent binomial draws at K=165 and α=.025 gives about 92% power for
16% vs 4%, 62% for 12% vs 4%, and 17% for 8% vs 4%. This is power for detecting a
difference, not for clearing the full decision rule below. The feasible sample
can detect a large lift, but cannot reliably settle modest differences or
demonstrate equivalence.

### Decision-level operating characteristics

Run `python -m validation.v2.power` with Python 3.12 to reproduce the table:
100,000 Monte Carlo draws per row, seed 20261223. Draw independent outcomes per
distinct account and reuse the same outcome wherever that account appears. The
inputs are marginal verified-hit rates, with a 4% hit rate assumed on shared
accounts. The second panel assumes a separate 2% probability of an unknown label
in every account group. Both panels assume a completed, uncompromised labelling
process and no other label error. Rows may not sum to 100% due to rounding.

| SiteSignal / random / commercial | Unknown | Scoring change justified | Further validation | No advantage | Inconclusive |
|---|---:|---:|---:|---:|---:|
| 4% / 4% / 4% | 0% | 0.45% | 0.49% | 0.12% | 98.94% |
| 4% / 4% / 16% | 0% | 91.94% | 0.25% | 0.00% | 7.80% |
| 4% / 4% / 12% | 0% | 62.23% | 0.47% | 0.00% | 37.30% |
| 8% / 4% / 16% | 0% | 44.44% | 14.13% | 0.00% | 41.43% |
| 12% / 4% / 12% | 0% | 0.81% | 61.94% | 0.00% | 37.26% |
| 4% / 4% / 4% | 2% | 0.10% | 0.86% | 0.00% | 99.04% |
| 4% / 4% / 16% | 2% | 89.79% | 2.10% | 0.00% | 8.12% |
| 4% / 4% / 12% | 2% | 55.40% | 7.32% | 0.00% | 37.29% |
| 8% / 4% / 16% | 2% | 43.29% | 15.32% | 0.00% | 41.39% |
| 12% / 4% / 12% | 2% | 0.74% | 61.82% | 0.00% | 37.44% |

This design can support proposing a change if the large 16% vs 4% head-to-head
gap replicates. It is a large-lift test, not a reliable basis for ruling out
worthwhile effects: even an eight-point gap can miss the recommendation more
often than not, and equal low rates usually yield neither a win nor a conclusive
no-advantage finding. The 0.45% figure is the false-proposal rate for the
4% / 4% / 4% scenario with no unknowns, not a family-wide error rate.
These probabilities are conditional on the scenario, not
predictions of how often the deeper-ranked sample will justify a change.

## Decision rule, in order

Set a practical lift threshold of **+5 percentage points**. A *material
confirmatory win* is a positive primary difference of at least +5 points with
two-sided Fisher p ≤ .025.

1. **Scoring change justified:** H1 rejects in commercial substance's favor and
   its worst-case observed lead over SiteSignal is at least +5 points (count
   SiteSignal-only unknowns as hits and commercial-substance-only unknowns as
   no hits; shared accounts cancel). Only justify **proposing** a scoring change
   to be tested on a later fresh sample or snapshot. Do not ship, retune, or claim
   a deployment benefit on this evidence.
2. **Further validation:** At least one material confirmatory win, but the
   preceding gate is not met. Keep scoring unchanged and recommend independent
   replication of the promising comparison. **Commercial substance beating
   random alone does not justify replacing the score.**
3. **No advantage:** For both primary contrasts, recompute the adjusted upper
   interval bound under the best-case unknown allocation for the first arm. If
   both upper bounds are below +5 points, report no practical advantage in
   either prespecified direction on this evaluation, not identical performance.
4. **Inconclusive:** Otherwise, or if labels cannot be completed under the locked
   protocol. **Inconclusive does not mean equivalent.** Do not retune scoring.

## Labelling, freeze, and limits

Reuse the pilot [rubric and fixed searches](../PROTOCOL.md#labelling-instructions),
including its [accessible substitutes](../PROTOCOL.md#pre-unblinding-amendment-2026-12-14),
evidence window (2025-12-14 through 2026-12-13), and CSV schema. Require a dated
qualifying event and a defensible exact-entity developer/applicant match; an
expected start or an in-window notice for an out-of-window event is not itself a
qualifying event. A negative means no qualifying evidence was found in completed
protocol searches, not inactivity. Unknown means unresolved identity, not an
unfinished search.

### Custody and dispatch

- The **coordinating session** is the key custodian. It generates and retains the
  arm key but cannot receive interim labels, coverage notes, or per-slice counts.
  A separate **label custodian** receives the returns and validates schema,
  completeness and company-number matches against only the packet, not the key.
  That custodian consolidates and commits the complete labels alone. The key
  custodian may read the labels and join the key only after the freeze commit.
- Before dispatch, commit a manifest recording the approved commit and Python
  version, K and the four digests above, and the exact prompt and slice assignments
  (session identifiers and packet-ID ranges, no key). Use the reviewed pilot
  rubric and substitutions verbatim from that commit, followed by these locked
  V2 labelling instructions. Retain the exact sent prompts and delivered slices.
  Assign sessions 1–9 consecutive 49-row slices in existing packet order
  (P001–P049 through P393–P441); assign P442–P491 to session 10.
- Give each AI labeller only its slice and prompt. Allow public web research
  under the rubric; forbid opening the repository, scored snapshot, key, other
  slices, or other sessions, and forbid sharing results between sessions.
  Disclose AI labelling and lack of human adjudication. The public inputs can
  reconstruct the key and Git cannot exclude a private join: describe the
  dispatch, isolation, and pre-join chronology as **reported** unless verifiable
  from repository artifacts.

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

These are fresh accounts on the **same** snapshot, not a temporal holdout. The
endpoint measures public evidence of development activity, not purchase intent,
conversion, customer traction, or the true activity rate. Search coverage and
entity visibility can differ by arm; the bounds address identity ambiguity, not
missed or incorrect evidence. Neither the intervals nor a positive comparison
generalize to another snapshot or a new random or tie draw.
