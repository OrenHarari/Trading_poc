"""
Autonomous Strategy Orchestrator
=================================
CEO oversees multi-asset strategy scanning with agent coordination.

STEP 0: SETUP (NEW)
- Create asset-specific directories
- Assign tasks to specialized agents
- Validate data quality per asset

STEP A: STRATEGY SCANNING (2017-2024)
- Scan for profitable strategies per asset
- Check risk management, parameters, regime

STEP B: OUT-OF-SAMPLE VALIDATION (2025)
- Validate on fresh data

STEP C: REPORT GENERATION
- Generate winning strategy reports

AUTONOMY: CEO coordinates all agents. No confirmation needed.
"""

import json
from pathlib import Path
from datetime import datetime

from .config import cfg, ASSETS
from .agents import (
    StrategyAgent, CoderAgent, TesterAgent, CEOAgent, ReporterAgent,
    RiskManagerAgent, DataQualityAgent, MarketRegimeDetector, ParameterOptimizer,
    PerformanceTracker, StrategyExplainabilityAgent, EnsembleAgent
)
from .schema import BacktestResult, CEODecision

# Import from tools using absolute imports
import sys
from pathlib import Path
_tools_path = str(Path(__file__).parent.parent / "tools")
if _tools_path not in sys.path:
    sys.path.insert(0, _tools_path)

from strategy_validator import validate_strategy_2025, delete_failed_strategy, save_validation_result
from strategy_report import save_strategy_report
from dashboard import save_dashboard


def setup_asset_structure():
    """
    STEP 0: Setup asset-specific directory structure
    Creates backtests/ETH/, backtests/MSFT/, etc.
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    STEP 0: INFRASTRUCTURE SETUP — Asset Organization         ║
║                                                              ║
║  CEO is setting up directory structure for each asset...     ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    for asset_name, asset_cfg in ASSETS.items():
        assets_to_scan = cfg.active_assets if cfg.active_assets else list(ASSETS.keys())
        
        if asset_name not in assets_to_scan:
            continue
        
        asset_dir = Path(f"backtests/{asset_name}")
        asset_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (asset_dir / "iterations").mkdir(exist_ok=True)
        (asset_dir / "logs").mkdir(exist_ok=True)
        (asset_dir / "reports").mkdir(exist_ok=True)
        
        print(f"\n  ✓ Created structure for {asset_name}:")
        print(f"    📁 backtests/{asset_name}/")
        print(f"       ├── iterations/")
        print(f"       ├── logs/")
        print(f"       └── reports/")
    
    # Create global logs
    Path("logs").mkdir(exist_ok=True)
    
    print(f"\n  ✓ Global logging directory: logs/")


def assign_agent_tasks():
    """
    STEP 0B: CEO assigns tasks to specialized agents
    Coordinating which agents to run per asset
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    STEP 0B: CEO AGENT TASK ASSIGNMENT                        ║
║                                                              ║
║  CEO is delegating tasks to specialized agents...            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    tasks = {
        "CORE_AGENTS": [
            "✓ Strategy Agent      → Designs trading strategies",
            "✓ Coder Agent         → Implements strategy code",
            "✓ Tester Agent        → Backtests & evaluates",
            "✓ CEO Agent           → Makes strategic decisions",
            "✓ Reporter Agent      → Generates reports",
        ],
        "SPECIALIZED_AGENTS": [],
    }
    
    if cfg.enable_risk_manager:
        tasks["SPECIALIZED_AGENTS"].append("✓ Risk Manager        → Validates risk parameters")
    if cfg.enable_data_quality:
        tasks["SPECIALIZED_AGENTS"].append("✓ Data Quality Agent  → Checks data integrity")
    if cfg.enable_regime_detector:
        tasks["SPECIALIZED_AGENTS"].append("✓ Regime Detector     → Analyzes market conditions")
    if cfg.enable_parameter_optimizer:
        tasks["SPECIALIZED_AGENTS"].append("✓ Parameter Optimizer → Tunes entry/exit")
    if cfg.enable_performance_tracker:
        tasks["SPECIALIZED_AGENTS"].append("✓ Performance Tracker → Tracks metrics")
    if cfg.enable_explainability:
        tasks["SPECIALIZED_AGENTS"].append("✓ Explainability      → Explains strategy edge")
    if cfg.enable_ensemble:
        tasks["SPECIALIZED_AGENTS"].append("⊡ Ensemble Agent      → Combines strategies (Advanced)")
    if cfg.enable_sentiment_analysis:
        tasks["SPECIALIZED_AGENTS"].append("⊡ Sentiment Analysis  → Market sentiment (Advanced)")
    if cfg.enable_live_monitor:
        tasks["SPECIALIZED_AGENTS"].append("⊡ Live Monitor        → Paper trading (Advanced)")
    if cfg.enable_genetic_algorithm:
        tasks["SPECIALIZED_AGENTS"].append("⊡ Genetic Algorithm   → Evolutionary optimization (Advanced)")
    
    print("\n  CORE AGENTS (Always active):")
    for task in tasks["CORE_AGENTS"]:
        print(f"    {task}")
    
    print("\n  SPECIALIZED AGENTS (Configurable):")
    if tasks["SPECIALIZED_AGENTS"]:
        for task in tasks["SPECIALIZED_AGENTS"]:
            print(f"    {task}")
    else:
        print("    (None enabled - set in config.py)")
    
    print(f"\n  📊 Assets to Scan: {', '.join(cfg.active_assets)}")
    print(f"  🔄 Max Iterations per Asset: {cfg.max_iterations}")
    
    return tasks


