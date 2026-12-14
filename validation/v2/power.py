"""Simulate the preregistered V2 decision rule on the locked arm overlaps."""

import math
import random
from collections import Counter
from functools import cache

from validation.v2.sample import TOP_K


ALPHA = 0.025
LIFT = 0.05
SEED = 20261223
REPLICATES = 100_000
SCENARIOS = ((.04, .04, .04), (.04, .04, .16), (.04, .04, .12),
             (.08, .04, .16), (.12, .04, .12))
OUTCOMES = ("scoring change justified", "further validation", "no advantage", "inconclusive")


@cache
def fisher_pvalue(first, second, n):
    total = first + second
    tail = sum(
        math.comb(n, x) * math.comb(n, total - x)
        for x in range(max(0, total - n), min(first, second) + 1)
    )
    return min(1.0, 2 * tail / math.comb(2 * n, total))


@cache
def rate_upper(hits, n):
    if hits == n:
        return 1.0
    coefficients = [math.comb(n, x) for x in range(hits + 1)]
    lo, hi = 0.0, 1.0
    for _ in range(50):
        p = (lo + hi) / 2
        cdf = math.fsum(c * p**x * (1 - p)**(n - x) for x, c in enumerate(coefficients))
        if cdf > ALPHA / 4:
            lo = p
        else:
            hi = p
    return hi


def material_win(first, second, n):
    return (first - second) / TOP_K >= LIFT and fisher_pvalue(first, second, n) <= ALPHA


def rules_out_lift(first, second, n):
    upper = rate_upper(first, n) + rate_upper(n - second, n) - 1
    return upper * n / TOP_K < LIFT


def decision(head_to_head, score_random):
    cs, score, cs_unknown, score_unknown, n = head_to_head
    cs_win = material_win(cs, score, n)
    if cs_win and (cs - score - score_unknown) / TOP_K >= LIFT:
        return "scoring change justified"

    s, r, s_unknown, _, m = score_random
    if cs_win or material_win(s, r, m):
        return "further validation"
    if rules_out_lift(cs + cs_unknown, score, n) and rules_out_lift(s + s_unknown, r, m):
        return "no advantage"
    return "inconclusive"


def draw_count(rng, n, positive_rate, unknown_rate):
    hits = rng.binomialvariate(n, positive_rate)
    unknown = rng.binomialvariate(n - hits, unknown_rate / (1 - positive_rate))
    return hits, unknown


def simulate(rates, *, unknown_rate=0.0, replicates=REPLICATES, seed=SEED):
    rng = random.Random(seed)
    score_rate, random_rate, cs_rate = rates
    shared_rate = .04
    s_n, r_n, c_n = TOP_K - 4, TOP_K - 1, TOP_K - 3
    s_rate = (TOP_K * score_rate - 4 * shared_rate) / s_n
    r_rate = (TOP_K * random_rate - shared_rate) / r_n
    c_rate = (TOP_K * cs_rate - 3 * shared_rate) / c_n
    outcomes = Counter()
    for _ in range(replicates):
        s, su = draw_count(rng, s_n, s_rate, unknown_rate)
        r, ru = draw_count(rng, r_n, r_rate, unknown_rate)
        c, cu = draw_count(rng, c_n, c_rate, unknown_rate)
        sr, sru = draw_count(rng, 1, shared_rate, unknown_rate)
        sc, scu = draw_count(rng, 3, shared_rate, unknown_rate)
        outcomes[decision((c, s + sr, cu, su + sru, c_n),
                          (s + sc, r, su + scu, ru, r_n))] += 1
    return outcomes


def main():
    print(f"K={TOP_K}; {REPLICATES:,} replicates per row; seed {SEED}")
    print("SiteSignal / random / commercial | Unknown | " + " | ".join(OUTCOMES))
    for unknown_rate in (0.0, .02):
        for rates in SCENARIOS:
            outcomes = simulate(rates, unknown_rate=unknown_rate)
            rate_text = " / ".join(f"{rate:.0%}" for rate in rates)
            probabilities = " | ".join(f"{outcomes[name] / REPLICATES:.2%}" for name in OUTCOMES)
            print(f"{rate_text} | {unknown_rate:.0%} | {probabilities}")


if __name__ == "__main__":
    main()
