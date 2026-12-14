# SiteSignal V3 rerun: preregistration

V3 is a new study, not a restart or continuation of V2. No changes to scoring
are part of this study.

## Launch gate

Do not generate or inspect the study packet, dry-run on any study account,
dispatch slices, or start labelling until **both** gates pass:

1. An independent reviewer approves this preregistration and it lands on main
   after the V2 stop record, preserving the cited V2 freeze commit.
2. An independent reviewer approves an immutable launch artifact that pins by
   SHA-256 the exact source profiles and literal signatures, prompt, request
   recorder, mechanical trace and sealed-row checks, access and release
   controls, and fixtures with their expected results. Develop and test these
   controls only on non-study fixtures, without V2 outcome material, study
   identities, rankings, or outcome clues. Include the acquisition and release
   tests specified below and verify all of them pass.

Before packet generation, verify the versions actually loaded against the
approved digests and record the approval references, loaded digests and fixture
results in a committed launch manifest. Recheck the loaded versions before
account-specific work, initial and repair dispatch. Also complete the
prior-exposure screening below before generation. Do not launch if any
approval, required profile, fixture check, access or recording control is
missing, fails, or does not match the lock. Do not tune profiles against study
accounts; unsupported responses keep the fixed disposition below.

## Which accounts

The [custodian's stop record][v2-stop] reports that V2 identities were
dispatched, the study stopped under its locked rule, and slice 06 posted a late
return. The committed V2 labels CSV is header-only; no label set was committed
and no join was reported. Git does not establish who read private returns or
whether there was private carryover. Report any claims of non-reading or no
carryover as such unless supported by access evidence.

| Option | What it tests and what it costs |
|---|---|
| Reuse the exact 491 V2 accounts | Preserves the fixed top-165 call-list comparison after pilot exclusions and the original uniform random draw. The accounts were exposed to V2 labellers, and the stop record is public; this is not a fresh-account replication. New isolated sessions and no use of prior work reduce carryover but do not prove independence or that no private join occurred. |
| Exclude V2 accounts and draw further down | Avoids known V2 exposure, but evaluates deeper available candidates, not the top of either ranked list. Even taking nominal ranks 166–330 can require skipping accounts already drawn by another arm and thus changes the evaluated lists and overlap. |
| Use a new scored snapshot | Provides a temporal holdout, but changes the population, rankings and evidence window. No new snapshot is frozen for this study, and this option would not answer the original snapshot's top-list question. |

**Choose the first option.** There is no V2 ranking estimate in Git to reuse or
select on. Reuse is defensible for re-asking the same fixed top-of-list
comparison if isolation and outcome-blind deviation handling hold, not as a
fresh-account replication. Use the exact reviewed [V2 sample
lock][v2-sample]: same snapshot, 149 pilot exclusions, rank and tie rules, seeds,
K=165, uniform random draw, overlaps, and all four digests. Verify those digests
with the existing V2 sampler only after both launch gates pass. Do not replace
an account, move it between arms, reroll, or select based on V2 activity.
Disclose the prior identity exposure and same-snapshot scope in the result.

## Analysis and decision (unchanged from V2)

The primary endpoint is verified public evidence of UK development activity,
not purchase intent. Report hits ÷ 165 for each fixed arm with unknowns counted
as no verified hit; give the unknown-as-hit upper bounds and opposing unknown
allocations for each contrast. Retain every account in its original arm and
denominator; cancel shared accounts, including shared unknowns, in differences.
The confirmatory family is
**H1: commercial substance minus SiteSignal** and **H2: SiteSignal minus
uniform random**, each a two-sided Fisher exact test on its exclusive sets at
Bonferroni α=.025 (family-wise α=.05). Commercial substance minus random is
exploratory only. These tests compare verified-hit rates under the model, not
latent activity rates if coverage differs by arm. The worst-case safeguard
below applies to the scoring-change gate, not all confirmatory tests, and does
not correct missed or misclassified evidence. Retain the
[V2 interval method][v2-analysis] and its model limitations.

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
cannot reliably settle smaller ones. The V2 complete-data 4/4/4 false-proposal
rate describes that single null scenario, not a family-wide rate.

## Labelling, custody, and retry

Retain the [pilot rubric, five mandatory search steps and CSV schema][rubric],
including the 2025-12-14 through 2026-12-13 window and exact-entity role and
qualifying-event requirements. Apply the [V2 ordered substitutes and effort
caps][v2-search], superseded only by the retry clarification and deviation
rules below. A negative means completed searches found no qualifying evidence,
not that the account was inactive. Distinguish identity ambiguity from the
specific unresolved-deviation unknown defined below.

Retain the [V2 custody and manifest rules][v2-custody] except for the staged
access and freeze below, and keep the same ten packet-ID ranges. Before
dispatch, complete the manifest with the approved revision, runtime, K, sample
digests, exact prompt and assignments. Name the key custodian, label custodian,
trace reviewer, and archival access holder:

- The coordinating session holds the private key and may access the pinned
  generator inputs, but gets no interim labels, traces, deviation logs, repair
  roster, coverage notes or per-slice counts. It does not brief labellers or
  the trace reviewer on accounts. The label custodian dispatches and manages
  returns via identity-only inputs, without access to the key or scored inputs.
- The separate trace reviewer has no key or outcome access and receives only
  the restricted trace fields, manifest rules and expected packet IDs. The
  labellers and repairers receive only their assigned identities and prompt.
  Provide a restricted public research surface for the rubric and ordered
  substitutes, excluding the project repository, mirrors of its artifacts,
  scored inputs, other sessions and any route to reconstruct the arms.
- Segregate V2 returns (including slice 06), attachments, transcripts,
  traces, drafts and evidence notes with a separate archival holder who has
  no V3 role or handoff. Use fresh workspaces and contexts: no V2 shared state,
  inherited prompts or memories, old session links, or informal transfer of V2
  work. The key custodian's repository access is for pinned study inputs, not
  V2 material from the archive.

Before generation and before assigning any original or repair role or handoff,
screen people, sessions, workspaces and inherited context for prior access to
V2 returns or outcome-bearing material, including before archive segregation.
Check available access records and record attestations without opening returns.
Exclude anyone or any context that saw such material or whose prior exposure
cannot be ruled out by this screening. Slice 06's readers are not verified;
exclude all V2 sessions and participants, including the V2 coordinating
context, from V3 roles and handoffs. Do not launch if material prior exposure
among the proposed roles or handoffs cannot be bounded; apply Tier 3 if this
emerges during the study.

Before generation, initial dispatch and repair dispatch, check the actual access
boundaries from each role and handoff surface in scope, including the
coordinator: verify intended inputs are available (use fixture inputs before
generation) and forbidden repo/key, archive, sibling-session and
interim-output paths are inaccessible to roles that must not see them. Test
denial without opening private returns. Record checks and separation
attestations. Do not dispatch if the boundary cannot be verified, and stop
under Tier 3 if uncertainty arising during the study prevents bounding
exposure. Disclose AI labelling, no human adjudication, and the public
reconstructability of the key. Describe actual isolation and chronology as
reported unless verifiable from repository artifacts.

### Locked acquisition and retry checks

Use the V2 30-second cap and one initial attempt per lookup, plus at most one
retry as specified here. Route each request through the same recording layer,
with automatic retries off. Use a stable key consisting of packet ID, rubric
step, source, lookup type, and canonical URL and query or request parameters.
A required detail page, rubric lookup or ordered substitute gets its own key;
changing an endpoint or query is not a retry of the same lookup and cannot
create extra steps. The V2 match and record caps still apply.

In the approved launch artifact, lock the following profiles and the literal
source signatures used by the recorder (endpoint/host, expected
content type and result structure, explicit empty state, and any block or
missing-capability markers). Use the same profiles for repairs. No ad hoc
signatures or inferred missing controls. For dynamically discovered hosts, use
only the locked profile for their source class; an unsupported signature
fails closed as unrecognized.

| V2 source or substitute | Expected response and valid completion | What establishes missing capability on an otherwise recognized response |
|---|---|---|
| Public web search, including alternate, official-domain, Index-domain and company-domain searches | Provider's expected result structure for the submitted query: results or the provider's explicit empty state. A recognized results list with no relevant record within the cap also completes the lookup. | Provider's explicit statement that the requested query or required restriction is unsupported; zero results is not enough. |
| Council portal, GLA Datahub or public planning-register mirror | Authority/register search response with applicant-name or known-reference results, including a recognized empty result; required detail pages must show the record structure for that reference. | A recognized portal explicitly documents that neither applicable search route is supported (a reference route is applicable only with a known reference). Absence of a field in extracted text is not enough. |
| Construction Index | Recognized company or scheme search result list or explicit empty state; expected article structure for a required detail lookup. | Recognized search page explicitly says the requested search is unavailable. |
| Official company site | Recognized project/news index or article on the confirmed official domain, or recognized on-site search results/empty state. An inspected index with no relevant record within the cap completes its lookup. | Recognized official page or help text explicitly says the required search or section is unavailable; a missing locally expected marker is not enough. |
| Companies House officers; company overview substitute | Expected officers list or explicit no-officers state for the requested company number; for the substitute, expected overview matching that number. These are identity-only. | Register's explicit source-defined indication that the requested view is unsupported; a valid empty officers list is not enough. |

Apply these acquisition dispositions in order:

1. **Retry-eligible:** The recorder observes a transport error (DNS,
   connection or TLS failure) before a complete response, a 30-second timeout,
   or an access block (HTTP 401, 403, 406 or 429, or a source's locked explicit
   block/challenge signature, even on HTTP 200). Also eligible: a
   source-specific missing-capability signature from the table. Log the
   matched predicate before the retry. If the second attempt establishes
   source unavailability, record both and proceed to the first applicable
   accessible V2 substitute in order, subject to these same limits.
2. **Usable:** The response matches the expected source structure, including
   a valid explicit empty result. Retain and use that first body for
   lookup, extraction, citation and review. No status-only probe, body discard,
   refetch after a local parser failure, or choice between bodies based on
   evidence. A valid no-match is complete and never retry-eligible.
3. **Unrecognized:** A failed parser, missing local marker, unexpected schema,
   or any other response without an established predicate is not proof of
   unavailability. Retain the response, do not retry or substitute for it,
   and mark the lookup incomplete unless the captured body itself can be
   processed under the locked profile without another request. Apply the
   incomplete-lookup disposition below if it remains incomplete. Continue
   any other required lookups that can be performed independently.

Before packet generation, test the locked profiles and logging on non-study
fixtures:
transport error and timeout; an explicit HTTP 200 block; an explicit
unsupported applicant/reference lookup; a valid empty register result; an
expected officers body that a local parser fails to read; and a generic HTTP
200 shell with no known signature. Verify retries are permitted only for the
eligible cases and that no-match, parser error and unknown body cannot
authorize a retry. Record those checks in the launch manifest.

## Outcome-blind reconciliation and repair

Independently of labeller self-report, capture each request and response in an
append-only trace. Record packet ID, session and prompt digest, step, stable
lookup key, attempt number, timestamps, transport/status, body digest and
retention, locked profile/predicate result, retry authorization, and body
delivery, inspection and use events. Persist the initial outcome before any
retry. Capture completion of all required steps, substitute order, the effort
caps, and return receipt. Seal labels, reasoning, evidence text, query terms,
raw bodies and evidence URLs away from the trace reviewer; provide opaque
lookup and body IDs, mechanical predicate and completion flags, and
value-blind return checks. Require capture controls that establish whether a
body was exposed to the agent, not just whether it was cited.

Reconcile **every one of the 491 accounts** against the loaded prompt, expected
assignment, attempt records, required step completions and return receipt.
Check row presence, uniqueness, matching company number and locked CSV schema
mechanically in sealed storage; expose only the pass/fail result, not the row.
The trace reviewer applies the matrix below to every original and repair in
order of precedence **Tier 3 → Tier 2 → Tier 1 → compliant**. Missing proof defaults to Tier 2 if
the affected IDs can be bounded without credible unblinding, otherwise Tier 3.
No inspection or adjudication of activity evidence is part of the review.

| Disposition | Trace-only test | Fixed consequence |
|---|---|---|
| **3 — unblinding or systemic failure** | Credible exposure to arms, scores, V2 returns or another V3 labeller's outcomes; access uncertainty prevents bounding exposure; affected account scope cannot be bounded; or more than **50 distinct original accounts** require Tier 2 handling. | Stop before any join. Record reasons and report inconclusive without partial analysis, replacements or restart. |
| **2 — bounded, potentially label-affecting** | An affected account has an incomplete, missing or nonconforming return, a missing required lookup or trace, a discarded usable body, excess evidence viewed, or another deviation not meeting Tier 1. A failed session with known assigned IDs is bounded unless Tier 3 applies. | Quarantine the original. Route the affected identity for one fresh full repair. If the repair is also Tier 2, code `unknown` with reason `unresolved protocol deviation`. Never reinstate the original or try again. |
| **1 — label-neutral** | All required lookups and return checks pass. The only deviation is a redundant request whose extra response and derived content were demonstrably never exposed to or used by the labeller, and whose retained original body was used. An uncited but viewed body does not qualify. | Log and retain the return. Do not repair or stop. |
| **Compliant** | All trace and return checks pass, with no deviation. | Retain the return. |

Freeze a private, immutable record of original classifications, affected IDs,
rule, reason and trace basis before any original label is exposed. Dispatch
the affected identities only, in packet order, to fresh isolated repair
sessions using the same prompt and full search effort; provide no original
label, reason for repair or prior evidence. Mechanically accept the sole
repair only if the same trace and sealed row checks classify it compliant or
Tier 1; otherwise apply Tier 2 or Tier 3 as above. Freeze the repair
classifications and final dispositions before any repair label is exposed.

The trace reviewer submits each stage's dispositions to a private append-only
audit store. The store records the immutable disposition record, its digest,
and a server-timestamped, ordered receipt before the release control can grant
any access to sealed returns. The control checks both the original and final
disposition records (record no repairs explicitly when applicable), denies
release if either record is missing, incomplete, mismatched or indicates a
stop, and grants only the label custodian access to accepted returns. Record
the access grant in the same audit trail, referencing the earlier receipts.
The trace reviewer never gets label access. Test these controls with locked
non-study fixtures covering a Tier 1 retention, a Tier 2 repair, a Tier 3
stop, missing trace events, malformed rows, and an attempted early release.
Require the recorder and sealed validator to fail closed on missing events or
malformed rows. The private receipts document ordering; a digest or the public
Git history alone does not establish when access was granted.

The **operational tolerance** is one largest original slice (50 distinct
accounts) across the whole study, counted before repairs; success does not
reset it. It is not calibrated to power or type-I error and does not cap
identity-ambiguity unknowns. Five SiteSignal-only unknowns can reduce a
13-hit commercial-exclusive lead to eight hits, below the nine needed for
+5 points. Fifty opposing unknowns can subtract 30.3 percentage points:
the observed lead would need to be at least 59 hits before the Fisher
requirement. Report identity-ambiguity unknowns separately from unresolved
protocol deviations, but give both types the same prespecified primary and
best/worst-case codings. For claimed lift, worst case counts the opposing arm's
exclusive unknowns as hits and the favored arm's exclusive unknowns as no hits;
shared unknowns cancel. This includes the H1 scoring-change gate above.

Keep both private freezes and the account-level deviation log inaccessible to
the key custodian until the final label freeze. After the audited release, the
label custodian produces and commits the final labels alone. Only then may
the key custodian read them and join.
Disclose deviation and repair dispositions after the freeze. After dispatch
allow only dated, label-neutral logistical amendments, documented and issued
before any join. An amendment does not exempt a slip from the locked matrix.
Do not change sample, rubric, effort, repair or stopping rules in response to
returns. Report deviations and repairs without implying the repo verifies
private session behavior.

[v2-stop]: https://github.com/K-eet/SiteSignal/blob/main/validation/v2/FAILURE_REASONS.md
[v2-sample]: ../v2/PREREGISTRATION.md#question-and-frozen-sample
[v2-analysis]: ../v2/PREREGISTRATION.md#endpoint-and-analysis
[v2-decision]: ../v2/PREREGISTRATION.md#decision-rule-in-order
[v2-power]: ../v2/PREREGISTRATION.md#decision-level-operating-characteristics
[v2-custody]: ../v2/PREREGISTRATION.md#custody-and-dispatch
[v2-search]: ../v2/PREREGISTRATION.md#locked-search-effort-and-stop-rules
[rubric]: ../PROTOCOL.md#labelling-instructions
