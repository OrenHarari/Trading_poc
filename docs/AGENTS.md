# 🤖 15-Agent Reference Guide

Complete documentation of all agents, their roles, models, and prompts.

---

## Core Agents (5)

### **AGENT 1️⃣ — STRATEGY AGENT**
- **Model:** `gemma4:26b` (Temperature: 0.8 - Creative)
- **Role:** Designs trading strategies with economic edge
- **Input:** Backtest config, previous feedback
- **Output:** `StrategySpec` (edge hypothesis + signals + rules)
- **Time:** 2-5 seconds

**System Prompt:**
```
Start with "What is the economic edge?" 
Think about failure modes BEFORE defining strategy
Prefer simplicity over complexity (3 rules beat 10)
Always specify regime filter (when NOT to use)
Return ONLY valid JSON with:
  - edge_hypothesis
  - signals
  - entry_condition
  - exit_condition
  - stop_loss_rule
  - take_profit_rule
  - position_sizing
  - regime_filter
  - known_failures
  - feedback_applied
```

**Example Output:**
```json
{
  "edge_hypothesis": "When price breaks above EMA + Bollinger Band, momentum continues until ATR contracts",
  "signals": ["EMA_20", "BBands_2std", "ATR_14", "RSI_14"],
  "entry_condition": "Close > EMA_20 AND Close > Upper_BBand AND RSI > 60",
  "exit_condition": "Close below Middle_BBand OR ATR contracts > 30%",
  "stop_loss_rule": "1.5 ATR",
  "take_profit_rule": "2.0 Risk-Reward",
  "position_sizing": "Kelly Criterion 0.25",
  "regime_filter": "Sideways when ATR < 50 pips",
  "known_failures": ["Gap downs", "Overnight gaps", "News events"],
  "feedback_applied": null
}
```

---

### **AGENT 2️⃣ — CODER AGENT**
- **Model:** `deepseek-coder-v2:16b` (Temperature: 0.2 - Precise)
- **Role:** Implements strategy spec into production-ready Python
- **Input:** `StrategySpec`
- **Output:** `CodeResult` (complete runnable code)
- **Time:** 5-10 seconds

**Rules:**
- ✅ ONLY pandas + numpy (NO external indicator libraries)
- ✅ All indicators manually calculated
- ✅ Vectorized operations (NO for-loops on DataFrames)
- ✅ `compute_signals(df)` MUST return df with all indicator columns
- ✅ `backtest(df)` returns dict with all metrics
- ❌ NO 'ta' library, NO 'talib', NO 'finta'

**Template Code Structure:**
```python
import pandas as pd
import numpy as np
from dataclasses import dataclass

@dataclass
class Config:
    # Tunable parameters
    pass

def compute_signals(df: pd.DataFrame) -> pd.DataFrame:
    """Compute all indicators. MUST return df with new columns."""
    required = ['open', 'high', 'low', 'close', 'volume']
    for col in required:
        if col not in df.columns:
            raise KeyError(f"Missing {col}")
    
    # Calculate SMA, EMA, RSI, ATR, etc. manually
    df['EMA_20'] = df['close'].ewm(span=20).mean()
    # ... all indicators here ...
    
    return df

def backtest(df: pd.DataFrame, cfg: Config = None) -> dict:
    """Complete standalone backtest."""
    df = compute_signals(df)
    
    # Trading logic here
    # Generate trades, calculate equity curve
    
    return {
        "sharpe_is": float,
        "sharpe_oos": float,
        "max_drawdown": float,
        "win_rate": float,
        "profit_factor": float,
        "total_pnl_oos": float,
        "num_trades_oos": int,
    }
```

---

### **AGENT 3️⃣ — TESTER AGENT**
- **Model:** `gpt-4o:latest` (Temperature: 0.1 - Analytical)
- **Role:** Executes backtest and analyzes results
- **Input:** `CodeResult` + historical data (2017-2024)
- **Output:** `BacktestResult` (all performance metrics)
- **Time:** 3-8 seconds

**Responsibilities:**
1. Execute code in isolated namespace (no side effects)
2. Separate In-Sample from Out-of-Sample metrics
3. Detect overfitting (IS >> OOS = red flag)
4. Identify specific failure modes
5. Flag if < 30 OOS trades (statistically invalid)

**Metrics Returned:**
```python
BacktestResult(
    sharpe_is=1.45,              # In-sample (may be overfitted)
    sharpe_oos=1.12,             # Out-of-sample (real metric!)
    max_drawdown=0.22,           # 22% max peak-to-trough
    win_rate=0.55,               # 55% of trades profitable
    profit_factor=1.35,          # Gross Profit / Gross Loss
    total_pnl_oos=145.6,         # 145.6% cumulative return%
    num_trades_oos=52,           # Number of trades
    equity_curve=[...],          # Day-by-day equity
    trade_log=[...],             # All trade details
    failure_reasons=[...],       # Specific problems
    what_worked=[...],           # Positive aspects
)
```

