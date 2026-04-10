# 🔧 Setup & Installation Guide

Complete guide to installing and configuring the Trading Strategy Orchestrator.

---

## Prerequisites

- **Python 3.8+** (check: `python --version`)
- **Git** (for version control)
- **Ollama running locally** (for LLM inference)
- **Internet connection** (for market data)
- **4GB+ RAM** recommended

---

## Step 1: Clone & Setup Python Environment

### Using venv (built-in)
```bash
# Navigate to project directory
cd Trading-Stock

# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### Using conda (alternative)
```bash
conda create -n trading-stock python=3.10
conda activate trading-stock
```

---

## Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Contents of requirements.txt:**
```
requests>=2.31.0
python-dotenv>=1.0.0
pandas>=2.0.0
numpy>=1.24.0
ccxt>=4.0.0
```

Verify installation:
```bash
python -c "import pandas, numpy, ccxt; print('Dependencies OK')"
```

---

## Step 3: Setup Ollama (LLM)

### Install Ollama

1. Download from [ollama.ai](https://ollama.ai)
2. Install and start: `ollama serve`
3. Verify it's running: `curl http://localhost:11434`

### Pull Required Models

Open another terminal:

```bash
# Pull the models used by agents
ollama pull gemma4:26b           # Core agent (Strategy, CEO, Reporter)
ollama pull deepseek-coder-v2:16b # Coder + Optimizer agent
ollama pull gpt-4o:latest         # Tester + Live Monitor agent

# Verify
ollama list
```

Expected output:
```
NAME                      ID              SIZE      MODIFIED
gemma4:26b               3c27b31...      26GB      5 minutes ago
deepseek-coder-v2:16b    8e1e4cc...      16GB      5 minutes ago
gpt-4o:latest            1f5f5c2...      7GB       5 minutes ago
```

---

## Step 4: Create Environment Variables

Create `.env` file in project root:

```bash
# .env
OLLAMA_BASE_URL=http://localhost:11434

# Optional: For advanced features
CCXT_API_KEY=your_api_key_here
SENTIMENT_API_KEY=your_api_key_here
```

Or copy from template:
```bash
cp .env.example .env
```

---

## Step 5: Project Structure Setup

Create necessary directories:

```bash
python src/orchestrator.py
```

This creates:
- `backtests/ETH/` (iterations/, logs/, reports/)
- `backtests/MSFT/` (iterations/, logs/, reports/)
- `logs/`

---

## Step 6: Verify Installation

```bash
# Test all components
python -c "
from src.config import cfg, ASSETS
from src.agents import StrategyAgent, CEOAgent, TesterAgent
print('✓ Config loaded')
print('✓ Assets:', list(ASSETS.keys()))
print('✓ Agents imported successfully')
"
```

Expected output:
```
✓ Config loaded
✓ Assets: ['ETH', 'MSFT']
✓ Agents imported successfully
```

---

## Configuration

### Edit `src/config.py`

**Customize which assets to scan:**
```python
cfg.active_assets = ["ETH", "MSFT"]  # or ["ETH"] or ["MSFT"]
```

**Toggle specialized agents:**
```python
cfg.enable_risk_manager = True          # Risk validation
cfg.enable_data_quality = True          # Data checks
cfg.enable_regime_detector = True       # Market analysis
cfg.enable_parameter_optimizer = True   # Parameter tuning
cfg.enable_performance_tracker = True   # Metric tracking
cfg.enable_explainability = True        # Edge explanation

# Advanced (slower):
cfg.enable_ensemble = False             # Multi-strategy
cfg.enable_sentiment_analysis = False   # Sentiment (needs API)
cfg.enable_live_monitor = False         # Paper trading
cfg.enable_genetic_algorithm = False    # Evolutionary opt
```

**Set performance targets:**
```python
targets = PerformanceTargets(
    annual_return_pct=120.0,       # 120% PNL target
    max_drawdown_pct=25.0,         # 25% max drawdown
    win_rate=0.50,                 # 50% win rate
    profit_factor=1.2,             # 1.2x profit/loss ratio
    sharpe_ratio=1.0,              # Sharpe OOS >= 1.0
    min_trades_oos=20,             # At least 20 trades
)
```

