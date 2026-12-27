import pandas as pd
import plotly.express as px
import streamlit as st

from quantlab.market_data import get_close_prices
from quantlab.backtester import run_momentum_backtest
from quantlab.metrics import calculate_metrics

# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Quantlab",
    page_icon="📈",
    layout="wide"
)

st.title("Quantlab")
st.caption(
    "A quantitiative research and backtesting platform"
)

# --------------------------------------------------
# MARKET DATA CACHING
# --------------------------------------------------

@st.cache_data(ttl=3600)
def load_prices(ticker, period):
    return get_close_prices(ticker, period)

# --------------------------------------------------
# USER INPUTS
# --------------------------------------------------

with st.sidebar:
    
    st.header("Backtest Settings")
    
    asset_ticker = st.text_input(
        "Stock ticker",
        value="AAPL"
    ).strip().upper()
    
    benchmark_ticker = st.text_input(
        "Benchmark ticker",
        value="SPY"
    ).strip().upper()
    
    period = st.selectbox(
        "Historical period",
        ["1y", "2y","5y","10y"],
        index=2
    )
    
    lookback_days = st.slider(
        "Momentum lookback(trading days)",
        min_value = 20,
        max_value = 200,
        value = 90,
        step = 10
    )
    
    initial_capital = st.number_input(
        "Initial capital ($)",
        min_value = 1000.0,
        value=100000.0,
        step=5000.0
    )
    
    transaction_cost_percent = st.number_input(
        "Transaction cost per trade (%)",
        min_value = 0.0,
        max_value = 2.0,
        value=0.1,
        step=0.05
    )
    
# --------------------------------------------------
# VALIDATE USER INPUT
# --------------------------------------------------

if not asset_ticker:
    st.error("Please enter a stock ticker.")
    st.stop()

# --------------------------------------------------
# RETRIEVE MARKET DATA
# --------------------------------------------------

try:
    
    with st.spinner("Retrieving market data..."):
        
        asset_prices = load_prices(
            asset_ticker,
            period
        )
        
        benchmark_prices = load_prices(
            benchmark_ticker,
            period
        )
        
        if asset_ticker == benchmark_ticker:

            prices = asset_prices.rename(asset_ticker).to_frame()
        else:

            prices = pd.concat(
                [
                    asset_prices.rename(asset_ticker),
                    benchmark_prices.rename(benchmark_ticker)
                ],
                axis=1
            )

        prices = prices.dropna()
        
except Exception as error:
    
    st.error(f"Unable to retrieve market data: {error}")
    st.info("Check your stock ticker and try again.")
    st.stop()
    
    
# --------------------------------------------------
# RUN BACKTEST
# --------------------------------------------------
try:
    
    results= run_momentum_backtest(
        prices=prices,
        asset_ticker=asset_ticker,
        benchmark_ticker = benchmark_ticker,
        lookback_days=lookback_days,
        initial_capital=initial_capital,
        transaction_cost=transaction_cost_percent / 100
    )

except(ValueError, KeyError) as error:
    
    st.error(f"Unable to run backtest: {error}")
    st.stop()
    

# --------------------------------------------------
# CALCULATE PERFORMANCE METRICS
# --------------------------------------------------

strategy_metrics = calculate_metrics(
    daily_returns = results["strategy_return"],
    equity_curve=results["strategy_equity"],
    initial_capital=initial_capital
)

benchmark_metrics = calculate_metrics(
    daily_returns=results["benchmark_return"],
    equity_curve=results["benchmark_equity"],
    initial_capital=initial_capital
)

# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

st.subheader("Market Overview")

price_chart = px.line(
    prices,
    x=prices.index,
    y=list(prices.columns),
    labels={
        "x": "Date",
        "value": "Adjusted price ($)",
        "variable": "Asset"
    },
    title="Historical Adjusted Closing Prices"
)

st.plotly_chart(
    price_chart,
    use_container_width = True
)

# --------------------------------------------------
# STRATEGY PERFORMANCE
# --------------------------------------------------

st.subheader("Momentum Strategy Performance")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Return",
    f"{strategy_metrics['total_return']:.2%}"
)

col2.metric(
    "Annualised Return",
    f"{strategy_metrics['cagr']:.2%}"
)

col3.metric(
    "Annualised Volatility",
    f"{strategy_metrics['volatility']:.2%}"
)

sharpe = strategy_metrics["sharpe_ratio"]

col4.metric(
    "Sharpe Ratio",
    "N/A" if pd.isna(sharpe) else f"{sharpe:.2f}"
)

col5.metric(
    "Maximum Drawdown",
    f"{strategy_metrics['max_drawdown']:.2%}"
)

# --------------------------------------------------
# BENCHMARK COMPARISON
# --------------------------------------------------

st.subheader("Strategy vs Benchmark")

st.write(
    f"Comparing our momentum strategy against "
    f"buy-and-hold {benchmark_ticker}."
)

chart_data = results[
    ["strategy_equity", "benchmark_equity"]
].rename(
    columns={
        "strategy_equity": "Momentum Strategy",
        "benchmark_equity": f"{benchmark_ticker} Buy & Hold"
    }
)

chart_data.index.name = "Date"

fig = px.line(
    chart_data,
    x=chart_data.index,
    y=list(chart_data.columns),
    labels={
        "x": "Date",
        "value": "Portfolio Value ($)",
        "variable": "Portfolio"
    }
)

fig.update_layout(
    legend_title_text="",
    hovermode="x unified"
)

st.plotly_chart(
    fig,
    use_container_width=True
)   

# --------------------------------------------------
# BENCHMARK METRICS
# --------------------------------------------------

st.subheader("Benchmark Performance")

benchmark_col1, benchmark_col2, benchmark_col3 = st.columns(3)

benchmark_col1.metric(
    "Total Return",
    f"{benchmark_metrics['total_return']:.2%}"
)

benchmark_col2.metric(
    "Annualised Return",
    f"{benchmark_metrics['cagr']:.2%}"
)

benchmark_col3.metric(
    "Sharpe Ratio",
    (
        "N/A"
        if pd.isna(benchmark_metrics["sharpe_ratio"])
        else f"{benchmark_metrics['sharpe_ratio']:.2f}"
    )
)

# --------------------------------------------------
# RECENT TRADING DATA
# --------------------------------------------------

st.subheader("Recent Strategy Data")

display_columns = [
    "asset_price",
    "momentum",
    "signal",
    "position",
    "strategy_return",
    "strategy_equity"
]

st.dataframe(
    results[display_columns].tail(10),
    use_container_width=True
)

# --------------------------------------------------
# STRATEGY EXPLANATION
# --------------------------------------------------

st.subheader("How the Strategy Works")

st.write(
    f"""
    This strategy uses a {lookback_days}-day momentum signal.

    If the historical momentum is positive, the strategy
    holds the selected stock.

    If momentum is zero or negative, the strategy holds cash.

    Positions are based on the previous trading day's signal
    to avoid look-ahead bias.

    Transaction costs are included in the simulation.
    """
)

st.caption(
    "Educational research simulation only. "
    "Historical results do not guarantee future performance."
)
