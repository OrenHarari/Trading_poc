# 📊 Logging & Monitoring System

סיסטם logging מקיף לעקוב אחרי משימת גילוי האסטרטגיות של ה-CEO.

## 🚀 אופן השימוש

### 1. **ריצה של Mission**

```bash
python main.py --symbol MSFT --timeframe 1h
```

זה יתחיל את תהליך גילוי האסטרטגיה עם logging מלא.

### 2. **צפיה בריצה בזמן אמת** (טרמינל נפרד)

```bash
python monitor.py MSFT
```

זה יפתח monitor שיעדכן כל 2 שניות עם:
- Progress percentage
- Agent שעובד כרגע
- Step שמבוצע
- Metrics עדכניות
- זמן שנותר הערכה

---

## 🚨 Error Detection System

### **How It Works**

כאשר שגיאה מתרחשת אثנאי iteration:

1. **Error Detector** - מזהה את סוג השגיאה
2. **CEO Error Handler** - מחליט איך להתמודד
3. **Auto-routing** - מכוונת את התיקון לעובד הנכון

### **CEO alerts look like this:**

```
╔═══════════════════════════════════════════════════════════════╗
║           🚨 CEO ERROR ALERT — ITERATION 19                  ║
╚═══════════════════════════════════════════════════════════════╝

🎯 ERROR TYPE:        Type Mismatch
⏱️  PRIORITY:           CRITICAL
👤 AFFECTED AGENT:    Coder Agent
⚙️  ROOT CAUSE:        Code returned as CodeResult object instead of string

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 ERROR MESSAGE:
   'CodeResult' object has no attribute 'split'

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 SUGGESTED FIX:
   In agents.py CodeResult should have .to_string() or code_str attribute

📁 FILES TO CHECK:
   engine/agents.py, engine/schema.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏭️  ACTION:
   1. Review engine/agents.py
   2. Fix issue according to suggested fix
   3. Iteration 20 will retry with fixed code

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### **Known Errors & Auto-Detection**

| Error Pattern | Type | Priority | Affected Agent | Fix |
|---|---|---|---|---|
| `'CodeResult' object has no attribute 'split'` | Type Mismatch | CRITICAL | Coder Agent | Use `code.strategy_code` instead of `code` |
| `no attribute.*sharpe` | Missing Attribute | CRITICAL | Tester Agent | Check schema.py BacktestResult |
| `division by zero` | Math Error | HIGH | Tester Agent | Check for num_trades > 0 |
| `not enough data` | Data Validation | HIGH | Tester Agent | Verify DataFrame length preserved |
| `NaN` in results | Calculation Error | HIGH | Tester Agent | Check for divide by zero |

---

## 📁 קבצי ה-Logs

### **1. `logs/orchestrator.log`** (יומן ראשי)
- **מה:** כל ה-actions והsystem messages
- **יתקבל:** Python logging format
- **דוגמה:**
```
2026-04-10 19:24:32 | INFO     | ITERATION 1/22 START
2026-04-10 19:24:32 | INFO     | Strategy Agent (Design): Designing strategy
2026-04-10 19:24:35 | INFO     | Coder Agent (Implement): Converting strategy specification
2026-04-10 19:56:53 | ERROR    |   Error: 'CodeResult' object has no attribute 'split'
```

### **2. `logs/status.jsonl`** (סטטוס בזמן אמת)
- **מה:** JSON line לכל update של סטטוס
- **יתקבל:** One JSON per line
- **דוגמה:**
```json
{
  "phase": "ITERATION_LOOP",
  "current_iteration": 1,
  "max_iterations": 22,
  "progress_pct": 0.0,
  "agent_currently_working": "Strategy Agent",
  "agent_step": "Design",
  "total_approved_strategies": 0,
  "best_pnl_so_far": 0.0,
  "best_sharpe_so_far": 0.0,
  "estimated_time_remaining_min": 110.0,
  "elapsed_time_min": 0.08
}
```
**משתמש:** Real-time monitoring, dashboards, external tracking

### **3. `backtests/MSFT/logs/iterations.jsonl`** (מפורטים למחט)
- **מה:** כל agent action ותוצאה
- **יתקבל:** One detailed JSON per action
- **דוגמה:**
```json
{
  "timestamp": "2026-04-10T19:24:33.123456",
  "iteration": 1,
  "agent_name": "Strategy Agent",
  "step": "Design",
  "status": "completed",
  "details": {
    "edge_hypothesis": "Volatility compression leads to breakout momentum",
    "signals": ["BBands", "Volume", "ATR"],
    "entry_condition": "Close > Upper_BB + Volume > 1.5x"
  },
  "reason": "Iteration 1: First strategy design",
  "duration_sec": 2.3,
  "error": null
}
```
**משתמש:** Post-analysis, strategy refinement, performance tracking

### **4. `backtests/MSFT/logs/errors.jsonl`** (שגיאות מלחושות)
- **מה:** כל שגיאה שהתרחשה עם routing info
- **יתקבל:** Structured error report per line
- **דוגמה:**
```json
{
  "timestamp": "2026-04-10T19:56:53.456789",
  "iteration": 19,
  "error_type": "Type Mismatch",
  "error_message": "'CodeResult' object has no attribute 'split'",
  "affected_agent": "Coder Agent",
  "root_cause": "Code returned as CodeResult object instead of string",
  "suggested_fix": "In agents.py CodeResult should have .to_string() or code_str attribute",
  "priority": "CRITICAL",
  "related_file": "engine/agents.py, engine/schema.py"
}
```

### **5. `logs/error_summary.md`** (סיכום שגיאות)
- **מה:** Summary of all errors encountered
- **יתקבל:** Markdown report
- **Example:**
```markdown
# Error Summary Report

