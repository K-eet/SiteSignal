# SiteSignal: Which 25 UK property developers should a sales team call first?

This project builds a ranked call list from the Companies House public register. It starts with
5.7 million UK companies, filters for London registrations and development-related activity codes,
and scores the results as potential sales prospects. It ends with three illustrative outbound emails.

The example client is a company selling land-sourcing and planning software to property
developers, the market that startups like [LandTech](https://land.tech), [Orbital](https://www.orbital.tech/uk) and [Searchland](https://searchland.co.uk/) are in. The scoring
choices below are made for these potential buyers and would be different for others.

There is also an interactive version where you can set the weights yourself. See
[Running it](#running-it).

> **Case study: [Acquirepad UK target accounts](case_studies/acquirepad_uk/).** An independent,
> hypothetical UK outreach exercise with manually scored public evidence. The
> [one-page shortlist](case_studies/acquirepad_uk/outputs/acquirepad_uk_targets.pdf)
> shows illustrative first moves where recorded.

## How the score works

| Component | Weight | What it measures |
|---|---|---|
| **Industry fit** | 35 | How close the company's best matching SIC code is to property development. Secondary codes are discounted. |
| **Lifecycle fit** | 25 | Company age. Zero under 2 years, full marks from 4 to 9, falling to zero at 20. |
| **Commercial substance** | 25 | Whether the company is big enough to buy: its accounts type, plus outstanding mortgage charges. |
| **Filing health** | 15 | Whether filings are up to date. Overdue filings and `DORMANT` or `NO ACCOUNTS FILED` categories lose points. |

Each component scores between 0 and 1, and the weights add up to 100, so the total is a score out
of 100.

The weights are set by hand. There is no data on which of these companies have bought software, so
there is nothing to train a model on. A hand-weighted score also has the advantage that a sales
team can see why an account ranks where it does and disagree with it.
## Results (2026-12-13 snapshot baseline)

| | |
|---|---|
| Companies scanned | 5,696,486 |
| Passed the segment filter | 157,249 (2.76%) |
| Additional legal entities matched by the grouping rule | 19,915 |
| **Accounts ranked** | **137,334** |
| Distinct scores | 803 |

The segment filter requires register status `Active`, a London registration postcode, and at least
one of six relevant SIC codes in any of the four slots. `Active` is not evidence of trading: the
committed ranking contains 44,686 rows in the `DORMANT` or `NO ACCOUNTS FILED` accounts categories.
It also contains 6,601 rows with a primary SIC outside the shortlist; secondary SIC codes can
qualify an entity. Those cases are permitted by design. Industry fit is the largest single weight,
not a guarantee that one eligible company outranks another.

![Age distribution of ranked representative legal entities against the lifecycle scoring window](outputs/segment_age.png)

**Top 5 accounts (2026-12-13 baseline):**

| # | Representative legal entity | Age | Accounts | Outstanding charges | Matched entities | Score |
|---|---|---|---|---|---|---|
| 1 | DSBL HMO Portfolio Limited | 6.5 | GROUP | 4 | 32 | 100.0 |
| 2 | Sibner Group Ltd | 4.5 | GROUP | 3 | 2 | 100.0 |
| 3 | Pearl Daventry Limited | 8.8 | FULL | 3 | 9 | 98.4 |
| 4 | Get Living Group (Middlewood Locks) Developments Limited | 8.4 | FULL | 3 | 34 | 98.4 |
| 5 | Thames Plaza Plc | 8.3 | FULL | 3 | 2 | 98.4 |

The active generation is pointed to atomically by [`outputs/manifest.json`](outputs/manifest.json)
(recording source archive, computed SHA-256 fingerprint, row counts, refresh timestamp, and artifact
paths under `outputs/generations/`, holding compressed `scored_segment.csv.gz`, `top_25.csv`, and
`segment_age.png`, with [`outputs/top_25.csv`](outputs/top_25.csv) and `outputs/segment_age.png`
mirrored for static readers). Publication is designed for a single-writer monthly job: the three
latest generations are retained (not leased to readers, so a reader pinned to an older generation
survives two newer rebuilds but not a third), and the flat mirror files are copied after the pointer
switch, so an interrupted mirror copy leaves `outputs/top_25.csv` or `outputs/segment_age.png` stale
until the next run repairs them (`python rebuild.py --validate-only` checks mirror parity before
committing).

At default weights the app preserves the committed export's scores and pipeline order. Ties in the
one-decimal score are broken by company number, in ascending order. Postcode syntax checks enforce
positional UK postcode rules at the segment gate, though syntax checks do not verify that an
address exists.

## Independent validation

On the frozen 2026-12-13 snapshot, we pooled the top 25 from SiteSignal and five baselines
(149 unique accounts). The reported handoff gave three AI labellers identity-only packet
slices and instructions not to consult the score or arm key; session isolation was not
independently verified. They searched for dated UK planning or project evidence. The frozen labels
were not human-adjudicated: 8 positives, 138 negatives (no qualifying evidence found), and 3
unknowns (ambiguous identity).
The lower and upper P@25 values count unknowns as negative and positive, respectively.

| Method | P@25 lower (nominal 95% Wilson CI) | P@25 upper (nominal 95% Wilson CI) | Score minus baseline, lower / upper (nominal 95% paired bootstrap CI, pp) |
|---|---|---|---|
| SiteSignal | 1/25 (4%) [0.7%, 19.5%] | 1/25 (4%) [0.7%, 19.5%] | — |
| SIC fit only | 1/25 (4%) [0.7%, 19.5%] | 1/25 (4%) [0.7%, 19.5%] | 0 [−11.1, 11.5] / 0 [−11.1, 11.5] |
| Accounts size only | 0/25 (0%) [0.0%, 13.3%] | 2/25 (8%) [2.2%, 25.0%] | +4 [0.0, 13.6] / −4 [−18.2, 8.8] |
| Outstanding charges only | 1/25 (4%) [0.7%, 19.5%] | 1/25 (4%) [0.7%, 19.5%] | 0 [−11.5, 11.5] / 0 [−11.5, 11.5] |
| Commercial substance only | 4/25 (16%) [6.4%, 34.7%] | 5/25 (20%) [8.9%, 39.1%] | −12 [−29.4, 3.8] / −16 [−34.6, 0.9] |
| Seeded random | 1/25 (4%) [0.7%, 19.5%] | 1/25 (4%) [0.7%, 19.5%] | 0 [−11.1, 11.1] / 0 [−11.1, 11.1] |

On these fixed lists and the as-returned labels, SiteSignal tied seeded random, SIC fit, and
outstanding charges; commercial substance alone had more labelled hits under both codings.
Every paired difference interval for the as-returned labels includes zero: there is no clear
SiteSignal advantage here, but this is not evidence of equivalence.

The hit counts are exact for these lists and labels. Wilson intervals are nominal under a binomial
model; the bootstrap resamples this selected pool. Neither covers new snapshots, new draws, or
search and label errors. The random and tied baselines are single seeded realizations.
In the [timing sensitivity](validation/results.md#timing-sensitivity), giving neither of two
flagged positives credit leaves SiteSignal at **0/25** and commercial substance at **3–4/25**.
A zero-hit arm stays at zero in every nonempty bootstrap resample; this is not a basis for retuning.
This is an activity benchmark, not evidence of purchase intent. See the
[labelling notes](validation/LABELLING.md) for the evidence flags and limits.
See the [protocol](validation/PROTOCOL.md) and [full results](validation/results.md).
Reproduce the results offline with `python -m validation.benchmark`.

**V3: blocked by design, rerun not launched.** Before generating a packet, the
design would require a deployed, reviewed gateway; signatures validated on live
non-study inputs; end-to-end recorder and audited release checks; cleared roles
and tested access limits; an approved immutable artifact with matching pins; and
passing evidence in the manifest. See the [closing status](validation/v3/STATUS.md).
The pilot remains the only ranking result and justifies no scoring change.

## Two problems I found in the output

**4,401 companies tied at exactly 100.** The first version scored industry, lifecycle and filing
health only. Those three say whether a company is the right kind of company, but not whether it is
big enough to have a budget, so thousands of companies got full marks and the top 25 was
effectively in alphabetical order. I added commercial substance, which uses the accounts type as a
size proxy and outstanding registered charges as a financing proxy. That cut the tie
from 4,401 companies to 2.

**Several highly ranked legal entities looked related.** `PEARL MK 340`, `PEARL MK 330` and
`PEARL LUTTERWORTH 4400` illustrate a shared name stem. The pipeline uses the first
word of the name, registered address line 1 and postcode as a heuristic key; missing fields do not
produce a match. This folded 19,915 additional legal entities into groups, though it can still miss
related companies or match unrelated ones — it does not establish ownership, identify a parent or
count active schemes.

Each ranked row represents one legal entity (`CompanyNumber`), selected by score and then company
number. Identical scored rows for a company count once; conflicting scored rows stop the rebuild.
Each rebuild keeps a stable `GroupID` for a matched key, the sorted member company numbers as
a JSON array of strings (`GroupMemberCompanyNumbers`), and `LinkageConfidence` (`heuristic` or
`not_linked`). `GroupCompanies` is the number of matched legal entities, including the representative.

## Outstanding charges are a financing proxy

A mortgage charge is debt secured against a company's assets. Lenders and credit agencies read a
high number of charges as a risk, and on a credit report five outstanding charges is bad news.

The score uses only the representative legal entity's outstanding registered charges, not a group
total. A charge may secure development finance, but it does not say what is being financed or
whether any site is active. No outstanding charges does not imply inactivity.

The cost of this choice is that an over-leveraged developer close to administration looks the same
as a busy one. Filing health catches the ones that have stopped filing, but a company can be in
trouble and still file on time. The score is for deciding who to call first. It should not be used
to decide whether a customer can pay.

## What I would do with it

Give the top 25 to one rep as a call order, and treat it as a list of leads to work through, not
as qualified pipeline. Open each call with the fact that put the company on the list, such as its
outstanding registered charges or the registered address shared by potentially related entities.

Then record the outcome of every call against the four component scores. After a few weeks those
outcomes are the data on who buys that the project currently lacks, and the weights can be adjusted
to match: more weight for the components that predict a meeting, less for the ones that do not.
Keep credit checks as a separate step, for the reason given above.

## What's in the repo

| File | |
|---|---|
| [`1. data_acquisition.ipynb`](1.%20data_acquisition.ipynb) | The data source, why it uses the bulk file and not the API, and the segment filter |
| [`2. scoring_model.ipynb`](2.%20scoring_model.ipynb) | Each score component, with examples and the reasoning for each boundary |
| [`3. target_list.ipynb`](3.%20target_list.ipynb) | The SPV problem, the chart and the ranked top 25 |
| [`4. outbound_emails.ipynb`](4.%20outbound_emails.ipynb) | The three emails and how each one was written |
| `config.py` | Every targeting decision: SIC codes, postcodes, age boundaries and weights |
| `scoring.py` | The four components as plain functions |
| `manifest.py` | Versioned artifact metadata (`outputs/manifest.json`) and atomic file publishing |
| `get_data.py` | Discovers and downloads the register snapshot and filters it to the segment |
| `pipeline.py` | Scores, merges groups and ranks |
| `chart.py` | Draws the age distribution chart |
| `rebuild.py` | One-command end-to-end rebuild (`--latest` or `--snapshot YYYY-MM-DD`) |
| `app.py` | The interactive ranking |
| `test_*.py` | Unit tests covering scoring, selection, linkage, ingest, rebuild, and app parity |
| [`commit-map.txt`](commit-map.txt) | Original Portfolio_Projects commit SHAs and their SiteSignal equivalents; all-zero new SHAs mark commits removed by the filter |

## Running it

Use Python 3.12, the version used in CI. Run the commands below from the repository root after cloning.

```bash
git clone https://github.com/K-eet/SiteSignal.git
cd SiteSignal
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Running the tests and notebooks

```bash
python -m pytest -q
```

The tests do not download the register. To explore the notebooks, run `jupyter lab` from
the same directory and open notebooks 1–4 using the Python 3 kernel from the virtual environment.
They can use the committed ranking without a register download.

### The interactive app

```bash
streamlit run app.py
```

This opens at `http://localhost:8501`. It reads the ranked list already committed in `outputs/`,
so there is nothing to download first. Custom weights use the exported component values (rounded
in the historical CSV). New exports keep full component precision and explicit ranks. In the app you can:

- move the four weights and watch the call list re-order, with each account's change in rank
  against the default weights
- narrow the list by postcode area, activity and age
- see why any account ranks where it does, and which facts an opening line could use

### Hand off ranked accounts to Terracotta

From the repository root, export the published shortlist and one first-outreach
draft per legal entity:

```sh
python export_terracotta.py sitesignal-export.json
```

The file follows the [versioned handoff format](terracotta-handoff.md). Import it
with the local intake command in [Terracotta](https://github.com/K-eet/Terracotta#sitesignal-handoff).
The ranking uses public register records for a hypothetical sales exercise;
these are not customers, and no email is sent.

### Rebuilding the ranking from the register

The committed outputs are the no-download path. To rebuild from the live Companies House register
on a clean clone:

```bash
python rebuild.py --latest              # discovers the latest ZIP (~493 MB), filters, scores, charts & writes outputs/manifest.json
```

To rebuild from a specific snapshot still available in the Companies House index, use
`python rebuild.py --snapshot 2026-12-13` instead, substituting the date as needed.
Run `python rebuild.py --validate-only` to validate the currently published artifacts,
including the committed baseline, without downloading the register.

`rebuild.py --latest --skip-if-unchanged` checks the Companies House index and avoids rebuilding
when the published generation is intact and matches `outputs/manifest.json`: a matching `HEAD`
ETag skips before downloading, while the SHA-256 fallback compares after downloading on a clean
runner when no ETag is returned. Rows with missing or future incorporation dates are not scored.
The scheduled GitHub Actions workflow (`.github/workflows/icp-refresh.yml`) runs twice a month
(at 06:23 UTC on the 2nd and 15th), validates the refreshed artifacts and volume against the
baseline manifest, runs the test suite, and opens a human-reviewed refresh PR against the default
branch. GitHub auto-disables scheduled workflows after 60 days of repository inactivity on public
repos; re-enable in the Actions tab or trigger manually via `workflow_dispatch` (which always runs
against the default branch). PRs opened with the default `GITHUB_TOKEN` get `pull_request` CI runs
that wait for maintainer approval via **Approve workflows to run** (triggering `ICP Project CI` via
`workflow_dispatch` on the refresh branch is a separate manual check, not PR-check approval and not
proof that the required `pull_request` check passed; the refresh workflow also runs
`rebuild.py --validate-only --previous-manifest` and `pytest` before opening the PR). To run
`ICP Project CI` automatically on refresh PRs without maintainer approval, add a `REFRESH_PR_TOKEN`
repository secret containing a fine-grained PAT with `Contents: Read and write` and `Pull requests:
Read and write` on this repo (a GitHub App installation token expires after an hour, so using a
GitHub App would require minting a short-lived token at run time instead of a static secret);
without a custom token, enable *Allow GitHub Actions to create and approve pull requests* under
*Settings → Actions → General*. No real scheduled run has been observed. An end-to-end manual
`workflow_dispatch` run on GitHub to verify that the refresh branch, PR, and `ICP Project CI`
check appear also remains unverified.

To rescore after changing the weights in `config.py`, run `python pipeline.py`. It uses the local
`data/segment.csv`, publishes a new validated generation, and mirrors `outputs/top_25.csv` and
`outputs/segment_age.png`. On a fresh clone, run `python rebuild.py --latest` first to create
that segment.

## Using it for a different market

The SIC codes, postcode areas, age boundaries and weights are all in `config.py`. To build a target
list for another segment, such as construction technology or general SaaS, edit that file and
re-run `get_data.py`. The code does not need to change, but the reasoning behind each number does,
because the current values are argued for property developers specifically.

## Limitations

1. **No revenue data.** Companies House does not publish turnover for small companies. Size is
   estimated from the accounts type and the number of charges.
2. **Registered address is not trading address.** Many companies use a formation agent or a head
   office as their registered address, so a London registration does not establish where a company
   trades or builds.
3. **SIC codes are self-declared.** Nobody audits them, and a company that changed its business
   years ago may never have updated its entry.

These limits are acceptable for a list that puts 25 plausible names in front of a salesperson in
priority order. They would not be acceptable if the score were used to qualify customers.

---

## License

The project code is licensed under the [MIT License](LICENSE).

**Data:** [Companies House Free Company Data Product](https://download.companieshouse.gov.uk/en_output.html),
snapshot `2026-12-13` (recorded in [`outputs/manifest.json`](outputs/manifest.json)). It is public
and needs no API key. Contains public sector information licensed under the Open Government Licence v3.0.
