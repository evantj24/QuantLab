import pandas as pd

from quantlab.backtester import run_multi_asset_backtest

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
    
import pandas as pd

from quantlab.backtester import run_momentum_backtest


def test_same_asset_and_benchmark():

    # Create 180 artificial trading days.
    dates = pd.date_range(
        start="2023-01-01",
        periods=180,
        freq="B"
    )

    # Create one artificial stock.
    prices = pd.DataFrame(
        {
            "TEST": [
                100 + i for i in range(180)
            ]
        },
        index=dates
    )

    # Use the same ticker for the asset and benchmark.
    results = run_momentum_backtest(
        prices=prices,
        asset_ticker="TEST",
        benchmark_ticker="TEST",
        lookback_days=20,
        initial_capital=10000,
        transaction_cost=0.001
    )

    # Check that the backtest generated results.
    assert not results.empty

    # Both return columns must be identical.
    pd.testing.assert_series_equal(
        results["asset_return"],
        results["benchmark_return"],
        check_names=False
    )

    # Check that both portfolio equity curves exist.
    assert "strategy_equity" in results.columns

    assert "benchmark_equity" in results.columns

    # Check that the price DataFrame has not created duplicate columns.
    assert prices.columns.is_unique

    # Check that the strategy has valid positions.
    assert results["position"].isin([0, 1]).all()
    
    
def test_multi_asset_backtest():

    # Create 120 artificial calendar days.
    dates = pd.date_range(
        start="2024-01-01",
        periods=120,
        freq="D"
    )

    # Create two artificial assets.
    asset_prices = pd.DataFrame(
        {
            "AAPL": [100 + i for i in range(120)],
            "BTC-USD": [100 + (2 * i) for i in range(120)]
        },
        index=dates
    )

    # Use AAPL as the benchmark.
    benchmark_prices = asset_prices["AAPL"]

    results = run_multi_asset_backtest(
        asset_prices=asset_prices,
        benchmark_prices=benchmark_prices,
        lookback_days=20,
        top_n=1,
        rebalance_days=30,
        initial_capital=10000,
        transaction_cost=0.001
    )

    # Check that the backtest generated results.
    assert not results.empty

    # Check that both equity curves exist.
    assert "strategy_equity" in results.columns

    assert "benchmark_equity" in results.columns

    # Check that benchmark prices produce the correct returns.
    expected_returns = (
        benchmark_prices.pct_change(
            fill_method=None
        ).fillna(0.0)
    )

    pd.testing.assert_series_equal(
        results["benchmark_return"],
        expected_returns,
        check_names=False
    )

    # Check that portfolio weights never exceed 100%.
    weight_columns = [
        "weight_AAPL",
        "weight_BTC-USD"
    ]

    assert (
        results[weight_columns].sum(axis=1) <= 1.0
    ).all()

    # Check that portfolio values remain positive.
    assert (results["strategy_equity"] > 0).all()

    assert (results["benchmark_equity"] > 0).all()
    
    