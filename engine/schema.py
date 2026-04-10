"""
Trading Agents - Shared Message Schema
=======================================
All agents communicate through these dataclasses.
No "free strings" between agents — everything is structured.
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
import json


@dataclass
class StrategySpec:
    """
    What strategy agent returns to coder agent.
    """
    edge_hypothesis:  str           # The economic edge we're looking for
    signals:          list[str]     # List of signals (EMA, RSI, Bollinger Bands, etc.)
    entry_condition:  str           # Natural language entry rule
    exit_condition:   str           # Natural language exit rule
    stop_loss_rule:   str           # ATR multiple / fixed % / etc.
    take_profit_rule: str           # Risk-reward multiple / fixed %
    position_sizing:  str           # Kelly criterion / fixed risk % / fixed size
    regime_filter:    Optional[str] # When strategy is NOT active (bear market, low volatility, etc.)
    known_failures:   list[str]     # When the strategy will fail
    iteration:        int = 0
    feedback_applied: Optional[str] = None   # What changed from previous iteration


@dataclass
class CodeResult:
    """
    What coder agent returns to tester agent.
    """
    strategy_code:  str             # Complete runnable Python code
    requirements:   list[str]       # Required Python packages
    config_params:  dict            # Parameters to optimize
    iteration:      int = 0
    error_log:      Optional[str] = None   # If there was a syntax error


@dataclass
class BacktestResult:
    """
    What tester agent returns to CEO.
    """
    # Core metrics
    sharpe_is:       float          # Sharpe in-sample
    sharpe_oos:      float          # Sharpe out-of-sample  ← MOST IMPORTANT
    max_drawdown:    float          # Max drawdown OOS (between 0-1)
    win_rate:        float          # Win rate OOS (0-1)
    profit_factor:   float          # Gross profit / Gross loss
    total_pnl_oos:   float          # Total PnL OOS in dollars
    num_trades_oos:  int            # Number of trades OOS

    # Details
    equity_curve:    list[float]    # Equity curve OOS
    trade_log:       list[dict]     # All trades with details
    failure_reasons: list[str]      # What didn't work
    what_worked:     list[str]      # What worked well

    # Metadata
    iteration:       int = 0
    runtime_seconds: float = 0.0
    timestamp:       str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CEODecision:
    """
    What the CEO decides at the end of each iteration.
    """
    approved:              bool          # Does the strategy meet all targets?
    targets_met:           dict          # Each target: True/False
    feedback_to_strategy:  str           # Instructions for next iteration
    priority_fix:          str           # Most urgent issue to address
    strategy_direction:    str           # "continue" / "adjust" / "restart"
    proceed_to_validation: bool = False  # Proceed to Step B (2025 validation)?
    delete_if_failed:      bool = True   # CEO autonomy to auto-delete if fails Step B?
    iteration:             int = 0


# ── Serialization helpers ────────────────────────────────────────
def to_json(obj) -> str:
    """Convert dataclass to JSON string for sending to LLM."""
    def default(o):
        if hasattr(o, '__dataclass_fields__'):
            return o.__dict__
        return str(o)
    return json.dumps(obj.__dict__, default=default, ensure_ascii=False, indent=2)


def targets_summary(result: BacktestResult, targets) -> dict:
    """Check if each target was met."""
    return {
        "sharpe_oos":   result.sharpe_oos   >= targets.sharpe_ratio,
        "max_drawdown": result.max_drawdown <= targets.max_drawdown_pct / 100,
        "win_rate":     result.win_rate     >= targets.win_rate,
        "profit_factor": result.profit_factor >= targets.profit_factor,
        "min_trades":   result.num_trades_oos >= targets.min_trades_oos,
    }
