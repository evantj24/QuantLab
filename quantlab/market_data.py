import pandas as pd
import yfinance as yf

def get_close_prices(ticker: str, period: str) -> pd.Series:
    """
    Retrieve historical adjusted closing prices for a stock.
    """
    
    ticker = ticker.strip().upper()
    
    if not ticker:
        raise ValueError("Please enter a stock ticker.")
    
    history = yf.Ticker(ticker).history(
        period=period,
        auto_adjust=True
    )
    
    if history.empty:
        raise ValueError(
            f"No market data found for {ticker}."
        )
    
    close_prices = history["Close"].dropna()
    
    close_prices.name = ticker
    
    return close_prices