def run_strategy_scan():
    """
    STEP A: Scan ETH 4H/Daily (2017-2024) for strategies with >120% PNL
    Run iterative agent loop until target found or max iterations reached
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           STEP A: STRATEGY SCANNING (2017-2024)              ║
║                                                              ║
║  Asset:     {cfg.backtest.symbol}                                          ║
║  Timeframe: {cfg.backtest.timeframe}                                         ║
║  Target:    Find strategies with >120% PNL                  ║
║  Data:      2017-01-01 to 2024-12-31                        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    from main import run
    result, spec, code = run()
    
    return result, spec, code


def step_b_validate(iteration: int, spec, code, result):
    """
    STEP B: Validate strategy on 2025 data (out-of-sample)
    If validation fails, delete strategy autonomously and return to Step A
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║      STEP B: VALIDATION GATE (2025 Out-of-Sample Data)       ║
║                                                              ║
║  Strategy from Iteration {iteration} — Testing on fresh 2025 data         ║
║  Target: Must maintain >120% PNL on unseen data             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    validation_result = validate_strategy_2025(iteration, code.strategy_code, cfg.backtest)
    
    save_validation_result(iteration, validation_result)
    
    if not validation_result.get("passed"):
        print(f"\n  ❌ VALIDATION FAILED — Deleting strategy {iteration}...")
        delete_failed_strategy(iteration)
        return False, validation_result
    else:
        print(f"\n  ✅ VALIDATION PASSED — Strategy {iteration} is profitable!")
        return True, validation_result


def step_c_report(iteration: int, spec, result, validation_result):
    """
    STEP C: Generate strategy report with Tailwind CSS
    Only called for strategies that passed both Step A and B
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       STEP C: REPORT GENERATION (Winning Strategy)           ║
║                                                              ║
║  Strategy #{iteration} — APPROVED FOR PORTFOLIO              ║
║  Generating strategy_report.html with Tailwind CSS...        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    report_path = save_strategy_report(iteration, spec, result, validation_result)
    print(f"\n  ✅ Report generated: {report_path}")
    print(f"  📊 Open in browser: file:///{Path(report_path).absolute()}")
    
    return report_path


def create_autonomous_orchestrator():
    """
    Main autonomous orchestrator - CEO coordinates Steps 0 → A → B → C
    
    STEP 0: Infrastructure setup + agent coordination
    STEP A: Scan for profitable strategies
    STEP B: Validate on 2025 data
    STEP C: Generate reports
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🤖 AUTONOMOUS STRATEGY ORCHESTRATOR — Multi-Asset Edition   ║
║                                                              ║
║   CEO PERMISSIONS:                                           ║
║   ✓ Create asset-specific directories                        ║
║   ✓ Coordinate specialized agents                            ║
║   ✓ Scan multiple assets sequentially                        ║
║   ✓ Delete failed strategies autonomously                    ║
║   ✓ Generate winning strategy reports                        ║
║   ✓ NO user confirmation needed                              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    # ═══════════════════════════════════════════════════════════
    # STEP 0: Infrastructure Setup
    # ═══════════════════════════════════════════════════════════
    print("\n\n" + "="*60)
    print("INITIALIZING INFRASTRUCTURE")
    print("="*60)
    
    print("\n📋 STEP 0A — Creating Asset Directory Structure...")
    setup_asset_structure()
    
    print("\n\n📋 STEP 0B — CEO Assigning Agent Tasks...")
    tasks = assign_agent_tasks()
    
    print("\n" + "="*60)
    print("INFRASTRUCTURE READY ✓")
    print("="*60)
    
    print(f"""
    
    Ready to proceed with strategy scanning:
    
    ✓ Directory structure created for each asset
    ✓ Specialized agents assigned to tasks
    ✓ CEO monitoring all iterations
    
    Next: python orchestrator.py --run-scan
    
    """)
    
    # Note: Actual strategy scanning starts in run_continuous_scanning()
    return {
        "status": "INFRASTRUCTURE_READY",
        "assets_to_scan": cfg.active_assets,
        "tasks_assigned": len(tasks["CORE_AGENTS"]) + len(tasks["SPECIALIZED_AGENTS"]),
    }