---

### **AGENT 4️⃣ — CEO AGENT**
- **Model:** `gemma4:26b` (Temperature: 0.3 - Decisive)
- **Role:** Makes strategic decisions • Approves/rejects strategies
- **Input:** `BacktestResult` + Risk reports + Regime analysis
- **Output:** `CEODecision` (approved? feedback? direction?)
- **Time:** 2-4 seconds

**Decision Logic:**
```
ALL targets met (Sharpe >= 1.0, DD <= 25%, WR >= 50%, PF >= 1.2)?
│
├─ YES → approved=True, proceed_to_validation=True
│        ↓ Go to STEP B (validate on 2025)
│
└─ NO  → approved=False, feedback for next iteration
         ↓ Strategy Agent learns from feedback
         ↓ Loop continues
```

**CEO Decision Output:**
```json
{
  "approved": false,
  "targets_met": {
    "sharpe_oos": false,
    "max_drawdown": true,
    "win_rate": true,
    "profit_factor": true
  },
  "proceed_to_validation": false,
  "priority_fix": "Sharpe ratio too low (0.85 vs target 1.0)",
  "feedback_to_strategy": "Try longer EMA period to reduce false signals",
  "strategy_direction": "continue"
}
```

---

### **AGENT 5️⃣ — REPORTER AGENT**
- **Model:** `gemma4:26b` (Temperature: 0.5)
- **Role:** Generates beautiful HTML reports
- **Input:** Strategy + Results + CEO Decision
- **Output:** HTML string (Tailwind CSS)
- **Produces:** `backtests/{ASSET}/reports/strategy_report_XXX.html`

**Report Sections:**
- Executive Summary (key metrics, approval status)
- Performance Metrics Table (Sharpe, Drawdown, Win Rate, etc.)
- Edge Hypothesis Explanation
- Trading Signals Visualization
- Entry/Exit Rules
- Risk Management Overview
- Historical Performance (2017-2024)
- 2025 Validation Results
- CEO Feedback & Next Steps

---

## Specialized Agents (6 - Currently Enabled)

### **AGENT 6️⃣ — RISK MANAGER AGENT**
- **Model:** `gemma4:26b` (Temperature: 0.2)
- **Role:** Validates risk parameters
- **Checks:**
  - ✓ Kelly Criterion compatibility
  - ✓ Leverage ratio (never > 3:1)
  - ✓ Stop loss distance (>0.5%, <20% reasonable)
  - ✓ Position sizing per trade (0.5%-5% risk)
  - ✓ Drawdown recovery viability

**Output:**
```json
{
  "risk_approved": true,
  "kelly_criterion_safe": true,
  "leverage_ratio": 1.25,
  "max_leverage_approved": true,
  "position_sizing_feedback": "1% risk per trade is reasonable",
  "critical_issues": [],
  "recommendations": ["Use 1.5 ATR instead of 1.2 ATR for wider stops"]
}
```

---

### **AGENT 7️⃣ — DATA QUALITY AGENT**
- **Model:** `deepseek-coder-v2:16b` (Temperature: 0.1)
- **Role:** Validates data integrity
- **Checks:**
  - ✓ Missing values (NaN)
  - ✓ Duplicates
  - ✓ Date range completeness
  - ✓ Price sanity (unrealistic values)
  - ✓ Volume consistency

**Output:**
```json
{
  "data_quality_ok": true,
  "missing_values": {},
  "duplicates": 0,
  "rows": 28500,
  "date_range": "2017-01-01 to 2024-12-31"
}
```

---

### **AGENT 8️⃣ — MARKET REGIME DETECTOR**
- **Model:** `gemma4:26b` (Temperature: 0.4)
- **Role:** Classifies current market conditions
- **Detects:**
  - Trend: Bull / Bear / Sideways
  - Volatility: High / Normal / Low
  - Liquidity: Good / Fair / Poor
  - Correlation with broader market

**Output:**
```json
{
  "current_regime": "bull",
  "volatility_regime": "normal",
  "trend_strength": 0.45,
  "atr_level": "normal",
  "regime_suitable_for_strategy": true
}
```

---

### **AGENT 9️⃣ — PARAMETER OPTIMIZER**
- **Model:** `deepseek-coder-v2:16b` (Temperature: 0.3)
- **Role:** Suggests parameter improvements
- **Suggests:**
  - Period length adjustments (SMA 20 → 25, 30)
  - Entry threshold tuning (RSI 30 → 35, 40)
  - Exit trigger optimization
  - Position sizing adjustments

