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
        periods=lookback_days,
        fill_method=None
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

def generate_multi_asset_momentum_weights(
    prices: pd.DataFrame,
    lookback_days:int = 90,
    top_n: int = 3,
    rebalance_days: int = 30
) -> pd.DataFrame:
    
    # Validate the price DataFrame.
    if prices.empty:
        raise ValueError("Price data is empty.")
    
    if not prices.columns.is_unique:
        raise ValueError(
            "Price coluns must be unique."
        )
        
    if len(prices.columns) == 0:
        raise ValueError("No assets were provided.")
    
    if(prices <-0).any().any():
        raise ValueError(
            "Lookback period must be positive."
        )
        
    if rebalance_days <=0:
        raise ValueError(
            "Rebalancing period must be positive."
        )
    if top_n <=0:
        raise ValueError(
            "Number of selected assets must be positive."
        )
    if top_n > len(prices.columns):
        raise ValueError(
            "Top N cannot exceed the number of available assets."
        )
        
    # Calculate momentum for every asset.
    momentum = prices.pct_change(
        periods=lookback_days,
        fill_method = None
    )
    
    # Create ann empty target-weight DataFrame.
    target_weights = pd.DataFrame(
        float("nan"),
        index=prices.index,
        columns=prices.columns
    )
    
    # Find the first date with date with sufficient momentum data.
    valid_rows = momentum.notna().any(axis=1)
    
    if not valid_rows.any():
        raise ValueError(
            "Not enough historical data for momentum calculations."
        )
    first_valid_position = (
        valid_rows.to_numpy().argmax()
    )
    
    # Recalculate portfolio allocations periodically.
    for row_position in range(
        first_valid_position,
        len(prices),
        rebalance_days
    ):
        # Get the momentum scores for the current date.
        scores = momentum.iloc[row_position].dropna()
        
        # Only consider assets with positive momentum.
        positive_scores = scores[
            scores > 0
        ]
        
        # Select the strongest assets.
        selected_assets = positive_scores.nlargest(top_n).index
        
        # Start with a fully cash allocation.
        target_weights.iloc[row_position] = 0.0
        
        # Allocate capital equally across selected assets.
        if len(selected_assets) > 0:

            weight_per_asset = (
                1.0 / len(selected_assets)
            )

            target_weights.loc[
                target_weights.index[row_position],
                selected_assets
            ] = weight_per_asset

    # Maintain allocations until the next rebalance.
    target_weights = target_weights.ffill()

    # Hold cash before the first valid allocation.
    target_weights = target_weights.fillna(0.0)

    return target_weights