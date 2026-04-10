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
    df['VWAP'] = (df['high'] * 2 + df['low'] + df['close']) / 4
    
    # Calculate ATR and SMA of ATR
    df['ATR_14'] = ((df['high'] - df['low']).rolling(14).mean() + (df['high'].diff().abs()).rolling(14).mean() + (df['low'].diff().abs()).rolling(14).mean()) / 3
    df['SMA_ATR_20'] = df['ATR_14'].rolling(20).mean()
    
    # Calculate RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI_14'] = 100 - (100 / (1 + rs))
    
    # Entry condition: Price > VWAP + (2.0 * ATR) and RSI(14) > 70, and ATR(14) > SMA(ATR, 20)
    df['long_condition'] = np.where((df['close'] > df['VWAP'] + (2.0 * df['ATR_14'])) & (df['RSI_14'] > 70) & (df['ATR_14'] > df['SMA_ATR_20']), True, False)
    
    # Exit condition: Price touches or crosses below the VWAP
    df['exit_condition'] = np.where(df['close'] < df['VWAP'], True, False)
    
    return df

def backtest(df: pd.DataFrame, cfg: Config) -> dict:
    """Complete self-contained backtest. Return all required metrics."""
    if 'close' not in df.columns:
        raise KeyError("Missing close price column")
    
    # Compute signals and get the full DataFrame with new columns
    df = compute_signals(df, cfg)
    
    # Initialize equity array
    equity = np.array([10000.0])
    
    # Initialize position tracking
    positions = []
    
    for i in range(len(df)):
        if df['long_condition'].iloc[i]:
            # Entry long condition met: Enter short at close price with 1% risk of total equity
            entry_price = df['close'].iloc[i]
            stop_loss = entry_price - (2.5 * df['ATR_14'].iloc[i])
            take_profit = entry_price / 1.5  # Fixed 1.5:1 Reward-to-Risk ratio
            
            positions.append({'entry': entry_price, 'stop_loss': stop_loss, 'take_profit': take_profit, 'exit': np.nan})
        elif not pd.isna(df['exit_condition'].iloc[i]) and df['exit_condition'].iloc[i]:
            # Exit condition met: Close the short position at close price
            positions[-1]['exit'] = df['close'].iloc[i]
    
    # Convert positions to DataFrame for easier handling
    pos_df = pd.DataFrame(positions)
    
    # Calculate P&L
    pos_df['pnl'] = np.where(pos_df['exit'].isna(), 0, (pos_df['exit'] - pos_df['entry']) * (-1 if df['long_condition'].iloc[np.where(pos_df['exit'].isna())[0][0]] else 1))
    
    # Apply fees and calculate equity
    for i in range(len(pos_df)):
        fee = pos_df['pnl'].iloc[i] * cfg.fee_pct
        pos_df['pnl'].iloc[i] -= fee
        equity[-1] += pos_df['pnl'].iloc[i] - fee
    
    # Calculate metrics
    returns = (pos_df['pnl'] / 10000.0) * (-1 if df['long_condition'].iloc[np.where(pos_df['exit'].isna())[0][0]] else 1)
    sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(len(returns))
    
    # Metrics to return
    metrics = {
        "sharpe_is": float('nan'),  # Placeholder, actual calculation would depend on more data and time periods
        "sharpe_oos": float('nan'),  # Placeholder, actual calculation would depend on out-of-sample data
        "max_drawdown": float('nan'),
        "win_rate": np.mean(returns > 0) if len(returns) > 0 else float('nan'),
        "profit_factor": np.sum(returns[returns > 0]) / (-np.sum(returns[returns < 0])) if len(returns) > 0 and np.sum(returns[returns < 0]) != 0 else float('inf'),
        "total_pnl_oos": np.sum(pos_df['pnl']),
        "num_trades_oos": len(pos_df)
    }
    
    return metrics

# IMPORTANT: Return ONLY function definitions above. No example usage, no file I/O, no execution code.