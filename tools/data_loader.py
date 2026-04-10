"""
Trading Agents - Data Loader
============================
Fetches real market data from CCXT (crypto) or CSV files.
"""

import pandas as pd
import ccxt
from pathlib import Path
from datetime import datetime


def load_data_ccxt(symbol: str, timeframe: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Download cryptocurrency data from Binance via CCXT.
    
    Args:
        symbol:    e.g., "BTC/USDT", "ETH/USDT"
        timeframe: e.g., "1h", "4h", "1d"
        start_date: e.g., "2022-01-01"
        end_date:   e.g., "2024-12-31"
    
    Returns:
        DataFrame with OHLCV data
    """
    print(f"\n📊 Loading {symbol} {timeframe} data...")
    
    exchange = ccxt.binance({
        'enableRateLimit': True,
        'options': {'defaultType': 'spot'},
    })
    
    # Convert date strings to timestamps
    start_ms = exchange.parse8601(start_date + "T00:00:00Z")
    end_ms = exchange.parse8601(end_date + "T23:59:59Z")
    
    all_candles = []
    current_ms = start_ms
    
    while current_ms < end_ms:
        try:
            candles = exchange.fetch_ohlcv(
                symbol,
                timeframe,
                since=current_ms,
                limit=1000  # CCXT limit
            )
            
            if not candles:
                break
            
            all_candles.extend(candles)
            current_ms = candles[-1][0] + 1  # Move to next batch
            
            progress_pct = min(100, (current_ms - start_ms) / (end_ms - start_ms) * 100)
            print(f"   ⏳ Progress: {progress_pct:.0f}%", end="\r")
            
        except Exception as e:
            print(f"\n   ⚠️  Error fetching data: {e}")
            break
    
    # Convert to DataFrame
    df = pd.DataFrame(
        all_candles,
        columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
    )
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df.set_index('timestamp', inplace=True)
    
    print(f"\n   ✓ Loaded {len(df)} candles ({df.index[0]} to {df.index[-1]})")
    return df


def load_data_csv(filepath: str) -> pd.DataFrame:
    """
    Load data from CSV file.
    Expected columns: Datetime (or timestamp), Open, High, Low, Close, Volume (or similar)
    """
    print(f"\n📊 Loading CSV: {filepath}")
    
    df = pd.read_csv(filepath)
    
    # Find datetime column (case insensitive)
    datetime_col = None
    for col in df.columns:
        if col.lower() in ['datetime', 'timestamp', 'date', 'time']:
            datetime_col = col
            break
    
    if datetime_col is None:
        datetime_col = df.columns[0]  # Assume first column is datetime
    
    # Rename columns to standard names (case insensitive)
    columns_map = {
        'datetime': 'timestamp', 'date': 'timestamp', 'time': 'timestamp',
        'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close', 
        'volume': 'volume', 'adj close': 'adj_close'
    }
    
    new_columns = {}
    for col in df.columns:
        col_lower = col.lower()
        if col_lower in columns_map:
            new_columns[col] = columns_map[col_lower]
        else:
            new_columns[col] = col
    
    df.rename(columns=new_columns, inplace=True)
    
    # Parse timestamp
    df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True)
    df.set_index('timestamp', inplace=True)
    
    # Keep only OHLCV columns
    required_cols = ['open', 'high', 'low', 'close', 'volume']
    df = df[[col for col in required_cols if col in df.columns]]
    
    print(f"   ✓ Loaded {len(df)} candles ({df.index[0]} to {df.index[-1]})")
    return df


def load_data(symbol: str, timeframe: str, start_date: str, end_date: str, source: str = "ccxt") -> pd.DataFrame:
    """
    Universal data loader.
    
    Args:
        source: "ccxt" for live crypto data, or "csv" for local file
        
    For CSV: looks in data/{symbol}/ folder with any .csv file
             or data/{symbol}_{timeframe}.csv
    """
    if source == "ccxt":
        return load_data_ccxt(symbol, timeframe, start_date, end_date)
    
    elif source == "csv":
        # Look for CSV in multiple locations
        from pathlib import Path
        from os import environ
        
        # Check if POC mode is enabled
        poc_mode = environ.get('POC_MODE', '').lower() == 'true'
        
        possible_paths = []
        
        # POC files first (if POC_MODE=true)
        if poc_mode:
            possible_paths.extend([
                Path(f"data/{symbol}/{symbol.lower()}_poc*.csv"),
                Path(f"data/{symbol}/*_poc*.csv"),
            ])
        
        # Regular files
        possible_paths.extend([
            Path(f"data/{symbol}/{symbol.lower()}_{timeframe}.csv"),
            Path(f"data/{symbol}/1h.csv"),
            Path(f"data/{symbol.lower()}_{timeframe}.csv"),
            Path(f"data/{symbol}/{symbol}_yf_{timeframe}.csv"),
            Path(f"data/{symbol}/{symbol.replace('/', '_')}.csv"),
        ])
        
        # Also check for any CSV file in data/{symbol}/
        symbol_dir = Path(f"data/{symbol}")
        if symbol_dir.exists():
            # Prefer POC files if POC mode
            if poc_mode:
                poc_files = list(symbol_dir.glob("*_poc*.csv"))
                if poc_files:
                    possible_paths.insert(0, poc_files[0])
            else:
                # For non-POC, get all CSV files but skip _poc files
                csv_files = [f for f in symbol_dir.glob("*.csv") if '_poc' not in f.name]
                if csv_files:
                    possible_paths.insert(0, csv_files[0])
        
        for csv_path_pattern in possible_paths:
            if '*' in str(csv_path_pattern):
                # Glob pattern
                matching = list(Path(".").glob(str(csv_path_pattern)))
                if matching:
                    csv_path = matching[0]
                else:
                    continue
            else:
                csv_path = csv_path_pattern
            
            if csv_path.exists():
                print(f"\n   ✓ Found data: {csv_path}")
                return load_data_csv(str(csv_path))
        
        raise FileNotFoundError(f"CSV not found for {symbol}. Tried: {[str(p) for p in possible_paths]}")
    
    else:
        raise ValueError(f"Unknown data source: {source}")


def split_data(df: pd.DataFrame, train_end: str, validation_end: str, test_end: str):
    """
    Split data into train/validation/test sets.
    
    Args:
        df: DataFrame with datetime index
        train_end: str date like "2025-10-10"
        validation_end: str date like "2025-10-10" 
        test_end: str date like "2026-04-10"
    
    Returns:
        (train_df, validation_df, test_df)
    """
    # Ensure index is datetime
    if not isinstance(df.index, pd.DatetimeIndex):
        df.index = pd.to_datetime(df.index)
    
    # Convert string dates to datetime, making sure to handle timezone
    train_end_dt = pd.to_datetime(train_end, utc=True)
    validation_end_dt = pd.to_datetime(validation_end, utc=True)
    test_end_dt = pd.to_datetime(test_end, utc=True)
    
    # If index is tz-naive but we have tz-aware dates, make index tz-naive for comparison
    if df.index.tz is None and train_end_dt.tz is not None:
        train_end_dt = train_end_dt.tz_localize(None)
        validation_end_dt = validation_end_dt.tz_localize(None)
        test_end_dt = test_end_dt.tz_localize(None)
    
    # If index is tz-aware but we have tz-naive dates, make dates tz-aware
    elif df.index.tz is not None and train_end_dt.tz is None:
        train_end_dt = train_end_dt.tz_localize('UTC')
        validation_end_dt = validation_end_dt.tz_localize('UTC')
        test_end_dt = test_end_dt.tz_localize('UTC')
    
    train_df = df[df.index <= train_end_dt]
    
    # If validation_end == train_end, skip validation and go straight to test
    if validation_end == train_end:
        validation_df = pd.DataFrame(columns=df.columns)  # Empty DataFrame with proper columns
        test_df = df[(df.index > validation_end_dt) & (df.index <= test_end_dt)]
    else:
        validation_df = df[(df.index > train_end_dt) & (df.index <= validation_end_dt)]
        test_df = df[(df.index > validation_end_dt) & (df.index <= test_end_dt)]
    
    return train_df, validation_df, test_df


# Example usage:
if __name__ == "__main__":
    # Download BTC/USDT hourly data
    df = load_data(
        symbol="BTC/USDT",
        timeframe="1h",
        start_date="2023-01-01",
        end_date="2024-12-31",
        source="ccxt"
    )
    
    print(f"\nDataFrame shape: {df.shape}")
    print(df.head())
