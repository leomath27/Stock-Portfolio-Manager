import math

import pandas as pd
import pytest

from analytics import allocation, concentration, max_drawdown, portfolio_returns, risk_metrics, risk_report


def test_allocation_sums_to_one():
    w = allocation({"A": 10, "B": 5}, {"A": 10.0, "B": 20.0})
    assert w == {"A": 0.5, "B": 0.5} and sum(w.values()) == pytest.approx(1.0)


def test_allocation_rejects_empty_value():
    with pytest.raises(ValueError):
        allocation({"A": 0}, {"A": 10.0})


def test_concentration_extremes():
    assert concentration({"A": 1.0}) == {"hhi": 1.0, "effective_holdings": 1.0}
    ten = concentration({str(i): 0.1 for i in range(10)})
    assert ten["effective_holdings"] == pytest.approx(10.0)


def test_max_drawdown_known_path():
    # +10%, then -20% (peak 1.10 -> 0.88), then +5%
    r = pd.Series([0.10, -0.20, 0.05])
    assert max_drawdown(r) == pytest.approx(-0.20)
    assert max_drawdown(pd.Series([0.01, 0.02])) == 0.0


def test_portfolio_returns_weights_by_shares():
    prices = pd.DataFrame({"A": [10.0, 11.0], "B": [100.0, 100.0]})
    r = portfolio_returns(prices, {"A": 10, "B": 1})  # value 200 -> 210
    assert r.iloc[0] == pytest.approx(0.05)


def test_risk_metrics_constant_growth_has_zero_vol():
    m = risk_metrics(pd.Series([0.001] * 50))
    assert m["annual_volatility"] == pytest.approx(0.0, abs=1e-12)
    assert m["max_drawdown"] == 0.0 and m["var_95_1d"] == pytest.approx(-0.001)


def test_risk_metrics_vol_scales_with_sqrt_of_time():
    r = pd.Series([0.01, -0.01] * 50)
    assert risk_metrics(r)["annual_volatility"] == pytest.approx(r.std(ddof=1) * math.sqrt(252))


def test_risk_metrics_needs_data():
    with pytest.raises(ValueError):
        risk_metrics(pd.Series([0.01]))


def test_report_warns_on_concentration():
    idx = pd.date_range("2026-01-01", periods=30)
    prices = pd.DataFrame({"BIG": [100 + i for i in range(30)], "TINY": [10.0] * 30}, index=idx)
    text = risk_report({"BIG": 10, "TINY": 1}, prices)
    assert "BIG" in text and "Warning: BIG is over 50%" in text
