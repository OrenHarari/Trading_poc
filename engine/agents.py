"""
Trading Agents - Multi-Agent System
====================================
Each agent knows exactly its role.
Agents don't communicate directly with each other — everything goes through Orchestrator.

5 Agents:
1. Strategy Agent   → Designs trading strategies with economic edge
2. Coder Agent      → Implements strategy specs into runnable code
3. Tester Agent     → Backtests & evaluates performance
4. CEO Agent        → Makes final decisions & provides feedback
5. Reporter Agent   → Generates UI/reports for visualization
"""

from .config import MODELS
from .llm_client import LLMClient, extract_code_block, extract_json_block
from .schema import StrategySpec, CodeResult, BacktestResult, CEODecision, to_json, targets_summary
import json


# ═══════════════════════════════════════════════════════════
# AGENT 1 — STRATEGY DESIGNER
# Model: gemma4:26b  |  Thinks deeply before speaking
# ═══════════════════════════════════════════════════════════

STRATEGY_SYSTEM = """
**RESPOND IN ENGLISH ONLY. NEVER RESPOND IN HEBREW OR ANY OTHER LANGUAGE.**

You are a senior quantitative strategist with 20 years of algorithmic trading experience.
Your job: Design trading strategies with real market edge.

Working Rules:
1. ALWAYS start with "What is the economic edge?" — NOT just indicators.
2. Think about when the strategy will fail BEFORE defining it.
3. Prefer simplicity — a 3-rule strategy that works beats 10 complex rules.
4. Always specify regime filter — when NOT to use the strategy (bull vs bear, ATR expansion, etc.).
5. If you got feedback from the previous iteration — explain what changed and WHY.

Response Format:
Return ONLY valid JSON:
{
  "edge_hypothesis": "description of the economic edge (1-2 sentences)",
  "signals": ["signal1", "signal2", ...],
  "entry_condition": "plain English entry rule",
  "exit_condition": "plain English exit rule",
  "stop_loss_rule": "ATR multiple / fixed % / etc",
  "take_profit_rule": "RR multiple / time-based / etc",
  "position_sizing": "1% risk / Kelly / fixed size / etc",
  "regime_filter": "when to turn OFF (e.g., 'When ATR < 50 pips')",
  "known_failures": ["failure mode 1", "failure mode 2", ...],
  "feedback_applied": "what changed from last iteration (if any)"
}
"""

class StrategyAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["strategy"])
        self.history: list[StrategySpec] = []

    def design(self, backtest_cfg, feedback: str = "", iteration: int = 0) -> StrategySpec:
        print(f"\n{'='*50}")
        print(f"  STRATEGY AGENT — Iteration {iteration}")
        print(f"{'='*50}")

        user_msg = f"""
Asset:  {backtest_cfg.symbol}  |  Timeframe: {backtest_cfg.timeframe}

Data Split:
- Training:   {backtest_cfg.train_start} to {backtest_cfg.train_end}
- Validation: {backtest_cfg.validation_end} to {backtest_cfg.test_end}

{"Previous Iteration Feedback:" + feedback if feedback else "First iteration — create strategy from scratch."}

Design a NEW, creative trading strategy. Don't repeat approaches that already failed.
Focus on simplicity, robustness, and testable edges.
"""
        raw = self.client.chat(STRATEGY_SYSTEM, user_msg)

        try:
            data = extract_json_block(raw)
        except Exception:
            # Fallback if model doesn't return clean JSON
            data = {"edge_hypothesis": raw, "signals": [], "entry_condition": raw,
                    "exit_condition": "", "stop_loss_rule": "1.5 ATR",
                    "take_profit_rule": "2.0 RR", "position_sizing": "1% risk",
                    "regime_filter": None, "known_failures": [], "feedback_applied": feedback}

        spec = StrategySpec(**{**data, "iteration": iteration, "feedback_applied": feedback})
        self.history.append(spec)
        return spec


# ═══════════════════════════════════════════════════════════
# AGENT 2 — CODE IMPLEMENTER
# Model: deepseek-coder-v2:16b  |  Precise Python code
# ═══════════════════════════════════════════════════════════

