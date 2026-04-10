# 🏛️ System Architecture

**Complete architectural overview of the Autonomous Trading Strategy Orchestrator**

---

## 📐 High-Level Design

```
┌─────────────────────────────────────────────────────────────┐
│                    USER / TERMINAL                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              ORCHESTRATOR.PY (CEO Brain)                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ STEP 0: Infrastructure Setup                        │   │
│  │  ├─ Create asset directories (ETH/, MSFT/)          │   │
│  │  └─ Assign agent tasks                              │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ STEP A: Strategy Scanning (2017-2024)              │   │
│  │  ├─ Strategy Agent → generates spec                 │   │
│  │  ├─ Coder Agent → implements code                   │   │
│  │  ├─ Tester Agent → backtests                        │   │
│  │  ├─ Risk Manager → validates risk                   │   │
│  │  ├─ Regime Detector → analyzes conditions           │   │
│  │  ├─ Parameter Optimizer → improves params           │   │
│  │  └─ CEO Agent → makes decision                      │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ STEP B: Validation Gate (2025 Fresh Data)           │   │
│  │  ├─ If pass: continue to Step C                     │   │
│  │  └─ If fail: delete >>> back to Step A              │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ STEP C: Report Generation (Winners)                 │   │
│  │  ├─ Reporter Agent → HTML (Tailwind CSS)            │   │
│  │  ├─ Explainability Agent → WHY it works             │   │
│  │  └─ Performance Tracker → metrics aggregation       │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                       │
           ┌───────────┴───────────┐
           ▼                       ▼
    ┌────────────────┐    ┌────────────────┐
    │  backtests/    │    │  logs/         │
    │  ├── ETH/      │    │ iterations.jsonl
    │  ├── MSFT/     │    │ session_*.json
    │  └── *.html    │    └────────────────┘
    └────────────────┘
```

---

## 🔄 Strategy Discovery Workflow (STEP A)

```
ITERATION LOOP (max_iterations = 22):
│
├─ [1] STRATEGY AGENT (gemma4:26b - creative)
│   Input:  Previous feedback (if any), backtest config
│   Output: StrategySpec (edge hypothesis, signals, rules)
│   Time:   ~2-5 seconds
│
├─ [2] CODER AGENT (deepseek-coder-v2:16b - precise)
│   Input:  StrategySpec
│   Output: CodeResult (Python implementation)
│   Time:   ~5-10 seconds
│   Rules:  ✓ pandas only, ✓ vectorized, ✓ no external indicators
│
├─ [3] DATA QUALITY AGENT (specialized)
│   Input:  Raw data for symbol
│   Output: validation report
│   Checks: missing values, duplicates, date range
│
├─ [4] TESTER AGENT (gpt-4o - analytical)
│   Input:  CodeResult + historical data (2017-2024)
│   Output: BacktestResult (Sharpe, PnL, Drawdown, etc.)
│   Method: In-sample vs Out-of-Sample split
│   Time:   ~3-8 seconds
│
├─ [5] RISK MANAGER AGENT (specialized)
│   Input:  StrategySpec + BacktestResult
│   Output: Risk validation report
│   Checks: Kelly criterion, leverage limits, drawdown recovery
│
├─ [6] MARKET REGIME DETECTOR (specialized)
│   Input:  Price data (last 250 candles)
│   Output: Market regime classification
│   Output: Bull/Bear/Sideways + volatility regime
│
├─ [7] PARAMETER OPTIMIZER AGENT (specialized)
│   Input:  BacktestResult + failure reasons
│   Output: Parameter adjustment suggestions
│   Suggests: Better SMA periods, RSI levels, etc.
│
├─ [8] PERFORMANCE TRACKER AGENT (specialized)
│   Input:  All previous iterations metrics
│   Output: Progress summary + trend detection
│   Tracks: Best sharpe, avg win rate, improvement trend
│
└─ [9] CEO AGENT (gemma4:26b - decisive)
    Input:  BacktestResult + Risk report + Regime analysis
    Output: CEODecision (approved/rejected + feedback)
    Decision Tree:
    ├─ All targets met? → YES → "proceed_to_validation"
    │                            ├─ STEP B (validation on 2025)
    │                            └─ ✓ Pass STEP B? → STEP C (report)
    │                            └─ ✗ Fail STEP B? → autonomous delete + restart
    │
    └─ Not all targets? → NO → feedback + continue loop
                               (Strategy Agent gets feedback)
```

---

## 📊 Data Flow Architecture

```
INPUT SOURCES:
  ├─ CCXT (crypto data: ETH/USDT)
  ├─ YFinance (stock data: MSFT)
  └─ CSV files (optional historical snapshots)

              ▼
         DATA LOADER
              │
    ┌─────────┬─────────┐
    ▼         ▼         ▼
  2017-24   2024-25   2025 (OOS)
  (train)   (test)    (validation)

              ▼
         STRATEGY CODE
    (compute_signals + backtest)

              ▼
    ┌─────────┬──────────┐
    ▼         ▼          ▼
  In-Sample  Out-Samp  Quality
  Metrics    Metrics    Checks

              ▼
        BACKTEST RESULT
    (Sharpe, PnL, Drawdown, etc.)

              ▼
    ┌────────────────────────────┐
    │  AGENT ANALYSIS PIPELINE   │
    │  ├─ Risk Manager           │
    │  ├─ Regime Detector        │
    │  ├─ Parameter Optimizer    │
    │  ├─ Performance Tracker    │
    │  └─ Explainability         │
    └────────────────────────────┘

              ▼
       CEO AGENT DECISION
    (approved? proceed? feedback?)

              ▼
        OUTPUT: Results stored in
        backtests/{ASSET}/
```

