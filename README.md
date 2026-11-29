# Stock Portfolio Manager

This is a Python-based command-line tool that allows you to manage a stock portfolio. You can add, remove, and view stocks, calculate the portfolio's current value, and analyze by plotting its graph seeing the performance over time.

## Features

- **Add Stocks**: Add stocks to your portfolio by specifying the ticker symbol and the number of shares.
- **Remove Stocks**: Remove a specified number of shares of a stock from your portfolio.
- **View Portfolio**: Display the list of stocks in your portfolio along with the number of shares you own.
- **Calculate Portfolio Worth**: Calculate and display the current total value of your portfolio.
- **Analyze Portfolio Gains**: Compare the value of your portfolio on a specific date to its current value to see your gains.
- **Portfolio Risk Report** (`portfolio_risk`: try "portfolio risk" or "how risky is it"): allocation by market value, concentration (HHI and effective number of holdings), annualised volatility, Sharpe ratio, max drawdown and 1-day 95% historical VaR over the last year, with a warning when one holding is over 50%. The maths lives in `analytics.py` as pure functions, covered by tests that need no network.
- **Plot Stock Charts**: Generate and display a candlestick chart for any stock in your portfolio over a specified time period.

### Prerequisites

- Python 3.7 or higher
- `yfinance` library
- `matplotlib` library
- `mplfinance` library
- `pandas` library

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```
