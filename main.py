"""
Main Execution Wrapper - Redirects to engine.main

For backward compatibility, this module delegates all main execution
to engine/main.py.

Usage:
  python main.py
  python main.py --symbol ETH/USDT --timeframe 4h
"""

import sys
import io
from pathlib import Path

# Fix encoding for Windows
if sys.stdout.encoding is None or sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Ensure engine is importable
sys.path.insert(0, str(Path(__file__).parent))

# Re-export from engine
from engine.main import run

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Trading Agents - Strategy Scanning")
    parser.add_argument("--symbol", type=str, help="Asset symbol (e.g., ETH/USDT, MSFT)")
    parser.add_argument("--timeframe", type=str, help="Timeframe (e.g., 4h, 1d)")
    
    args = parser.parse_args()
    
    print(f"""
╔════════════════════════════════════════════════════════╗
║    Trading Stock - Autonomous Strategy Orchestrator     ║
║                                                        ║
║  New Directory Structure:                              ║
║  ├── engine/      ← Core system                        ║
║  ├── tools/       ← Utilities                          ║
║  ├── data/        ← Market data (ETH/, MSFT/)          ║
║  └── backtests/   ← Results (per asset)                ║
║                                                        ║
╚════════════════════════════════════════════════════════╝
""")
    
    # Run main execution
    result, spec, code = run(args.symbol, args.timeframe)
    
    if result:
        print("\n✅ Successfully found profitable strategy!")
    else:
        print("\n⏳ No profitable strategy found within max iterations")
"""
Main Orchestrator - Redirects to engine.main

The actual implementation is in engine/main.py
All related modules have been reorganized:
  - engine/: Core agents, config, schema, llm_client, main orchestration
  - tools/: Data loading, validation, reporting, dashboard
  - data/: Market data storage (per asset: ETH/, MSFT/)
"""

import sys
from pathlib import Path

# Ensure engine is importable
sys.path.insert(0, str(Path(__file__).parent))

# Re-export from engine
from engine.main import run, ensure_logs_dir, log_iteration, save_session_log, save_iteration, print_progress
from engine.config import cfg

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Trading Agents - Strategy Scanning")
    parser.add_argument("--symbol", type=str, help="Asset symbol (e.g., ETH/USDT, MSFT)")
    parser.add_argument("--timeframe", type=str, help="Timeframe (e.g., 4h, 1d)")
    
    args = parser.parse_args()
    
    print(f"""
╔════════════════════════════════════════════════════════╗
║    Trading Stock - Autonomous Strategy Orchestrator     ║
║                                                        ║
║  New Directory Structure:                              ║
║  ├── engine/      ← Core system                        ║
║  ├── tools/       ← Utilities                          ║
║  ├── data/        ← Market data (ETH/, MSFT/)          ║
║  └── backtests/   ← Results (per asset)                ║
║                                                        ║
╚════════════════════════════════════════════════════════╝
""")
    
    # Run main execution
    result, spec, code = run(args.symbol, args.timeframe)
    
    if result:
        print("\n✅ Successfully found profitable strategy!")
    else:
        print("\n⏳ No profitable strategy found within max iterations")


# ═════════════════════════════════════════════════════════════════
# LOGGING UTILITIES — Track every iteration for analysis
# ═════════════════════════════════════════════════════════════════

def ensure_logs_dir():
    """Create logs directory if it doesn't exist."""
    Path("logs").mkdir(exist_ok=True)


def log_iteration(iteration: int, status: str, spec=None, result=None, 
                  decision=None, error_msg: str = "", elapsed_seconds: float = 0):
    """
    Log iteration details to JSON file.
    Called after every iteration (success or failure).
    """
    ensure_logs_dir()
    
    log_entry = {
        "iteration": iteration,
        "timestamp": datetime.now().isoformat(),
        "status": status,  # "SUCCESS", "FAILED", "COMPLETED", etc.
        "elapsed_seconds": elapsed_seconds,
        "edge_hypothesis": spec.edge_hypothesis if spec else None,
        "signals": spec.signals if spec else None,
        "metrics": {
            "sharpe_oos": result.sharpe_oos if result else None,
            "sharpe_is": result.sharpe_is if result else None,
            "max_drawdown": f"{result.max_drawdown:.1%}" if result else None,
            "win_rate": f"{result.win_rate:.1%}" if result else None,
            "profit_factor": result.profit_factor if result else None,
            "total_pnl_oos": f"${result.total_pnl_oos:,.2f}" if result else None,
            "num_trades_oos": result.num_trades_oos if result else None,
        } if result else {},
        "decision": {
            "approved": decision.approved if decision else None,
            "targets_met": decision.targets_met if decision else None,
            "priority_fix": decision.priority_fix if decision else None,
        } if decision else {},
        "error": error_msg if error_msg else None,
    }
    
    # Append to iterations log
    log_file = Path("logs/iterations.jsonl")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
    
    return log_entry


