import pandas as pd
import plotly.express as px
import streamlit as st

from quantlab.market_data import get_close_prices

from quantlab.strategies import (
    generate_momentum_signal,
    generate_moving_average_signal
)

from quantlab.backtester import run_backtest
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
    
    st.divider()
    
    st.header("Strategy Settings")
    
    strategy_name = st.selectbox(
        "Select strategy",
        [
            "Momentum",
            "Moving Average Crossover"
        ]
    )
    
    if strategy_name == "Momentum":
    
        lookback_days = st.slider(
            "Momentum lookback(trading days)",
            min_value = 20,
            max_value = 200,
            value = 90,
            step = 10
        )
    elif strategy_name == "Moving Average Crossover":
        
        short_window = st.slider(
            "Short Moving Average",
            min_value=5,
            max_value=100,
            value=20,
            key="short_ma"
    )

        long_window = st.slider(
            "Long Moving Average",
            min_value=20,
            max_value=300,
            value=50,
            key="long_ma"
        )

    st.divider()
    
    st.header("Portfolio Settings")
    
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
    
if not benchmark_ticker:
    st.error("Please enter a benchmark ticker.")
    st.stop()


# --------------------------------------------------
# RETRIEVE MARKET DATA
# --------------------------------------------------

try:

    with st.spinner("Retrieving market data..."):

        asset_prices = load_prices(
            asset_ticker,
            period
        ).rename(asset_ticker)

        # Check whether both tickers are identical.
        if asset_ticker == benchmark_ticker:

            # Only one price series is needed.
            prices = asset_prices.to_frame(
                name=asset_ticker
            )

        else:

            # Retrieve the benchmark separately.
            benchmark_prices = load_prices(
                benchmark_ticker,
                period
            ).rename(benchmark_ticker)

            # Combine both price series.
            prices = pd.concat(
                [
                    asset_prices,
                    benchmark_prices
                ],
                axis=1
            )

        prices = prices.dropna()

except Exception as error:

    st.error(
        f"Unable to retrieve market data: {error}"
    )

    st.info(
        "Check your stock tickers and internet connection."
    )

    st.stop()

# --------------------------------------------------
# GENERATE STRATEGY SIGNALS
# --------------------------------------------------

try:
    
    if strategy_name == "Momentum":
        
        signals = generate_momentum_signal(
            prices=prices[asset_ticker],
            lookback_days=lookback_days
        )
        
        strategy_description = (
            f"A {lookback_days}-day momentum trading strategy."
        )
    elif strategy_name == "Moving Average Crossover":
        
        signals = generate_moving_average_signal(
            prices=prices[asset_ticker],
            short_window=short_window,
            long_window=long_window
        )
        
        strategy_description = (
            f"A moving-average crossover strategy "
            f"using {short_window}-day and "
            f"{long_window}-day averages."
        )
        
except ValueError as error:
    
    st.error(
        f"Unable to generate trading signals: {error}"
    )
    
    st.stop()
    
        
# --------------------------------------------------
# RUN BACKTEST
# --------------------------------------------------
try:
    
    results= run_backtest(
        prices=prices,
        asset_ticker=asset_ticker,
        benchmark_ticker = benchmark_ticker,
        signals=signals,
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
# DASHBOARD HEADER
# --------------------------------------------------

st.subheader("Market Overview")

if asset_ticker == benchmark_ticker:

    st.info(
        "Same-ticker comparison: your strategy is being "
        "compared against buying and holding the same asset."
    )

else:

    st.info(
        f"Comparing {asset_ticker} against "
        f"{benchmark_ticker}."
    )

# --------------------------------------------------
# HISTORICAL PRICE CHART
# --------------------------------------------------

price_chart = px.line(
    prices,
    x=prices.index,
    y=[asset_ticker],
    labels={
        "x": "Date",
        "value": "Adjusted price ($)",
        "variable": "Asset"
    },
    title="{asset_ticker} Historical Price"
)

st.plotly_chart(
    price_chart,
    use_container_width = True
)

# --------------------------------------------------
# STRATEGY PERFORMANCE
# --------------------------------------------------

st.subheader(f"{strategy_name} Performance")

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
    f"Comparing our {strategy_name} against "
    f"buy-and-hold {benchmark_ticker}."
)

