# SiteSignal → Terracotta handoff, version 1

The export is a UTF-8 JSON object with two required fields: integer
`schema_version` (exactly `1`) and an `accounts` array, ordered by rank. The
[synthetic fixture](sitesignal-handoff-v1.json) is exercised by both repositories.

| Field in each account | Meaning |
| --- | --- |
| `id` | `companies-house:<company_number>`, unique in the file |
| `company_number` | Eight uppercase ASCII letters/digits; preserved as text including leading zeros |
| `company_name` | Nonblank legal name |
| `rank` | Integer, starting at 1 and incrementing by 1 in file order |
| `score` | Finite number from 0 to 100 (inclusive) |
| `draft` | An object containing `id` (`<account id>:first-outreach`), `status` (exactly `"draft"`), and nonblank `subject` and `body` strings |

All fields are required; additional fields are not part of v1. The outreach
draft is addressed to a placeholder, with no email address or delivery metadata.
Account identity follows the ranked **legal entity**, not its position, display
name, or heuristic group. If a later run selects a different legal entity to
represent a group, that entity has a different ID. An identical ranking produces
the same export; no export-time timestamps are added.

Terracotta validates the whole file before writing and keeps the first imported
record for each ID, so importing again does not overwrite tracked drafts.
The file represents prospects and draft copy in a hypothetical exercise, not
customers, sent messages, or replies.
