# 🚀 Trading Strategy Orchestrator - Multi-Asset Edition

**Autonomous AI-driven strategy discovery, validation, and optimization system for cryptocurrency and stock markets.**

---

## 📋 Quick Overview

This project implements a **CEO-managed multi-agent system** that autonomously:
- ✅ **Designs** trading strategies with economic edge (Strategy Agent)
- ✅ **Implements** strategies in production-ready Python (Coder Agent)
- ✅ **Backtests** on historical data with rigorous validation (Tester Agent)
- ✅ **Validates** winners on fresh 2025 out-of-sample data
- ✅ **Manages risk** with Kelly Criterion & leverage controls (Risk Manager)
- ✅ **Optimizes parameters** for maximum Sharpe ratio (Parameter Optimizer)
- ✅ **Generates reports** with Tailwind CSS visualization (Reporter Agent)

**Assets Supported:** ETH/USDT (4H), MSFT (daily), and extensible to any symbol

---

## 🏛️ Project Structure

```
Trading-Stock/                    # Root project folder
│
├── 📖 README.md                  # This file
├── 📖 QUICKSTART.md              # Getting started guide
├── .env.example                  # Environment variables template
├── requirements.txt              # Python dependencies
│
├── 📁 docs/                      # Documentation (CLEANCODE)
│   ├── ARCHITECTURE.md           # System design & workflows
│   ├── AGENTS.md                 # 15-agent detailed reference
│   ├── DIRECTORY_STRUCTURE.md    # Full file tree documentation
│   ├── SETUP.md                  # Installation instructions
│   └── API.md                    # Function/class API reference
│
├── 📁 src/                       # Source code (CORE LOGIC)
│   ├── agents.py                 # All 15 Agent classes
│   ├── config.py                 # Configuration & asset registry
│   ├── main.py                   # Main orchestration loop
│   ├── orchestrator.py           # CEO workflow coordination
│   ├── schema.py                 # Data structures (StrategySpec, etc.)
│   ├── llm_client.py             # LLM integration (Ollama)
│   ├── data_loader.py            # Data fetching (CCXT, CSV)
│   ├── dashboard.py              # HTML dashboard generation
│   ├── strategy_validator.py     # 2025 validation logic
│   ├── strategy_report.py        # Winning strategy reports
│   └── __init__.py               # Package init
│
├── 📁 config_templates/          # Configuration examples
│   ├── config_default.py         # Default configuration
│   └── assets_registry.json      # Asset definitions (future)
│
├── 📁 backtests/                 # Results & outputs (GENERATED)
│   ├── ETH/                      # ETH/USDT strategies
│   │   ├── iterations/           # Iteration directories (iter_001/, iter_002/, etc.)
│   │   ├── logs/                 # Asset-specific logs
│   │   └── reports/              # Winning strategy HTML reports
│   ├── MSFT/                     # MSFT strategies
│   │   ├── iterations/
│   │   ├── logs/
│   │   └── reports/
│   └── dashboard.html            # Main performance dashboard
│
├── 📁 logs/                      # Global system logs
│   ├── iterations.jsonl          # All iterations (one JSON per line)
│   └── session_*.json            # Session summaries
│
├── 📁 data/                      # Data files (GENERATED)
│   ├── eth_data.csv              # Historical ETH/USDT data
│   └── msft_data.csv             # Historical MSFT data
│
└── 📁 notebooks/                 # Jupyter notebooks (OPTIONAL)
    └── analysis.ipynb            # Example analysis notebook
```

---

## 🎯 Key Concepts

### **Three-Step Pipeline**

| Step | Purpose | Data | Output |
|------|---------|------|--------|
| **STEP A** | Strategy Scanning | 2017-2024 historical | Profitable strategy (>120% PNL) |
| **STEP B** | Out-of-Sample Validation | 2025 fresh data | Confirmed profitable |
| **STEP C** | Report Generation | Historical + 2025 results | Beautiful HTML strategy report |

### **15 Agents Coordinated by CEO**

**Core Agents (5):** Strategy, Coder, Tester, CEO, Reporter  
**Specialized Agents (6):** Risk Manager, Data Quality, Regime Detector, Parameter Optimizer, Performance Tracker, Explainability  
**Advanced Agents (4):** Ensemble, Sentiment Analysis, Live Monitor, Genetic Algorithm  

👉 See [docs/AGENTS.md](docs/AGENTS.md) for detailed reference.

---

## 🚀 Quick Start

### 1. **Setup Infrastructure** (Organization & Agent Assignment)
```bash
python src/orchestrator.py
```
This creates:
- Asset-specific directories (backtests/ETH/, backtests/MSFT/)
- Agent task assignments
- Logging structure

### 2. **Run Strategy Scanning** (When Ready - NOT YET)
```bash
python src/orchestrator.py --scan
```

This launches:
- Strategy discovery loop (STEP A)
- 2025 validation (STEP B)
- Report generation (STEP C)

---

## 🔧 Configuration

Edit **`src/config.py`** to control:

