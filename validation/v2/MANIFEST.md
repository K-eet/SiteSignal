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
