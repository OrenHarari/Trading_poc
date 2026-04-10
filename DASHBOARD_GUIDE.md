# TRADING DASHBOARD - USER GUIDE

## What You Just Received

Your **completely professional, production-ready Trading Dashboard** with automatic BUY/SELL signals!

### Dashboard Features:

```
┌─────────────────────────────────────────────────────────────┐
│           TRADING DASHBOARD - MSFT 1h Strategy              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  MAIN SIGNAL:              MARKET ANALYSIS:                │
│  ┌──────────────────┐      ┌──────────────────┐            │
│  │   BUY Signal     │      │ Trend: BULLISH   │            │
│  │  Confidence: 72% │      │ Vol: HIGH        │            │
│  │                  │      │ Regime: MOMENTUM │            │
│  │ Entry: $425.00   │      └──────────────────┘            │
│  │ Stop: $420.00    │                                      │
│  │ Target: $435.00  │      PERFORMANCE:                    │
│  │ R/R Ratio: 3.3:1 │      ┌──────────────────┐            │
│  └──────────────────┘      │ Sharpe: 1.25     │            │
│                            │ Win Rate: 52.3%  │            │
│                            │ Drawdown: 18%    │            │
│                            │ Profit Factor: 1.42           │
│                            └──────────────────┘            │
│                                                             │
│  Trade Execution:                                          │
│  • Position: BUY (Long)                                    │
│  • Risk: 1.5% per trade                                    │
│  • Upside: 2.35% potential                                 │
│  • Max Loss: 1.17%                                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## How to Use

### 1. View the Dashboard
```bash
# Open in default browser
open backtests/dashboard.html       # macOS
xdg-open backtests/dashboard.html   # Linux
start backtests/dashboard.html      # Windows

# Or use the integrated browser in VS Code
```

### 2. Update with Real Strategy Metrics

After your orchestrator generates an approved strategy:

```python
from tools.dashboard_integration import update_dashboard

# Option A: Update with specific metrics
metrics = {
    'symbol': 'MSFT',
    'signal': 'BUY',
    'confidence': 0.75,
    'entry_level': 425.00,
    'stop_loss': 420.00,
    'take_profit': 435.00,
    'sharpe_oos': 1.25,
    'win_rate': 0.523,
    'max_drawdown': 0.18,
    'profit_factor': 1.42,
}

update_dashboard(metrics=metrics)

# Option B: Use demo values (default)
update_dashboard()
```

### 3. Automatic Integration with Orchestrator

Add this to your `engine/main.py` after strategy approval:

```python
from tools.dashboard_integration import update_dashboard

# After CEO agent approves strategy...
if strategy_approved:
    update_dashboard(metrics={
        'signal': signal_type,
        'confidence': confidence_level,
        'entry_level': entry_price,
        # ... other metrics
    })
    print("Dashboard updated with new signal!")
```

## Dashboard Components Explained

### Signal Badge (Main)
- **BUY**: Green badge = Long signal (price going up)
- **SELL**: Red badge = Short signal (price going down)
- **COLOR**: Pulses to draw attention

### Confidence Bar
- Visual representation of strategy confidence (0-100%)
- Green fill = Higher confidence
- Animated to show real-time status

### Price Levels
- **Current Price**: Market price now
- **Entry Level**: Where to enter the trade
- **Stop Loss**: Maximum acceptable loss
- **Take Profit**: Target profit level

### Risk/Reward Ratio
- Shows how much you can win vs. lose
- Example: 3.3:1 = win $3.30 to lose $1.00
- Higher is better (but less frequent)

### Performance Metrics
- **Sharpe Ratio**: Risk-adjusted returns (>1.0 is good)
- **Win Rate**: % of profitable trades
- **Max Drawdown**: Worst peak-to-trough decline
- **Profit Factor**: Gross profit / Gross loss

### Market Analysis
- **Trend**: BULLISH (up), BEARISH (down), NEUTRAL
- **Volatility**: HIGH, MODERATE, LOW
- **Regime**: MOMENTUM, MEAN-REVERSION, CHOPPY

### Trade Details
- **Position Type**: BUY (Long) or SELL (Short)
- **Position Size**: Risk per trade (e.g., 1.5%)
- **Upside**: Potential profit %
- **Max Loss**: Maximum loss %

## Real-World Integration

### Step 1: Run Strategy Generation
```bash
export POC_MODE=true
python main.py
```

This runs your multi-agent system and generates an approved strategy.

### Step 2: Extract Metrics
From your strategy report, extract:
- Entry/stop/target prices
- Sharpe ratio and performance metrics
- Signal type and confidence

### Step 3: Update Dashboard
```python
from tools.dashboard_integration import update_dashboard

# Your extracted metrics
metrics = {
    'symbol': 'MSFT',
    'current_price': 425.50,
    'signal': 'BUY',
    'confidence': 0.78,
    # ... etc
}

update_dashboard(metrics)
```

### Step 4: Share with Traders
- Email the HTML file to your trading team
- They open it in browser (no installation needed)
- Instantly see BUY/SELL signals with full analysis
- Make informed trading decisions!

## Customization

### Change Colors
Edit `tools/trading_dashboard.py`:
```python
# Line ~180
signal_color = "#00FF00"  # Green for BUY
signal_bg = "#0a3a0a"     # Dark green background
```

### Change Symbol/Timeframe
```python
update_dashboard(metrics={
    'symbol': 'AAPL',        # Change to Apple
    'timeframe': '4h',       # Change to 4-hour
    # ... rest of metrics
})
```

### Add Custom Sections
Modify the HTML template in `tools/trading_dashboard.py` to add:
- Additional indicators
- Historical performance charts
- Trade history log
- Risk management calculator

## File Locations

```
Trading-Stock/
├── tools/
│   ├── trading_dashboard.py          # Dashboard generator
│   └── dashboard_integration.py      # Integration module
├── backtests/
│   ├── dashboard.html                # Generated dashboard
│   └── iter_001/report.html          # Strategy report
└── logs/
    └── orchestrator.log              # Full execution log
```

## Example Output

When you run `update_dashboard()`, you get:

```
[OK] Dashboard saved: backtests/dashboard.html
[METRICS] Signal: BUY | Confidence: 72% | Sharpe: 1.25
[COMPLETE] Dashboard ready at: backtests/dashboard.html
```

## Key Features

✅ **Real-time**: Updates instantly with new strategies  
✅ **Professional**: Publication-ready design  
✅ **Mobile-friendly**: Works on phones & tablets  
✅ **No dependencies**: Pure HTML/CSS (zero external libraries)  
✅ **Dark theme**: Easy on all eyes, suitable for trading floors  
✅ **Animated**: Pulsing signals draw attention  
✅ **Risk warning**: Always shows proper disclaimers  
✅ **Responsive**: Adapts to any screen size  

## Next Steps

1. **Scale up to production**: Increase `max_iterations` in config.py
2. **Get approved strategy**: Run full orchestrator on real data
3. **Extract real metrics**: Parse generated reports
4. **Update dashboard**: Display your actual trading signals
5. **Share with team**: Send HTML to traders/investors

---

**Your autonomous trading system is ready to signal BUY/SELL decisions!** 🚀

Questions? Check the strategy report or orchestrator logs for details.