```python
# Which assets to scan
cfg.active_assets = ["ETH", "MSFT"]

# Which specialized agents to enable
cfg.enable_risk_manager = True          # Risk validation
cfg.enable_data_quality = True          # Data integrity checks
cfg.enable_regime_detector = True       # Market condition analysis
cfg.enable_parameter_optimizer = True   # Entry/exit tuning
cfg.enable_performance_tracker = True   # Metric tracking
cfg.enable_explainability = True        # Edge explanation

# Advanced features (slower)
cfg.enable_ensemble = False             # Multi-strategy combination
cfg.enable_sentiment_analysis = False   # Market sentiment
cfg.enable_live_monitor = False         # Paper trading
cfg.enable_genetic_algorithm = False    # Evolutionary optimization
```

---

## 📊 Asset Configuration

Two assets pre-configured:

**ETH/USDT** (Crypto)
- Timeframe: 4H
- Symbol: ETH/USDT
- Historical: 2017-2024
- Target PNL: 120%+

**MSFT** (Stock - for testing!)
- Timeframe: Daily
- Symbol: MSFT
- Historical: 2018-2024
- Target PNL: 120%+

To add more assets, edit **`src/config.py`** ASSETS registry.

---

## 📖 Documentation

| Document | Purpose |
|----------|---------|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design, workflows, data flow |
| [docs/AGENTS.md](docs/AGENTS.md) | 15-agent reference with system prompts |
| [docs/DIRECTORY_STRUCTURE.md](docs/DIRECTORY_STRUCTURE.md) | Full file tree + descriptions |
| [docs/SETUP.md](docs/SETUP.md) | Installation, environment setup, troubleshooting |
| [docs/API.md](docs/API.md) | Function signatures & usage examples |
| [QUICKSTART.md](QUICKSTART.md) | Get up & running in 5 minutes |

---

## 🔌 Technology Stack

| Component | Technology |
|-----------|-----------|
| **LLMs** | Ollama (gemma4:26b, deepseek-coder-v2:16b, gpt-4o) |
| **Data** | CCXT (crypto), pandas (stocks) |
| **Backtesting** | pandas + numpy (manual CalCS) |
| **UI** | Tailwind CSS, HTML5 |
| **Logging** | JSONL format |
| **Python** | 3.8+ with venv |

---

## 📋 System Requirements

- Python 3.8+
- Ollama running locally (http://localhost:11434)
- 4GB+ RAM
- Internet (for data fetching)

---

## 🤖 Agent System Architecture

```
                    ┌─────────────┐
                    │  CEO AGENT  │◄──── Orchestrates all decisions
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
    ┌───▼────┐      ┌──────▼────┐      ┌────▼───┐
    │Strategy │◄─────┤  Feedback  │◄────│ Tester │
    │ Agent   │      │   Loop     │     │ Agent  │
    └───┬────┘      └──────▲────┘      └────┬───┘
        │                   │                │
        │           ┌──────────────┐        │
        └──────────►│ Coder Agent  │◄───────┘
                    └──────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
    ┌───▼─────┐      ┌────▼────┐      ┌─────▼──┐
    │Risk Mgr │      │Regime   │      │Parameter
    │         │      │Detector │      │Optimizer│
    └─────────┘      └─────────┘      └─────────┘
        │                  │                   │
        └──────────────────┼───────────────────┘
                           │
                    ┌──────▼──────┐
                    │  Reporter   │
                    │   Agent     │
                    └─────────────┘
```

---

## 📊 Example Output

After successful strategy discovery:

```
backtests/ETH/reports/
├── strategy_report_001.html      # Winning strategy (Tailwind CSS)
├── strategy_report_002.html      # Second winner
└── dashboard.html

logs/
├── iterations.jsonl              # All iteration history
└── session_20260410_143022.json  # Session metrics
```

---

## 🛠️ Development Notes

### **Adding a New Asset**
1. Edit `src/config.py` ASSETS registry
2. Add data source in `src/data_loader.py` if needed
3. Create new folder: `backtests/{SYMBOL}/`
4. Run orchestrator setup

### **Adding a New Agent**
1. Create Agent class in `src/agents.py`
2. Add model config in `src/config.py`
3. Add toggle in `OrchestratorConfig`
4. Integrate in workflow functions

### **Customizing Targets**
```python
# src/config.py
targets = PerformanceTargets(
    annual_return_pct=120.0,
    max_drawdown_pct=25.0,
    win_rate=0.50,
    profit_factor=1.2,
    sharpe_ratio=1.0,
)
```

---

## 🔐 Privacy & Security

- ✅ All LLM calls run locally (Ollama)
- ✅ No external API calls (except CCXT for data)
- ✅ No data leaves your machine
- ✅ .env file for API keys (if needed)

---

## 📝 License

[Add your license here]

---

## 🤝 Contributing

[Add contribution guidelines]

---

## 📧 Questions?

See [docs/SETUP.md](docs/SETUP.md) for troubleshooting or check individual agent docs in [docs/AGENTS.md](docs/AGENTS.md).

---

**Last Updated:** April 10, 2026  
**Status:** Infrastructure Ready ✅ | Scanning: Ready (pending execution ⏹️)