**Customize LLM parameters:**
```python
MODELS = {
    "strategy": ModelConfig(
        name="gemma4:26b",
        temperature=0.8,   # Increase for more creative
        max_tokens=8192,
    ),
    # ... for each agent
}
```

---

## Troubleshooting

### **Issue: "ModuleNotFoundError: No module named 'pandas'"**
```bash
pip install pandas numpy ccxt requests python-dotenv
```

### **Issue: "Connection refused" (Ollama not running)**
```bash
# Terminal 1:
ollama serve

# Terminal 2:
python orchestrator.py
```

### **Issue: Model not found**
```bash
ollama list                      # Check what you have
ollama pull gemma4:26b           # Download missing
```

### **Issue: "No data available"**

Check if CCXT can fetch data:
```bash
python -c "
import ccxt
exchange = ccxt.binance()
data = exchange.fetch_ohlcv('ETH/USDT', '4h', limit=100)
print(f'Fetched {len(data)} candles')
"
```

### **Issue: Low memory during backtest**

Reduce iterations:
```python
cfg.max_iterations = 5  # Instead of 22
```

### **Issue: LLM responses too slow**

Use smaller model:
```python
MODELS["strategy"] = ModelConfig(name="mistral:latest", ...)
```

---

## Running the System

### **Phase 1: Infrastructure Setup (No Scanning)**
```bash
python src/orchestrator.py
```

Output:
```
✓ Created backtests/ETH/
✓ Created backtests/MSFT/
✓ Created logs/
✓ Assigned 11 agents
```

### **Phase 2: Strategy Scanning (When Ready)**
```bash
python src/orchestrator.py --scan
```

The system will:
1. Start STEP A (strategy scanning 2017-2024)
2. Auto-run STEP B (2025 validation)
3. Generate STEP C (reports if winners)

### **Monitor Progress**

While running, open in browser:
```
backtests/dashboard.html
```

Or check logs:
```bash
tail -f logs/iterations.jsonl
```

---

## Development

### Adding a Custom Asset

Edit `src/config.py`:
```python
ASSETS = {
    "ETH": AssetConfig(...),
    "MSFT": AssetConfig(...),
    "BTC": AssetConfig(  # ← Add new
        symbol="BTC/USDT",
        asset_name="BTC",
        asset_type="crypto",
        backtest_cfg=BacktestConfig(symbol="BTC/USDT"),
    ),
}

cfg.active_assets = ["ETH", "MSFT", "BTC"]
```

### Adding a Custom Agent

1. Create class in `src/agents.py`
2. Add model config in `src/config.py`
3. Add toggle in `OrchestratorConfig`
4. Integrate in workflow

### Using Different Data Source

Edit `src/data_loader.py` to fetch from CSV or API.

---

## Performance Tuning

**Faster (fewer quality checks):**
```python
cfg.enable_data_quality = False
cfg.enable_sentiment_analysis = False
cfg.max_iterations = 10
```

**Higher Quality (slower):**
```python
cfg.enable_parameter_optimizer = True
cfg.enable_ensemble = True
cfg.enable_genetic_algorithm = True
cfg.max_iterations = 22
```

**Balanced (default):**
```python
cfg.enable_risk_manager = True
cfg.enable_regime_detector = True
cfg.enable_explainability = True
cfg.max_iterations = 22
```

---

## Version Control

Initialize git:
```bash
git init
git add .
git commit -m "Initial commit: Trading orchestrator"
```

Ignore generated files:
```
# .gitignore
.venv/
backtests/
logs/
data/
*.csv
.env
__pycache__/
.DS_Store
```

---

## Docker (Optional)

Create `Dockerfile`:
```dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY src/ ./src/
EXPOSE 11434
CMD ["python", "src/orchestrator.py"]
```

Build & run:
```bash
docker build -t trading-orchestrator .
docker run --rm trading-orchestrator
```

---

## Next Steps

1. ✅ Python environment ready
2. ✅ Ollama models loaded
3. ✅ Project structure created
4. ⏹️ **Ready to run:** `python src/orchestrator.py --scan`

---

## Support

If issues persist:
1. Check `docs/ARCHITECTURE.md` for system overview
2. Review `docs/AGENTS.md` for agent details
3. Check logs in `logs/iterations.jsonl`

---

**Last Updated:** April 10, 2026