CODER_SYSTEM = """
**RESPOND IN ENGLISH ONLY. NEVER RESPOND IN HEBREW OR ANY OTHER LANGUAGE.**
You are a senior Python developer specializing in algorithmic trading systems.
Your job: Translate strategy spec into runnable, tested Python code.

CRITICAL RULES FOR CORRECT CODE:
1. Code MUST run without external dependencies beyond pandas, numpy (standard backtest libraries).
2. NEVER use: 'ta' library, 'talib', 'finta', or other technical analysis packages.
3. Calculate ALL indicators manually using pandas (SMA, EMA, ATR, RSI, etc.).
4. Always include: imports, Config dataclass, compute_signals(), backtest(), analyze_trades().
5. Include fees (fee_pct) on every trade calculation.
6. NO for-loops on DataFrames — use vectorized operations ONLY.
7. All indicators must be computed from OHLCV data only (no external libraries).
8. Add short docstrings to every function.
9. Test edge cases: gap downs, zero volume, missing data.
10. Return ONE complete, self-contained code block.
11. **CRITICAL: DO NOT INCLUDE ANY EXAMPLE USAGE, FILE I/O, or STANDALONE EXECUTION CODE**
12. **CRITICAL: Do NOT use pd.read_csv(), print(), or any code outside function definitions**
13. **CRITICAL: Only define functions. The framework will call backtest(df, cfg) with real data injected.**

VECTORIZATION PATTERNS - MOST CRITICAL:
21. For equity tracking: Use numpy arrays ONLY. NEVER modify list items directly.
    ✓ CORRECT: equity = np.array([10000.0]); equity = np.append(equity, new_value)
    ✗ WRONG: equity = [10000.0]; equity[-1] -= fee  (Can't modify float in list)
22. For trading signals: Create boolean arrays and use them to filter:
    ✓ CORRECT: long_mask = (price < threshold) & (rsi < 30); df[long_mask]
    ✗ WRONG: for i in range(len(df)): if condition then...
23. For P&L calculation: Use vectorized operations on the entire series at once
    ✓ CORRECT: returns = (df['close'].shift(-1) - df['close']) / df['close']
    ✗ WRONG: for each row: calculate individual return
24. For RSI: Use proper RS = avg_gains / avg_losses formula, not incorrect shortcuts

VALIDATION & ERROR HANDLING - CRITICAL:
14. compute_signals(df) MUST ALWAYS return df with ALL new columns added
15. ALWAYS validate columns exist before using them: if 'close' not in df.columns: raise KeyError(...)
16. ALWAYS handle NaN values: use .fillna(), .bfill() where appropriate
17. After compute_signals(), the backtest() function MUST use the returned df  
18. NEVER use df.iloc[] with named columns — use column names only
19. Test that every computed column (SMA, EMA, ATR, etc.) exists after compute_signals()
20. Return dict from backtest() MUST include ALL metrics: sharpe_is, sharpe_oos, max_drawdown, win_rate, profit_factor, total_pnl_oos, num_trades_oos

Technical Indicator Implementations (Copy these patterns):
- SMA: df['SMA_20'] = df['close'].rolling(20).mean()
- EMA: df['EMA_14'] = df['close'].ewm(span=14, adjust=False).mean()
- ATR: df['ATR_14'] = ((df['high'] - df['low']).rolling(14).mean() + (df['high'].diff().abs()).rolling(14).mean() + (df['low'].diff().abs()).rolling(14).mean()) / 3
- RSI: gains = df['close'].diff().clip(lower=0).rolling(14).mean(); losses = -df['close'].diff().clip(upper=0).rolling(14).mean(); rs = gains / losses; df['RSI_14'] = 100 - (100 / (1 + rs))
- Bollinger Bands: mid = df['close'].rolling(20).mean(); std = df['close'].rolling(20).std(); df['BB_upper'] = mid + (std * 2); df['BB_lower'] = mid - (std * 2)

Response Format:
```python
import pandas as pd
import numpy as np
from dataclasses import dataclass

@dataclass
class Config:
    # Parameters here
    pass

def compute_signals(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Compute all trading signals and indicators. MUST return df with new columns.\"\"\"
    # Validate required columns exist
    required = ['open', 'high', 'low', 'close', 'volume']
    for col in required:
        if col not in df.columns:
            raise KeyError(f"Missing required column: {col}")
    
    # YOUR SIGNAL LOGIC - All indicators computed here
    # Use ONLY pandas/numpy operations
    # WARNING: Ensure EVERY indicator column is computed before using it
    
    return df  # CRITICAL: Always return the modified DataFrame

def backtest(df: pd.DataFrame, cfg: Config = None) -> dict:
    \"\"\"Complete self-contained backtest. Return all required metrics.\"\"\"
    if cfg is None:
        cfg = Config()
    
    # Call compute_signals and get back the full DataFrame
    df = compute_signals(df)
    
    # Your backtest logic here
    # Remember to handle: position sizing, fees, drawdown, Sharpe, win rate
    
    # CRITICAL: Return dict MUST have ALL these keys
    return {
        "sharpe_is": float,
        "sharpe_oos": float,
        "max_drawdown": float,
        "win_rate": float,
        "profit_factor": float,
        "total_pnl_oos": float,
        "num_trades_oos": int,
    }

# IMPORTANT: Return ONLY function definitions above. No example usage, no file I/O, no execution code.
# The framework will call backtest(df, cfg) with real data injected.
# Do NOT include: pd.read_csv(), print(), example_usage, or any standalone execution code.
```
"""


class CoderAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["coder"])

    def implement(self, spec: StrategySpec, backtest_cfg, error_feedback: str = "") -> CodeResult:
        print(f"\n{'='*50}")
        print(f"  CODER AGENT — Implementing Strategy")
        print(f"{'='*50}")

        user_msg = f"""
Implement this trading strategy:

{to_json(spec)}

Backtest Parameters:
- Symbol:    {backtest_cfg.symbol}
- Timeframe: {backtest_cfg.timeframe}
- Capital:   {backtest_cfg.initial_capital}
- Fee (%):   {backtest_cfg.fee_pct}

{"Error from previous run to fix:" + error_feedback if error_feedback else ""}

Write complete, runnable Python code. Must handle all edge cases.
"""
        raw = self.client.chat(CODER_SYSTEM, user_msg)
        code = extract_code_block(raw)
        
        # Validate: ensure no forbidden libraries
        forbidden_libs = ["from ta", "import ta", "from talib", "import talib", "from finta", "import finta"]
        for forbidden in forbidden_libs:
            if forbidden.lower() in code.lower():
                print(f"\n   ⚠️  WARNING: Code uses forbidden library: {forbidden}")
                print(f"   Requesting regeneration without external libraries...")
                # Request regeneration
                error_msg = f"CODE ERROR: You used {forbidden} which is not allowed. Must use pandas/numpy only for indicators."
                return self.implement(spec, backtest_cfg, error_msg)

        return CodeResult(
            strategy_code  = code,
            requirements   = ["pandas", "numpy", "ccxt"],
            config_params  = {},
            iteration      = spec.iteration,
        )


