import pandas as pd
import plotly.express as px
import streamlit as st

from quantlab.market_data import get_close_prices_for_tickers

from quantlab.strategies import (
    generate_momentum_signal,
    generate_moving_average_signal
)

from quantlab.backtester import (
    run_backtest,
    run_multi_asset_backtest
)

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
# HELPER FUNCTIONS
# --------------------------------------------------

def parse_tickers(ticker_text: str) -> list[str]:
    
    # Split tickers using commas or new lines.
    tickers = ticker_text.replace(
        "\n",
        ","
    ).split(",")
    
    # Clean each ticker.
    cleaned_tickers = [
        ticker.strip().upper()
        for ticker in tickers
        if ticker.strip()
    ]
    
    # Remove duplicates.
    return list(
        dict.fromkeys(cleaned_tickers)
    )
# --------------------------------------------------
# MARKET DATA CACHING
# --------------------------------------------------

@st.cache_data(ttl=3600)
def load_market_prices(ticker, period):
    return get_close_prices_for_tickers(list(ticker), period)

# --------------------------------------------------
# USER INPUTS
# --------------------------------------------------

with st.sidebar:
    
    st.header("Backtest Settings")
    
    research_mode = st.radio(
        "Research mode",
        [
            "Single-Asset Research",
            "Multi-Asset Portfolio"
        ]
    )
    
    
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
    
    # --------------------------------------------------
    # SINGLE-ASSET SETTINGS
    # --------------------------------------------------
    
    if research_mode == "Single-Asset Research":
        
        st.header("Asset Settings")
        
        asset_ticker = st.text_input(
            "Asset ticker",
            value="AAPL"
        ).strip().upper()
        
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

    # --------------------------------------------------
    # MULTI-ASSET SETTINGS
    # --------------------------------------------------

    else:
        st.header("Portfolio Assets")
        
        asset_tickers_text = st.text_area(
            "Enter asset tickers",
            value="AAPL, MSFT, NVDA, BTC-USD, ETH-USD",
            height=100
        )
        
        st.caption(
            "Separate tickers with commas. "
            "For example: AAPL, BTC-USD, ETH-USD."
        )
        
        st.header("Strategy Settings")

        lookback_days = st.slider(
            "Momentum lookback (days)",
            min_value=20,
            max_value=200,
            value=90,
            step=10
        )

        top_n = st.number_input(
            "Number of assets to hold",
            min_value=1,
            max_value=10,
            value=3,
            step=1
        )

        rebalance_days = st.slider(
            "Rebalancing frequency (calendar days)",
            min_value=7,
            max_value=90,
            value=30,
            step=1
        )

    st.divider()

    # --------------------------------------------------
    # PORTFOLIO SETTINGS
    # --------------------------------------------------
    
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

if not benchmark_ticker:
    
    st.error("Please enter a benchmark ticker.")
    
    st.stop()
    
if research_mode == "Single-Asset Research":
    
    if not asset_ticker:
        
        st.error("Please enter an asset ticker.")
        
        st.stop()
        
    asset_tickers = [asset_ticker]
    
else:
    
    asset_tickers = parse_tickers(
        asset_tickers_text
    )
    
    if not asset_tickers:
        
        st.error(
            "Please enter at least one asset ticker."
        )
        
        st.stop()
        
    if top_n > len(asset_tickers):
        
        st.error(
            "Number of assets to hold cannot exceed "
        "the number of selected assets."
        )
        
        st.stop()
        

# --------------------------------------------------
# RETRIEVE MARKET DATA
# --------------------------------------------------

try:
    
    # Download each unique asset only once.
    all_tickers = tuple(
        dict.fromkeys(
            asset_tickers + [benchmark_ticker]
        )
    )

    with st.spinner("Retrieving market data..."):

        market_prices = load_market_prices(
            all_tickers,
            period
        )
        
except Exception as error:
    st.error(f"Unable to retrieve market data: {error}")
    
    st.info(
        "Check your tickers and internet connection."
    )
    
    st.stop()
    
# --------------------------------------------------
# RUN SINGLE-ASSET RESEARCH
# --------------------------------------------------

if research_mode == "Single-Asset Research":
    
    try: 
        
        # Generate momentum signals.
        
        if strategy_name == "Momentum":
            
            signals = generate_momentum_signal(
                prices=market_prices[asset_ticker],
                lookback_days=lookback_days
            )
            
            strategy_description = (
                f"A {lookback_days}-day momentum strategy."
            )
            
        else:
            signals = generate_moving_average_signal(
                prices=market_prices[asset_ticker],
                short_window=short_window,
                long_window=long_window
            )
            
            strategy_description = (
                f"A moving-average crossover strategy "
                f"using {short_window}-day and "
                f"{long_window}-day averages."
            )
            
        # Run the backtest.
        results = run_backtest(
            prices = market_prices,
            asset_ticker=asset_ticker,
            benchmark_ticker=benchmark_ticker,
            signals=signals,
            initial_capital=initial_capital,
            transaction_cost=transaction_cost_percent / 100
        )
        
        strategy_label = strategy_name
        
    except (ValueError, KeyError) as error:
        
        st.error(
            f"Unable to run single-asset research: {error}"
        )
        
        st.stop()

# --------------------------------------------------
# RUN MULTI-ASSET RESEARCH
# --------------------------------------------------

