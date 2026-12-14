# SiteSignal V3 rerun: preregistration

Do not generate a packet, dispatch slices, or start labelling until an independent
reviewer approves this plan and it is on main. V3 is a new study, not a restart
or continuation of V2. No changes to scoring are part of this study.

## Which accounts

V2 stopped under its locked rule. The [custodian's stop record][v2-stop] reports
that identities were dispatched, but there was no arm-key join or consolidated
label set; the committed V2 labels CSV is header-only. A late slice-06 return
was reported. Its contents and any other V2 returns, drafts, lookup traces or
evidence notes must stay unread and unused by V3. No V2 labeller may participate
in V3, including in custody, classification, or repair.

| Option | What it tests and what it costs |
|---|---|
| Reuse the exact 491 V2 accounts | Preserves the fixed top-165 call-list comparison after pilot exclusions and the original uniform random draw. The accounts were exposed to V2 labellers, and the stop record is public; this is not a fresh-account replication. New isolated sessions and no use of prior work reduce carryover but do not prove independence or that no private join occurred. |
| Exclude V2 accounts and draw further down | Avoids known V2 exposure, but evaluates deeper available candidates, not the top of either ranked list. Even taking nominal ranks 166–330 can require skipping accounts already drawn by another arm and thus changes the evaluated lists and overlap. |
| Use a new scored snapshot | Provides a temporal holdout, but changes the population, rankings and evidence window. No new snapshot is frozen for this study, and this option would not answer the original snapshot's top-list question. |

**Choose the first option.** V2 supplied no ranking estimate to reuse or select
on. Preserve the original top-list question rather than substituting a
deeper-list or changed-population question. Use the exact reviewed [V2 sample
lock][v2-sample]: same snapshot, 149 pilot exclusions, rank and tie rules, seeds,
K=165, uniform random draw, overlaps, and all four digests. Verify those digests
with the existing V2 sampler only after approval. Do not replace an account,
move it between arms, reroll, or select based on V2 activity. Disclose the prior
identity exposure and same-snapshot scope in the result.

## Analysis and decision (unchanged from V2)

The primary endpoint is verified public evidence of UK development activity,
not purchase intent. Report hits ÷ 165 for each fixed arm with unknowns counted
as no verified hit; give the unknown-as-hit upper bounds and opposing unknown
allocations for each contrast. Retain every account in its original arm and
denominator; cancel shared accounts in differences. The confirmatory family is
**H1: commercial substance minus SiteSignal** and **H2: SiteSignal minus
uniform random**, each a two-sided Fisher exact test on its exclusive sets at
Bonferroni α=.025 (family-wise α=.05). Commercial substance minus random is
exploratory only. Retain the [V2 interval method][v2-analysis] and its model
limitations.

Keep the [V2 decision order][v2-decision] and the practical **+5 percentage
points** threshold:

1. **Scoring change justified:** H1 rejects in commercial substance's favor
   and its observed lead is at least +5 points even when SiteSignal-only
   unknowns count as hits and commercial-substance-only unknowns do not.
   This only justifies proposing a change for a later fresh sample or snapshot,
   not shipping or retuning it now.
2. **Further validation:** Either confirmatory contrast rejects with an
   observed positive lift of at least +5 points, but the preceding gate is not
   met. A commercial-substance win over random alone cannot justify replacing
   the score. Report whether the claimed direction survives worst-case
   unknown allocation; do not describe a fragile lead as robust.
3. **No advantage:** Both adjusted upper interval bounds under each first
   arm's best-case unknown allocation are below +5 points. This rules out a
   practical advantage in the prespecified directions on this evaluation,
   not equivalence.
4. **Inconclusive:** Otherwise, or when a study-level stop below prevents a
   valid join. Inconclusive does not mean equivalent.

The sample and numerical decision rule are unchanged, so use the [V2 planning
simulation][v2-power] as-is. It models independent outcomes and specified
unknown rates, conditional on an otherwise valid study. It does not estimate
repair or stop frequencies, account for clustered or differential missingness,
or establish V3's unconditional power. The pilot's 25 slots per arm give
uncertain rates beyond those slots. The design can detect a large lift but
cannot reliably settle smaller ones.

## Labelling, custody, and retry

Retain the [pilot rubric, five mandatory search steps and CSV schema][rubric],
including the 2025-12-14 through 2026-12-13 window and exact-entity role and
qualifying-event requirements. Apply the [V2 ordered substitutes and effort
caps][v2-search], superseded only by the retry clarification and deviation
rules below. A negative means completed searches found no qualifying evidence,
not that the account was inactive. Distinguish identity ambiguity from the
specific unresolved-deviation unknown defined below.

Retain the [V2 custody and manifest rules][v2-custody] and the same ten packet-ID
ranges. Before dispatch, commit the approved revision, runtime, K, pinned
digests, exact prompt, and assignments; keep the key private. The coordinator
holds the key but sees no interim labels, traces or per-slice counts. A separate
label custodian, blind to arms, receives those materials, handles deviations,
and validates labels against the identity packet only. Give each new AI
labeller only its assigned slice and prompt; allow rubric-specific public
research, not the repository, score data, key, other sessions or V2 materials.
The public inputs can reconstruct the key; disclose AI labelling and no human
adjudication, and describe isolation, prior returns and pre-join chronology as
reported unless verifiable from repository artifacts.

For each required lookup, use one initial request with the V2 30-second cap.
Allow **one** retry of that lookup only after logging the initial transport
error, timeout, HTTP block, or concrete missing lookup capability (which can
occur on an HTTP 200 page with no applicable search facility). A usable
response completes acquisition: retain its body and use it for lookup,
extraction, citation and review. Do not discard it after a status probe or
fetch it again to extract a date, role or quote. An accessible no-match is
complete, not retry-eligible. A different lookup required by the rubric or the
first applicable and accessible substitute is not a retry; apply the same
initial-request and one-retry cap to it. Do not expand search depth because an
account looks promising. Retain a private per-account trace of queries, attempt
outcomes, which response was used and why, and any deviation. Send it only to
the label custodian.

## Deviation classification before any join

The label custodian reviews the reported deviations and available traces
against the fixed instructions, before freezing any labels or seeing the key.
Record the affected packet IDs, rule and reason, evidence supporting the
classification, action, and repair disposition in a separate pre-join log.
Decide by whether an action could change evidence coverage, identity, role,
date, or the label, not by whether the submitted label is favorable. If the
trace is insufficient to establish neutrality, treat the deviation as
potentially label-affecting. This is protocol review, not adjudication of
activity evidence. Apply the following tiers, with study-level stops taking
precedence.

| Tier | Test | Fixed consequence |
|---|---|---|
| **1 — label-neutral** | The trace shows every required lookup was completed within the allowed evidence scope and the deviation cannot change evidence or its interpretation. For example, a redundant request's response was not inspected or used and the retained original response was used. | Log and retain the original label. Do not relabel or stop the study. |
| **2 — bounded, potentially label-affecting** | A specific account may have had different evidence coverage or interpretation, or lacks a completed compliant return. Examples: discarded successful response, use of an ineligible retry's result, omitted or exhausted lookup, or failed session whose affected accounts are known. No credible indication of unblinding. | Quarantine the original label or incomplete return. Send the affected identities only, in packet order, for **one** fresh full relabel each under the same prompt and request caps. Use new isolated repair sessions with no prior exposure to the accounts and no access to original labels or reasons for repair. Accept only their compliant complete returns. Otherwise record `unknown` with reason `unresolved protocol deviation`; never reinstate the original or attempt a second repair. |
| **3 — unblinding or systemic failure** | Credible evidence of exposure to arm membership, score data, prior V2 returns, or another V3 labeller's outcomes before freeze; or a potentially label-affecting defect whose account scope cannot be bounded; or more than **50 distinct accounts** require Tier 2 handling. | Stop before any join. Report the study inconclusive without partial analysis, replacements or restarting. Record the stop even if no join occurs. |

The repair budget is at most one largest original slice (50 distinct accounts)
for the whole study, not per labeller or failure. Count the affected accounts
before repairs; successful repairs do not reset the budget. Do not choose
repairs by label or predicted arm. A confirmed label-neutral batch slip does
not consume it. Report identity-ambiguity unknowns separately from unresolved
protocol deviations, but give both types the same prespecified primary and
best/worst-case codings. For claimed lift, worst case counts the opposing arm's
exclusive unknowns as hits and the favored arm's exclusive unknowns as no hits;
shared unknowns cancel. This includes the H1 scoring-change gate above.

Commit the classification and disposition log before any join. Only after all
491 accounts have a disposition, commit the final labels alone; only then may
the key custodian read them and join. After dispatch allow only dated,
label-neutral logistical amendments, documented and issued before any join.
Do not change sample, rubric, effort, repair or stopping rules in response to
returns. Report deviations and repairs without implying the repo verifies
private session behavior.

[v2-stop]: https://github.com/K-eet/SiteSignal/blob/6dba5460338a2d04cc6740423655e6f7aba96dde/validation/v2/FAILURE_REASONS.md
[v2-sample]: ../v2/PREREGISTRATION.md#question-and-frozen-sample
[v2-analysis]: ../v2/PREREGISTRATION.md#endpoint-and-analysis
[v2-decision]: ../v2/PREREGISTRATION.md#decision-rule-in-order
[v2-power]: ../v2/PREREGISTRATION.md#decision-level-operating-characteristics
[v2-custody]: ../v2/PREREGISTRATION.md#custody-and-dispatch
[v2-search]: ../v2/PREREGISTRATION.md#locked-search-effort-and-stop-rules
[rubric]: ../PROTOCOL.md#labelling-instructions