---

## 🤖 Agent Coordination Model

### **Agent Types**

#### **1. Autonomous Agents** (Make decisions with reasoning)
- **Strategy Agent** → Designs edge-based strategies
- **CEO Agent** → Approves/rejects + provides feedback
- **Explainability Agent** → Explains strategy logic

#### **2. Deterministic Agents** (Run analysis, return facts)
- **Coder Agent** → Translates to code
- **Tester Agent** → Runs backtest
- **Risk Manager** → Validates parameters
- **Data Quality** → Checks data integrity
- **Regime Detector** → Classifies market state
- **Parameter Optimizer** → Suggests improvements
- **Performance Tracker** → Aggregates metrics

#### **3. Output Agents** (Generate reports)
- **Reporter Agent** → HTML reports
- **Dashboard** → Live monitoring

#### **4. Advanced Agents** (Optional, slower)
- **Ensemble Agent** → Combines strategies
- **Sentiment Analysis** → Market sentiment signals
- **Live Monitor** → Paper trading simulation
- **Genetic Algorithm** → Evolutionary optimization

---

## 📋 Data Structures (schema.py)

```python
# Strategy specification from Strategy Agent
@dataclass
class StrategySpec:
    edge_hypothesis: str        # "When price > EMA + 2 RSI, trade"
    signals: list[str]         # ["EMA_20", "RSI_14", "ATR"]
    entry_condition: str       # Plain English rule
    exit_condition: str        # Plain English rule
    stop_loss_rule: str        # "1.5 ATR" or "2% fixed"
    take_profit_rule: str      # "2:1 RR" or "5% fixed"
    position_sizing: str       # "1% risk" or "Kelly 0.25"
    regime_filter: str         # When NOT to use (e.g., "When ATR < 50")
    known_failures: list[str]  # Explicit failure modes
    iteration: int             # Which iteration number
    feedback_applied: str      # What changed from previous attempt

# Implementation from Coder Agent
@dataclass
class CodeResult:
    strategy_code: str         # Complete standalone Python
    requirements: list[str]    # Dependencies
    config_params: dict        # Tunable parameters
    iteration: int
    error_log: str             # If there was an error

# Results from Tester Agent
@dataclass
class BacktestResult:
    sharpe_is: float           # In-sample Sharpe (may be overfitted)
    sharpe_oos: float          # Out-of-sample Sharpe ← KEY METRIC
    max_drawdown: float        # Maximum drawdown (0-1)
    win_rate: float            # % of winning trades (0-1)
    profit_factor: float       # Gross profit / Gross loss
    total_pnl_oos: float       # Total PnL out-of-sample (%)
    num_trades_oos: int        # Number of trades OOS
    equity_curve: list[float]  # Day-by-day equity
    trade_log: list[dict]      # All trades with details
    failure_reasons: list[str] # What didn't work
    what_worked: list[str]     # What did work well
    iteration: int
    runtime_seconds: float

# Decision from CEO Agent
@dataclass
class CEODecision:
    approved: bool                    # All targets met?
    targets_met: dict                # Each target: True/False
    feedback_to_strategy: str        # Instructions for next iteration
    priority_fix: str                # Most urgent issue
    strategy_direction: str          # "continue" / "adjust" / "validate"
    proceed_to_validation: bool      # STEP B: Validate on 2025?
    delete_if_failed: bool           # Auto-delete if fails 2025?
    iteration: int
```

---

## 🔗 Configuration Hierarchy

```
config.py (Main Configuration)
│
├─ Provider Enum
│  ├─ OLLAMA
│  ├─ GEMINI
│  └─ ANTHROPIC
│
├─ ModelConfig (per agent)
│  ├─ name (e.g., "gemma4:26b")
│  ├─ provider
│  ├─ base_url
│  ├─ temperature (0.0-1.0)
│  └─ max_tokens
│
├─ PerformanceTargets
│  ├─ annual_return_pct (120%)
│  ├─ max_drawdown_pct (25%)
│  ├─ win_rate (50%)
│  ├─ profit_factor (1.2)
│  ├─ sharpe_ratio (1.0)
│  └─ min_trades_oos (20)
│
├─ BacktestConfig (per asset)
│  ├─ symbol (ETH/USDT, MSFT, etc.)
│  ├─ timeframe (4h, 1d, etc.)
│  ├─ date ranges (2017-24, 2025)
│  ├─ initial_capital
│  └─ fee_pct
│
├─ AssetConfig
│  ├─ symbol
│  ├─ asset_name (ETH, MSFT)
│  ├─ asset_type (crypto, stock)
│  ├─ backtest_cfg ← BacktestConfig
│  └─ targets ← PerformanceTargets
│
├─ ASSETS Registry
│  ├─ "ETH" → AssetConfig
│  └─ "MSFT" → AssetConfig
│
└─ OrchestratorConfig
   ├─ active_assets: ["ETH", "MSFT"]
   ├─ max_iterations: 22
   ├─ enable_* flags (for 10 specialized agents)
   ├─ data_source: "ccxt"
   └─ create_asset_dirs: True
```

