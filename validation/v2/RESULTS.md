# V2 validation result: inconclusive

The custodian reports that the study stopped under the [locked stop rule](PREREGISTRATION.md#locked-search-effort-and-stop-rules).
The [custodian's stop record](FAILURE_REASONS.md) reports that the slice-04
Companies House officers helper repeated successful HTTP 200 requests without
establishing a condition that permitted a retry. For one account, the helper
discarded the only successful response body. The custodian reports stopping the
remaining sessions without consolidating partial returns. No key join was reported.
These process and chronology claims were not independently verified.

The committed [V2 labels CSV](data/labels.csv) remains header-only. No V2 label
set or ranking comparison was committed.

**Recommendation:** V2 does not justify a scoring change. The only ranking
evidence remains the [inconclusive pilot](../results.md). Any rerun needs a new
preregistration, not a restart of this study. Clarify when a second request is
allowed and how to retain and use the first successful response without
requesting it again.