else:
    
    try:
        
        # Select the asset price columns.
        asset_prices = market_prices[asset_tickers]
        
        # Retrieve the benchmark price series.
        benchmark_prices = market_prices[benchmark_ticker]
        
        # Run the multi-asset portfolio backtest.
        results = run_multi_asset_backtest(
            asset_prices=asset_prices,
            benchmark_prices=benchmark_prices,
            lookback_days=lookback_days,
            top_n=top_n,
            rebalance_days=rebalance_days,
            initial_capital=initial_capital,
            transaction_cost=transaction_cost_percent / 100
        )
        
        strategy_label = "Multi-Asset Momentum"

        strategy_description = (
            f"A cross-sectional momentum strategy that "
            f"selects the top {top_n} assets with positive "
            f"{lookback_days}-day momentum and rebalances "
            f"every {rebalance_days} calendar days."
        )
    except (ValueError, KeyError) as error:

            st.error(
                f"Unable to run portfolio research: {error}"
            )

            st.stop()
            
# --------------------------------------------------
# CALCULATE PERFORMANCE METRICS
# --------------------------------------------------

strategy_metrics = calculate_metrics(
    daily_returns=results["strategy_return"],
    equity_curve=results["strategy_equity"],
    initial_capital=initial_capital,
    periods_per_year=365
)

benchmark_metrics = calculate_metrics(
    daily_returns=results["benchmark_return"],
    equity_curve=results["benchmark_equity"],
    initial_capital=initial_capital,
    periods_per_year=365
)

# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.subheader("Market Overview")

if research_mode == "Single-Asset Research":
    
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
        
else:

    st.info(
        f"Portfolio containing {len(asset_tickers)} selected assets, "
        f"compared against {benchmark_ticker}."
    )

        
# --------------------------------------------------
# MARKET PERFORMANCE CHART
# --------------------------------------------------

st.subheader("Historical Merket Performance")

chart_tickers = list(
    dict.fromkeys(
        asset_tickers + [benchmark_ticker]
    )
)

selected_prices = market_prices[
    chart_tickers
]

# Normalise all prices to a starting value of 100.
normalised_prices = (
    selected_prices.div(
        selected_prices.iloc[0]
    ) * 100
)

price_chart = px.line(
    normalised_prices,
    x=normalised_prices.index,
    y=list(normalised_prices.columns),
    labels={
        "x": "Date",
        "value" : "Indexed value",
        "Variable": "Asset"
    },
    title= "Asset Performance (Starting Value = 100)"
)

st.plotly_chart(
    price_chart,
    use_container_width= True
)

# --------------------------------------------------
# STRATEGY PERFORMANCE
# --------------------------------------------------

st.subheader(f"{strategy_label} Performance")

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

performance_chart = px.line(
    chart_data,
    x=chart_data.index,
    y=list(chart_data.columns),
    labels={
        "x": "Date",
        "value": "Portfolio Value ($)",
        "variable": "Portfolio"
    }
)

performance_chart.update_layout(
    legend_title_text="",
    hovermode="x unified"
)

st.plotly_chart(
    performance_chart,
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
# MULTI-ASSET PORTFOLIO HOLDINGS
# --------------------------------------------------

if research_mode == "Multi-asset Portfolio":
    
    st.subheader("Current Portfolio Allocation")
    
    weight_columns = [
        f"weight_{ticker}"
        for ticker in asset_tickers
    ]
    
    latest_weights = (
        results[weight_columns].iloc[-1]
    )
    
    latest_weights = latest_weights[latest_weights>0]
    
    if latest_weights.empty:
        st.info(
            "The strategy is currently holding cash "
            "because no selected asset has positive momentum."
        )
    else:
        allocation = latest_weights.rename(
            "Portfolio Weight"
        ).to_frame()
        
        allocation.index = [
            column.replace("weight_", "")
            for column in allocation.index
        ]

        st.dataframe(
            allocation.style.format(
                "{:.2%}"
            ),
            use_container_width=True
        )

# --------------------------------------------------
# RECENT TRADING DATA
# --------------------------------------------------

st.subheader("Recent Strategy Data")

if research_mode == "Single-Asset Research":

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
            market_prices[asset_ticker]
            .pct_change(periods=lookback_days, fill_method=None)
            .reindex(results.index)
        )
        
        display_columns.insert(
            1,
            "momentum"
        )

else:

    weight_columns = [
        f"weight_{ticker}"
        for ticker in asset_tickers
    ]
    
    display_columns = [
        "strategy_return",
        "benchmark_return",
        "turnover",
        "transaction_cost",
        "strategy_equity",
        "benchmark_equity"
    ] + weight_columns

st.dataframe(
    results[display_columns].tail(20),
    use_container_width=True
)


# --------------------------------------------------
# STRATEGY EXPLANATION
# --------------------------------------------------

st.subheader("How the Strategy Works")

st.write(strategy_description)

if research_mode == "Multi-Asset Portfolio":

    st.write(
        """
        The strategy ranks all selected assets by their historical
        momentum.

        Only assets with positive momentum are eligible.

        The strongest selected assets receive equal portfolio weights.
        Assets are re-evaluated at each scheduled rebalance.

        Trading positions are applied one day after the signal
        is generated to avoid look-ahead bias.
        """
    )

else:

    st.write(
        """
        Trading positions are based on the previous trading
        day's signal to avoid look-ahead bias.
        """
    )

st.caption(
    "Educational research simulation only. "
    "Historical results do not guarantee future performance."
)

st.caption(
    "V1.2 uses daily calendar data and assumes all selected "
    "assets and benchmarks are denominated in USD. "
    "Do not mix AUD-denominated .AX stocks with USD assets yet."
)