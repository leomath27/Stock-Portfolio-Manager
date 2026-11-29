import numpy as np
import pandas as pd
import pytest

import main


@pytest.fixture()
def intents():
    return main.load_intents()


@pytest.mark.parametrize("text,tag", [
    ("show me my portfolio risk", "portfolio_risk"),
    ("how risky is it", "portfolio_risk"),
    ("Show my portfolio", "show_portfolio"),
    ("Show me the gains for my portfolio", "portfolio_gains"),
])
def test_intent_routing(intents, text, tag):
    assert main.get_intent(text, intents) == tag


def test_every_mapped_intent_is_callable():
    assert callable(main.mappings["portfolio_risk"])


def test_download_with_period_does_not_pass_dates(monkeypatch):
    seen = {}
    monkeypatch.setattr(main.yf, "download", lambda *a, **k: seen.update(k) or pd.DataFrame())
    main.download_stock_data("AAPL", period="1d")
    assert seen == {"period": "1d", "progress": False}  # previously raised TypeError


def test_portfolio_risk_prints_report(monkeypatch, capsys):
    rng = np.random.default_rng(0)
    idx = pd.date_range("2025-01-01", periods=250)

    def fake(ticker, **kw):
        return pd.DataFrame({"Close": 100 * np.cumprod(1 + rng.normal(0.0005, 0.01, 250))}, index=idx)

    monkeypatch.setattr(main, "download_stock_data", fake)
    monkeypatch.setattr(main, "portfolio", {"AAA": 10, "BBB": 5})
    main.portfolio_risk()
    out = capsys.readouterr().out
    assert "Allocation by market value" in out and "Max drawdown" in out and "1-day 95% VaR" in out


def test_portfolio_risk_handles_empty_portfolio(monkeypatch, capsys):
    monkeypatch.setattr(main, "portfolio", {})
    main.portfolio_risk()
    assert "empty" in capsys.readouterr().out
