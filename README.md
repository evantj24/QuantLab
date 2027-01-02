# QuantLab
### A Quantitative Research and Backtesting Platform

QuantLab is a Python-based quantitative research platform designed to develop, test, and evaluate systematic trading strategies using historical market data.

The project explores quantitative finance concepts such as momentum, moving averages, portfolio construction, risk-adjusted returns, and backtesting. It provides an environment to experiment with investment strategies without risking real capital.

**Current Version:** V1.2  
**Language:** Python  
**Framework:** Streamlit

---

## Project Overview

QuantLab aims to make quantitative investment research more accessible by combining historical market data, strategy development, portfolio backtesting, and performance evaluation into one interactive application.

The platform has evolved through three development stages:

| Version | Main Development |
|---|---|
| V1 | Single-asset momentum strategy |
| V1.1 | Moving average crossover strategy |
| V1.2 | Multi-asset portfolio research and cryptocurrency support |

---

## Version History

### V1 — Momentum Strategy Backtester

The initial version established the foundation of QuantLab.

It focused on developing and testing a basic systematic momentum strategy using historical stock market data.

**Features:**
- Historical price data retrieval using Yahoo Finance (`yfinance`).
- 90-day momentum strategy.
- Generation of trading signals based on historical price movements.
- Basic backtesting engine.
- Buy-and-hold benchmark comparison.
- Calculation of investment performance metrics.

**Performance metrics:**
- Total Return
- Compound Annual Growth Rate (CAGR)
- Annualised Volatility
- Sharpe Ratio
- Maximum Drawdown

**Objective:** Establish the core infrastructure for retrieving market data, generating trading signals, simulating trades, and evaluating strategy performance.

### V1.1 — Expanded Strategy Research

V1.1 expanded the original backtesting engine by introducing a second trading strategy and making the research process more flexible.

**New features:**
- Moving Average Crossover strategy.
- Configurable short-term and long-term moving average windows.
- Strategy selection through the Streamlit interface.
- Improved backtesting functionality.
- Enhanced performance comparison against a benchmark.
- More detailed trading data, including signals, positions, and trades.

**Supported strategies:**

**1. Momentum Strategy**

Generates trading signals based on the asset's historical percentage price change over a specified lookback period.

**2. Moving Average Crossover**

Uses the relationship between short-term and long-term moving averages to identify potential market trends.

A bullish signal occurs when the short-term moving average crosses above the long-term moving average. A bearish signal occurs when it crosses below.

**Objective:** Expand QuantLab from a single-strategy backtester into a more flexible environment for comparing systematic trading strategies.

### V1.2 — Multi-Asset Portfolio Research

V1.2 represents a major expansion of QuantLab, moving beyond individual asset research towards portfolio-level quantitative analysis.

It introduces multi-asset portfolio backtesting and cryptocurrency support.

**New features:**
- Multi-asset portfolio research mode.
- Support for cryptocurrency market data through Yahoo Finance.
- Ability to research stocks and cryptocurrencies.
- Cross-sectional momentum ranking across multiple assets.
- Selection of the highest-ranked assets.
- Equal-weight portfolio allocation.
- Periodic portfolio rebalancing.
- Portfolio turnover tracking.
- Transaction cost modelling.
- Portfolio benchmark comparison.
- Daily calendar alignment for assets with different trading schedules.

**Portfolio construction**

The multi-asset strategy ranks eligible assets according to their historical momentum.

The portfolio then allocates capital across the selected assets using equal weights. At each scheduled rebalance, the portfolio adjusts its holdings according to the updated rankings.

When no assets qualify, the strategy can hold cash rather than forcing an investment.

**Supported asset examples:**
- Equities: AAPL, MSFT, NVDA
- Cryptocurrencies: BTC-USD, ETH-USD

**Objective:** Develop QuantLab into a platform capable of researching investment strategies across multiple asset classes and evaluating the effects of portfolio construction, rebalancing, and transaction costs.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Financial data manipulation and analysis |
| NumPy | Numerical calculations |
| yfinance | Historical market data retrieval |
| Streamlit | Interactive research interface |
| Plotly | Interactive financial charts |
| pytest | Automated testing |

---

## Project Structure

```text
QuantLab/
│
├── app.py
│
├── quantlab/
│   ├── __init__.py
│   ├── market_data.py
│   ├── strategies.py
│   ├── backtester.py
│   └── metrics.py
│
├── tests/
│   └── test_backtester.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

**Core modules:**

- `app.py` — Streamlit application and user interface.
- `market_data.py` — Retrieves and processes historical market prices.
- `strategies.py` — Generates trading signals and portfolio weights.
- `backtester.py` — Simulates strategy performance using historical data.
- `metrics.py` — Calculates investment performance and risk metrics.
- `tests/` — Contains automated tests for the platform.

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/evantj24/quantlab.git
cd quantlab
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run QuantLab

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Testing

QuantLab uses `pytest` for automated testing.

Run the test suite with:

```bash
python -m pytest -v
```

Tests are used to check the behaviour of the backtesting engine and help prevent regressions as new functionality is introduced.

---

## Key Quantitative Finance Concepts

QuantLab incorporates several foundational concepts in quantitative research:

- **Momentum:** Evaluating assets based on their historical price performance.
- **Moving Average Crossover:** Identifying trends through moving average relationships.
- **Backtesting:** Simulating investment strategies using historical market data.
- **Portfolio Construction:** Allocating capital across multiple assets.
- **Rebalancing:** Adjusting portfolio holdings to maintain target allocations.
- **Transaction Costs:** Modelling the costs associated with portfolio trading.
- **Risk-Adjusted Performance:** Evaluating returns relative to the risk taken.

---

## Limitations

QuantLab is an educational and quantitative research project, not a live trading platform.

Current limitations include:

- Historical data is sourced from Yahoo Finance and may contain gaps or inaccuracies.
- Backtests use historical daily price data.
- Transaction costs are simplified and do not fully represent real-world execution costs.
- The platform does not account for every real-world trading constraint, including market impact, liquidity, slippage, or taxes.
- Stock and cryptocurrency prices are assumed to be denominated in USD.
- Historical performance does not guarantee future results.

---

## Future Development

Potential future improvements include:

- Additional quantitative strategies, including mean reversion.
- Portfolio optimisation and risk allocation.
- More sophisticated risk management.
- Volatility-based position sizing.
- Additional performance and risk analytics.
- More advanced transaction cost and slippage modelling.
- Expanded asset coverage.
- More comprehensive automated testing.

---

## Disclaimer

QuantLab is an independent educational and research project developed to explore quantitative finance, financial data analysis, and systematic investment strategies.

It is not financial advice and should not be used as the sole basis for investment decisions. Backtested results are hypothetical and do not represent guaranteed future performance.
