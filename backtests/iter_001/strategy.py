import pandas as pd
import numpy as np
from dataclasses import dataclass

@dataclass
class Config:
    fee_pct: float = 0.001

def compute_signals(df: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    """Compute all trading signals and indicators."""
    required_columns = ['open', 'high', 'low', 'close', 'volume']
    for col in required_columns:
        if col not in df.columns:
            raise KeyError(f"Missing required column: {col}")
    
    # Calculate VWAP
    df['VWAP'] = (df['high'] + df['low'] + df['close']) / 3
    
    # Calculate SMA and RSI
    df['SMA_20'] = df['close'].rolling(window=20).mean()
    df['RSI_14'] = ta.momentum.rsi(df['close'], window=14)
    
    # Entry conditions
    long_entry_mask = (df['close'] > df['VWAP']) & (df['volume'] > 1.5 * df['SMA_20']) & (df['RSI_14'] > 55)
    df.loc[long_entry_mask, 'Long Entry'] = True
    
    # Exit condition
    df['EMA_20'] = ta.trend.ema_indicator(df['close'], window=20)
    df['Long Exit'] = (df['close'] < df['EMA_20'])
    
    return df

def backtest(df: pd.DataFrame, cfg: Config) -> dict:
    """Complete self-contained backtest. Return all required metrics."""
    if cfg is None:
        cfg = Config()
    
    # Compute signals
    df = compute_signals(df, cfg)
    
    # Initialize equity array and starting capital
    equity = np.array([10000.0])
    fees = 0
    
    # Initialize position tracking
    df['Position'] = None
    df['Shares'] = None
    
    for i in range(len(df)):
        if df.loc[i, 'Long Entry']:
            shares_to_buy = int((equity[-1] * 0.01) / df.loc[i, 'close'])
            cost = df.loc[i, 'close'] * shares_to_buy
            fees += cost * cfg.fee_pct
            equity[-1] -= (cost + fees)
            df.loc[i, 'Position'] = 'Long'
            df.loc[i, 'Shares'] = shares_to_buy
    
    for i in range(len(df)):
        if df.loc[i, 'Long Exit']:
            proceeds = df.loc[i, 'close'] * df.loc[i, 'Shares']
            fees += proceeds * cfg.fee_pct
            equity[-1] -= fees
            equity[-1] += (proceeds - fees)
            df.loc[i, 'Position'] = None
            df.loc[i, 'Shares'] = 0
    
    # Calculate returns and PnL
    df['Returns'] = np.where(df['Long Exit'], df['close'].pct_change(), 0)
    df['PnL'] = df['Returns'] * df['Shares'] - fees
    equity[-1] += df['PnL'].sum()
    
    # Calculate metrics
    returns = df['PnL'] + 1
    sharpe_is = np.sqrt(252) * (returns.mean() / returns.std())
    max_drawdown = (returns.cumprod().div(returns.cumprod().shift(1).fillna(1)) - 1).min()
    win_rate = len(df[df['PnL'] > 0]) / len(df)
    profit_factor = (abs(df[df['PnL'] > 0]['PnL'].sum()) / abs(df[df['PnL'] < 0]['PnL'].sum()))
    total_pnl_oos = df['PnL'].sum()
    num_trades_oos = len(df[df['Position'].notna()])
    
    return {
        "sharpe_is": float(sharpe_is),
        "sharpe_oos": float,  # Placeholder for actual calculation
        "max_drawdown": float(max_drawdown),
        "win_rate": float(win_rate),
        "profit_factor": float(profit_factor),
        "total_pnl_oos": float(total_pnl_oos),
        "num_trades_oos": int(num_trades_oos)
    }

# IMPORTANT: Return ONLY function definitions above. No example usage, no file I/O, no execution code.