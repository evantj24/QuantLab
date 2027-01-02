import pandas as pd
import yfinance as yf

def get_close_prices(
    ticker: str,
    period: str
) -> pd.Series:
    
    # Clean the ticker.
    ticker = ticker.strip().upper()
    
    if not ticker:
        raise ValueError("Please enter a ticker.")
    
    # Retrieve historical market data.
    history = yf.Ticker(ticker).history(
        period=period,
        auto_adjust=True
    )
    
    if history.empty:
        raise ValueError(
            f"No market data found for {ticker}"
        )
        
    # Extract adjusted closing prices.
    close_prices = history["Close"].dropna().copy()
    
    # Standardise the date index.
    date_index = pd.DatetimeIndex(close_prices.index)
    
    if date_index.tz is not None:
        date_index = date_index.tz_localize(None)
        
    close_prices.index = date_index.normalize()
    
    # Remove duplicate dates.
    close_prices = close_prices[
        ~close_prices.index.duplicated(keep="last")
    ]
    
    close_prices.name = ticker
    
    return close_prices

def get_close_prices_for_tickers(
    tickers: list[str],
    period: str
    )-> pd.DataFrame:
    
    # Remove whitespace and convert tickers to uppercase.
    cleaned_tickers = [
                    ticker.strip().upper()
                    for ticker in tickers 
                    if ticker.strip()
                    ]
    
    # Remove duplicate tickers while preserving their order.
    unique_tickers = list(
        dict.fromkeys(cleaned_tickers)
    )
    
    if not unique_tickers:
        raise ValueError(
            "Please provide at least one ticker."
        )
        
    # Store the downloaded price series.
    price_series = []
    
    # Store any failed downloads.
    failed_tickers = []
    
    # Retrieve each asset's historical prices.
    for ticker in unique_tickers:
        try:
            prices = get_close_prices(
                ticker,
                period
            )
            
            price_series.append(prices)
            
        except Exception as error:
            
            failed_tickers.append(
                f"{ticker}: {error}"
            )
    
    if failed_tickers:
        
        error_message = "\n".join(failed_tickers)
        
        raise ValueError(
            f"Unable to retrieve the following assets:\n"
            f"{error_message}"
        )
        
    # Combine all price series into one DataFrame.
    market_prices = pd.concat(
        price_series,
        axis=1
    )
    
    # Sort prices chronologically.
    market_prices = market_prices.sort_index()
    
    # Create a complete daily calendar.
    daily_calendar = pd.date_range(
        start = market_prices.index.min(),
        end=market_prices.index.max(),
        freq="D"
    )
    
    # Align all assets to the same calendar.
    market_prices = market_prices.reindex(
        daily_calendar
    )

    # Carry the last available price forward.
    market_prices = market_prices.ffill()

    # Remove dates before every asset has valid data.
    market_prices = market_prices.dropna()

    if market_prices.empty:
        raise ValueError(
            "No common historical data is available."
        )

    return market_prices

