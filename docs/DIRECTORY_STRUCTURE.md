# 📁 Complete Directory Structure

Comprehensive guide to all directories and their purposes.

---

## Full File Tree

```
Trading-Stock/
│
├── 📖 Documentation (Root Level)
│   ├── README.md                          # Main project overview
│   ├── QUICKSTART.md                      # 5-minute start guide
│   ├── requirements.txt                   # Python dependencies
│   └── .env.example                       # Environment variables template
│
├── 📚 docs/                               # DOCUMENTATION FOLDER
│   ├── ARCHITECTURE.md                    # System design & workflows
│   ├── AGENTS.md                          # 15-agent complete reference
│   ├── DIRECTORY_STRUCTURE.md             # This file
│   ├── SETUP.md                           # Installation & troubleshooting
│   ├── API.md                             # Function/class reference
│   └── WORKFLOW.md                        # Step A → B → C explained
│
├── 🔧 src/                                # SOURCE CODE (CORE LOGIC)
│   ├── __init__.py                        # Package initialization
│   │
│   ├── 🤖 AGENT CLASSES
│   │   └── agents.py                      # All 15 agent classes
│   │       ├── StrategyAgent (Agent 1)
│   │       ├── CoderAgent (Agent 2)
│   │       ├── TesterAgent (Agent 3)
│   │       ├── CEOAgent (Agent 4)
│   │       ├── ReporterAgent (Agent 5)
│   │       ├── RiskManagerAgent (Agent 6)
│   │       ├── DataQualityAgent (Agent 7)
│   │       ├── MarketRegimeDetector (Agent 8)
│   │       ├── ParameterOptimizer (Agent 9)
│   │       ├── PerformanceTracker (Agent 10)
│   │       ├── StrategyExplainabilityAgent (Agent 11)
│   │       ├── EnsembleAgent (Agent 12 - Advanced)
│   │       ├── SentimentAnalysisAgent (Agent 13 - Advanced)
│   │       ├── LiveTradingMonitor (Agent 14 - Advanced)
│   │       └── GeneticAlgorithmOptimizer (Agent 15 - Advanced)
│   │
│   ├── ⚙️ CONFIGURATION & SCHEMA
│   │   ├── config.py                      # All configuration
│   │   │   ├── Provider enum
│   │   │   ├── ModelConfig (per agent)
│   │   │   ├── MODELS dict (15 agents)
│   │   │   ├── PerformanceTargets
│   │   │   ├── BacktestConfig
│   │   │   ├── AssetConfig
│   │   │   ├── ASSETS registry {ETH, MSFT}
│   │   │   └── OrchestratorConfig
│   │   │
│   │   └── schema.py                      # Data structures
│   │       ├── StrategySpec (from Strategy Agent)
│   │       ├── CodeResult (from Coder Agent)
│   │       ├── BacktestResult (from Tester Agent)
│   │       ├── CEODecision (from CEO Agent)
│   │       └── Serialization helpers
│   │
│   ├── 🔄 ORCHESTRATION
│   │   ├── orchestrator.py                # CEO workflow
│   │   │   ├── setup_asset_structure()
│   │   │   ├── assign_agent_tasks()
│   │   │   ├── create_autonomous_orchestrator()
│   │   │   └── run_continuous_scanning()
│   │   │
│   │   └── main.py                        # Main iteration loop
│   │       ├── run() - main backtest loop
│   │       ├── log_iteration()
│   │       └── save_session_log()
│   │
│   ├── 🌐 INTEGRATION LAYERS
│   │   ├── llm_client.py                  # LLM communication
│   │   │   ├── LLMClient class
│   │   │   ├── extract_json_block()
│   │   │   └── extract_code_block()
│   │   │
│   │   └── data_loader.py                 # Data fetching
│   │       ├── load_data() - CCXT/CSV
│   │       ├── split_data() - train/test split
│   │       └── normalize_data()
│   │
│   ├── 📊 VALIDATION & REPORTING
│   │   ├── strategy_validator.py          # STEP B validation
│   │   │   ├── validate_strategy_2025()
│   │   │   ├── delete_failed_strategy()
│   │   │   └── save_validation_result()
│   │   │
│   │   ├── strategy_report.py             # STEP C reporting
│   │   │   ├── generate_strategy_report()
│   │   │   └── save_strategy_report()
│   │   │
│   │   └── dashboard.py                   # Dashboard HTML
│   │       ├── save_dashboard()
│   │       └── Dashboard generation logic
│   │
│
├── 📋 config_templates/                   # Configuration examples
│   ├── config_default.py                  # Default config snapshot
│   ├── config_eth_only.py                 # ETH-only example (optional)
│   └── config_msft_only.py                # MSFT-only example (optional)
│
├── 📊 backtests/                          # RESULTS (Generated automatically)
│   │
│   ├── ETH/                               # ETH/USDT strategies
│   │   ├── iterations/                    # ETH strategy iterations
│   │   │   ├── iter_001/                  # Iteration 1
│   │   │   │   ├── strategy.py            # Generated strategy code
│   │   │   │   ├── metrics.json           # Performance metrics
│   │   │   │   ├── results.json           # Full backtest output
│   │   │   │   ├── trades.csv             # Trade-by-trade log
│   │   │   │   ├── report.html            # Iteration HTML report
│   │   │   │   └── validation_2025.json   # STEP B validation result
│   │   │   ├── iter_002/
│   │   │   ├── iter_003/
│   │   │   └── ... (up to max_iterations)
│   │   │
│   │   ├── logs/                          # ETH-specific logs
│   │   │   ├── iterations.jsonl           # ETH iterations JSONL
│   │   │   └── session_20260410_*.json    # ETH session logs
│   │   │
│   │   └── reports/                       # ETH winning strategies (STEP C)
│   │       ├── strategy_report_001.html   # Winner 1 (Tailwind CSS)
│   │       ├── strategy_report_002.html   # Winner 2
│   │       └── ... (only passed strategies)
│   │
│   ├── MSFT/                              # MSFT strategies
│   │   ├── iterations/                    # MSFT iterations
│   │   ├── logs/                          # MSFT logs
│   │   └── reports/                       # MSFT winners
│   │
│   └── dashboard.html                     # Global dashboard
│       (visible metrics across all assets & iterations)
│
├── 📝 logs/                               # GLOBAL LOGGING
│   ├── iterations.jsonl                   # All iterations from all assets
│   │   (One JSON object per line)
│   │   {
│   │     "iteration": 1,
│   │     "asset": "ETH",
│   │     "timestamp": "2026-04-10T14:30:22Z",
│   │     "status": "COMPLETED",
│   │     "metrics": {...},
│   │     "decision": {...}
│   │   }
│   │
│   └── session_20260410_143022.json       # Session summary
│       {
│         "session_started": "2026-04-10T14:30:22Z",
│         "total_iterations": 42,
│         "assets_scanned": ["ETH", "MSFT"],
│         "best_sharpe": 1.45,
│         "winners": 2
│       }
│
├── 📥 data/                               # DATA FILES (Optional)
│   ├── eth_historical_2017_2024.csv       # Historical ETH/USDT
│   ├── eth_2025.csv                       # 2025 validation data
│   ├── msft_historical_2018_2024.csv      # Historical MSFT
│   └── msft_2025.csv                      # 2025 validation data
│
└── 📓 notebooks/                          # JUPYTER NOTEBOOKS (Optional)
    ├── analysis.ipynb                     # Exploratory analysis
    ├── backtest_deep_dive.ipynb           # Detailed backtest review
    └── performance_comparison.ipynb       # Cross-asset comparison
```

