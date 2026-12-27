import pandas as pd

def run_momentum_backtest(
    prices: pd.DataFrame,
    asset_ticker: str,
    benchmark_ticker: str,
    lookback_days: int = 90,
    initial_capital: float = 100000.0,
    transaction_cost: float = 0.001
) -> pd.DataFrame:
    
    # Check that the selected assets exist.
    if asset_ticker not in prices.columns:
        raise ValueError("Asset ticker not found.")

    if benchmark_ticker not in prices.columns:
        raise ValueError("Benchmark ticker not found.")

    if asset_ticker == benchmark_ticker:
        raise ValueError("Asset and benchmark must differ.")

    if lookback_days <= 0:
        raise ValueError("Lookback period must be positive.")

    if initial_capital <= 0:
        raise ValueError("Initial capital must be positive.")

    if not 0 <= transaction_cost < 1:
        raise ValueError("Invalid transaction cost.")
    
    # Select the two price series and align their dates.
    
    data = prices[[asset_ticker, benchmark_ticker]].dropna().copy()
    
    # Calculate daily returns.
    data["asset_return"] = data[asset_ticker].pct_change()
    
    data["benchmark_return"] = data[benchmark_ticker].pct_change()
    
    # Calculate historical momentum.
    data["momentum"] = (
        data[asset_ticker].pct_change(periods=lookback_days)
    )
    
    # Generate trading signals.
    data["signal"] = (data["momentum"] > 0).astype(int)
    
    # Apply the signal one trading day later.
    data["position"] = data["signal"].shift(1).fillna(0)
    
    # Remove obeservations without sufficient historical information.
    data = data.dropna(
        subset=[
            "asset_return",
            "benchmark_return",
            "momentum"
        ]
    ).copy()
    
    if data.empty:
        raise ValueError("Not enough data to run the backtest.")
    
    # Calculate how much the portfolio position changes.
    data["trades"] = data["position"].diff().abs()
    
    # Charge an entry cost if the simulation starts invested.
    data.loc[data.index[0],"trades"] = abs(
        data["position"].iloc[0]
    )
    
    # Calculate the strategy's daily returns after costs.
    data["strategy_return"] = (
        data["position"] * data["asset_return"]
        - data["trades"] * transaction_cost
    )
    
    # Calculate the strategy's portfolio value.
    data["strategy_equity"] = (
        initial_capital
        *(1+ data["strategy_return"]).cumprod()
    )
    
    # Calculate the benchmark's portfolio value.
    data["benchmark_equity"] = (
        initial_capital
        * (1 + data["benchmark_return"]).cumprod()
    )
    
    return data