Generated: 2026-04-10T20:15:00
Asset: MSFT
Total Errors: 3

## Errors by Type

### Type Mismatch (3 occurrences)
- Iteration 19: 'CodeResult' object has no attribute 'split'
  - Root Cause: Code returned as CodeResult object
- Iteration 20: Same error
- Iteration 21: Same error
```

### **6. Console Output** (Print לטרמינל)
- **מה:** Beautiful real-time output with emojis
- **דוגמה:**
```
██████████████████████████████████████
  ITERATION 1/22 — Progress: 0.0%
  🎯 Searching for profitable MSFT 1h strategy
██████████████████████████████████████

  ⏳ Strategy Agent — Design
     ⏱️  Duration: 2.3s
     📌 Iteration 1: First strategy design

  ✅ Coder Agent — Implement
     ⏱️  Duration: 3.1s
     📌 Converting strategy specification to production code

  📊 BACKTEST RESULTS:
     Sharpe Ratio (OOS): 0.85
     Max Drawdown: 23.2%
     Win Rate: 52.3%
     Profit Factor: 1.42
     Total PNL (OOS): 142.8%
     Number of Trades: 47

  🤖 CEO DECISION:
     ❌ REJECTED - Back to drawing board
     💡 Feedback: Sharpe ratio too low (0.85 vs target 1.0)
```

---

## 📊 מה כל סוכן עושה ומדוע

### **1. Strategy Agent** 🧠
- **מה:** יוצר אסטרטגיה חדשה
- **מדוע:** לחפש edge חדש בשוק
- **Input:** Backtest config, feedback מ-CEO
- **Output:** Strategy spec (signals, rules, regime)
- **זמן:** ~2-5 seconds

### **2. Coder Agent** 💻
- **מה:** ממיר spec לקוד Python
- **מדוע:** יישום שניתן להריץ
- **Input:** Strategy spec
- **Output:** Vectorized pandas code
- **זמן:** ~3-8 seconds

### **3. Tester Agent** 🧪
- **מה:** רץ backtesting על 2622 נרות
- **מדוע:** להעריך ביצועי אסטרטגיה
- **Input:** Code, historical data
- **Output:** Sharpe, DD, Win Rate, PNL, etc.
- **זמן:** ~3-8 seconds

### **4. CEO Agent** 👨‍💼
- **מה:** מחליט אם strategy מאושרת
- **מדוע:** Only proceed if ALL targets met:
  - ✓ Sharpe >= 1.0
  - ✓ DD <= 25%
  - ✓ WR >= 50%
  - ✓ PF >= 1.2
  - ✓ PNL >= 150%
- **Input:** Backtest results
- **Output:** Approved/Rejected + Feedback
- **זמן:** ~1-2 seconds

### **5. Reporter Agent** 📊
- **מה:** יוצר HTML report
- **מדוע:** להציג תוצאות נוח
- **Input:** Strategy, results, CEO decision
- **Output:** strategy_report_XXX.html
- **זמן:** ~2-3 seconds

---

## 🎯 Status Messages Explained

### **Phase Messages:**
```
🚀 PHASE: DATA_LOADING_COMPLETE
📝 Loaded 2622 training candles, 860 test candles
```

### **Iteration Start:**
```
██████████████████████████████████████
  ITERATION 1/22 — Progress: 0.0%
  🎯 Searching for profitable MSFT 1h strategy