---

## Directory Purposes

### **Root Level** (Documentation & Config)
- **README.md** → Main project overview
- **QUICKSTART.md** → 5-minute getting started
- **requirements.txt** → Python package dependencies
- **.env.example** → Environment variable template

### **docs/** (All Documentation)
- **ARCHITECTURE.md** → System design, workflows, data flow
- **AGENTS.md** → Detailed reference for all 15 agents
- **DIRECTORY_STRUCTURE.md** → This file (what's where)
- **SETUP.md** → Installation, environment, troubleshooting
- **API.md** → Function/class signatures

### **src/** (Source Code - The Magic)
| Folder | Purpose |
|--------|---------|
| agents.py | All 15 agent class definitions |
| config.py | Configuration (models, assets, targets) |
| schema.py | Data structures (StrategySpec, etc.) |
| orchestrator.py | CEO workflow coordination |
| main.py | Main iteration loop |
| llm_client.py | LLM integration (Ollama) |
| data_loader.py | Data fetching (CCXT, CSV) |
| strategy_validator.py | 2025 validation (STEP B) |
| strategy_report.py | Report generation (STEP C) |
| dashboard.py | Dashboard HTML generation |

### **config_templates/** (Configuration Examples)
- **config_default.py** → Snapshot of current config
- **config_eth_only.py** → Example: ETH only
- **config_msft_only.py** → Example: MSFT only

### **backtests/** (Results from Strategy Scanning)

#### **backtests/ETH/iterations/**
```
iter_001/
├── strategy.py              # Generated Python code
├── metrics.json             # {"sharpe_oos": 1.25, ...}
├── results.json             # Full backtest output
├── trades.csv               # All trades
├── report.html              # Iteration HTML
└── validation_2025.json     # STEP B validation result
```

#### **backtests/ETH/logs/**
- **iterations.jsonl** → ETH-specific iteration logs
- **session_*.json** → ETH session summaries

#### **backtests/ETH/reports/**
- **strategy_report_001.html** → Winning strategy report (Tailwind CSS)
- **strategy_report_002.html** → Second winner (if exists)
- *Only contains strategies that PASSED both STEP A & STEP B*

### **backtests/dashboard.html**
- Global dashboard showing metrics across all assets
- Auto-refreshes (visible in browser)

### **logs/** (Global Logging)
- **iterations.jsonl** → All iterations from ALL assets
- **session_*.json** → Overall session summaries

### **data/** (Optional - Historical Data)
- Pre-downloaded OHLCV data (speeds up backtesting)
- Format: CSV with columns `[timestamp, open, high, low, close, volume]`

### **notebooks/** (Optional - Analysis)
- Jupyter notebooks for exploratory analysis
- Deep-dive into strategy mechanics
- Cross-asset performance comparison

---

## File Naming Conventions

### **Iteration Directories**
```
iter_001/  ← Iteration 1 (001 = zero-padded)
iter_002/  ← Iteration 2
iter_010/  ← Iteration 10
iter_022/  ← Iteration 22 (max)
```

### **Strategy Reports**
```
strategy_report_001.html    ← Winners only! (passed STEP A + STEP B)
strategy_report_eth_001.html ← Asset-specific (if multiple assets)
```

### **Logs**
```
iterations.jsonl            ← All iterations (JSONL format = one JSON per line)
session_20260410_143022.json ← Date_Time format
```

---

## Size Reference (After Running)

Approximate disk usage after scanning one asset (22 iterations):

```
backtests/ETH/iterations/     ~150 MB  (22 iterations × code + data)
backtests/ETH/logs/           ~5 MB   (JSONL logs)
backtests/ETH/reports/        ~10 MB  (HTML reports, if winners)
logs/                         ~2 MB   (Global logs)
Total                         ~170 MB
```

---

## Quick Navigation

**Looking for...**
| What | Where |
|------|-------|
| System architecture | `docs/ARCHITECTURE.md` |
| Agent reference | `docs/AGENTS.md` |
| Installation help | `docs/SETUP.md` |
| Configuration | `src/config.py` |
| Strategy code | `backtests/{ASSET}/iterations/iter_XXX/strategy.py` |
| Results | `backtests/{ASSET}/reports/strategy_report_XXX.html` |
| All metrics | `logs/iterations.jsonl` |
| Dashboard | `backtests/dashboard.html` |

---

**Last Updated:** April 10, 2026
