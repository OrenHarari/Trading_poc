# Trading Strategy Orchestrator - Quick Start

## One Command to Run Everything

```bash
python orchestrator.py
```

This single command executes the autonomous 3-step pipeline:

## What Happens Automatically

### STEP A: Strategy Scanning (2017-2024)
- Runs multi-agent loop searching for ETH strategies
- Targets >120% annual PNL on historical data
- Each iteration:
  - Strategy Agent designs potential strategy
  - Coder Agent writes Python code
  - Tester Agent backtests on 2017-2024 data
  - CEO Agent evaluates performance
  - Reporter Agent logs results

**Success Condition:** Find strategy with PNL ≥ 120%

### STEP B: Validation on Fresh Data (2025)
- Takes winning strategy from Step A
- Tests on completely new 2025 data (out-of-sample)
- **CEO makes autonomous decision:**
  - ✅ If 2025 PNL ≥ 120%: PASS → Go to Step C
  - ❌ If 2025 PNL < 120%: FAIL → Autonomously DELETE strategy & retry Step A

### STEP C: Generate Beautiful Report
- Creates `strategy_report_XXX.html` with:
  - Tailwind CSS responsive design
  - Performance metrics dashboard
  - Trading signals visualization
  - Risk management rules
  - Historical & validation results
  - Economic edge analysis

## Monitor Progress

While running, check:

1. **Terminal Output**
   - Real-time iteration updates
   - Status badges (✅ COMPLETED, ⚠️ FAILED)
   - CEO decisions
   - 2025 validation results

2. **Live Dashboard** (every 30 seconds)
   ```
   backtests/dashboard.html
   ```
   - Summary of all iterations
   - Best performing strategies
   - Latest metrics
   - Auto-refreshes while system runs

3. **Detailed Logs**
   ```
   logs/iterations.jsonl    ← Every iteration
   logs/session_*.json      ← Session summaries
   ```

## Output Files

After successful execution:

```
backtests/
├── strategy_report_001.html    ← 🎉 FINAL REPORT (Tailwind CSS)
├── dashboard.html              ← Live monitoring dashboard
├── iter_001/                   ← Step A: Generated strategy
│   ├── strategy.py             ← Trading code
│   ├── metrics.json            ← Performance metrics
│   ├── results.json            ← Full backtest results
│   └── validation_2025.json    ← Step B validation results
└── ...other iterations...
```

## First Time Setup

1. **Environment Already Configured?**
   - ✅ Yes! Python venv is ready with all dependencies
   - Just run: `python orchestrator.py`

2. **Missing Dependencies?**
   ```bash
   pip install pandas numpy ccxt python-dotenv requests
   ```

3. **Ollama Models Missing?**
   - Check: `ollama list`
   - Need: `gemma4:26b`, `deepseek-coder-v2:16b`, `gpt-4o:latest`
   - Install: `ollama pull gemma4:26b`

## Customization

Edit `config.py` to change:

```python
# Asset pair
symbol = "ETH/USDT"  # Change to BTC/USDT, SOL/USDT, etc.

# Timeframe
timeframe = "4h"     # Change to 1h, 1d, 4d, etc.

# Performance targets
annual_return_pct = 120.0  # Change minimum PNL target

# Data ranges
train_start = "2017-01-01"    # Historical scan start
val_end = "2024-12-31"        # Historical scan end
validation_2025_start = "2025-01-01"  # New data validation start
```

## Expected Execution Time

⏱️ Per iteration: ~5-15 minutes
- Strategy design + Code generation: ~2 min
- Backtesting (27,000 candles): ~8-10 min
- Evaluation and logging: ~1 min

**First winner:** Usually iteration 3-7 (15-60 mins total)

## Understanding CEO Autonomy

The CEO Agent has full authority to:

1. **Approve Step A Winners**
   - Decision: "This strategy looks good, 120% PNL achieved"
   - Action: Approves for Step B validation

2. **Make Step B Decisions**
   - If 2025 PNL ≥ 120%: "Excellent! Proceed to reporting"
   - If 2025 PNL < 120%: "Failed validation, DELETE and continue scanning"

3. **Autonomous Deletion**
   - NO user confirmation needed
   - Auto-deletes `backtests/iter_XXX/` if failed validation
   - Restarts Step A immediately

4. **Report Generation**
   - Creates beautiful Tailwind CSS report
   - Only successful, validated strategies appear
   - Customized for email delivery

## Common Scenarios

### Scenario 1: Finding First Winner (Most Likely)
```
Iteration 1: Strategy found, 115% PNL → Not yet 120%
Iteration 2: Strategy found, 95% PNL → Too low
Iteration 3: Strategy found, 125% PNL → ✅ PASSES STEP A
  Step B: Validates on 2025 data → 118% PNL → Failed
  🔄 Auto-deleted, restarting...
Iteration 4: Strategy found, 140% PNL → ✅ PASSES STEP A
  Step B: Validates on 2025 data → 135% PNL → ✅ PASSES
  Step C: Report generated → SUCCESS
```

### Scenario 2: Multiple Failures (Normal)
- Each failed 2025 validation triggers auto-delete & restart
- System continues until a strategy passes both Steps A AND B
- Dashboard tracks all attempts

### Scenario 3: System Interrupted (Handled)
- All iteration data saved to `logs/iterations.jsonl`
- Resume with: `python orchestrator.py`
- Picks up from last iteration point

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ollama` models not found | `ollama list` then install missing |
| `CCXT` data fails | Check internet, Binance not blocked |
| Memory error (large data) | Reduce date range in config.py |
| Slow backtest | Increase timeframe (1h → 4h) |
| Always fails validation | Lower PNL target in config.py |

## Next Steps After Success

1. **Review the Report**
   - Open `strategy_report_001.html` in browser
   - Share with team

2. **Deploy the Strategy**
   - Use code from `backtests/iter_XXX/strategy.py`
   - Integrate with trading platform

3. **Run Again with Different Asset**
   - Edit `config.symbol` (e.g., "BTC/USDT")
   - Run `python orchestrator.py` again

## Questions?

- Check logs: `logs/session_*.json`
- Review iteration details: `logs/iterations.jsonl`
- Dashboard shows real-time progress: `backtests/dashboard.html`
- Code for each strategy: `backtests/iter_XXX/strategy.py`

---

**Ready? Run it:**
```bash
python orchestrator.py
```

🚀 Let the CEO orchestrate your strategy discovery!
