import pandas as pd
import pytest

from quantlab.strategies import (
    generate_momentum_signal,
    generate_moving_average_signal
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