def save_session_log(total_iterations: int, best_sharpe: float, all_results: list, 
                     symbol: str, timeframe: str, targets):
    """Save complete session summary to logs."""
    ensure_logs_dir()
    
    session_log = {
        "session_started": datetime.now().isoformat(),
        "total_iterations": total_iterations,
        "symbol": symbol,
        "timeframe": timeframe,
        "targets": {
            "annual_return": f"{targets.annual_return_pct:.0f}%",
            "sharpe_ratio": f"{targets.sharpe_ratio:.1f}",
            "max_drawdown": f"{targets.max_drawdown_pct:.0f}%",
            "win_rate": f"{targets.win_rate:.0%}",
        },
        "best_sharpe_oos": best_sharpe if best_sharpe > -999 else None,
        "iterations_summary": []
    }
    
    for iter_num, spec_iter, _, result_iter, decision_iter in all_results:
        session_log["iterations_summary"].append({
            "iteration": iter_num,
            "edge": spec_iter.edge_hypothesis[:80] if spec_iter.edge_hypothesis else "",
            "sharpe_oos": f"{result_iter.sharpe_oos:.2f}",
            "approved": decision_iter.approved,
        })
    
    # Save as session log
    log_file = Path(f"logs/session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(log_file, "w", encoding="utf-8") as f:
        json.dump(session_log, f, indent=2, ensure_ascii=False)
    
    return log_file


def save_iteration(
    iteration: int, 
    spec, 
    code, 
    result: BacktestResult, 
    decision: CEODecision,
    html_report: str = ""
):
    """Save each iteration to disk for future analysis & visualization."""
    path = Path(f"backtests/iter_{iteration:03d}")
    path.mkdir(parents=True, exist_ok=True)

    # Save strategy code
    (path / "strategy.py").write_text(code.strategy_code, encoding="utf-8")

    # Save metrics as JSON
    results_data = {
        "iteration":     iteration,
        "timestamp":     datetime.now().isoformat(),
        "spec":          spec.__dict__,
        "metrics": {
            "sharpe_oos":    result.sharpe_oos,
            "sharpe_is":     result.sharpe_is,
            "max_drawdown":  result.max_drawdown,
            "win_rate":      result.win_rate,
            "profit_factor": result.profit_factor,
            "total_pnl_oos": result.total_pnl_oos,
            "num_trades":    result.num_trades_oos,
        },
        "ceo_decision": decision.__dict__,
    }
    (path / "results.json").write_text(
        json.dumps(results_data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    
    # Save HTML report if provided
    if html_report:
        (path / "report.html").write_text(html_report, encoding="utf-8")
        print(f"   📊 Report saved: {path}/report.html")

    print(f"   ✓ Iteration {iteration} saved to: {path}/")


def print_progress(iteration: int, result: BacktestResult, targets):
    """Display iteration progress and metrics."""
    met = {
        "sharpe_oos": result.sharpe_oos >= targets.sharpe_ratio,
        "max_drawdown": result.max_drawdown <= targets.max_drawdown_pct / 100,
        "win_rate": result.win_rate >= targets.win_rate,
        "profit_factor": result.profit_factor >= targets.profit_factor,
    }
    
    metrics = [
        ("Sharpe OOS",    result.sharpe_oos,    targets.sharpe_ratio,      False, met["sharpe_oos"]),
        ("Drawdown",      result.max_drawdown,  targets.max_drawdown_pct/100, True, met["max_drawdown"]),
        ("Win Rate",      result.win_rate,      targets.win_rate,          False, met["win_rate"]),
        ("Profit Factor", result.profit_factor, targets.profit_factor,     False, met["profit_factor"]),
    ]

    print(f"\n  ┌────────────────────────────────────────────────┐")
    print(f"  │  ITERATION {iteration} — Results & Targets")
    print(f"  ├────────────────────────────────────────────────┤")
    
    for name, value, target, lower_is_better, is_met in metrics:
        icon = "✓" if is_met else "✗"
        
        if lower_is_better:
            comparison = "<"
        else:
            comparison = ">"
        
        if "Drawdown" in name:
            print(f"  │  {icon} {name:<14} {value:7.1%}  (target: {comparison}{target:7.1%})")
        elif "Rate" in name:
            print(f"  │  {icon} {name:<14} {value:7.1%}  (target: {comparison}{target:.1%})")
        else:
            print(f"  │  {icon} {name:<14} {value:7.2f}   (target: {comparison}{target})")
    
    print(f"  └────────────────────────────────────────────────┘")
    print(f"  └{'─'*44}┘")


def run(symbol: str = None, timeframe: str = None):
    """Main orchestrator loop."""

    # Override from CLI if provided
    if symbol:
        cfg.backtest.symbol = symbol
    if timeframe:
        cfg.backtest.timeframe = timeframe

    # Load real market data
    print(f"""
╔════════════════════════════════════════════════════════╗
║     TRADING AGENTS — Data Loading & Setup              ║
╚════════════════════════════════════════════════════════╝
""")
    
    try:
        print(f"\n📥 Loading market data...")
        print(f"   Source: {cfg.data_source.upper()}")
        print(f"   Asset:  {cfg.backtest.symbol}")
        print(f"   Range:  {cfg.backtest.train_start} to {cfg.backtest.test_end}")
        
        all_data = load_data(
            symbol=cfg.backtest.symbol,
            timeframe=cfg.backtest.timeframe,
            start_date=cfg.backtest.train_start,
            end_date=cfg.backtest.test_end,
            source=cfg.data_source
        )
        
        train_data, val_data, test_data = split_data(
            all_data,
            cfg.backtest.train_end,
            cfg.backtest.validation_end,
            cfg.backtest.test_end
        )
        
        print(f"\n✓ Data loaded successfully!")
        print(f"   Training:   {len(train_data)} candles ({train_data.index[0].date()} → {train_data.index[-1].date()})")
        print(f"   Validation: {len(val_data)} candles ({val_data.index[0].date()} → {val_data.index[-1].date()})")
        print(f"   Test/OOS:   {len(test_data)} candles ({test_data.index[0].date()} → {test_data.index[-1].date()})")
        
    except Exception as e:
        print(f"\n❌ Data loading failed: {e}")
        print(f"\n   If using CCXT:")
        print(f"   • Requires internet connection")
        print(f"   • Check CCXT availability: pip install ccxt")
        print(f"   • Try a different symbol (BTC/USDT, ETH/USDT, etc.)")
        print(f"\n   If using CSV:")
        print(f"   • Place data files in: data/ folder")
        print(f"   • Name format: data/BTC_USDT.csv (or similar)")
        print(f"   • Columns: timestamp, open, high, low, close, volume")
        
        # Use dummy data fallback for demo
        print(f"\n⚙️  Falling back to DUMMY DATA for demonstration...")
        import pandas as pd
        dates = pd.date_range("2023-01-01", periods=500, freq="h")
        dummy_df = pd.DataFrame({
            "open":   100 + pd.Series(range(500)).cumsum() * 0.01,
            "high":   100 + pd.Series(range(500)).cumsum() * 0.01 + 0.5,
            "low":    100 + pd.Series(range(500)).cumsum() * 0.01 - 0.5,
            "close":  100 + pd.Series(range(500)).cumsum() * 0.01,
            "volume": 1000 + pd.Series(range(500)) * 10,
        }, index=dates)
        all_data = dummy_df
        print(f"   ⚠️  Using synthetic data: {len(all_data)} candles")
        train_data = all_data
        val_data = all_data.tail(200)
        test_data = all_data.tail(200)

    print(f"""
╔════════════════════════════════════════════════════════╗
║        TRADING AGENTS — Multi-Iteration Loop           ║
║                                                        ║
║  Asset:     {cfg.backtest.symbol:<35}║
║  Timeframe: {cfg.backtest.timeframe:<35}║
║                                                        ║
║  Targets:                                              ║
║  • Annual Return:  {cfg.targets.annual_return_pct:>3.0f}%                                     ║
║  • Sharpe Ratio:   {cfg.targets.sharpe_ratio:>3.1f}+                                      ║
║  • Max Drawdown:   {cfg.targets.max_drawdown_pct:>3.0f}%                                      ║
║  • Win Rate:       {cfg.targets.win_rate:>3.0%}                                       ║
║                                                        ║
╚════════════════════════════════════════════════════════╝
""")

    # Create all agents
    strategy_agent = StrategyAgent()
    coder_agent    = CoderAgent()
    tester_agent   = TesterAgent()
    ceo_agent      = CEOAgent()
    reporter_agent = ReporterAgent()

    feedback = ""
    best_result = None
    best_sharpe = -999.0
    all_results = []

    for iteration in range(1, cfg.max_iterations + 1):
        start_time = time.time()
        print(f"\n{'█'*60}")
        print(f"  ITERATION {iteration}/{cfg.max_iterations} — Starting Agent Loop")
        print(f"{'█'*60}")

        spec = None
        code = None
        result = None
        decision = None
        error_msg = ""

        try:
            # ── STEP 1: Strategy Agent Designs ──────────────────────
            print(f"\n  📋 Step 1: Strategy Design")
            spec = strategy_agent.design(cfg.backtest, feedback, iteration)

            # ── STEP 2: Coder Agent Implements ──────────────────────
            print(f"\n  💻 Step 2: Code Implementation")
            code = coder_agent.implement(spec, cfg.backtest)

            # ── STEP 3: Tester Agent Evaluates ─────────────────────
            print(f"\n  🧪 Step 3: Backtest & Evaluation")
            result = tester_agent.run_and_evaluate(code, cfg.backtest)
            result.runtime_seconds = time.time() - start_time

            # Update best results tracking
            if result.sharpe_oos > best_sharpe:
                best_sharpe = result.sharpe_oos
                best_result = result
                print(f"\n  🏆 New Best Sharpe OOS: {best_sharpe:.2f}")

            # Display progress
            print_progress(iteration, result, cfg.targets)

            # ── STEP 4: CEO Agent Decides ──────────────────────────
            print(f"\n  👨‍💼 Step 4: CEO Decision")
            decision = ceo_agent.evaluate(result, cfg.targets, iteration)

            # ── STEP 5: Reporter Generates Report ──────────────────
            print(f"\n  📊 Step 5: Generate Report")
            html_report = ""
            if cfg.generate_html:
                html_report = reporter_agent.generate_report(
                    iteration, spec, result, decision, cfg.targets, all_results
                )

            # Save iteration with report
            if cfg.save_all_strategies:
                save_iteration(iteration, spec, code, result, decision, html_report)
            
            all_results.append((iteration, spec, code, result, decision))

            # ✅ LOG THIS ITERATION
            elapsed = time.time() - start_time
            log_iteration(iteration, "COMPLETED", spec, result, decision, "", elapsed)
            print(f"  📝 Logged to: logs/iterations.jsonl")
            
            # 📊 UPDATE DASHBOARD
            try:
                dashboard_path = save_dashboard()
                print(f"  📊 Dashboard updated: dashboard.html")
            except Exception as e:
                print(f"  ⚠️  Dashboard update failed: {str(e)[:100]}")

            # Check for approval
            if decision.approved:
                print(f"""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║  ✓✓✓ SUCCESS! ALL TARGETS MET IN ITERATION {iteration}!  ║
║                                                      ║
║  📈 Sharpe OOS:      {result.sharpe_oos:.2f}                    ║
║  💰 Total PnL OOS:   ${result.total_pnl_oos:,.2f}              ║
║  🎯 Win Rate:        {result.win_rate:.1%}                    ║
║  📉 Max Drawdown:    {result.max_drawdown:.1%}                    ║
║                                                      ║
║  Strategy saved to: backtests/iter_{iteration:03d}/     ║
║  Report:            backtests/iter_{iteration:03d}/report.html ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
""")
                # Log success
                log_iteration(iteration, "SUCCESS_ALL_TARGETS_MET", spec, result, decision, "", elapsed)
                return result, spec, code

            # Prepare feedback for next iteration
            feedback = f"""
FEEDBACK FROM ITERATION {iteration}:

Priority Issue: {decision.priority_fix}

Recommendations:
{decision.feedback_to_strategy}

Direction: {decision.strategy_direction}
"""
            print(f"\n  ⏱️  Iteration time: {elapsed:.0f}s")

        except Exception as e:
            elapsed = time.time() - start_time
            error_msg = str(e)[:500]
            
            print(f"\n  ❌ Error in iteration {iteration}:")
            print(f"     {error_msg[:200]}")
            
            # ❌ LOG ERROR
            log_iteration(iteration, "FAILED", spec, result, decision, error_msg, elapsed)
            print(f"  📝 Logged error to: logs/iterations.jsonl")
            
            feedback = f"ERROR: {error_msg[:300]} — Try a different approach."
            import traceback
            traceback.print_exc()

    # ════════════════════════════════════════════════════════════════════════
    # MAX ITERATIONS REACHED — Create Final Summary Report
    # ════════════════════════════════════════════════════════════════════════
    
    print(f"""
╔════════════════════════════════════════════════════════╗
║                                                        ║
║       MAX ITERATIONS REACHED: {cfg.max_iterations} Attempts Complete                ║
║                                                        ║
║  STATUS: No strategy met all targets                  ║
║  Next Steps: Analysis & Strategy Adjustment Needed    ║
║                                                        ║
╚════════════════════════════════════════════════════════╝
""")

    # Create final summary report
    summary_report = {
        "session_status": "INCOMPLETE - Max iterations reached",
        "total_iterations": cfg.max_iterations,
        "timestamp": datetime.now().isoformat(),
        "asset": cfg.backtest.symbol,
        "timeframe": cfg.backtest.timeframe,
        "targets": {
            "annual_return": f"{cfg.targets.annual_return_pct:.0f}%",
            "sharpe_ratio": f"{cfg.targets.sharpe_ratio:.1f}",
            "max_drawdown": f"{cfg.targets.max_drawdown_pct:.0f}%",
            "win_rate": f"{cfg.targets.win_rate:.0%}",
        },
        "best_result": {
            "sharpe_oos": best_sharpe if best_sharpe > -999 else None,
            "iteration": None,
        },
        "all_iterations": []
    }

    # Collect all iteration data
    if best_result:
        summary_report["best_result"]["iteration"] = best_result.iteration
        
    for iter_num, spec_iter, _, result_iter, decision_iter in all_results:
        summary_report["all_iterations"].append({
            "iteration": iter_num,
            "edge_hypothesis": spec_iter.edge_hypothesis[:100] if spec_iter.edge_hypothesis else "",
            "sharpe_oos": f"{result_iter.sharpe_oos:.2f}",
            "max_drawdown": f"{result_iter.max_drawdown:.1%}",
            "win_rate": f"{result_iter.win_rate:.1%}",
            "approved": decision_iter.approved,
        })

    # Save final summary
    summary_path = Path(f"backtests/FINAL_SUMMARY.json")
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary_report, f, indent=2, ensure_ascii=False)

    # ✅ SAVE SESSION LOG
    session_log_file = save_session_log(
        cfg.max_iterations, best_sharpe, all_results,
        cfg.backtest.symbol, cfg.backtest.timeframe, cfg.targets
    )
    
    # 📊 FINAL DASHBOARD UPDATE
    try:
        dashboard_path = save_dashboard()
        print(f"\n  📊 Final Dashboard: {dashboard_path}")
        print(f"  🔗 Open in browser: file:///{Path(dashboard_path).absolute()}")
    except Exception as e:
        print(f"\n  ⚠️  Dashboard save failed: {e}")

    print(f"""
╔════════════════════════════════════════════════════════╗
║                    ANALYSIS                           ║
╠════════════════════════════════════════════════════════╣
║                                                        ║
║  Best Sharpe OOS:  {best_sharpe:.2f} (Target: {cfg.targets.sharpe_ratio:.1f}+)        ║
║  Iterations Run:   {cfg.max_iterations}/22                                  ║
║                                                        ║
║  📋 LOGS & REPORTS:                                    ║
║  • logs/iterations.jsonl   ← Line-by-line iteration log║
║  • {str(session_log_file).split('/')[-1]:<38}║
║  • backtests/FINAL_SUMMARY.json                       ║
║                                                        ║
║  📊 What to do next:                                   ║
║                                                        ║
║  1. Review logs/iterations.jsonl for each step        ║
║  2. Check each iteration in backtests/iter_XXX/       ║
║  3. Adjust strategy targets (may be too aggressive)   ║
║  4. Try different asset or timeframe                  ║
║  5. Increase max_iterations to 50-100                 ║
║  6. Loosen performance targets slightly               ║
║                                                        ║
║  Files saved:                                          ║
║  • backtests/FINAL_SUMMARY.json                       ║
║  • backtests/iter_001/ through iter_{cfg.max_iterations:03d}/         ║
║                                                        ║
╚════════════════════════════════════════════════════════╝
""")

    return best_result, None, None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trading Multi-Agent System")
    parser.add_argument("--symbol",    default=None, help="Asset symbol (e.g., BTC/USDT, ETH/USDT)")
    parser.add_argument("--timeframe", default=None, help="Timeframe (e.g., 1h, 4h, 1d)")
