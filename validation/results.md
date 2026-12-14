# SiteSignal shortlist benchmark

Unique labelled accounts: **149**. Lower treats unknowns as negative; upper treats them as positive.

| Method | Unknown in top 25 | P@25 lower (Wilson 95%) | P@25 upper (Wilson 95%) | P@10 lower | P@10 upper |
| --- | --- | --- | --- | --- | --- |
| score | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 1/10 (10.0%) | 1/10 (10.0%) |
| industry_fit | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 0/10 (0.0%) | 0/10 (0.0%) |
| accounts_size | 2 | 0/25 (0.0%) [0.0%, 13.3%] | 2/25 (8.0%) [2.2%, 25.0%] | 0/10 (0.0%) | 1/10 (10.0%) |
| outstanding_charges | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 0/10 (0.0%) | 0/10 (0.0%) |
| commercial_substance | 1 | 4/25 (16.0%) [6.4%, 34.7%] | 5/25 (20.0%) [8.9%, 39.1%] | 2/10 (20.0%) | 2/10 (20.0%) |
| random | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 1/10 (10.0%) | 1/10 (10.0%) |

## P@25 differences (SiteSignal minus baseline)

Paired percentile bootstrap: 10,000 replicates (seed 20261220). Resampling accounts preserves shortlist overlap.

| Baseline | Lower difference (95% CI) | Upper difference (95% CI) |
| --- | --- | --- |
| industry_fit | +0.0% [-11.1%, 11.5%] | +0.0% [-11.1%, 11.5%] |
| accounts_size | +4.0% [0.0%, 13.6%] | -4.0% [-18.2%, 8.8%] |
| outstanding_charges | +0.0% [-11.5%, 11.5%] | +0.0% [-11.5%, 11.5%] |
| commercial_substance | -12.0% [-29.4%, 3.8%] | -16.0% [-34.6%, 0.9%] |
| random | +0.0% [-11.1%, 11.1%] | +0.0% [-11.1%, 11.1%] |

These intervals are conditional on the labelled shortlist pool. The AI-made, score-blind labels measure publicly evidenced activity, not purchase intent. See [the protocol](PROTOCOL.md) for definitions and limitations.
