# SiteSignal fresh-account validation: preregistration

No labels may be collected until an independent reviewer has reviewed this plan. No
scoring changes are part of this study.

## Question and frozen sample

**Hypothesis:** SiteSignal and/or the commercial-substance component alone enrich
their call lists for publicly evidenced UK development activity relative to the
eligible population's uniform random baseline. Test equality of evidenced-hit rates
in two two-sided confirmatory contrasts: **SiteSignal minus random** and
**commercial substance minus random** (family-wise α=.05, Bonferroni α=.025 each).
Only positive differences support lift. **Commercial substance minus SiteSignal**
is an exploratory direct comparison, not a third confirmatory test.

Use the same [SHA-256-pinned 2026-12-13 scored snapshot](../PROTOCOL.md#freeze-and-sample)
and its account representatives. Remove every company number in the
[149-account pilot packet](../data/packet.csv), irrespective of its label, leaving
137,185 eligible accounts. Take the first **165 eligible accounts** from each
ranked order and 165 from the seeded uniform draw without replacement. If capacity
is insufficient for 165, record the **K=150** fallback in a commit before issuing
any packets or starting labelling; use that K for all arms, denominators, and
decisions. Do not switch K based on interim results or label availability.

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
random do not overlap. Label once per company: **491** unique accounts (about ten
sessions at the pilot throughput of 50 per session), or **447** at K=150 (about
nine sessions).

After review, generate the identity-only packet and separate arm key:

```sh
python -m validation.v2.sample --output-dir /path/to/operator-only-directory
```

Use `--top-k 150` only for the recorded fallback. Keep the key with the evaluation
operator; send labellers only separately shuffled-packet slices and the rubric,
not the output directory, key, score data, repository, or arm membership.

## Endpoint and analysis

Primary metric: **verified publicly evidenced hits ÷ 165 per arm** (÷150 at the
locked fallback), with unknowns counted as no verified hit. Report the label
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
requiring independence between the two contrasts sharing the random arm. Report
the direct head-to-head as exploratory using the same shared-account cancellation
and label-ambiguity bounds. Inference assumes independent account outcomes within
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
| Commercial substance vs random | 12% vs 4% | 180 | 218 |
| Commercial substance vs random | 16% vs 4% | 97 | 118 |
| Commercial substance vs random | 20% vs 4% | 64 | 78 |
| Commercial substance vs SiteSignal (exploratory) | 16% vs 4% | 96 | 117 |
| Commercial substance vs SiteSignal (exploratory) | 16% vs 8% | 256 | 310 |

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

## Decision rule, in order

Set a practical lift threshold of **+5 percentage points**. A *material
confirmatory win* is a positive primary difference of at least +5 points with
two-sided Fisher p ≤ .025.

1. **Scoring change justified:** Commercial substance has a material confirmatory
   win; the lower simultaneous bound for commercial substance minus random less
   the upper simultaneous bound for SiteSignal minus random is at least +5
   points; and the worst-case unknown allocations still leave commercial
   substance at least +5 points ahead of both random and SiteSignal. The
   simultaneous bounds imply a material head-to-head difference without treating
   the exploratory comparison as a third confirmatory test. Recommend proposing
   a separately reviewed scoring change for this activity endpoint, not making
   the change in this study or claiming a deployment benefit.
2. **Further validation:** At least one material confirmatory win, but the
   preceding gate is not met. Keep scoring unchanged and recommend independent
   replication of the promising comparison. **Commercial substance beating
   random alone does not justify replacing the score.**
3. **No advantage:** Both primary contrasts' adjusted upper interval bounds and
   best-case unknown-allocation differences are below +5 points. Report no
   practical advantage at the prespecified threshold on this evaluation, not
   identical performance.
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

Use AI labellers blind to rankings, scores, and arms via the identity-only handoff.
Disclose AI labelling and lack of human adjudication. Call handoff, isolation, and
operator chronology **reported** unless independently verifiable from the repo.
Validate labels against the identity packet only, then commit the complete labels
alone before any label-to-arm or label-to-score join. Do not change the protocol
after labelling begins except through a dated amendment issued to all labellers
before any join and committed separately with the reason and affected scope.
An operational amendment cannot change K, ranks, seeds, endpoints, contrast
family, or decision thresholds; disclose any amendment in the result.

These are fresh accounts on the **same** snapshot, not a temporal holdout. The
endpoint measures public evidence of development activity, not purchase intent,
conversion, customer traction, or the true activity rate. Search coverage and
entity visibility can differ by arm; the bounds address identity ambiguity, not
missed or incorrect evidence. Neither the intervals nor a positive comparison
generalize to another snapshot or a new random or tie draw.
