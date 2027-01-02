import pandas as pd

from quantlab.strategies import (
    generate_momentum_signal,
    generate_multi_asset_momentum_weights
)

def run_backtest(
    prices: pd.DataFrame,
    asset_ticker: str,
    benchmark_ticker: str,
    signals: pd.Series,
    initial_capital: float = 100000.0,
    transaction_cost: float = 0.001
) -> pd.DataFrame:

    # Check that the selected assets exist.
    if asset_ticker not in prices.columns:
        raise ValueError("Asset ticker not found.")

    if benchmark_ticker not in prices.columns:
        raise ValueError("Benchmark ticker not found.")

    # Ensure that the price DataFrame has unique columns.
    if not prices.columns.is_unique:
        raise ValueError(
            "Price DataFrame contains duplicate columns."
        )

    # Validate initial capital and transaction costs.
    if initial_capital <= 0:
        raise ValueError(
            "Initial capital must be positive."
        )

    if not 0 <= transaction_cost < 1:
        raise ValueError(
            "Invalid transaction cost."
        )

    # Select the necessary price columns.
    # If both tickers are identical, select the column only once.
    if asset_ticker == benchmark_ticker:
        data = prices[
            [asset_ticker]
        ].copy()

    else:
        data = prices[
            [asset_ticker, benchmark_ticker]
        ].copy()

    # Remove dates with missing prices.
    data = data.dropna().copy()

    # Calculate daily asset returns.
    data["asset_return"] = (
        data[asset_ticker].pct_change()
    )

    # Calculate benchmark returns.
    # When both tickers are identical, use the same returns.
    if asset_ticker == benchmark_ticker:

        data["benchmark_return"] = (
            data["asset_return"]
        )

    else:

        data["benchmark_return"] = (
            data[benchmark_ticker].pct_change()
        )

    # Align trading signals with market data.
    data["signal"] = signals.reindex(data.index)

    # Remove observations without sufficient information.
    data = data.dropna(
        subset=[
            "signal",
            "asset_return",
            "benchmark_return"
        ]
    ).copy()

    if data.empty:
        raise ValueError(
            "Not enough data to run the backtest."
        )

    # Check that signals are either 0 or 1.
    if not data["signal"].isin([0, 1]).all():
        raise ValueError(
            "Trading signals must contain only 0 or 1."
        )

    # Apply trading signals one trading day later.
    data["position"] = (
        data["signal"].shift(1).fillna(0).astype(int)
    )

    # Calculate the number of position changes.
    data["trades"] = (
        data["position"].diff().abs()
    )

    # Account for an initial entry, if applicable.
    data.loc[data.index[0], "trades"] = abs(
        data["position"].iloc[0]
    )

    # Calculate daily strategy returns after costs.
    data["strategy_return"] = (
        data["position"] * data["asset_return"]
        - data["trades"] * transaction_cost
    )

    # Calculate strategy portfolio value.
    data["strategy_equity"] = (
        initial_capital
        * (1 + data["strategy_return"]).cumprod()
    )

    # Calculate benchmark portfolio value.
    data["benchmark_equity"] = (
        initial_capital
        * (1 + data["benchmark_return"]).cumprod()
    )

    return data


def run_momentum_backtest(
    prices: pd.DataFrame,
    asset_ticker: str,
    benchmark_ticker: str,
    lookback_days: int = 90,
    initial_capital: float = 100000.0,
    transaction_cost: float = 0.001
) -> pd.DataFrame:

    # Check that the asset exists.
    if asset_ticker not in prices.columns:
        raise ValueError("Asset ticker not found.")

    # Generate momentum signals.
    signals = generate_momentum_signal(
        prices[asset_ticker],
        lookback_days
    )

    # Run the generic backtesting engine.
    results = run_backtest(
        prices=prices,
        asset_ticker=asset_ticker,
        benchmark_ticker=benchmark_ticker,
        signals=signals,
        initial_capital=initial_capital,
        transaction_cost=transaction_cost
    )

    # Preserve the momentum column for analysis.
    results["momentum"] = (
        prices[asset_ticker]
        .pct_change(periods=lookback_days)
        .reindex(results.index)
    )

    return results

