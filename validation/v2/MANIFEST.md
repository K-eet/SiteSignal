# V2 validation pre-dispatch manifest

- Approved head: `0fa51dc99b7e219b233a6e8415e28ac139d07b9b`
- Main merge commit: `7a9aae0ca65d8e81a1a46113cf7d57b492bf1d78`
- Sampler runtime: Python 3.12.16
- Fixed K: 165 per arm; 491 unique accounts
- Session identifiers: assigned by label custodian at dispatch; recorded as a label-neutral logistics amendment

## Locked artifact digests

| Artifact | SHA-256 |
|---|---|
| Scored snapshot (compressed) | `a1c87a3b320aa02567822253035a6dd05f34b0b1dbea046789c9773f9ad7ab8f` |
| Pilot exclusion packet (CRLF treated as LF) | `387a3493b9d326bdfb560e5842078cb41d56309846b37b6fd6c2327521c21e05` |
| V2 packet | `a681fbc3384e8f216a186d18a27c663b50015739247adcf67ea13041319a4710` |
| V2 arm key | `bb3ed1863fed36d9b12490ce79a7c981b8c511b56da29c430f9580f0c6bdb0cc` |

## Prompt

Send [`LABELLER_INSTRUCTIONS.md`](LABELLER_INSTRUCTIONS.md) verbatim.
SHA-256: `eb3bb2a580cdba31af004f9d0a6816c9ce3aacb1b42b1618ad950bf80b0625d9`.

## Slice assignments

| Slice | Packet IDs (inclusive) | Data rows |
|---|---|---:|
| `slice-01.csv` | P001–P049 | 49 |
| `slice-02.csv` | P050–P098 | 49 |
| `slice-03.csv` | P099–P147 | 49 |
| `slice-04.csv` | P148–P196 | 49 |
| `slice-05.csv` | P197–P245 | 49 |
| `slice-06.csv` | P246–P294 | 49 |
| `slice-07.csv` | P295–P343 | 49 |
| `slice-08.csv` | P344–P392 | 49 |
| `slice-09.csv` | P393–P441 | 49 |
| `slice-10.csv` | P442–P491 | 50 |

Only the assigned identity-only slice and exact prompt go to each labeller.
The slice files and arm key are not committed.

## Label-neutral logistics amendment (2026-12-14, reported)

- **Date:** 2026-12-14
- **Status:** Reported (dispatch, isolation, and pre-join chronology are reported by the label custodian, not independently verified from repository artifacts)
- **Label custodian session:** `devin-fa2a2cc9f9a34486ad2184d241dccfb0`
- **Justification:** Record assigned labeller session identifiers at dispatch and specify the return-file transfer mechanism (attaching completed labels CSV and any failure/stop-reason notes to each labeller's final message to the label custodian session). No changes to sources, effort, rubric, sample, endpoints, or decision rules.

| Slice | Packet IDs (inclusive) | Data rows | Labeller session ID |
|---|---|---:|---|
| `slice-01.csv` | P001–P049 | 49 | `devin-71139a33c0eb4066b8a74f22c108a2e2` |
| `slice-02.csv` | P050–P098 | 49 | `devin-f6eb4ee87e884f7b85ee14b7d8994b95` |
| `slice-03.csv` | P099–P147 | 49 | `devin-94e10c344219445e8593746bf4ec24e3` |
| `slice-04.csv` | P148–P196 | 49 | `devin-13796ab0867648ea8df8493b580ccaca` |
| `slice-05.csv` | P197–P245 | 49 | `devin-b7e3c2b2f5274f31801da2de1177975e` |
| `slice-06.csv` | P246–P294 | 49 | `devin-b428d87c39b64fb192fee1e3cc9f5aed` |
| `slice-07.csv` | P295–P343 | 49 | `devin-f0d1bd147c844673999ea1d8308a16fd` |
| `slice-08.csv` | P344–P392 | 49 | `devin-fefc7243836843dba6726f23ab275ccb` |
| `slice-09.csv` | P393–P441 | 49 | `devin-8656484396b441c3a0d6ae39c5c8a156` |
| `slice-10.csv` | P442–P491 | 50 | `devin-145cf925a6aa437591f25f7610ed8f57` |
