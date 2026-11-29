"""Portfolio analytics: pure functions over prices, so they are testable without any network access."""
from __future__ import annotations

import math

import pandas as pd

TRADING_DAYS = 252


def allocation(shares: dict[str, float], prices: dict[str, float]) -> dict[str, float]:
    """Weight of each holding by current market value (weights sum to 1)."""
    values = {t: shares[t] * prices[t] for t in shares}
    total = sum(values.values())
    if total <= 0:
        raise ValueError("portfolio has no value")
    return {t: v / total for t, v in values.items()}


def concentration(weights: dict[str, float]) -> dict[str, float]:
    """Herfindahl-Hirschman index and the 'effective number of holdings' it implies.

    Ten equal holdings give HHI 0.10 and 10 effective holdings; one holding gives HHI 1.0 and 1.
    """
    hhi = sum(w * w for w in weights.values())
    return {"hhi": hhi, "effective_holdings": 1.0 / hhi}


def portfolio_returns(prices: pd.DataFrame, shares: dict[str, float]) -> pd.Series:
    """Daily returns of the buy-and-hold portfolio (current share counts held through the window)."""
    value = sum(prices[t] * n for t, n in shares.items())
    return value.pct_change().dropna()


def max_drawdown(returns: pd.Series) -> float:
    """Worst peak-to-trough fall of cumulative growth, as a negative fraction (0.0 if never down)."""
    growth = (1 + returns).cumprod()
    return float((growth / growth.cummax() - 1).min())


def risk_metrics(returns: pd.Series, risk_free_annual: float = 0.0) -> dict[str, float]:
    """Annualised volatility, Sharpe ratio, max drawdown and 1-day 95% historical VaR."""
    if len(returns) < 2:
        raise ValueError("need at least two daily returns")
    vol = float(returns.std(ddof=1) * math.sqrt(TRADING_DAYS))
    excess = float(returns.mean() * TRADING_DAYS - risk_free_annual)
    return {
        "annual_volatility": vol,
        "sharpe": excess / vol if vol > 0 else float("nan"),
        "max_drawdown": max_drawdown(returns),
        "var_95_1d": float(-returns.quantile(0.05)),  # loss not exceeded on 95% of days
    }


def risk_report(shares: dict[str, float], prices: pd.DataFrame) -> str:
    """Human-readable summary used by the CLI."""
    last = {t: float(prices[t].iloc[-1]) for t in shares}
    w = allocation(shares, last)
    c = concentration(w)
    m = risk_metrics(portfolio_returns(prices, shares))
    lines = ["Allocation by market value:"]
    lines += [f"  {t:<8}{w[t] * 100:6.1f}%" for t in sorted(w, key=w.get, reverse=True)]
    lines += [
        f"Concentration: HHI {c['hhi']:.2f} (~{c['effective_holdings']:.1f} effective holdings)",
        f"Annualised volatility: {m['annual_volatility'] * 100:.1f}%",
        f"Sharpe ratio (rf 0%): {m['sharpe']:.2f}",
        f"Max drawdown over the window: {m['max_drawdown'] * 100:.1f}%",
        f"1-day 95% VaR: {m['var_95_1d'] * 100:.2f}% of portfolio value",
    ]
    if max(w.values()) > 0.5:
        top = max(w, key=w.get)
        lines.append(f"Warning: {top} is over 50% of the portfolio.")
    return "\n".join(lines)