def run_multi_asset_backtest(
    asset_prices: pd.DataFrame,
    benchmark_prices: pd.Series,
    lookback_days: int = 90,
    top_n: int = 3,
    rebalance_days: int = 30,
    initial_capital: float = 100000.0,
    transaction_cost: float = 0.001
) -> pd.DataFrame:
    
    # Validate the asset rice DataFrame.
    if asset_prices.empty:
        raise ValueError("Asset prices are empty.")
    
    if not asset_prices.columns.is_unique:
        raise ValueError(
            "Asset price columns must be unique."
        )
    
    if benchmark_prices.empty:
        raise ValueError("Benchmark prices are empty.")
    
    if initial_capital <= 0:
        raise ValueError(
            "Initial capital must be positive."
        )

    if not 0 <= transaction_cost < 1:
        raise ValueError(
            "Invalid transaction cost."
        )
        
    # Store the asset ticker names.
    asset_tickers = list(asset_prices.columns)

    # Give the benchmark a separate internal column name.
    benchmark_column = "__benchmark_price__"

    # Prevent a naming conflict.
    if benchmark_column in asset_prices.columns:
        raise ValueError(
            "Asset ticker conflicts with benchmark column."
        )
        
    # Combine asset and benchmark prices.
    combined_prices = pd.concat(
        [
            asset_prices,
            benchmark_prices.rename(benchmark_column)
        ],
        axis=1
    ).sort_index()
    
    # Align everything to a continuous daily calendar.
    daily_calendar = pd.date_range(
        start=combined_prices.index.min(),
        end=combined_prices.index.max(),
        freq="D"
    )
    
    # Remove dates without complete historical prices.
    combined_prices = combined_prices.dropna()
    
    if combined_prices.empty:
        raise ValueError(
            "No commmon market data is available."
        )
    
    # Seperate asset prices and benchmark prices.
    asset_prices = combined_prices[asset_tickers]
    
    benchmark_prices = combined_prices[benchmark_column]
    
    # Calculate daily returns returns for each asset.
    asset_returns = asset_prices.pct_change(
        fill_method=None
    ).fillna(0.0)
    
    # Calculate benchmark daily returns.
    benchmark_returns = benchmark_prices.pct_change(
        fill_method=None
    ).fillna(0.0)
    
    # Generate target portfolio weights.
    target_weights = generate_multi_asset_momentum_weights(
        prices=asset_prices,
        lookback_days=lookback_days,
        top_n=top_n,
        rebalance_days=rebalance_days
    )
    
    # Apply weights one day later.
    positions = target_weights.shift(1).fillna(0.0)
    
    # Calculate portfolio turnover.
    turnover = positions.diff().abs().sum(axis=1)
    
    # Account for initial investment.
    turnover.iloc[0] = positions.iloc[0].abs().sum()
    
    # Calculate gross portfolio returns.
    gross_returns = (
        positions * asset_returns
    ).sum(axis=1)
    
    # Calculate transaction costs.
    transaction_costs = (
        turnover * transaction_cost
    )
    
    # Calculate net portfolio returns.
    strategy_returns = (
        gross_returns - transaction_costs
    )
    
    # Calculate strategy portfolio value.
    strategy_equity = (
        initial_capital * (1 + strategy_returns).cumprod()
    )
    
    # Calculate buy-and-hold benchmark value.
    benchmark_equity = (
        initial_capital * (1 + benchmark_returns).cumprod()
    )
    
    # Create the results DataFrame.
    results = pd.DataFrame(
        index=asset_prices.index
    )
    
    results["strategy_gross_return"] = gross_returns

    results["turnover"] = turnover

    results["transaction_cost"] = transaction_costs

    results["strategy_return"] = strategy_returns

    results["benchmark_return"] = benchmark_returns

    results["strategy_equity"] = strategy_equity

    results["benchmark_equity"] = benchmark_equity

    # Store the actual daily portfolio weights.
    for ticker in asset_tickers:
        
        results[f"weight_{ticker}"] = positions[ticker]
        
    return results