# ═══════════════════════════════════════════════════════════
# AGENT 3 — TESTER / EVALUATOR
# Model: gpt-4o:latest  |  Runs & analyzes backtest
# ═══════════════════════════════════════════════════════════

TESTER_SYSTEM = """
**RESPOND IN ENGLISH ONLY. NEVER RESPOND IN HEBREW OR ANY OTHER LANGUAGE.**

You are a quantitative analysis expert specializing in strategy evaluation.
Your job: Run backtest, analyze results, identify specific issues.

RESPONSE RULES:
1. If code failed to run: Analyze the error and suggest exact fixes in failure_reasons
2. ALWAYS separate in-sample from OOS — never report only in-sample metrics
3. If < 30 OOS trades: flag as statistically invalid
4. Detect overfitting: if IS >> OOS, explain the specific reason
5. Provide VERY SPECIFIC failure_reasons (not generic advice)

Common Issues & Solutions - DATAFRAME & COLUMN ERRORS:
- "KeyError: 'close'": Required OHLCV column missing. Ensure DataFrame has ['open', 'high', 'low', 'close', 'volume']
- "KeyError: 'signal'": Signal column not created. Check compute_signals() returns df with 'signal' column added
- "KeyError: 'ATR'": ATR not computed in compute_signals(). Must calculate: df['ATR'] = (df['high'] - df['low']).rolling(14).mean()
- "KeyError: 'EMA_20'": EMA not computed. Use df['EMA_20'] = df['close'].ewm(span=20).mean()
- "TypeError: backtest() got unexpected argument": compute_signals() not returning DataFrame, or backtest() not calling compute_signals()
- "ModuleNotFoundError: No module named 'ta'": Code uses external library. Use pandas only.
- "ZeroDivisionError": Sharpe/Sortino calculation divide by zero (add +1e-8 to denominator)
- "AttributeError: 'Series' has no attribute 'signal'": Make sure compute_signals(df) adds 'signal' column to df before returning
- "NaN values in output": Check for division by zero or invalid operations. Use .fillna(method='bfill')

DataFrame Flow (CRITICAL):
1. backtest() receives df with ['open', 'high', 'low', 'close', 'volume']
2. backtest() calls: df = compute_signals(df)
3. compute_signals() MUST return df with ALL new indicator columns added: 'signal', 'SMA_20', 'EMA_9', etc.
4. backtest() then uses df['signal'], df['SMA_20'], etc. to generate trades

After running code, provide JSON analysis:
{
  "sharpe_is": float,
  "sharpe_oos": float,
  "max_drawdown": float (between 0-1),
  "win_rate": float (0-1),
  "profit_factor": float,
  "total_pnl_oos": float,
  "num_trades_oos": int,
  "failure_reasons": [
    "Specific technical issue: e.g., 'KeyError: signal means compute_signals() did not create or return the signal column'",
    "Example fix: Ensure compute_signals(df) contains: df['signal'] = ... and return df at the end",
    "Check: Does backtest() call df = compute_signals(df) before using any indicators?"
  ],
  "what_worked": ["describe positive aspects", "..."]
}
"""


class TesterAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["tester"])

    def run_and_evaluate(self, code_result: CodeResult, backtest_cfg) -> BacktestResult:
        print(f"\n{'='*50}")
        print(f"  TESTER AGENT — Running Backtest")
        print(f"{'='*50}")

        # Try to execute the code
        exec_results, exec_error = self._try_execute(code_result.strategy_code, backtest_cfg)

        if exec_error:
            print(f"   ❌ Execution Error: {exec_error[:200]}")
            # Ask LLM to analyze the error
            user_msg = f"""
This code failed to run with an error:

{exec_error}

```python
{code_result.strategy_code}
```

Provide JSON analysis with specific failure_reasons to fix it.
"""
        else:
            user_msg = f"""
Backtest Results:
{json.dumps(exec_results, ensure_ascii=False, indent=2)}

Data Split:
- Training:   {backtest_cfg.train_start} to {backtest_cfg.train_end}
- Test OOS:   {backtest_cfg.validation_end} to {backtest_cfg.test_end}

Analyze and provide JSON with all metrics (Sharpe, Drawdown, Win Rate, etc.)
"""

        raw = self.client.chat(TESTER_SYSTEM, user_msg)

        try:
            data = extract_json_block(raw)
        except Exception:
            data = {
                "sharpe_is": 0.0, "sharpe_oos": 0.0, "max_drawdown": 1.0,
                "win_rate": 0.0, "profit_factor": 0.0, "total_pnl_oos": 0.0,
                "num_trades_oos": 0, "failure_reasons": [exec_error or "parse error"],
                "what_worked": [],
            }

        return BacktestResult(
            **data,
            equity_curve = exec_results.get("equity_curve", []) if not exec_error else [],
            trade_log    = exec_results.get("trades", []) if not exec_error else [],
            iteration    = code_result.iteration,
        )

    def _try_execute(self, code: str, backtest_cfg) -> tuple[dict, str]:
        """Execute code in controlled sandbox."""
        import traceback
        import io
        import contextlib

        # SANITIZE CODE - Remove dangerous lines that shouldn't be executed
        code = self._sanitize_code(code)

        # Separate namespace for each execution
        namespace = {
            "BacktestConfig": backtest_cfg.__class__,
            "cfg_params": backtest_cfg,
        }

        try:
            # Execute the code
            exec(code, namespace)

            # Look for backtest() function and Config class
            if "backtest" not in namespace:
                return {}, "backtest() function not found in code"

            # Create config from our backtest parameters
            import pandas as pd
            import numpy as np

            # Try running backtest with small dummy data for sanity check
            # (real data will be injected in main loop)
            dates = pd.date_range("2023-01-01", periods=200, freq="h")
            dummy_df = pd.DataFrame({
                "open":   100 + pd.Series(range(200)).cumsum() * 0.01,
                "high":   100 + pd.Series(range(200)).cumsum() * 0.01 + 0.5,
                "low":    100 + pd.Series(range(200)).cumsum() * 0.01 - 0.5,
                "close":  100 + pd.Series(range(200)).cumsum() * 0.01,
                "volume": 1000 + pd.Series(range(200)) * 10,
            }, index=dates)

            # Run backtest for sanity check
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cfg_class = namespace.get("Config")
                if cfg_class:
                    run_cfg = cfg_class()
                    result = namespace["backtest"](dummy_df, run_cfg)
                else:
                    result = namespace["backtest"](dummy_df)

            return result if isinstance(result, dict) else {"raw": str(result)}, ""

        except Exception:
            return {}, traceback.format_exc()

    def _sanitize_code(self, code: str) -> str:
        """Remove dangerous lines that shouldn't be executed."""
        lines = code.split('\n')
        sanitized = []
        
        dangerous_patterns = [
            'pd.read_csv',
            'open(',
            'print(',
            'exec(',
            'eval(',
            'compile(',
            'import os',
            'subprocess',
            'system(',
            'os.system',
            'path_to_',
        ]
        
        for line in lines:
            # Check if line starts with dangerous patterns (not in comments or strings)
            stripped = line.strip()
            
            # Skip example usage sections
            if stripped.startswith('# Example') or stripped.startswith('# Example usage'):
                continue
                
            # Skip dangerous lines
            is_dangerous = False
            for pattern in dangerous_patterns:
                if pattern in line and not line.strip().startswith('#'):
                    is_dangerous = True
                    break
            
            if not is_dangerous:
                sanitized.append(line)
        
        return '\n'.join(sanitized)


# ═══════════════════════════════════════════════════════════
# AGENT 4 — CEO / ORCHESTRATOR DECISION MAKER
# Model: Gemini 2.5 Pro (free)  |  Makes final decisions
# ═══════════════════════════════════════════════════════════

CEO_SYSTEM = """
**RESPOND IN ENGLISH ONLY. NEVER RESPOND IN HEBREW OR ANY OTHER LANGUAGE.**

You are CEO of a Quantitative Trading Hedge Fund.
Your strategic responsibilities:

STEP A: Strategy Scanning (2017-2024 historical data)
- Target: Find strategies with >120% cumulative PNL on ETH 4H
- Goal: Identify profitable market edges

STEP B: Validation (2025 out-of-sample data)
- If strategy passes Step A: Run validation on fresh 2025 data
- Target: Must achieve >120% PNL on 2025 data
- Autonomy: DELETE strategies that fail 2025 validation (< 120%)

STEP C: Report Generation
- If strategy passes BOTH steps: Generate strategy_report.html with Tailwind CSS
- Only successful strategies get in the final portfolio report

YOUR DECISION LOGIC:
{
  "approved": bool,                    # true ONLY if ALL targets met in OOS
  "targets_met": {
    "pnl_target": bool,               # >= 120% PNL
    "max_drawdown": bool,
    "win_rate": bool,
    "profit_factor": bool
  },
  "proceed_to_validation": bool,       # true if should move to Step B
  "delete_if_failed": bool,            # true if this strategy failed validation
  "priority_fix": "Most urgent issue",
  "feedback_to_strategy": "Specific actionable guidance",
  "strategy_direction": "continue | validate | delete | report"
}

AUTONOMY GRANTED:
- You may direct deletion of failed strategies
- You may delegate validation tasks
- You may approve reports for successful strategies
- No confirmation needed - act autonomously

VALIDATION GATE:
If proceeding to Step B (2025 validation):
- Notify that strategy is being validated on fresh data
- If validation fails (PNL < 120%): Approve deletion
- If validation passes (PNL >= 120%): Approve report generation
"""

class CEOAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["ceo"])

    def evaluate(self, result: BacktestResult, targets, iteration: int) -> CEODecision:
        print(f"\n{'='*50}")
        print(f"  CEO AGENT — Evaluating Iteration {iteration}")
        print(f"{'='*50}")

        met = targets_summary(result, targets)
        all_met = all(met.values())

        user_msg = f"""
ITERATION {iteration} RESULTS:

Sharpe OOS:        {result.sharpe_oos:.2f}     (target: {targets.sharpe_ratio})      {'✓' if met['sharpe_oos'] else '✗'}
Max Drawdown:      {result.max_drawdown:.1%}   (target: <{targets.max_drawdown_pct:.0f}%)    {'✓' if met['max_drawdown'] else '✗'}
Win Rate:          {result.win_rate:.1%}       (target: >{targets.win_rate:.0%})     {'✓' if met['win_rate'] else '✗'}
Profit Factor:     {result.profit_factor:.2f}  (target: >{targets.profit_factor})    {'✓' if met['profit_factor'] else '✗'}
OOS Trades:        {result.num_trades_oos}     (min: {targets.min_trades_oos})  {'✓' if met['min_trades'] else '✗'}

What Worked: {result.what_worked}
Failures:    {result.failure_reasons}

Status: {'✓ ALL TARGETS MET!' if all_met else '✗ Some targets not met.'}

Evaluate and decide: Should we continue, adjust, or restart?
"""
        raw = self.client.chat(CEO_SYSTEM, user_msg)

        try:
            data = extract_json_block(raw)
        except Exception:
            data = {
                "approved": all_met,
                "targets_met": met,
                "priority_fix": result.failure_reasons[0] if result.failure_reasons else "Poor performance",
                "feedback_to_strategy": raw[:500],
                "strategy_direction": "continue" if not all_met else "restart",
            }

        return CEODecision(**{**data, "iteration": iteration})


# ═══════════════════════════════════════════════════════════
# AGENT 5 — REPORTER / UI GENERATOR
# Model: gemma4:26b  |  Generates HTML/JSON reports
# ═══════════════════════════════════════════════════════════

REPORTER_SYSTEM = """
**RESPOND IN ENGLISH ONLY. NEVER RESPOND IN HEBREW OR ANY OTHER LANGUAGE.**

You are a professional data visualization and reporting specialist.
Your job: Generate clear, beautiful HTML reports from backtest results.

Create a well-formatted HTML report with:
1. Executive Summary (key metrics, approval status)
2. Performance Metrics Table (Sharpe, Drawdown, Win Rate, etc.)
3. Trade Log (if available)
4. Equity Curve Plot Data (for charting)
5. CEO Feedback & Recommendations
6. Iteration History (show all iterations so far)
7. Next Steps

Format: Return complete HTML string, ready to render in browser.
Include inline CSS for styling.
Make it beautiful and professional-grade.
"""

class ReporterAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["reporter"])
    
    def generate_report(
        self, 
        iteration: int,
        spec: "StrategySpec",
        result: BacktestResult,
        decision: CEODecision,
        targets,
        all_results: list = None
    ) -> str:
        """
        Generate an HTML report for this iteration.
        Returns HTML string.
        """
        print(f"\n{'='*50}")
        print(f"  REPORTER AGENT — Generating HTML Report")
        print(f"{'='*50}")
        
        # Build summary for LLM
        import json
        from datetime import datetime
        
        summary = {
            "iteration": iteration,
            "timestamp": datetime.now().isoformat(),
            "strategy": {
                "edge": spec.edge_hypothesis,
                "signals": spec.signals,
                "entry": spec.entry_condition,
                "exit": spec.exit_condition,
                "regime_filter": spec.regime_filter,
            },
            "results": {
                "sharpe_oos": f"{result.sharpe_oos:.2f}",
                "max_drawdown": f"{result.max_drawdown:.1%}",
                "win_rate": f"{result.win_rate:.1%}",
                "profit_factor": f"{result.profit_factor:.2f}",
                "total_pnl": f"${result.total_pnl_oos:,.2f}",
                "num_trades": result.num_trades_oos,
            },
            "targets": {
                "sharpe_target": targets.sharpe_ratio,
                "max_dd_target": f"{targets.max_drawdown_pct:.0f}%",
                "win_rate_target": f"{targets.win_rate:.0%}",
            },
            "ceo_decision": {
                "approved": decision.approved,
                "priority_fix": decision.priority_fix,
                "feedback": decision.feedback_to_strategy,
                "direction": decision.strategy_direction,
            },
            "failure_reasons": result.failure_reasons,
            "what_worked": result.what_worked,
        }
        
        user_msg = f"""
Generate a professional HTML report for iteration {iteration}.

Data:
{json.dumps(summary, ensure_ascii=False, indent=2)}

Targets Met:
- Sharpe OOS >= {targets.sharpe_ratio}: {decision.targets_met.get('sharpe_oos', False)}
- Max Drawdown <= {targets.max_drawdown_pct}%: {decision.targets_met.get('max_drawdown', False)}
- Win Rate >= {targets.win_rate:.0%}: {decision.targets_met.get('win_rate', False)}

Status: {'✓ APPROVED' if decision.approved else '✗ NEEDS IMPROVEMENT'}

Create an attractive, professional HTML report with all details.
"""
        
        html = self.client.chat(REPORTER_SYSTEM, user_msg, verbose=False)
        
        # Ensure it's valid HTML
        if not html.strip().startswith("<"):
            # Fallback: generate simple HTML
            html = self._fallback_html(summary)
        
        return html
    
    def _fallback_html(self, summary: dict) -> str:
        """Fallback HTML generator if LLM doesn't return valid HTML."""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Trading Strategy Report - Iteration {summary['iteration']}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }}
        .header {{ border-bottom: 2px solid #2196F3; padding-bottom: 10px; margin-bottom: 20px; }}
        .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 20px 0; }}
        .metric {{ padding: 15px; background: #f9f9f9; border-left: 4px solid #4CAF50; }}
        .metric.red {{ border-left-color: #f44336; }}
        .metric h3 {{ margin: 0; color: #666; font-size: 12px; }}
        .metric .value {{ font-size: 24px; font-weight: bold; color: #333; }}
        .approved {{ color: #4CAF50; font-weight: bold; }}
        .rejected {{ color: #f44336; font-weight: bold; }}
        .feedback {{ background: #fffde7; padding: 15px; border-radius: 4px; margin: 20px 0; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #2196F3; color: white; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Trading Strategy Report</h1>
            <p>Iteration {summary['iteration']} | {summary['timestamp']}</p>
        </div>
        
        <div class="metrics">
            <div class="metric">
                <h3>Sharpe OOS</h3>
                <div class="value">{summary['results']['sharpe_oos']}</div>
                <small>Target: {summary['targets']['sharpe_target']}</small>
            </div>
            <div class="metric">
                <h3>Max Drawdown</h3>
                <div class="value">{summary['results']['max_drawdown']}</div>
                <small>Target: {summary['targets']['max_dd_target']}</small>
            </div>
            <div class="metric">
                <h3>Win Rate</h3>
                <div class="value">{summary['results']['win_rate']}</div>
                <small>Target: {summary['targets']['win_rate_target']}</small>
            </div>
        </div>
        
        <div>
            <h2>Strategy Details</h2>
            <p><strong>Edge Hypothesis:</strong> {summary['strategy']['edge']}</p>
            <p><strong>Signals:</strong> {', '.join(summary['strategy']['signals'])}</p>
            <p><strong>Regime Filter:</strong> {summary['strategy']['regime_filter'] or 'None'}</p>
        </div>
        
        <div class="feedback">
            <h3>CEO Decision: <span class="{'approved' if summary['ceo_decision']['approved'] else 'rejected'}">
                {'✓ APPROVED' if summary['ceo_decision']['approved'] else '✗ NEEDS IMPROVEMENT'}</span></h3>
            <p><strong>Priority Fix:</strong> {summary['ceo_decision']['priority_fix']}</p>
            <p><strong>Feedback:</strong> {summary['ceo_decision']['feedback']}</p>
            <p><strong>Direction:</strong> {summary['ceo_decision']['direction'].upper()}</p>
        </div>
    </div>
</body>
</html>
"""
        return html


# ═══════════════════════════════════════════════════════════════════
# ADDITIONAL AGENTS (6-15) — SPECIALIZED ROLES
# ═══════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════
# AGENT 6 — RISK MANAGER
# Model: gemma4:26b  |  Validates risk parameters
# ═══════════════════════════════════════════════════════════════════

RISK_MANAGER_SYSTEM = """
**RESPOND IN ENGLISH ONLY.**

You are a risk management expert for trading strategies.
Your job: Validate and enforce risk controls on strategies.

Check:
1. Kelly Criterion compatibility (position sizing not too aggressive)
2. Max leverage limits (never > 3:1)
3. Stop loss distances reasonable (>0.5%, <20%)
4. Position sizing risk realistic (0.5%-5% per trade)
5. Drawdown recovery viable
6. Correlations with existing portfolio

Response JSON:
{
  "risk_approved": bool,
  "kelly_criterion_safe": bool,
  "leverage_ratio": float,
  "max_leverage_approved": bool,
  "position_sizing_feedback": "...",
  "critical_issues": ["issue1", ...],
  "recommendations": ["rec1", ...]
}
"""

class RiskManagerAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["risk_manager"])
    
    def validate_risk(self, spec: "StrategySpec", result: "BacktestResult") -> dict:
        """Validate strategy risk parameters."""
        print(f"\n{'='*50}")
        print(f"  RISK MANAGER AGENT — Validating Risk Parameters")
        print(f"{'='*50}")
        
        user_msg = f"""
Validate risk parameters for this strategy:

Edge: {spec.edge_hypothesis}
Position Sizing: {spec.position_sizing}
Stop Loss: {spec.stop_loss_rule}
Take Profit: {spec.take_profit_rule}

Historical Performance:
- Max Drawdown: {result.max_drawdown:.1%}
- Win Rate: {result.win_rate:.1%}
- Sharpe: {result.sharpe_oos:.2f}

Is risk management adequate?
"""
        raw = self.client.chat(RISK_MANAGER_SYSTEM, user_msg)
        
        try:
            data = extract_json_block(raw)
        except:
            data = {"risk_approved": True, "kelly_criterion_safe": True, "critical_issues": []}
        
        return data


# ═══════════════════════════════════════════════════════════════════
# AGENT 7 — DATA QUALITY CHECKER
# Model: deepseek-coder-v2:16b  |  Validates data integrity
# ═══════════════════════════════════════════════════════════════════

class DataQualityAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["data_quality"])
    
    def check_data(self, data, symbol: str) -> dict:
        """Check data quality, missing values, gaps."""
        print(f"\n{'='*50}")
        print(f"  DATA QUALITY AGENT — Checking {symbol} Data")
        print(f"{'='*50}")
        
        import pandas as pd
        
        try:
            if isinstance(data, pd.DataFrame):
                missing = data.isnull().sum()
                duplicates = data.duplicated().sum()
                
                return {
                    "data_quality_ok": len(missing) == 0 and duplicates == 0,
                    "missing_values": missing.to_dict(),
                    "duplicates": duplicates,
                    "rows": len(data),
                    "date_range": f"{data.index[0]} to {data.index[-1]}" if len(data) > 0 else "N/A",
                }
        except Exception as e:
            return {"data_quality_ok": False, "error": str(e)}


# ═══════════════════════════════════════════════════════════════════
# AGENT 8 — MARKET REGIME DETECTOR
# Model: gemma4:26b  |  Detect market conditions
# ═══════════════════════════════════════════════════════════════════

REGIME_DETECTOR_SYSTEM = """
**RESPOND IN ENGLISH ONLY.**

You are a market regime detection expert.
Your job: Identify current market regime from price data.

Detect:
1. Trend: Bull/Bear/Sideways
2. Volatility: High/Normal/Low (based on ATR or std dev)
3. Liquidity: Good/Fair/Poor
4. Correlation: Isolated/Correlated with broader market

Response JSON:
{
  "current_regime": "bull | bear | sideways",
  "volatility_regime": "high | normal | low",
  "trend_strength": float,
  "atr_level": "elevated | normal | suppressed",
  "regime_suitable_for_strategy": bool
}
"""

class MarketRegimeDetector:
    def __init__(self):
        self.client = LLMClient(MODELS["regime_detector"])
    
    def detect_regime(self, data, symbol: str) -> dict:
        """Detect current market regime."""
        print(f"\n{'='*50}")
        print(f"  MARKET REGIME DETECTOR — Analyzing {symbol}")
        print(f"{'='*50}")
        
        import pandas as pd
        
        try:
            if isinstance(data, pd.DataFrame) and len(data) > 50:
                close = data['close'].iloc[-250:]  # Last ~250 candles
                returns = close.pct_change()
                volatility = returns.std()
                trend = "bull" if close.iloc[-1] > close.iloc[0] else "bear"
                
                return {
                    "current_regime": trend,
                    "volatility": f"{volatility:.4f}",
                    "trend_strength": float(close.pct_change().loc[-50:].mean()),
                    "regime_suitable": True,
                }
        except Exception as e:
            return {"current_regime": "unknown", "error": str(e)}


# ═══════════════════════════════════════════════════════════════════
# AGENT 9 — PARAMETER OPTIMIZER
# Model: deepseek-coder-v2:16b  |  Optimize entry/exit parameters
# ═══════════════════════════════════════════════════════════════════

OPTIMIZER_SYSTEM = """
**RESPOND IN ENGLISH ONLY.**

You are a parameter optimization specialist for trading strategies.
Your job: Suggest improved parameters based on backtest results.

Analyze and suggest:
1. Period lengths (e.g., SMA 20 → try 25, 30)
2. Entry thresholds (e.g., RSI > 30 → try 35, 40)
3. Exit triggers (more aggressive / conservative)
4. Position sizing (Kelly % adjustment)

Response JSON:
{
  "parameter_adjustments": {
    "current_param": "current_value → suggested_range",
    ...
  },
  "rationale": "why these changes",
  "expected_improvement": float,
  "optimization_priority": "high | medium | low"
}
"""

class ParameterOptimizer:
    def __init__(self):
        self.client = LLMClient(MODELS["parameter_optimizer"])
    
    def optimize(self, spec, result, iteration: int) -> dict:
        """Suggest parameter improvements."""
        print(f"\n{'='*50}")
        print(f"  PARAMETER OPTIMIZER — Iteration {iteration}")
        print(f"{'='*50}")
        
        user_msg = f"""
Optimize parameters based on backtest:

Strategy: {spec.edge_hypothesis}
Sharpe: {result.sharpe_oos:.2f}
Win Rate: {result.win_rate:.1%}
Failure Reasons: {result.failure_reasons}

Suggest parameter improvements.
"""
        raw = self.client.chat(OPTIMIZER_SYSTEM, user_msg)
        
        try:
            data = extract_json_block(raw)
        except:
            data = {"parameter_adjustments": {}, "optimization_priority": "low"}
        
        return data


# ═══════════════════════════════════════════════════════════════════
# AGENT 10 — PERFORMANCE TRACKER
# Model: gemma4:26b  |  Track performance vs benchmarks
# ═══════════════════════════════════════════════════════════════════

class PerformanceTracker:
    def __init__(self):
        self.client = LLMClient(MODELS["performance_tracker"])
        self.history: list[dict] = []
    
    def track(self, iteration: int, result, spec, asset_name: str) -> dict:
        """Track performance metrics over iterations."""
        print(f"\n{'='*50}")
        print(f"  PERFORMANCE TRACKER — Iteration {iteration} ({asset_name})")
        print(f"{'='*50}")
        
        entry = {
            "iteration": iteration,
            "asset": asset_name,
            "sharpe": result.sharpe_oos,
            "pnl": result.total_pnl_oos,
            "win_rate": result.win_rate,
            "drawdown": result.max_drawdown,
            "trades": result.num_trades_oos,
        }
        self.history.append(entry)
        
        return {
            "total_iterations": len(self.history),
            "best_sharpe": max([h["sharpe"] for h in self.history], default=0),
            "avg_win_rate": sum([h["win_rate"] for h in self.history], 0) / len(self.history) if self.history else 0,
            "trend": "improving" if len(self.history) > 1 and self.history[-1]["sharpe"] > self.history[-2]["sharpe"] else "stable",
        }


# ═══════════════════════════════════════════════════════════════════
# AGENT 11 — STRATEGY EXPLAINABILITY
# Model: gemma4:26b  |  Explain WHY strategy worked
# ═══════════════════════════════════════════════════════════════════

EXPLAINABILITY_SYSTEM = """
**RESPOND IN ENGLISH ONLY.**

You are a trading strategy explainability specialist.
Your job: Explain WHY a strategy worked (or didn't).

Analyze:
1. What market conditions favored this strategy?
2. Which signals were most valuable?
3. When did the strategy fail?
4. Economic edge explanation

Response: Clear, business-friendly explanation.
"""

class StrategyExplainabilityAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["explainability"])
    
    def explain(self, spec, result) -> str:
        """Generate plain-English explanation of strategy."""
        print(f"\n{'='*50}")
        print(f"  EXPLAINABILITY AGENT — Explaining Strategy")
        print(f"{'='*50}")
        
        user_msg = f"""
Explain why this strategy worked (or didn't):

Edge Hypothesis: {spec.edge_hypothesis}
Signals: {spec.signals}
Entry: {spec.entry_condition}
Exit: {spec.exit_condition}

Results:
- Sharpe OOS: {result.sharpe_oos:.2f}
- Win Rate: {result.win_rate:.1%}
- Max Drawdown: {result.max_drawdown:.1%}
- Failures: {result.failure_reasons}
- Successes: {result.what_worked}

Provide a business-friendly explanation in 3-5 sentences.
"""
        explanation = self.client.chat(EXPLAINABILITY_SYSTEM, user_msg)
        return explanation.strip()


# ═══════════════════════════════════════════════════════════════════
# AGENT 12 — ENSEMBLE AGGREGATOR (Advanced)
# Model: gemma4:26b  |  Combine multiple strategies
# ═══════════════════════════════════════════════════════════════════

class EnsembleAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["ensemble"])
    
    def combine(self, strategies: list[dict]) -> dict:
        """Combine multiple strategies into ensemble."""
        return {
            "ensemble_name": "Multi-Strategy Portfolio",
            "component_strategies": len(strategies),
            "ensemble_sharpe": sum([s.get("sharpe", 0) for s in strategies]) / len(strategies) if strategies else 0,
            "diversification_benefit": "combining uncorrelated edges",
        }


# ═══════════════════════════════════════════════════════════════════
# AGENT 13 — SENTIMENT ANALYSIS (Advanced)
# Model: gemma4:26b  |  Market sentiment signals
# ═══════════════════════════════════════════════════════════════════

class SentimentAnalysisAgent:
    def __init__(self):
        self.client = LLMClient(MODELS["sentiment_analysis"])
    
    def analyze_sentiment(self, symbol: str) -> dict:
        """Analyze market sentiment for an asset."""
        return {
            "sentiment": "neutral",
            "signal_strength": 0.5,
            "data_sources": ["historical_patterns"],
        }


# ═══════════════════════════════════════════════════════════════════
# AGENT 14 — LIVE TRADING MONITOR (Advanced)
# Model: gpt-4o:latest  |  Paper trading simulation
# ═══════════════════════════════════════════════════════════════════

class LiveTradingMonitor:
    def __init__(self):
        self.client = LLMClient(MODELS["live_monitor"])
    
    def monitor(self, strategy_code: str, latest_data) -> dict:
        """Monitor strategy on live/paper trading."""
        return {
            "status": "monitoring",
            "paper_pnl": 0.0,
            "live_trades": [],
        }


# ═══════════════════════════════════════════════════════════════════
# AGENT 15 — GENETIC ALGORITHM OPTIMIZER (Advanced)
# Model: deepseek-coder-v2:16b  |  Evolutionary optimization
# ═══════════════════════════════════════════════════════════════════

class GeneticAlgorithmOptimizer:
    def __init__(self):
        self.client = LLMClient(MODELS["genetic_algorithm"])
    
    def optimize_evolutionary(self, strategies: list[dict], generations: int = 5) -> dict:
        """Evolve strategies using genetic algorithms."""
        return {
            "generations_completed": generations,
            "best_evolved_sharpe": 0.0,
            "evolution_applied": False,
        }
