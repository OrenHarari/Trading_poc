"""
Trading Agents - Central Configuration
======================================
All models, parameters, and PNL targets are defined here.
Edit this file to control the entire system.
"""

from dataclasses import dataclass, field
from enum import Enum


# ── Model Providers ──────────────────────────────────────────────
class Provider(Enum):
    OLLAMA  = "ollama"
    GEMINI  = "gemini"
    ANTHROPIC = "anthropic"


@dataclass
class ModelConfig:
    name: str
    provider: Provider
    base_url: str = ""
    api_key_env: str = ""
    temperature: float = 0.7
    max_tokens: int = 4096


# ── Model Definitions ────────────────────────────────────────────
MODELS = {
    # CORE AGENTS (5)
    "ceo": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.3,
        max_tokens  = 2048,
    ),
    "strategy": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.8,
        max_tokens  = 8192,
    ),
    "coder": ModelConfig(
        name        = "deepseek-coder-v2:16b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.2,
        max_tokens  = 8192,
    ),
    "tester": ModelConfig(
        name        = "gpt-4o:latest",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.1,
        max_tokens  = 4096,
    ),
    "reporter": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.5,
        max_tokens  = 2048,
    ),
    
    # ADDITIONAL AGENTS (10)
    "risk_manager": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.2,
        max_tokens  = 4096,
    ),
    "data_quality": ModelConfig(
        name        = "deepseek-coder-v2:16b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.1,
        max_tokens  = 4096,
    ),
    "ensemble": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.6,
        max_tokens  = 4096,
    ),
    "regime_detector": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.4,
        max_tokens  = 3000,
    ),
    "parameter_optimizer": ModelConfig(
        name        = "deepseek-coder-v2:16b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.3,
        max_tokens  = 4096,
    ),
    "performance_tracker": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.2,
        max_tokens  = 3000,
    ),
    "sentiment_analysis": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.5,
        max_tokens  = 3000,
    ),
    "live_monitor": ModelConfig(
        name        = "gpt-4o:latest",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.2,
        max_tokens  = 4096,
    ),
    "explainability": ModelConfig(
        name        = "gemma4:26b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.6,
        max_tokens  = 8192,
    ),
    "genetic_algorithm": ModelConfig(
        name        = "deepseek-coder-v2:16b",
        provider    = Provider.OLLAMA,
        base_url    = "http://localhost:11434",
        temperature = 0.3,
        max_tokens  = 8192,
    ),
}


# ── Performance Targets (Edit Here!) ──────────────────────────────
@dataclass
class PerformanceTargets:
    annual_return_pct:  float = 120.0      # Target: 120% annual return (Strategy Scan Mode)
    max_drawdown_pct:   float = 25.0       # Maximum 25% drawdown (relaxed for scan)
    win_rate:           float = 0.50       # Minimum 50% win rate
    profit_factor:      float = 1.2        # Profit / Loss > 1.2
    sharpe_ratio:       float = 1.0        # Minimum Sharpe OOS
    min_trades_oos:     int   = 20         # Minimum 20 trades in OOS


# ── Asset & Time Split ────────────────────────────────────────────
@dataclass
class BacktestConfig:
    symbol:          str   = "ETH/USDT"    # Default: ETH, can be overridden per asset
    timeframe:       str   = "4h"           # 4H timeframe for daily analysis
    
    # Data ranges - Step A: Historical backtest 2017-2024
    train_start:     str   = "2017-01-01"
    train_end:       str   = "2022-12-31"
    validation_end:  str   = "2024-06-30"
    test_end:        str   = "2024-12-31"
    
    # Step B: 2025 out-of-sample validation
    validation_2025_start: str = "2025-01-01"
    validation_2025_end:   str = "2025-12-31"
    
    # Backtest params
    initial_capital: float = 10_000.0
    fee_pct:         float = 0.001         # 0.1% per side


# ── Supported Assets (Multi-Asset Support) ─────────────────────
@dataclass
class AssetConfig:
    """Configuration for each asset/symbol"""
    symbol:          str                      # ETH/USDT, MSFT, etc.
    asset_name:      str                      # Short name: ETH, MSFT
    asset_type:      str                      # crypto, stock, etc.
    backtest_cfg:    BacktestConfig = field(default_factory=BacktestConfig)
    targets:         PerformanceTargets = field(default_factory=PerformanceTargets)


# ── Asset Registry ──────────────────────────────────────────────
ASSETS = {
    "ETH": AssetConfig(
        symbol="ETH/USDT",
        asset_name="ETH",
        asset_type="crypto",
        backtest_cfg=BacktestConfig(symbol="ETH/USDT"),
        targets=PerformanceTargets(annual_return_pct=120.0),
    ),
    "MSFT": AssetConfig(
        symbol="MSFT",
        asset_name="MSFT",
        asset_type="stock",
        backtest_cfg=BacktestConfig(symbol="MSFT", train_start="2018-01-01", train_end="2022-12-31"),
        targets=PerformanceTargets(annual_return_pct=120.0),
    ),
}


# ── Orchestrator Parameters ──────────────────────────────────────
@dataclass
class OrchestratorConfig:
    # Asset selection - MSFT ONLY
    active_assets:      list = field(default_factory=lambda: ["MSFT"])  # MSFT only
    current_asset:      str = "MSFT"        # MSFT is target
    
    # Scanning parameters
    max_iterations:     int = 5            # Scale up: Run 5 iterations to find approved strategy
    targets:            PerformanceTargets = field(default_factory=lambda: PerformanceTargets(annual_return_pct=150.0))
    backtest:           BacktestConfig = field(default_factory=lambda: BacktestConfig(
        symbol="MSFT",
        timeframe="1h",
        train_start="2024-04-10",
        train_end="2024-05-20",           # POC: Just 40 days
        validation_end="2024-05-20",      # POC: No validation split
        test_end="2024-05-20"             # POC: All data for testing
    ))
    
    # Agent coordination
    enable_risk_manager:        bool = True
    enable_data_quality:        bool = True
    enable_ensemble:            bool = False    # Advanced feature
    enable_regime_detector:     bool = True
    enable_parameter_optimizer: bool = True
    enable_performance_tracker: bool = True
    enable_sentiment_analysis:  bool = False    # Advanced: needs API
    enable_live_monitor:        bool = False    # Advanced: paper trading
    enable_explainability:      bool = True
    enable_genetic_algorithm:   bool = False    # Advanced: slow
    
    # Output
    log_every_n:        int = 1
    save_all_strategies: bool = True
    data_source:        str = "csv"       # CSV for MSFT local data
    generate_html:      bool = True
    save_plots:         bool = True
    create_asset_dirs:  bool = True        # Create backtests/MSFT structure


# ── Global Config Instance ───────────────────────────────────────
cfg = OrchestratorConfig()
