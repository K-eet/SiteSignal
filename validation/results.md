# SiteSignal shortlist benchmark

Unique labelled accounts: **149**. Lower treats unknowns as negative; upper treats them as positive.

Hit counts are exact for the fixed lists under each label coding. Wilson intervals are nominal under a binomial model; paired percentile bootstrap intervals resample only the observed pool. Neither accounts for new snapshots, new tie or random draws, or search and label errors. Random and tied baselines are single seeded realizations. In a zero-hit arm, every nonempty bootstrap resample still has zero hits.

The AI-made labels measure publicly evidenced activity, not purchase intent. See the [protocol](PROTOCOL.md) and [labelling notes](LABELLING.md) for the reported blinding procedure and its verification limits.

## As-returned labels

| Method | Unknown in top 25 | P@25 lower (nominal Wilson 95%) | P@25 upper (nominal Wilson 95%) | P@10 lower | P@10 upper |
| --- | --- | --- | --- | --- | --- |
| score | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 1/10 (10.0%) | 1/10 (10.0%) |
| industry_fit | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 0/10 (0.0%) | 0/10 (0.0%) |
| accounts_size | 2 | 0/25 (0.0%) [0.0%, 13.3%] | 2/25 (8.0%) [2.2%, 25.0%] | 0/10 (0.0%) | 1/10 (10.0%) |
| outstanding_charges | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 0/10 (0.0%) | 0/10 (0.0%) |
| commercial_substance | 1 | 4/25 (16.0%) [6.4%, 34.7%] | 5/25 (20.0%) [8.9%, 39.1%] | 2/10 (20.0%) | 2/10 (20.0%) |
| random | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 1/10 (10.0%) | 1/10 (10.0%) |

### P@25 differences (SiteSignal minus baseline)

Paired percentile bootstrap: 10,000 replicates (seed 20261220). Resampling accounts preserves shortlist overlap.

| Baseline | Lower difference (nominal 95% CI) | Upper difference (nominal 95% CI) |
| --- | --- | --- |
| industry_fit | +0.0% [-11.1%, 11.5%] | +0.0% [-11.1%, 11.5%] |
| accounts_size | +4.0% [0.0%, 13.6%] | -4.0% [-18.2%, 8.8%] |
| outstanding_charges | +0.0% [-11.5%, 11.5%] | +0.0% [-11.5%, 11.5%] |
| commercial_substance | -12.0% [-29.4%, 3.8%] | -16.0% [-34.6%, 0.9%] |
| random | +0.0% [-11.1%, 11.1%] | +0.0% [-11.1%, 11.1%] |

## Timing sensitivity

Give no credit to P113, P135 by treating them as negative in this analysis only. Ranks, all shortlist slots, and the frozen CSV are unchanged. No credit is not a finding of inactivity; see the [evidence flags](LABELLING.md#sanity-check-and-limitations).

| Method | Unknown in top 25 | P@25 lower (nominal Wilson 95%) | P@25 upper (nominal Wilson 95%) | P@10 lower | P@10 upper |
| --- | --- | --- | --- | --- | --- |
| score | 0 | 0/25 (0.0%) [0.0%, 13.3%] | 0/25 (0.0%) [0.0%, 13.3%] | 0/10 (0.0%) | 0/10 (0.0%) |
| industry_fit | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 0/10 (0.0%) | 0/10 (0.0%) |
| accounts_size | 2 | 0/25 (0.0%) [0.0%, 13.3%] | 2/25 (8.0%) [2.2%, 25.0%] | 0/10 (0.0%) | 1/10 (10.0%) |
| outstanding_charges | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 0/10 (0.0%) | 0/10 (0.0%) |
| commercial_substance | 1 | 3/25 (12.0%) [4.2%, 30.0%] | 4/25 (16.0%) [6.4%, 34.7%] | 1/10 (10.0%) | 1/10 (10.0%) |
| random | 0 | 1/25 (4.0%) [0.7%, 19.5%] | 1/25 (4.0%) [0.7%, 19.5%] | 1/10 (10.0%) | 1/10 (10.0%) |

### P@25 differences (SiteSignal minus baseline)

Paired percentile bootstrap: 10,000 replicates (seed 20261220). Resampling accounts preserves shortlist overlap.

| Baseline | Lower difference (nominal 95% CI) | Upper difference (nominal 95% CI) |
| --- | --- | --- |
| industry_fit | -4.0% [-13.3%, 0.0%] | -4.0% [-13.3%, 0.0%] |
| accounts_size | +0.0% [0.0%, 0.0%] | -8.0% [-20.0%, 0.0%] |
| outstanding_charges | -4.0% [-13.6%, 0.0%] | -4.0% [-13.6%, 0.0%] |
| commercial_substance | -12.0% [-26.1%, 0.0%] | -16.0% [-31.8%, -3.7%] |
| random | -4.0% [-13.3%, 0.0%] | -4.0% [-13.3%, 0.0%] |
