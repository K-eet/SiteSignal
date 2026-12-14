# How the blind labels were made

Three AI labellers worked in parallel. The reported handoff gave each only its shuffled packet slice (registered company identity) and the [labelling instructions](PROTOCOL.md), with instructions not to open the repository or arm key. The packet itself has no SIC, accounts, charges, scores, ranks, or selection arms. The returned data rows were concatenated unchanged and matched against the 149 packet IDs and company numbers. Git records a [label-only freeze commit](https://github.com/K-eet/SiteSignal/commit/3fc82d088ef3aea522db2f31032f0b72de9f277c) before results were published. This does not verify session isolation: the key was publicly available on the proposed branch, and the independent reviewer could not access the linked labeller sessions.

| Labeller | Packet IDs | Positive | Negative | Unknown |
|---|---|---:|---:|---:|
| [Part 1](https://app.devin.ai/sessions/feb1fc428dc74a55820064251e61af02) | P001–P050 | 2 | 46 | 2 |
| [Part 2](https://app.devin.ai/sessions/8e45c0ff9d0b4c388cf9dc55e0f84a95) | P051–P100 | 1 | 49 | 0 |
| [Part 3](https://app.devin.ai/sessions/68a67e186466416cb39c5e51e1ba6911) | P101–P149 | 5 | 43 | 1 |
| **Total** | | **8** | **138** | **3** |

## Searches and coverage

The labellers looked for dated evidence from 2025-12-14 through 2026-12-13 of the exact legal entity acting as developer or applicant on a UK planning application, permission, or project start. They used legal-name searches, council records, trade coverage, and company project pages, with Companies House for identity only.

The reported procedure issued the [2026-12-14 pre-unblinding amendment](PROTOCOL.md#pre-unblinding-amendment-2026-12-14) to all three sessions before joining the arm key. Part 1 redid searches that had left placeholder unknowns; Part 3 had already used substitute searches. Unavailable sources were recorded and the step completed using accessible substitutes. Direct requests to The Construction Index returned 403, so labellers used site-restricted search. Westminster timed out, Hackney returned 406, and Camden's old portal returned 403; Camden open data was used instead. PlanIt returned 403 or 429; public mirrors sometimes omitted applicant names. The GLA Planning London Datahub covers London projects and does not provide an applicant search field. The three final unknowns reflect unresolved legal-entity identity, not unfinished searches.

## Sanity check and limitations

All eight positive rows include a public evidence URL and a recorded date within the window. Two have evidence-timing concerns: **P113** cites a commitment announcement that says demolition is expected, not a verified start; the cited Camden application for a separate scheme lists the applicant as `C/O Agent` in the open data. **P135** uses a statutory notice's in-window publication date; public register mirrors show the application was received and validated on 2025-12-02, before the window, and was awaiting a decision. The primary benchmark uses the returned labels unchanged; the [timing sensitivity](results.md#timing-sensitivity) gives neither row credit without removing it from its shortlist.

A negative means the searches found no qualifying evidence, not that the company was inactive. Search coverage varies by company name, project visibility, geography, and portal access. There was no human adjudication and no inter-rater check: the slices did not overlap. The label is a public activity proxy, not proof of software buying intent or of the accuracy of every citation.
