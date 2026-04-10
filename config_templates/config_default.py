"""
Default Configuration Template
==============================
This is a snapshot of the default configuration structure.
For actual configuration, edit src/config.py directly.

Use this as a reference for understanding all available options.
"""

# ── Asset Configuration Examples ──────────────────────────────

EXAMPLE_ASSETS = {
    "ETH": {
        "symbol": "ETH/USDT",
        "asset_name": "ETH",
        "asset_type": "crypto",
        "timeframe": "4h",
        "historical_period": "2017-2024",
        "data_source": "ccxt",
    },
    "MSFT": {
        "symbol": "MSFT",
        "asset_name": "MSFT",
        "asset_type": "stock",
        "timeframe": "1d",
        "historical_period": "2018-2024",
        "data_source": "yfinance",
    },
    "BTC": {
        "symbol": "BTC/USDT",
        "asset_name": "BTC",
        "asset_type": "crypto",
        "timeframe": "1h",
        "historical_period": "2015-2024",
        "data_source": "ccxt",
    },
}

# ── Performance Targets ───────────────────────────────────────

PERFORMANCE_TARGETS_CONSERVATIVE = {
    "annual_return_pct": 80.0,      # 80% (conservative)
    "max_drawdown_pct": 20.0,
    "win_rate": 0.55,
    "profit_factor": 1.3,
    "sharpe_ratio": 1.2,
    "min_trades_oos": 30,
}

PERFORMANCE_TARGETS_AGGRESSIVE = {
    "annual_return_pct": 150.0,     # 150% (aggressive)
    "max_drawdown_pct": 30.0,
    "win_rate": 0.45,
    "profit_factor": 1.1,
    "sharpe_ratio": 0.8,
    "min_trades_oos": 15,
}

PERFORMANCE_TARGETS_DEFAULT = {
    "annual_return_pct": 120.0,     # Balanced (default)
    "max_drawdown_pct": 25.0,
    "win_rate": 0.50,
    "profit_factor": 1.2,
    "sharpe_ratio": 1.0,
    "min_trades_oos": 20,
}

# ── Agent Configuration Examples ─────────────────────────────

AGENT_CONFIGS_FAST = {
    # Fast mode - smaller models, lower quality
    "strategy": {"model": "mistral:latest", "temperature": 0.7, "max_tokens": 4096},
    "coder": {"model": "mistral:latest", "temperature": 0.2, "max_tokens": 4096},
    "tester": {"model": "mistral:latest", "temperature": 0.1, "max_tokens": 2048},
    "ceo": {"model": "mistral:latest", "temperature": 0.3, "max_tokens": 2048},
}

AGENT_CONFIGS_BALANCED = {
    # Balanced (current default)
    "strategy": {"model": "gemma4:26b", "temperature": 0.8, "max_tokens": 8192},
    "coder": {"model": "deepseek-coder-v2:16b", "temperature": 0.2, "max_tokens": 8192},
    "tester": {"model": "gpt-4o:latest", "temperature": 0.1, "max_tokens": 4096},
    "ceo": {"model": "gemma4:26b", "temperature": 0.3, "max_tokens": 2048},
}

AGENT_CONFIGS_QUALITY = {
    # Highest quality - larger models
    "strategy": {"model": "llama2:13b", "temperature": 0.8, "max_tokens": 8192},
    "coder": {"model": "deepseek-coder-v2:16b", "temperature": 0.2, "max_tokens": 8192},
    "tester": {"model": "gpt-4o:latest", "temperature": 0.1, "max_tokens": 4096},
    "ceo": {"model": "llama2:13b", "temperature": 0.3, "max_tokens": 2048},
}

# ── Orchestrator Settings ────────────────────────────────────

ORCHESTRATOR_SETTINGS_QUICK = {
    "active_assets": ["ETH"],
    "max_iterations": 5,
    "enable_risk_manager": False,
    "enable_data_quality": False,
    "enable_regime_detector": False,
    "enable_parameter_optimizer": False,
    "enable_performance_tracker": False,
    "enable_explainability": False,
    "enable_ensemble": False,
    "enable_sentiment_analysis": False,
    "enable_live_monitor": False,
    "enable_genetic_algorithm": False,
}

