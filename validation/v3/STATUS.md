# V3 status: blocked by design, rerun not launched

The coordinator closed V3 without launching it. The preregistration was
reviewed, but this repository contains only a synthetic fixture prototype.
It cannot authorize a launch or approve or release study returns. No V3
packet was generated, no study-account dry run was performed, and no V3
labelling began, as reported by the project team.

The [preregistered rerun](PREREGISTRATION.md) would have reused the exact V2
pool of 491 accounts to re-ask the same fixed top-of-list comparison. It would
not have been a fresh-account replication.

Before any packet could be generated under this design, a separate effort
would need all of the following:

- A deployed, independently reviewed, restricted gateway and labeller interface.
- Source signatures validated on live **non-study** inputs.
- End-to-end checks of the recorder and the private, audited label-release flow.
- Cleared roles and handoffs with past-exposure evidence and tested access limits.
- Independent approval of an immutable launch artifact with matching loaded
  SHA-256 pins.
- A committed manifest recording the approvals, matching digests, and passing
  fixture and deployed checks.

Those prerequisites were not established. [V2 stopped inconclusively](../v2/RESULTS.md)
and V3 produced no comparison. The [pilot](../results.md) remains the only
ranking result and justifies no scoring change.