**Output:**
```json
{
  "parameter_adjustments": {
    "EMA_period": "20 → try 25, 30, 35",
    "RSI_threshold": "30 → try 35, 40",
    "BB_std_dev": "2.0 → try 2.2, 2.5"
  },
  "rationale": "Strategy triggered too often, reducing false signals",
  "expected_improvement": 0.15,
  "optimization_priority": "high"
}
```

---

### **AGENT 🔟 — PERFORMANCE TRACKER**
- **Model:** `gemma4:26b` (Temperature: 0.2)
- **Role:** Tracks metrics across iterations
- **Maintains:**
  - Historical performance log
  - Best Sharpe ratio achieved
  - Average win rate trend
  - Improvement direction (up/stable/down)

**Output:**
```json
{
  "total_iterations": 8,
  "best_sharpe": 1.35,
  "avg_win_rate": 0.54,
  "trend": "improving",
  "iteration_history": [...]
}
```

---

### **AGENT 1️⃣1️⃣ — STRATEGY EXPLAINABILITY AGENT**
- **Model:** `gemma4:26b` (Temperature: 0.6)
- **Role:** Explains WHY strategy worked
- **Analyzes:**
  - Market conditions that favored edge
  - Most valuable signals
  - Failure modes
  - Economic explanation

**Output:**
```
"This strategy exploits mean-reversion in overbought markets.
When price breaks above Bollinger Bands but RSI diverges (lower high),
the market tends to pull back. Entry on RSI > 70 + Close > 2σ catches
the reversal early. Risk: Works poorly in strong trending markets."
```

---

## Advanced Agents (4 - Optional/Disabled)

### **AGENT 1️⃣2️⃣ — ENSEMBLE AGENT** (Advanced)
- **Status:** Can enable in config.py
- **Role:** Combines multiple strategies
- **Output:** Portfolio-level metrics + correlation analysis

---

### **AGENT 1️⃣3️⃣ — SENTIMENT ANALYSIS AGENT** (Advanced)
- **Status:** Can enable (requires API keys)
- **Role:** Analyzes market sentiment
- **Data:** News sentiment, social media, fear/greed index

---

### **AGENT 1️⃣4️⃣ — LIVE TRADING MONITOR** (Advanced)
- **Model:** `gpt-4o:latest` (Temperature: 0.2)
- **Status:** Can enable (slow)
- **Role:** Simulates paper trading on live data
- **Output:** Real-time P&L, signal timing, slippage impact

---

### **AGENT 1️⃣5️⃣ — GENETIC ALGORITHM OPTIMIZER** (Advanced)
- **Model:** `deepseek-coder-v2:16b` (Temperature: 0.3)
- **Status:** Can enable (very slow)
- **Role:** Evolutionary parameter optimization
- **Method:** Population-based search + mutation + crossover

---

## Agent Communication Flow

```
User/Terminal
    ↓
Orchestrator (CEO) coordinates:
    ├─ Strategy Agent (design)
    ├─ Coder Agent (implement)
    ├─ Tester Agent (backtest)
    ├─ Risk Manager (validate risk)
    ├─ Regime Detector (market conditions)
    ├─ Parameter Optimizer (improve params)
    ├─ Performance Tracker (track progress)
    ├─ Explainability Agent (explain)
    └─ CEO Agent (make decision)
         ├─ If approved → Reporter (generate report)
         └─ If rejected → Strategy Agent (gets feedback, loop)
    
Results → backtests/{ASSET}/
Logs → logs/ + backtests/{ASSET}/logs/
```

---

## Configuration per Agent

Edit `src/config.py`:

```python
MODELS = {
    "strategy": ModelConfig(name="gemma4:26b", temperature=0.8),
    "coder": ModelConfig(name="deepseek-coder-v2:16b", temperature=0.2),
    "tester": ModelConfig(name="gpt-4o:latest", temperature=0.1),
    "ceo": ModelConfig(name="gemma4:26b", temperature=0.3),
    "reporter": ModelConfig(name="gemma4:26b", temperature=0.5),
    "risk_manager": ModelConfig(name="gemma4:26b", temperature=0.2),
    "data_quality": ModelConfig(name="deepseek-coder-v2:16b", temperature=0.1),
    # ... etc
}

cfg.enable_risk_manager = True
cfg.enable_data_quality = True
cfg.enable_regime_detector = True
cfg.enable_parameter_optimizer = True
cfg.enable_performance_tracker = True
cfg.enable_explainability = True
cfg.enable_ensemble = False  # Advanced
cfg.enable_sentiment_analysis = False  # Advanced
cfg.enable_live_monitor = False  # Advanced
cfg.enable_genetic_algorithm = False  # Advanced
```

---

**Last Updated:** April 10, 2026