```

### **Agent Action:**
```
  ✅ Strategy Agent — Design
     ⏱️  Duration: 2.3s
     📌 Iteration 1: First strategy design
```

### **Backtest Results:**
```
  📊 BACKTEST RESULTS:
     Sharpe Ratio (OOS): 0.85
     Max Drawdown: 23.2%
     Win Rate: 52.3%
     Profit Factor: 1.42
     Total PNL (OOS): 142.8%
     Number of Trades: 47
```

### **CEO Decision:**
```
  ✅ APPROVED! Ready for Phase 2 validation
  💡 Feedback: Strategy meets all targets
  📋 Next Step: Proceed to validation
```

---

## 📈 Progress Tracking

**Status Banner** (printed every iteration):
```
╔═══════════════════════════════════════════════════════════════╗
║                    🤖 LIVE EXECUTION STATUS                   ║
├───────────────────────────────────────────────────────────────┤
║  Asset:            MSFT 1h                                    ║
║  Iteration:        1/22 (Progress: 4.5%)                     ║
║  Elapsed Time:     0.1 minutes                               ║
║  Approved:         0 strategies                              ║
║  Best Metrics:     PNL: 142.8% | Sharpe: 0.85                ║
╚═══════════════════════════════════════════════════════════════╝
```

**Understanding Progress:**
- Progress % = (current_iteration - 1) / max_iterations * 100
- After iteration 1: (1-1)/22 * 100 = 0%
- After iteration 11: (11-1)/22 * 100 = 45%
- After iteration 22: (22-1)/22 * 100 = 95% (then mission ends)

**Time Estimates:**
- ~5 minutes per iteration average
- Max 22 iterations = ~110 minutes total (~2 hours)
- But could finish much sooner if strategy found early

---

## 🔍 How to Analyze Logs

### **Check if mission succeeded:**
```bash
tail logs/orchestrator.log | grep "MISSION COMPLETE"
```

### **See all errors:**
```bash
cat backtests/MSFT/logs/errors.jsonl | jq '.'
```

### **View best metrics per iteration:**
```bash
cat backtests/MSFT/logs/iterations.jsonl | jq '.details | {sharpe: .sharpe_oos, pnl: .total_pnl_oos, wr: .win_rate}'
```

### **Check specific iteration:**
```bash
cat backtests/MSFT/logs/iterations.jsonl | jq 'select(.iteration == 5)'
```

### **See error summary:**
```bash
cat logs/error_summary.md
```

---

## 💡 What Each Log Tells You

| Log File | Purpose | When to Check |
|----------|---------|---------------|
| `orchestrator.log` | Overall mission progress | During/after mission |
| `status.jsonl` | Real-time updates | Live monitoring |
| `iterations.jsonl` | Iteration details | Post-analysis |
| `errors.jsonl` | Error tracking | When errors occur |
| `error_summary.md` | Error analysis | After mission complete |
| Console output | Human-readable status | Live development |

---

## 🎓 Example: Following Iteration 1

1. **Console shows:**
   ```
   ITERATION 1/22 — Progress: 0.0%
   ```

2. **Status.jsonl records:**
   ```json
   {"current_iteration": 1, "progress_pct": 0.0, ...}
   ```

3. **Strategy Agent logs:**
   ```json
   {"agent_name": "Strategy Agent", "step": "Design", "status": "completed", ...}
   ```

4. **Coder Agent logs:**
   ```json
   {"agent_name": "Coder Agent", "step": "Implement", "status": "completed", ...}
   ```

5. **Tester logs results:**
   ```json
   {"details": {"sharpe_oos": 0.85, "total_pnl_oos": 142.8, ...}}
   ```

6. **CEO logs decision:**
   ```json
   {"agent_name": "CEO Agent", "details": {"approved": false, "priority_fix": "Sharpe too low"}}
   ```

7. **Orchestrator.log summarizes:**
   ```
   Iteration 1: REJECTED (duration: 25.1s)
   ```

### **If Error Occurs:**

8. **Error Detector activates:**
   ```json
   {"error_type": "Type Mismatch", "priority": "CRITICAL", ...}
   ```

9. **CEO prints alert with fix suggestions**

10. **Error is logged and mission continues/stops based on severity**

---

## 🚀 To Monitor Your Specific Mission

Terminal 1 (Main mission):
```bash
python main.py --symbol MSFT --timeframe 1h
```

Terminal 2 (Live monitor):
```bash
python monitor.py MSFT
```

Terminal 3 (Check logs live):
```bash
tail -f logs/orchestrator.log   # Real-time log tail
```

Terminal 4 (Watch errors):
```bash
tail -f backtests/MSFT/logs/errors.jsonl   # Real-time errors
```

---

## 🟢 Error Recovery Strategy

**CEO Decision Logic:**

- **CRITICAL error (first time):** Continue to next iteration
- **CRITICAL error (3+ times):** STOP mission, print summary
- **HIGH priority error:** Skip current iteration, continue
- **MEDIUM priority error:** Log and continue

---

## 📌 Summary

The logging system provides:

✅ **Fine-grained tracking** - Know exactly what each agent does and why  
✅ **Real-time updates** - Live status without delays  
✅ **Error detection** - Automatic routing to right agent  
✅ **Intelligent recovery** - CEO decides when to stop vs continue  
✅ **Structured data** - JSON for easy analysis  
✅ **Human-readable** - Beautiful console output  
✅ **Complete history** - Every action recorded  
✅ **Progress monitoring** - See % complete and time remaining  

All information flows through this pipeline:
```
Agents → Logger → JSON Files → Error Handler → CEO → Console/Monitor/Analysis
```

---

**אתה יכול עכשיו לעקוב אחרי המנכל בזמן אמת עם FULL ERROR HANDLING! 🤖📊🚨**

---

## 📁 קבצי ה-Logs

### **1. `logs/orchestrator.log`** (יומן ראשי)
- **מה:** כל ה-actions והsystem messages
- **יתקבל:** Python logging format
- **דוגמה:**
```
2026-04-10 19:24:32 | INFO     | ITERATION 1/22 START
2026-04-10 19:24:32 | INFO     | Strategy Agent (Design): Designing strategy
2026-04-10 19:24:35 | INFO     | Coder Agent (Implement): Converting strategy specification
```

### **2. `logs/status.jsonl`** (סטטוס בזמן אמת)
- **מה:** JSON line לכל update של סטטוס
- **יתקבל:** One JSON per line
- **דוגמה:**
```json
{
  "phase": "ITERATION_LOOP",
  "current_iteration": 1,
  "max_iterations": 22,
  "progress_pct": 0.0,
  "agent_currently_working": "Strategy Agent",
  "agent_step": "Design",
  "total_approved_strategies": 0,
  "best_pnl_so_far": 0.0,
  "best_sharpe_so_far": 0.0,
  "estimated_time_remaining_min": 110.0,
  "elapsed_time_min": 0.08
}
```
**משתמש:** Real-time monitoring, dashboards, external tracking

### **3. `backtests/MSFT/logs/iterations.jsonl`** (מפורטים למחט)
- **מה:** כל agent action ותוצאה
- **יתקבל:** One detailed JSON per action
- **דוגמה:**
```json
{
  "timestamp": "2026-04-10T19:24:33.123456",
  "iteration": 1,
  "agent_name": "Strategy Agent",
  "step": "Design",
  "status": "completed",
  "details": {
    "edge_hypothesis": "Volatility compression leads to breakout momentum",
    "signals": ["BBands", "Volume", "ATR"],
    "entry_condition": "Close > Upper_BB + Volume > 1.5x"
  },
  "reason": "Iteration 1: First strategy design",
  "duration_sec": 2.3,
  "error": null
}
```
**משתמש:** Post-analysis, strategy refinement, performance tracking

### **4. Console Output** (Print לטרמינל)
- **מה:** Beautiful real-time output with emojis
- **דוגמה:**
```
██████████████████████████████████████
  ITERATION 1/22 — Progress: 0.0%
  🎯 Searching for profitable MSFT 1h strategy
