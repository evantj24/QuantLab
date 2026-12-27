import pandas as pd

from quantlab.backtester import run_momentum_backtest

def test_momentum_backtest():
    
    # Create 180 artificial trading days.
    dates = pd.date_range(
        start="2023-01-01",
        periods=180,
        freq="B"
    )
    
    # Create artificial stock prices.
    asset_prices = [
        100 + i for i in range(180)
    ]
    
    benchmark_prices = [
        100 + (0.5 * i) for i in range(180)
    ]
    
    # Combine prices into a DataFrame.
    prices = pd.DataFrame(
        {
            "TEST": asset_prices,
            "SPY": benchmark_prices
        },
        index=dates
    )
    
    # Run the backtest.
    results = run_momentum_backtest(
        prices=prices,
        asset_ticker="TEST",
        benchmark_ticker="SPY",
        lookback_days=20,
        initial_capital=10000,
        transaction_cost=0.001
    )
    
    # Check that results were generated.
    assert not results.empty

    # Check that portfolio values exist.
    assert "strategy_equity" in results.columns

    assert "benchmark_equity" in results.columns

    # Check that all portfolio values are positive.
    assert (results["strategy_equity"] > 0).all()

    # Check that the strategy only holds cash or the asset.
    assert results["position"].isin([0, 1]).all()

    # Check that the backtest did not use today's signal
    # to determine today's position.
    assert results["position"].iloc[0] == 0
    assert results["position"].iloc[1] == 1
    
def test_transaction_costs_reduce_performance():
    
    dates = pd.date_range(
        start="2023-01-01",
        periods=180,
        freq="B"
    )

    prices = pd.DataFrame(
        {
            "TEST": [100 + i for i in range(180)],
            "SPY": [100 + (0.5 * i) for i in range(180)]
        },
        index=dates
    )

    results_without_costs = run_momentum_backtest(
        prices,
        "TEST",
        "SPY",
        20,
        10000,
        0
    )

    results_with_costs = run_momentum_backtest(
        prices,
        "TEST",
        "SPY",
        20,
        10000,
        0.01
    )

    assert (
        results_with_costs["strategy_equity"].iloc[-1]
        <
        results_without_costs["strategy_equity"].iloc[-1]
    )