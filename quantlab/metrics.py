import numpy as np
import pandas as pd

def calculate_metrics(
    daily_returns : pd.Series,
    equity_curve: pd.Series,
    initial_capital: float,
    risk_free_rate: float = 0.0
)->dict:
    
    if initial_capital <=0:
        raise ValueError("Initial capital must be positive.")
    
    returns = daily_returns.dropna()

    if returns.empty:
        raise ValueError("No returns available for analysis.")

    final_value = float(equity_curve.iloc[-1])
    
    # Total return.
    total_return = (final_value / initial_capital) - 1
    
    # Annualised return.
    years = len(returns)/252
    
    cagr = ((final_value / initial_capital) ** (1/years)) - 1
    
    # Annualised volatility.
    daily_volatility = returns.std(ddof=1)
    
    annual_volatility = (
        daily_volatility * np.sqrt(252)
    )    
    
    # Sharpe ratio
    if pd.isna(annual_volatility) or annual_volatility == 0:
        sharpe_ratio = float("nan")
    else:
        annual_excess_return = (
            returns.mean() * 252 - risk_free_rate
        )
        
        sharpe_ratio = (
            annual_excess_return / annual_volatility
        )
        
    # Maximum drawdown.
    starting_value = pd.Series([initial_capital])
    
    equity_values = equity_curve.reset_index(drop=True)
    
    complete_equity = pd.concat(
        [starting_value, equity_values],
        ignore_index=True
    )
    
    running_peak = complete_equity.cummax()
    
    drawdown = (
        complete_equity / running_peak
    ) - 1
    
    max_drawdown = drawdown.min()
    
    return {
        "total_return" : float(total_return),
        "cagr" : float(cagr),
        "volatility" : float(annual_volatility),
        "sharpe_ratio" : float(sharpe_ratio),
        "max_drawdown": float(max_drawdown)
    }