██████████████████████████████████████

  ⏳ Strategy Agent — Design
     ⏱️  Duration: 2.3s
     📌 Iteration 1: First strategy design

  ✅ Coder Agent — Implement
     ⏱️  Duration: 3.1s
     📌 Converting strategy specification to production code

  📊 BACKTEST RESULTS:
     Sharpe Ratio (OOS): 0.85
     Max Drawdown: 23.2%
     Win Rate: 52.3%
     Profit Factor: 1.42
     Total PNL (OOS): 142.8%
     Number of Trades: 47

  🤖 CEO DECISION:
     ❌ REJECTED - Back to drawing board
     💡 Feedback: Sharpe ratio too low (0.85 vs target 1.0)
```

---

## 📊 מה כל סוכן עושה ומדוע

### **1. Strategy Agent** 🧠
- **מה:** יוצר אסטרטגיה חדשה
- **מדוע:** לחפש edge חדש בשוק
- **Input:** Backtest config, feedback מ-CEO
- **Output:** Strategy spec (signals, rules, regime)
- **זמן:** ~2-5 seconds

### **2. Coder Agent** 💻
- **מה:** ממיר spec לקוד Python
- **מדוע:** יישום שניתן להריץ
- **Input:** Strategy spec
- **Output:** Vectorized pandas code
- **זמן:** ~3-8 seconds

### **3. Tester Agent** 🧪
- **מה:** רץ backtesting על 2622 נרות
- **מדוע:** להעריך ביצועי אסטרטגיה
- **Input:** Code, historical data
- **Output:** Sharpe, DD, Win Rate, PNL, etc.
- **זמן:** ~3-8 seconds

### **4. CEO Agent** 👨‍💼
- **מה:** מחליט אם strategy מאושרת
- **מדוע:** Only proceed if ALL targets met:
  - ✓ Sharpe >= 1.0
  - ✓ DD <= 25%
  - ✓ WR >= 50%
  - ✓ PF >= 1.2
  - ✓ PNL >= 150%
- **Input:** Backtest results
- **Output:** Approved/Rejected + Feedback
- **זמן:** ~1-2 seconds

### **5. Reporter Agent** 📊
- **מה:** יוצר HTML report
- **מדוע:** להציג תוצאות נוח
- **Input:** Strategy, results, CEO decision
- **Output:** strategy_report_XXX.html
- **זמן:** ~2-3 seconds

---

## 🎯 Status Messages Explained

### **Phase Messages:**
```
🚀 PHASE: DATA_LOADING_COMPLETE
📝 Loaded 2622 training candles, 860 test candles
```

### **Iteration Start:**
```
██████████████████████████████████████
  ITERATION 1/22 — Progress: 0.0%
  🎯 Searching for profitable MSFT 1h strategy
