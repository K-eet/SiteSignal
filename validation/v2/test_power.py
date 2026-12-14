import pytest

from validation.v2 import power


def test_exact_test_and_interval_endpoints():
    assert power.fisher_pvalue(2, 0, 2) == pytest.approx(1 / 3)
    assert power.fisher_pvalue(1, 1, 2) == 1
    assert power.rate_upper(0, 10) == pytest.approx(1 - (power.ALPHA / 4)**.1)


def test_decision_uses_direct_contrast_and_worst_case_unknowns():
    score_random = (6, 6, 0, 0, 164)
    assert power.decision((26, 6, 0, 0, 162), score_random) == "scoring change justified"
    assert power.decision((26, 6, 0, 12, 162), score_random) == "further validation"
    assert power.decision((6, 6, 0, 0, 162), (26, 6, 0, 0, 164)) == "further validation"
    assert power.decision((6, 6, 0, 0, 162), score_random) == "inconclusive"
    assert power.decision((0, 0, 0, 0, 162), (0, 0, 0, 0, 164)) == "no advantage"


def test_simulation_is_reproducible_and_uses_the_full_decision_rule():
    rates = (.04, .04, .16)
    outcomes = power.simulate(rates, unknown_rate=.02, replicates=1_000)
    assert outcomes == power.simulate(rates, unknown_rate=.02, replicates=1_000)
    assert outcomes.total() == 1_000
    assert 800 < outcomes["scoring change justified"] < 1_000
