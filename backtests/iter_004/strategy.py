import pandas as pd
import numpy as np
from dataclasses import dataclass

@dataclass
class Config:
    fee_pct: float = 0.001

def compute_signals(df: pd.DataFrame) -> pd.DataFrame:
    """Compute all trading signals and indicators."""
    required_columns = ['open', 'high', 'low', 'close', 'volume']
    for col in required_columns:
        if col not in df.columns:
            raise KeyError(f"Missing required column: {col}")
    
    # Compute ATR and its SMA
    df['ATR_14'] = ((df['high'] - df['low']).rolling(14).mean() + (df['high'].diff().abs()).rolling(14).mean() + (df['low'].diff().abs()).rolling(14).mean()) / 3
    df['ATR_SMA_20'] = df['ATR_14'].rolling(20).mean()
    
    # Compute EMA and its SMA
    df['EMA_20'] = df['close'].ewm(span=20, adjust=False).mean()
    
    # Compute Volume SMA
    df['VOLUME_SMA_20'] = df['volume'].rolling(20).mean()
    
    # Compute 200-period SMA for regime filter
    df['SMA_200'] = df['close'].rolling(200).mean()
    
    # Entry conditions
    long_entry_mask = (df['ATR_14'] < df['ATR_SMA_20']) & (df['close'] > df['EMA_20']) & (df['volume'] > 1.2 * df['VOLUME_SMA_20'])
    
    # Exit conditions
    long_exit_mask = df['close'] < df['EMA_20']
    
    # Regime filter
    regime_filter_mask = (df['close'] >= df['SMA_200']) & (df['ATR_14'] <= df['ATR_14'].rolling(10).max())
    
    # Apply masks for entry and exit
    df.loc[long_entry_mask & regime_filter_mask, 'position'] = 1
    df.loc[long_exit_mask | (~regime_filter_mask), 'position'] = 0
    
    return df

def backtest(df: pd.DataFrame, cfg: Config = None) -> dict:
    """Complete self-contained backtest. Return all required metrics."""
    if cfg is None:
        cfg = Config()
    
    # Compute signals and get the full DataFrame with positions
    df = compute_signals(df)
    
    # Initialize equity array
    equity = np.array([10000.0])
    
    # Initialize position size based on risk (1% of total equity per trade)
    initial_risk = 0.01 * equity[0]
    
    for i in range(1, len(df)):
        if df['position'].iloc[i-1] == 1:
            # Calculate potential profit and loss
            current_price = df['close'].iloc[i]
            entry_price = df['close'].iloc[i-1]
            stop_loss = entry_price - 2.0 * df['ATR_14'].iloc[i-1]
            take_profit = entry_price + 4.0 * df['ATR_14'].iloc[i-1]
            
            # Check if stop loss is violated
            if current_price < stop_loss:
                equity[-1] -= initial_risk
                equity = np.append(equity, equity[-1] - initial_risk)
                df['position'].iloc[i] = 0
            elif current_price > take_profit:
                # Close position if take profit is reached
                equity[-1] += initial_risk * (1 - cfg.fee_pct)
                equity = np.append(equity, equity[-1] + initial_risk * (1 - cfg.fee_pct))
                df['position'].iloc[i] = 0
            else:
                # Hold position if neither stop loss nor take profit is reached
                equity[-1] += initial_risk * (1 - cfg.fee_pct)
                equity = np.append(equity, equity[-1])
    
    # Calculate returns and cumulative returns for Sharpe ratio calculation
    df['returns'] = (df['close'].shift(-1) - df['close']) / df['close']
    df['cum_returns'] = (1 + df['returns']).cumprod()
    
    # Calculate metrics
    total_pnl = equity[-1] - 10000.0
    trade_dates = df[df['position'] != df['position'].shift(1)].index
    num_trades = len(trade_dates)
    avg_return = np.mean(df['returns'][df['returns'] > 0]) - np.mean(df['returns'][df['returns'] < 0])
    std_dev = np.std(df['returns'])
    
    sharpe_is = (np.sqrt(252) * np.mean(df['returns'])) / std_dev if std_dev != 0 else 0
    sharpe_oos = (np.sqrt(252) * np.mean(df['returns'][trade_dates])) / np.std(df['returns'][trade_dates]) if num_trades > 0 else 0
    
    max_drawdown, _, _ = ((1 + df['cum_returns']).cumprod()).dropna().values.min(), None, None
    win_rate = len([r for r in df['returns'][df['position'] == 1] if r > 0]) / num_trades if num_trades > 0 else 0
    profit_factor = -np.sum(df['returns'][df['returns'] < 0]) / np.sum(df['returns'][df['returns'] > 0]) if win_rate != 0 else float('inf')
    
    return {
        "sharpe_is": sharpe_is,
        "sharpe_oos": sharpe_oos,
        "max_drawdown": max_drawdown,
        "win_rate": win_rate,
        "profit_factor": profit_factor,
        "total_pnl_oos": total_pnl,
        "num_trades_oos": num_trades
    }