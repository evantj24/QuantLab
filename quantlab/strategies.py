import pandas as pd


def generate_momentum_signal(
    prices: pd.Series,
    lookback_days: int = 90
) -> pd.Series:

    # Validate the lookback period.
    if lookback_days <= 0:
        raise ValueError(
            "Lookback period must be positive."
        )

    if prices.empty:
        raise ValueError("Price data is empty.")

    # Calculate historical momentum.
    momentum = prices.pct_change(
        periods=lookback_days
    )

    # Generate trading signals.
    signal = (momentum > 0).astype(float)

    # Keep unavailable observations as missing.
    signal.loc[momentum.isna()] = float("nan")

    return signal.rename("signal")


def generate_moving_average_signal(
    prices: pd.Series,
    short_window: int = 20,
    long_window: int = 50
) -> pd.Series:

    # Validate moving average periods.
    if short_window <= 0 or long_window <= 0:
        raise ValueError(
            "Moving average periods must be positive."
        )

    if short_window >= long_window:
        raise ValueError(
            "Short window must be smaller than long window."
        )

    if prices.empty:
        raise ValueError("Price data is empty.")

    # Calculate short-term moving average.
    short_ma = prices.rolling(
        window=short_window
    ).mean()

    # Calculate long-term moving average.
    long_ma = prices.rolling(
        window=long_window
    ).mean()

    # Generate trading signals.
    signal = (short_ma > long_ma).astype(float)

    # Identify observations with sufficient data.
    valid_data = (
        short_ma.notna()
        & long_ma.notna()
    )

    # Keep unavailable observations as missing.
    signal.loc[~valid_data] = float("nan")

    return signal.rename("signal")