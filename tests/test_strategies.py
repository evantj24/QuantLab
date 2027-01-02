import pandas as pd
import pytest

from quantlab.strategies import (
    generate_momentum_signal,
    generate_moving_average_signal,
    generate_multi_asset_momentum_weights
)


def test_momentum_signal():

    # Create artificial stock prices.
    prices = pd.Series(
        [100, 110, 120, 130],
        index=pd.date_range(
            start="2024-01-01",
            periods=4,
            freq="B"
        )
    )

    signals = generate_momentum_signal(
        prices,
        lookback_days=2
    )

    # The first two observations lack enough data.
    assert pd.isna(signals.iloc[0])
    assert pd.isna(signals.iloc[1])

    # Momentum is positive.
    assert signals.iloc[2] == 1


def test_moving_average_signal():

    # Create artificial prices with an accelerating upward trend.
    prices = pd.Series(
        [100, 90, 100, 130, 160],
        index=pd.date_range(
            start="2024-01-01",
            periods=5,
            freq="B"
        )
    )

    signals = generate_moving_average_signal(
        prices,
        short_window=2,
        long_window=3
    )

    # The first two observations lack enough data.
    assert pd.isna(signals.iloc[0])
    assert pd.isna(signals.iloc[1])

    # The short moving average is above the long one.
    assert signals.iloc[3] == 1


def test_invalid_moving_average_periods():

    prices = pd.Series(
        [100, 110, 120, 130]
    )

    with pytest.raises(ValueError):

        generate_moving_average_signal(
            prices,
            short_window=50,
            long_window=20
        )
        

def test_multi_asset_momentum_weights():

    # Create 10 artificial calendar days.
    dates = pd.date_range(
        start="2024-01-01",
        periods=10,
        freq="D"
    )

    # Create three artificial assets.
    prices = pd.DataFrame(
        {
            "AAPL": [100, 101, 102, 103, 104, 105, 106, 107, 108, 109],

            "BTC-USD": [100, 102, 104, 106, 108, 110, 112, 114, 116, 118],

            "MSFT": [100, 90, 80, 70, 60, 50, 40, 30, 20, 10]
        },
        index=dates
    )

    # Generate multi-asset portfolio weights.
    weights = generate_multi_asset_momentum_weights(
        prices=prices,
        lookback_days=2,
        top_n=2,
        rebalance_days=3
    )

    # The first two observations lack enough data.
    assert weights.iloc[:2].sum(axis=1).eq(0).all()

    # Check that Bitcoin and Apple are selected.
    assert weights.iloc[2]["BTC-USD"] == 0.5

    assert weights.iloc[2]["AAPL"] == 0.5

    # Microsoft has negative momentum.
    assert weights.iloc[2]["MSFT"] == 0

    # Check that no portfolio allocation exceeds 100%.
    assert (weights.sum(axis=1) <= 1.0).all()


def test_multi_asset_strategy_holds_cash_without_positive_momentum():

    dates = pd.date_range(
        start="2024-01-01",
        periods=10,
        freq="D"
    )

    prices = pd.DataFrame(
        {
            "AAPL": [100 - i for i in range(10)],
            "BTC-USD": [200 - (2 * i) for i in range(10)]
        },
        index=dates
    )

    weights = generate_multi_asset_momentum_weights(
        prices=prices,
        lookback_days=2,
        top_n=1,
        rebalance_days=3
    )

    # All assets have negative momentum.
    # The strategy should hold cash.
    assert (weights.sum(axis=1) == 0).all()