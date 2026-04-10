"""
Trading Agents - Main Orchestrator
====================================
The main loop. Runs all agents sequentially until PNL targets are met.

Usage:
    python main.py

Or with specific asset:
    python main.py --symbol BTC/USDT --timeframe 4h
"""

import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from .config import cfg
from .agents import StrategyAgent, CoderAgent, TesterAgent, CEOAgent, ReporterAgent
from .schema import BacktestResult, CEODecision, to_json
from .logger import OrchestratorLogger
from .error_handler import CEOErrorHandler

# Import from tools using absolute imports
import sys
from pathlib import Path
from dataclasses import asdict
_tools_path = str(Path(__file__).parent.parent / "tools")
if _tools_path not in sys.path:
    sys.path.insert(0, _tools_path)

from data_loader import load_data, split_data
from dashboard import save_dashboard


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
            "max_drawdown": f"{result.max_drawdown:.1%}" if result and result.max_drawdown is not None else None,
            "win_rate": f"{result.win_rate:.1%}" if result and result.win_rate is not None else None,
            "profit_factor": result.profit_factor if result else None,
            "total_pnl_oos": f"${result.total_pnl_oos:,.2f}" if result and result.total_pnl_oos is not None else None,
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
        
        # Handle empty validation set (if validation_end == train_end)
        if len(val_data) > 0:
            print(f"   Validation: {len(val_data)} candles ({val_data.index[0].date()} → {val_data.index[-1].date()})")
        else:
            print(f"   Validation: (skipped - validation_end == train_end)")
        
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
    
    # 🚀 Initialize comprehensive logger
    logger = OrchestratorLogger(
        asset=cfg.backtest.symbol,
        timeframe=cfg.backtest.timeframe,
        max_iterations=cfg.max_iterations
    )
    
    logger.log_phase_start(
        "DATA_LOADING_COMPLETE",
        f"Loaded {len(train_data)} training candles, {len(test_data)} test candles"
    )
    
    logger.print_status_banner()
    
    # 🚨 Initialize CEO Error Handler for intelligent error routing
    error_handler = CEOErrorHandler(asset=cfg.backtest.symbol)

    feedback = ""
    best_result = None
    best_sharpe = -999.0
    all_results = []

    for iteration in range(1, cfg.max_iterations + 1):
        start_time = time.time()
        logger.log_iteration_start(iteration)

        spec = None
        code = None
        result = None
        decision = None
        error_msg = ""

        try:
            # ── STEP 1: Strategy Agent Designs ──────────────────────
            logger.log_status_update(
                agent_working="Strategy Agent",
                agent_step="Design",
                phase="ITERATION_LOOP"
            )
            
            spec = strategy_agent.design(cfg.backtest, feedback, iteration)
            
            logger.log_agent_action(
                agent_name="Strategy Agent",
                step="Design",
                status="completed",
                details={
                    "edge_hypothesis": spec.edge_hypothesis,
                    "signals": spec.signals[:3] if len(spec.signals) > 3 else spec.signals,
                    "entry_condition": spec.entry_condition[:100] + "..." if len(spec.entry_condition) > 100 else spec.entry_condition,
                },
                reason=f"Iteration {iteration}: Designing strategy with feedback from previous iterations" if feedback else f"Iteration {iteration}: First strategy design",
                duration_sec=2.0
            )

            # ── STEP 2: Coder Agent Implements ──────────────────────
            logger.log_status_update(
                agent_working="Coder Agent",
                agent_step="Implement",
                phase="ITERATION_LOOP"
            )
            
            code = coder_agent.implement(spec, cfg.backtest)
            
            logger.log_agent_action(
                agent_name="Coder Agent",
                step="Implement",
                status="completed",
                details={
                    "language": "Python",
                    "lines_of_code": len(code.strategy_code.split('\n')),
                    "uses_indicators": "compute_signals" in code.strategy_code,
                },
                reason="Converting strategy specification to production code",
                duration_sec=3.0
            )

            # ── STEP 3: Tester Agent Evaluates ─────────────────────
            logger.log_status_update(
                agent_working="Tester Agent",
                agent_step="Backtest",
                phase="ITERATION_LOOP"
            )
            
            result = tester_agent.run_and_evaluate(code, cfg.backtest)
            result.runtime_seconds = time.time() - start_time
            
            logger.log_backtest_results({
                'sharpe_oos': result.sharpe_oos,
                'sharpe_is': result.sharpe_is,
                'max_drawdown': result.max_drawdown,
                'win_rate': result.win_rate,
                'profit_factor': result.profit_factor,
                'total_pnl_oos': result.total_pnl_oos,
                'num_trades_oos': result.num_trades_oos,
            })
            
            logger.log_agent_action(
                agent_name="Tester Agent",
                step="Backtest",
                status="completed",
                details={
                    "sharpe_oos": f"{result.sharpe_oos:.2f}" if result.sharpe_oos is not None else "N/A",
                    "max_drawdown": f"{result.max_drawdown:.1%}" if result.max_drawdown is not None else "N/A",
                    "win_rate": f"{result.win_rate:.1%}" if result.win_rate is not None else "N/A",
                    "total_pnl_oos": f"{result.total_pnl_oos:.1f}%" if result.total_pnl_oos is not None else "N/A",
                    "trades": result.num_trades_oos if result.num_trades_oos is not None else 0,
                },
                reason="Executing backtest on historical data to evaluate strategy performance",
                duration_sec=time.time() - start_time
            )

            # Update best results tracking
            if result.sharpe_oos is not None and result.sharpe_oos > best_sharpe:
                best_sharpe = result.sharpe_oos
                best_result = result
                print(f"\n  🏆 New Best Sharpe OOS: {best_sharpe:.2f}")

            # Display progress
            print_progress(iteration, result, cfg.targets)

            # ── STEP 4: CEO Agent Decides ──────────────────────────
            logger.log_status_update(
                agent_working="CEO Agent",
                agent_step="Decision",
                phase="ITERATION_LOOP"
            )
            
            decision = ceo_agent.evaluate(result, cfg.targets, iteration)
            
            logger.log_agent_action(
                agent_name="CEO Agent",
                step="Decision",
                status="completed",
                details={
                    "approved": decision.approved,
                    "targets_met": decision.targets_met,
                    "proceed_to_validation": decision.proceed_to_validation,
                },
                reason=f"Evaluate if all targets met. Priority: {decision.priority_fix}",
                duration_sec=1.0
            )
            
            approval_status = logger.log_ceo_decision(asdict(decision))

            # ── STEP 5: Reporter Generates Report ──────────────────
            logger.log_status_update(
                agent_working="Reporter Agent",
                agent_step="Report",
                phase="ITERATION_LOOP"
            )
            
            html_report = ""
            if cfg.generate_html:
                html_report = reporter_agent.generate_report(
                    iteration, spec, result, decision, cfg.targets, all_results
                )
                logger.log_agent_action(
                    agent_name="Reporter Agent",
                    step="Report",
                    status="completed",
                    details={
                        "format": "HTML",
                        "file": f"backtests/{cfg.backtest.symbol}/reports/strategy_report_{iteration:03d}.html",
                    },
                    reason="Generating comprehensive HTML report for stakeholder review",
                    duration_sec=2.0
                )

            # Save iteration with report
            if cfg.save_all_strategies:
                save_iteration(iteration, spec, code, result, decision, html_report)
            
            all_results.append((iteration, spec, code, result, decision))

            # ✅ LOG THIS ITERATION
            elapsed = time.time() - start_time
            iteration_outcome = logger.log_iteration_complete(
                approved=decision.approved,
                proceed_to_validation=decision.proceed_to_validation
            )
            
            log_iteration(iteration, "COMPLETED", spec, result, decision, "", elapsed)
            
            # 📊 UPDATE DASHBOARD
            try:
                dashboard_path = save_dashboard()
            except Exception as e:
                pass

            # Check for approval
            if decision.approved:
                logger.log_mission_summary("SUCCESS - STRATEGY APPROVED")
                # 📊 Print error dashboard if any errors occurred
                if error_handler.error_count_by_type:
                    error_handler.print_error_dashboard()
                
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
            import traceback
            full_traceback = traceback.format_exc()
            
            # 🚨 CEO ERROR HANDLING — Get intelligent routing
            should_continue, action_msg = error_handler.handle_iteration_error(
                error_msg=full_traceback,
                iteration=iteration,
                agent="Strategy/Coder/Tester Agent"
            )
            
            logger.log_agent_action(
                agent_name="System",
                step="Exception",
                status="failed",
                details={"error_type": type(e).__name__},
                reason="Unexpected error during iteration",
                error=error_msg
            )
            
            # ❌ LOG ERROR
            log_iteration(iteration, "FAILED", spec, result, decision, error_msg, elapsed)
            
            if not should_continue:
                logger.log_mission_summary("STOPPED_DUE_TO_CRITICAL_ERROR")
                error_handler.print_error_dashboard()
                return None, None, None
            
            feedback = f"ERROR: {error_msg[:300]} — Try a different approach."
            import traceback
            traceback.print_exc()

    # ════════════════════════════════════════════════════════════════════════
    # MAX ITERATIONS REACHED — Create Final Summary Report
    # ════════════════════════════════════════════════════════════════════════
    
    logger.log_mission_summary("MAX_ITERATIONS_REACHED")
    
    # 📊 Print error dashboard
    error_handler.print_error_dashboard()
    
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
