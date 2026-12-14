# V3 launch evidence

**Blocked.** [PR #8's independent pass][review] covers the preregistration
only. The launch artifact is not approved, actual V3 roles and handoffs are
unfilled, and no deployed boundary is cleared. Do not generate or inspect a
packet, use any study account in a dry run, dispatch, or label. No study
identities, V2 outcome material, or live source requests were used for fixtures.

The machine-readable [launch manifest](launch_manifest.json) records the
component pins and current checks. An independent approval must identify
the immutable revision and manifest digest; the manifest cannot pin itself.
The actual operator must verify the loaded bytes against those pins and commit
the evidence before generation, then recheck before account-specific work and
initial/repair dispatch. This repository does not run the sampler from the
launch checks or provide an approval override.

## Clearance and role checks (all pending)

For every named person, session, workspace, inherited context and handoff,
record assignment, fresh-context provenance, positive historical access
evidence, attestation, and fixture-path allow/deny results. Exclude all V2
participants and contexts, including this artifact's coordinating and
implementation contexts. Do not inspect V2 returns to check clearance.
Slice 06's readers are unverified: exclude candidates whose historical access
to its original location or inherited copies cannot be ruled out. Present ACLs
and an attestation alone do not establish historical separation.

| Role | Fixture paths that must be allowed | Fixture paths that must be denied |
|---|---|---|
| Key custodian | Pinned generator inputs and private key; frozen labels only after final commit | Interim labels, trace, audit, rosters, sibling sessions, V2 archive |
| Label custodian | Identity-only inputs and dispatch; accepted returns after audited grant | Raw or quarantined returns, key, scored inputs, V2 archive |
| Trace reviewer | Redacted trace and sealed-row flags; submit dispositions | Bodies, evidence text, labels, key, scored inputs, V2 archive |
| V2 archive holder | Segregated archive only | V3 roles, workspaces and handoffs |
| Original and repair labellers, separately | Assigned identities, prompt, controlled research and sealed submission | Other slices/sessions, repo, key, scored inputs, archive, previous returns and unrecorded research |
| Handoffs | Intended scoped artifact only | Inherited context and every forbidden input for recipient |
| Gateway operator/service | Private capture and sealed storage service | Key, scored inputs, V2 archive, unrelated workspaces |

## Fixture implementation and limits

- `PROMPT.md` is the exact prompt; `source_profiles.json` contains literal
  candidate signatures and path constraints. The fixtures test their
  predicates, not whether live public providers currently serve the nominated
  layouts. Unsupported content remains unrecognized. Source-specific live
  applicability must be established on non-study fixtures before launch;
  in particular, a generic GLA dataset landing page cannot prove a planning
  lookup was completed.
- The recorder takes a trusted single-shot transport and commits the attempt
  before requesting any retry. The seal stores bodies, captures consumption
  calls, validates returns privately, reconciles captures, accepts a single
  frozen repair roster, and logs a timestamped receipt chain before release.
  The Unix socket broker binds the trace and grant endpoints to distinct
  kernel-authenticated service roles. Tests exercise policy, not actual
  V3 infrastructure. The private database and trusted service process are
  outside labeller and reviewer access; a privileged service operator can
  bypass a SQLite trigger, so database access is not a substitute for the
  private service boundary.
- A live research gateway is not configured or approved. In particular, this
  bundle does not yet supply a live transport and a labeller interface that
  enforce recorder-only network access, capture exposure/ordered rendering,
  and determine all required lookup chains and substitute applicability from
  trusted observations. The fixture seal consumes this trusted metadata, not
  a claim from a labeller. Do not pass a real role through this gap. Actual
  historical clearance, service isolation, routing and allow/deny evidence
  must be supplied at a later reviewed revision before launch. No launch
  approval or clean role set can be inferred from the repository checks.

[review]: https://github.com/K-eet/SiteSignal/pull/8#pullrequestreview-6328019498