def run_continuous_scanning():
    """
    Main autonomous orchestrator - CEO coordinates Steps A → B → C
    for all active assets
    """
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           STRATEGY SCANNING LOOP — CEO Controlling            ║
║                                                              ║
║           Assets to Scan: {', '.join(cfg.active_assets)}
║           Max Iterations: {cfg.max_iterations}
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    # STEP A: Scan for profitable strategies
    result, spec, code = run_strategy_scan()
    
    if result is None:
        print("\n❌ No profitable strategy found in Step A")
        return None
    
    # Get iteration number from latest successful strategy
    iterations_log = Path("logs/iterations.jsonl")
    if not iterations_log.exists():
        print("No iterations found")
        return None
    
    # Find last successful iteration
    last_iteration = 0
    with open(iterations_log, "r") as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                if data.get("status") == "COMPLETED":
                    last_iteration = data.get("iteration", 0)
    
    if last_iteration == 0:
        print("No completed iterations found")
        return None
    
    # STEP B: Validate on 2025 data
    print(f"\n{'='*60}")
    passed_validation, validation_result = step_b_validate(last_iteration, spec, code, result)
    
    if not passed_validation:
        print("\n  ⚠️  Strategy failed 2025 validation")
        print("\n  🔄 Restarting Step A...")
        # Could recursively call step_a again for continuous scanning
        return None
    
    # STEP C: Generate report for winner
    report_path = step_c_report(last_iteration, spec, result, validation_result)
    
    # Generate final dashboard
    try:
        from dashboard import save_dashboard
        dashboard_path = save_dashboard()
        print(f"\n📊 Final Dashboard: {dashboard_path}")
    except:
        pass
    
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║              🎉 ORCHESTRATION COMPLETE                       ║
║                                                              ║
║  ✅ Strategy #{last_iteration} APPROVED                      ║
║  ✅ Passed 2025 Validation with {validation_result.get('pnl_2025', 0):.1f}% PNL    ║
║  ✅ Report: strategy_report_{last_iteration}.html            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    return report_path


if __name__ == "__main__":
    import sys
    
    print("🚀 Starting Autonomous Strategy Orchestrator...\n")
    
    # STEP 0: Always run setup first
    print("PHASE 1: INFRASTRUCTURE SETUP")
    print("-" * 60)
    setup_result = create_autonomous_orchestrator()
    
    if setup_result and setup_result["status"] == "INFRASTRUCTURE_READY":
        print("\n\n" + "="*60)
        print("✅ INFRASTRUCTURE SETUP COMPLETE")
        print("="*60)
        print(f"""
        
Assets configured:     {', '.join(cfg.active_assets)}
Specialized agents:    {setup_result['tasks_assigned']} active
Directory structure:   OK ✓

To start strategy scanning, run:
  python orchestrator.py --scan
        """)
        
        # Check if user wants to run scanning now
        if "--scan" in sys.argv:
            print("\n\n" + "="*60)
            print("PHASE 2: STRATEGY SCANNING")
            print("-" * 60)
            run_continuous_scanning()
        else:
            print("\n💡 Tip: Ready to scan. Use --scan flag to start:\n  python orchestrator.py --scan")
    else:
        print("\n❌ Infrastructure setup failed")
        sys.exit(1)
