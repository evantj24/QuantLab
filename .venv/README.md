# QuantLab

A quantitative research and trading strategy
backtesting platform built using Python.

## Features

- Historical stock market data exploration
- Time-series momentum strategy
- Historical backtesting
- Transaction cost modelling
- Portfolio performance analytics
- Benchmark comparison

## Strategy Methodology

QuantLab uses a 90-day time-series momentum strategy.

The strategy holds an asset when its previous
90-trading-day return is positive.

Otherwise, it holds cash.

## Performance Metrics

- Total return
- Annualised return
- Annualised volatility
- Sharpe ratio
- Maximum drawdown

## Technology Stack

- Python
- pandas
- NumPy
- yfinance
- Plotly
- Streamlit

## Limitations

- Daily historical data
- Long-only or cash positions
- Simplified transaction cost assumptions
- No real order execution
- Historical performance does not
  guarantee future results

## Run Locally

Install dependencies:

pip install -r requirements.txt

Run the application:

streamlit run app.py