```

### **Agent Action:**
```
  ✅ Strategy Agent — Design
     ⏱️  Duration: 2.3s
     📌 Iteration 1: First strategy design
```

### **Backtest Results:**
```
  📊 BACKTEST RESULTS:
     Sharpe Ratio (OOS): 0.85
     Max Drawdown: 23.2%
     Win Rate: 52.3%
     Profit Factor: 1.42
     Total PNL (OOS): 142.8%
     Number of Trades: 47
```

### **CEO Decision:**
```
  ✅ APPROVED! Ready for Phase 2 validation
  💡 Feedback: Strategy meets all targets
  📋 Next Step: Proceed to validation
```

---

## 📈 Progress Tracking

**Status Banner** (printed every iteration):
```
╔═══════════════════════════════════════════════════════════════╗
║                    🤖 LIVE EXECUTION STATUS                   ║
├───────────────────────────────────────────────────────────────┤
║  Asset:            MSFT 1h                                    ║
║  Iteration:        1/22 (Progress: 4.5%)                     ║
║  Elapsed Time:     0.1 minutes                               ║
║  Approved:         0 strategies                              ║
║  Best Metrics:     PNL: 142.8% | Sharpe: 0.85                ║
╚═══════════════════════════════════════════════════════════════╝
```

**Understanding Progress:**
- Progress % = (current_iteration - 1) / max_iterations * 100
- After iteration 1: (1-1)/22 * 100 = 0%
- After iteration 11: (11-1)/22 * 100 = 45%
- After iteration 22: (22-1)/22 * 100 = 95% (then mission ends)

**Time Estimates:**
- ~5 minutes per iteration average
- Max 22 iterations = ~110 minutes total (~2 hours)
- But could finish much sooner if strategy found early

---

## 🔍 How to Analyze Logs

### **Check if mission succeeded:**
```bash
tail logs/orchestrator.log | grep "MISSION COMPLETE"
```

### **See all approved strategies:**
```bash
grep '"approved": true' backtests/MSFT/logs/iterations.jsonl
```

### **View best metrics per iteration:**
```bash
cat backtests/MSFT/logs/iterations.jsonl | jq '.details | {sharpe: .sharpe_oos, pnl: .total_pnl_oos, wr: .win_rate}'
```

### **Check specific iteration:**
```bash
cat backtests/MSFT/logs/iterations.jsonl | jq 'select(.iteration == 5)'
```

---

## 💡 What Each Log Tells You

| Log File | Purpose | When to Check |
|----------|---------|---------------|
| `orchestrator.log` | Overall mission progress | During/after mission |
| `status.jsonl` | Real-time updates | Live monitoring |
| `iterations.jsonl` | Iteration details | Post-analysis |
| Console output | Human-readable status | Live development |

---

## 🎓 Example: Following Iteration 1

1. **Console shows:**
   ```
   ITERATION 1/22 — Progress: 0.0%
   ```

2. **Status.jsonl records:**
   ```json
   {"current_iteration": 1, "progress_pct": 0.0, ...}
   ```

3. **Strategy Agent logs:**
   ```json
   {"agent_name": "Strategy Agent", "step": "Design", "status": "completed", ...}
   ```

4. **Coder Agent logs:**
   ```json
   {"agent_name": "Coder Agent", "step": "Implement", "status": "completed", ...}
   ```

5. **Tester logs results:**
   ```json
   {"details": {"sharpe_oos": 0.85, "total_pnl_oos": 142.8, ...}}
   ```

6. **CEO logs decision:**
   ```json
   {"agent_name": "CEO Agent", "details": {"approved": false, "priority_fix": "Sharpe too low"}}
   ```

7. **Orchestrator.log summarizes:**
   ```
   Iteration 1: REJECTED (duration: 25.1s)
   ```

---

## 🚀 To Monitor Your Specific Mission

Terminal 1 (Main mission):
```bash
python main.py --symbol MSFT --timeframe 1h
```

Terminal 2 (Live monitor):
```bash
python monitor.py MSFT
```

Terminal 3 (Check logs live):
```bash
tail -f logs/orchestrator.log   # טאיל מורכב
```

---

## 📌 Summary

The logging system provides:

✅ **Fine-grained tracking** - Know exactly what each agent does and why  
✅ **Real-time updates** - Live status without delays  
✅ **Structured data** - JSON for easy analysis  
✅ **Human-readable** - Beautiful console output  
✅ **Complete history** - Every action recorded  
✅ **Progress monitoring** - See % complete and time remaining  

All information flows through this pipeline:
```
Agents → Logger → JSON Files → Console/Monitor/Analysis
```

---

**אתה יכול עכשיו לעקוב אחרי המנכל בזמן אמת! 🤖📊**