ORCHESTRATOR_SETTINGS_STANDARD = {
    # Current default
    "active_assets": ["ETH", "MSFT"],
    "max_iterations": 22,
    "enable_risk_manager": True,          # ✓
    "enable_data_quality": True,          # ✓
    "enable_regime_detector": True,       # ✓
    "enable_parameter_optimizer": True,   # ✓
    "enable_performance_tracker": True,   # ✓
    "enable_explainability": True,        # ✓
    "enable_ensemble": False,
    "enable_sentiment_analysis": False,
    "enable_live_monitor": False,
    "enable_genetic_algorithm": False,
}

ORCHESTRATOR_SETTINGS_FULL = {
    # All features enabled
    "active_assets": ["ETH", "MSFT"],
    "max_iterations": 22,
    "enable_risk_manager": True,          # ✓
    "enable_data_quality": True,          # ✓
    "enable_regime_detector": True,       # ✓
    "enable_parameter_optimizer": True,   # ✓
    "enable_performance_tracker": True,   # ✓
    "enable_explainability": True,        # ✓
    "enable_ensemble": True,              # ✓
    "enable_sentiment_analysis": True,    # ✓
    "enable_live_monitor": True,          # ✓
    "enable_genetic_algorithm": True,     # ✓
}

# ── Data Configuration ───────────────────────────────────────

DATA_SOURCE_CCXT = {
    # For crypto via CCXT
    "name": "ccxt",
    "exchange": "binance",
    "symbols": ["ETH/USDT", "BTC/USDT"],
}

DATA_SOURCE_CSV = {
    # For local CSV files
    "name": "csv",
    "directory": "data/",
    "files": ["eth_historical.csv", "msft_historical.csv"],
}

DATA_SOURCE_API = {
    # For Yahoo Finance via yfinance
    "name": "yfinance",
    "symbols": ["MSFT", "AAPL", "GOOGL"],
}

# ── Backtest Data Splits ────────────────────────────────────

DATA_SPLIT_CRYPTO = {
    # For 8 years of crypto history
    "train_start": "2017-01-01",
    "train_end": "2022-12-31",
    "validation_end": "2024-06-30",
    "test_end": "2024-12-31",
    "validation_2025_start": "2025-01-01",
    "validation_2025_end": "2025-12-31",
}

DATA_SPLIT_STOCK = {
    # For 6 years of stock history
    "train_start": "2018-01-01",
    "train_end": "2022-12-31",
    "validation_end": "2024-06-30",
    "test_end": "2024-12-31",
    "validation_2025_start": "2025-01-01",
    "validation_2025_end": "2025-12-31",
}

# ── Backtest Parameters ──────────────────────────────────────

BACKTEST_PARAMS_CONSERVATIVE = {
    "initial_capital": 10000.0,
    "fee_pct": 0.002,           # 0.2% per trade (realistic)
    "slippage_pct": 0.001,      # 0.1% slippage
}

BACKTEST_PARAMS_OPTIMISTIC = {
    "initial_capital": 100000.0,
    "fee_pct": 0.0005,          # 0.05% per trade (low fees)
    "slippage_pct": 0.0,        # No slippage
}

BACKTEST_PARAMS_REALISTIC = {
    # Current default
    "initial_capital": 10000.0,
    "fee_pct": 0.001,           # 0.1% per trade
    "slippage_pct": 0.0005,     # 0.05% slippage
}

# ── How to Use This File ─────────────────────────────────────
"""
Copy any of these examples into src/config.py to use them.

Example:
    1. Open src/config.py
    2. Copy PERFORMANCE_TARGETS_CONSERVATIVE
    3. Paste into PerformanceTargets definition
    4. Or edit individual fields directly

For custom configs:
    - Modify target values based on your risk tolerance
    - Toggle agents based on your needs
    - Choose data source based on available data
    - Set iteration count based on time/resources available
"""