---

## 📁 Directory Structure by Purpose

```
CONFIGURATION & DOCUMENTATION:
├── README.md                 # Main overview
├── QUICKSTART.md            # 5-min setup
├── requirements.txt         # Dependencies
├── .env.example             # API keys template
├── docs/                    # All documentation
│   ├── ARCHITECTURE.md      # This file
│   ├── AGENTS.md           # Agent reference
│   ├── DIRECTORY_STRUCTURE.md
│   ├── SETUP.md
│   └── API.md

SOURCE CODE (LOGIC):
└── src/
    ├── __init__.py
    ├── agents.py            # All 15 Agent classes
    ├── config.py            # Configuration
    ├── schema.py            # Data classes
    ├── main.py              # Main loop
    ├── orchestrator.py      # CEO workflow
    ├── llm_client.py        # LLM calls
    ├── data_loader.py       # Data fetching
    ├── dashboard.py         # HTML generation
    ├── strategy_validator.py # 2025 validation
    └── strategy_report.py   # Report generation

CONFIGURATION EXAMPLES:
└── config_templates/
    └── config_default.py

RESULTS (GENERATED):
├── backtests/
│   ├── ETH/
│   │   ├── iterations/      # iter_001, iter_002, ...
│   │   ├── logs/           # ETH-specific JSONL logs
│   │   └── reports/        # HTML reports
│   ├── MSFT/
│   │   ├── iterations/
│   │   ├── logs/
│   │   └── reports/
│   └── dashboard.html

LOGGING:
└── logs/
    ├── iterations.jsonl     # All iterations
    └── session_*.json       # Session summaries

DATA (OPTIONAL):
└── data/
    ├── eth_historical.csv
    └── msft_historical.csv

NOTEBOOKS (OPTIONAL):
└── notebooks/
    └── analysis.ipynb
```

---

## 🔐 Agent Communication Pattern

**All agent communication goes through a structured request-response pattern:**

```python
# Agent receives structured input
input_data = {
    "symbol": "ETH/USDT",
    "timeframe": "4h",
    "backtest_cfg": BacktestConfig(...),
    "previous_result": BacktestResult(...),
    "feedback": "..."  # if from previous iteration
}

# Agent processes using LLM
response = llm_client.chat(
    system_prompt=AGENT_SYSTEM,
    user_message=user_msg,
)

# Agent returns structured output (JSON)
json_output = extract_json_block(response)
result = DataClass(**json_output)

# Result flows to next agent in pipeline
```

---

## 🔄 Error Handling & Recovery

```
Strategy Code Error
        ↓
Tester Agent catches exception
        ↓
Analyzes error → suggests fix
        ↓
Feedback → Strategy Agent sees error
        ↓
Strategy Agent learns from error
        ↓
Next iteration uses better rules
        ↓
Coder implements improved version
        ↓
[Loop continues]
```

---

## 📊 Performance Tracking

Every iteration is logged to JSONL:

```json
{
  "iteration": 1,
  "timestamp": "2026-04-10T14:30:22Z",
  "status": "COMPLETED",
  "asset": "ETH",
  "metrics": {
    "sharpe_oos": 1.25,
    "max_drawdown": 0.18,
    "win_rate": 0.58,
    "profit_factor": 1.45,
    "total_pnl_oos": 156.3,
    "num_trades_oos": 45
  },
  "decision": {
    "approved": true,
    "targets_met": {...},
    "proceed_to_validation": true
  },
  "elapsed_seconds": 42.5
}
```

This allows:
- Historical analysis of all attempts
- Trend detection (improving/stable/degrading)
- Portfolio-level metrics
- Audit trail of all decisions

---

## 🎯 Success Criteria (Per Strategy)

```
STEP A TARGET: ✓ PNL >= 120% (on 2017-2024 historical)
              ✓ Max Drawdown <= 25%
              ✓ Win Rate >= 50%
              ✓ Profit Factor >= 1.2
              ✓ Sharpe OOS >= 1.0
              ✓ Min 20 trades OOS

STEP B TARGET: ✓ PNL >= 120% (on 2025 fresh data)
              (If fails: ❌ DELETE strategy, loop back to STEP A)

STEP C OUTPUT: HTML report with all metrics + edge explanation
```

---

## 🔧 Extension Points

To make this system modular and extensible:

1. **Add new asset:** Update ASSETS registry in config.py
2. **Add new agent:** Create class in agents.py + toggle in config
3. **Add new data source:** Extend data_loader.py
4. **Add new model provider:** Extend llm_client.py
5. **Custom strategy validator:** Override strategy_validator.py

---

**Last Updated:** April 10, 2026