chart_data = results[
    ["strategy_equity", "benchmark_equity"]
].rename(
    columns={
        "strategy_equity": f"{strategy_name} Strategy",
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
# PERFORMANCE COMPARISON TABLE
# --------------------------------------------------

st.subheader("Performance Comparison")

comparison = pd.DataFrame(
    {
        strategy_name: strategy_metrics,
        f"{benchmark_ticker} Buy & Hold": benchmark_metrics
    }
)

st.dataframe(
    comparison.style.format("{:.2%}"),
    use_container_width=True
)

# --------------------------------------------------
# DRAWDOWN ANALYSIS
# --------------------------------------------------

st.subheader("Drawdown Analysis")

def calculate_drawdown(
    equity_curve: pd.Series,
    initial_capital: float
) -> pd.Series:
    
    # Include initial capital when calculating the running peak
    starting_value = pd.Series([initial_capital])
    
    equity_values = equity_curve.reset_index(drop=True)
    
    complete_equity = pd.concat(
        [starting_value, equity_values],
        ignore_index = True
    )
    
    running_peak = complete_equity.cummax()
    
    drawdown = (
        complete_equity / running_peak
    ) - 1
    
    # Remove the artificial starting observation.
    return pd.Series(
        drawdown.iloc[1:].to_numpy(),
        index=equity_curve.index,
        name="Drawdown"
    )
    
drawdown_data = pd.DataFrame(
    {
        strategy_name: calculate_drawdown(
            results["strategy_equity"],
            initial_capital
        ),

        f"{benchmark_ticker} Buy & Hold": calculate_drawdown(
            results["benchmark_equity"],
            initial_capital
        )
    }
)

drawdown_chart = px.area(
    drawdown_data,
    x=drawdown_data.index,
    y=list(drawdown_data.columns),
    labels={
        "x": "Date",
        "value": "Drawdown",
        "variable": "Portfolio"
    },
    title = "Portfolio Drawdowns"
)

drawdown_chart.update_layout(
    yaxis_tickformat=".0%",
    hovermode="x unified"
)

st.plotly_chart(
    drawdown_chart,
    use_container_width=True
)

# --------------------------------------------------
# RECENT TRADING DATA
# --------------------------------------------------

display_columns = [
    asset_ticker,
    "signal",
    "position",
    "trades",
    "asset_return",
    "strategy_return",
    "strategy_equity"
]

if strategy_name == "Momentum" : 
    
    results["momentum"] = (
        prices[asset_ticker]
        .pct_change(periods=lookback_days)
        .reindex(results.index)
    )
    
    display_columns.insert(
        1,
        "momentum"
    )
    
formatted_comparison = (
    comparison.style

    .format(
        "{:.2%}",
        subset=pd.IndexSlice[
            [
                "total_return",
                "cagr",
                "volatility",
                "max_drawdown"
            ],
            :
        ]
    )

    .format(
        "{:.2f}",
        subset=pd.IndexSlice[
            ["sharpe_ratio"],
            :
        ]
    )
)

st.dataframe(
    formatted_comparison,
    use_container_width=True
)
# --------------------------------------------------
# STRATEGY EXPLANATION
# --------------------------------------------------

st.subheader("How the Strategy Works")

st.write(strategy_description)

st.write(
    """
    Trading positions are based on the previous trading
    day's signal to avoid look-ahead bias.

    Transaction costs are included in the simulation.
    The benchmark assumes a buy-and-hold investment.
    """
)

st.caption(
    "Educational research simulation only. "
    "Historical results do not guarantee future performance."
)