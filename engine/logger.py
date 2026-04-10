"""
Comprehensive Logging System for Trading Strategy Orchestrator
==============================================================
Real-time status tracking, progress monitoring, agent actions, and decision logging.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional
import sys


# ═══════════════════════════════════════════════════════════════════════════════
# STRUCTURED LOGGING DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class AgentAction:
    """Record of what an agent did and why"""
    timestamp: str
    iteration: int
    agent_name: str  # e.g., "Strategy Agent", "Coder Agent", "Tester Agent"
    step: str        # e.g., "Design", "Implement", "Backtest", "Decision"
    status: str      # "in_progress", "completed", "failed"
    details: Dict[str, Any]  # What the agent did
    reason: str      # Why they did it
    duration_sec: float = 0.0
    error: Optional[str] = None


@dataclass
class IterationLog:
    """Complete log of one iteration (1 design cycle)"""
    iteration: int
    asset: str
    timeframe: str
    start_time: str
    end_time: Optional[str] = None
    duration_sec: float = 0.0
    
    # Phase tracking
    strategy_design: Optional[AgentAction] = None
    code_implementation: Optional[AgentAction] = None
    backtest_execution: Optional[AgentAction] = None
    ceo_decision: Optional[AgentAction] = None
    
    # Results
    backtest_results: Optional[Dict[str, Any]] = None
    ceo_decision_result: Optional[Dict[str, Any]] = None
    
    # Status
    success: bool = False
    approved: bool = False
    next_iteration: bool = False


@dataclass
class ExecutionStatus:
    """Real-time execution status"""
    phase: str           # "SETUP", "DATA_LOADING", "ITERATION_LOOP", "COMPLETED", "FAILED"
    current_iteration: int
    max_iterations: int
    progress_pct: float
    
    agent_currently_working: str
    agent_step: str
    
    total_approved_strategies: int = 0
    best_pnl_so_far: float = 0.0
    best_sharpe_so_far: float = 0.0
    
    estimated_time_remaining_min: float = 0.0
    elapsed_time_min: float = 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# ORCHESTRATOR LOGGER
# ═══════════════════════════════════════════════════════════════════════════════

class OrchestratorLogger:
    """
    Central logging hub for the entire trading system.
    
    Logs to:
    1. logs/orchestrator.log - All messages (DEBUG level)
    2. logs/status.jsonl - Real-time status updates (one JSON per line)
    3. backtests/{ASSET}/logs/iterations.jsonl - Per-asset iteration details
    4. Console - Formatted output for human readability
    """
    
    def __init__(self, asset: str, timeframe: str, max_iterations: int = 22):
        self.asset = asset
        self.timeframe = timeframe
        self.max_iterations = max_iterations
        
        # Paths
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)
        
        self.asset_logs_dir = Path(f"backtests/{asset}/logs")
        self.asset_logs_dir.mkdir(parents=True, exist_ok=True)
        
        self.main_log_file = self.logs_dir / "orchestrator.log"
        self.status_file = self.logs_dir / "status.jsonl"
        self.iterations_file = self.asset_logs_dir / "iterations.jsonl"
        
        # Setup Python logging
        self._setup_logging()
        
        # Tracking
        self.current_iteration = 0
        self.start_time = datetime.now()
        self.iteration_start_time = None
        
        self.approved_count = 0
        self.best_pnl = 0.0
        self.best_sharpe = 0.0
        
        self.logger = logging.getLogger("CEOOrchestrator")
        
    def _setup_logging(self):
        """Configure Python logging"""
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler - all messages
        fh = logging.FileHandler(self.main_log_file, encoding='utf-8')
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(formatter)
        
        # Console handler - important messages
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.INFO)
        ch.setFormatter(formatter)
        
        logger = logging.getLogger("CEOOrchestrator")
        logger.setLevel(logging.DEBUG)
        logger.addHandler(fh)
        logger.addHandler(ch)
    
    # ─────────────────────────────────────────────────────────────────────────
    # PHASE LOGGING
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_phase_start(self, phase: str, description: str):
        """Log start of execution phase"""
        msg = f"{'═'*70}\n"
        msg += f"  🚀 PHASE: {phase}\n"
        msg += f"  📝 {description}\n"
        msg += f"{'═'*70}\n"
        print(msg)
        self.logger.info(f"PHASE START: {phase} - {description}")
    
    def log_phase_end(self, phase: str, success: bool = True):
        """Log end of execution phase"""
        status = "✅ SUCCESS" if success else "❌ FAILED"
        msg = f"\n{status} — {phase} completed\n"
        print(msg)
        self.logger.info(f"PHASE END: {phase} - {status}")
    
    # ─────────────────────────────────────────────────────────────────────────
    # ITERATION TRACKING
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_iteration_start(self, iteration: int):
        """Log start of new iteration"""
        self.current_iteration = iteration
        self.iteration_start_time = datetime.now()
        
        progress = (iteration - 1) / self.max_iterations * 100
        
        msg = f"\n{'█'*70}\n"
        msg += f"  ITERATION {iteration}/{self.max_iterations} — Progress: {progress:.1f}%\n"
        msg += f"  🎯 Searching for profitable {self.asset} {self.timeframe} strategy\n"
        msg += f"{'█'*70}\n"
        print(msg)
        
        self.logger.info(f"═"*70)
        self.logger.info(f"ITERATION {iteration}/{self.max_iterations} START")
        self.logger.info(f"Progress: {progress:.1f}%")
    
    # ─────────────────────────────────────────────────────────────────────────
    # AGENT ACTION LOGGING
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_agent_action(self, 
                        agent_name: str,
                        step: str,
                        status: str,
                        details: Dict[str, Any],
                        reason: str,
                        duration_sec: float = 0.0,
                        error: Optional[str] = None):
        """
        Log what an agent did and why.
        
        Args:
            agent_name: "Strategy Agent", "Coder Agent", etc.
            step: "Design", "Implement", "Backtest", "Decision"
            status: "in_progress", "completed", "failed"
            details: What they produced (strategy spec, code, results, etc.)
            reason: Why they did it
            duration_sec: How long it took
            error: Any error that occurred
        """
        timestamp = datetime.now().isoformat()
        
        action = AgentAction(
            timestamp=timestamp,
            iteration=self.current_iteration,
            agent_name=agent_name,
            step=step,
            status=status,
            details=details,
            reason=reason,
            duration_sec=duration_sec,
            error=error
        )
        
        # Console output
        status_emoji = "⏳" if status == "in_progress" else "✅" if status == "completed" else "❌"
        print(f"\n  {status_emoji} {agent_name} — {step}")
        print(f"     ⏱️  Duration: {duration_sec:.1f}s")
        print(f"     📌 Reason: {reason}")
        
        if error:
            print(f"     ❌ Error: {error}")
        
        # File logging (JSONL)
        action_json = json.dumps(asdict(action), ensure_ascii=False, indent=None)
        self._append_to_file(self.iterations_file, action_json)
        
        # Main log
        self.logger.info(f"{agent_name} ({step}): {reason}")
        if error:
            self.logger.error(f"  Error: {error}")
    
    # ─────────────────────────────────────────────────────────────────────────
    # BACKTEST RESULTS LOGGING
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_backtest_results(self, results: Dict[str, Any]):
        """
        Log backtest execution results.
        
        Results should contain:
        - sharpe_is, sharpe_oos
        - max_drawdown
        - win_rate
        - profit_factor
        - total_pnl_oos
        - num_trades_oos
        """
        print(f"\n  📊 BACKTEST RESULTS:")
        sharpe_val = results.get('sharpe_oos', 0) or 0
        dd_val = results.get('max_drawdown', 0) or 0
        wr_val = results.get('win_rate', 0) or 0
        pf_val = results.get('profit_factor', 0) or 0
        pnl_val = results.get('total_pnl_oos', 0) or 0
        nt_val = results.get('num_trades_oos', 0) or 0
        
        print(f"     Sharpe Ratio (OOS): {sharpe_val:.2f}")
        print(f"     Max Drawdown: {dd_val:.2%}")
        print(f"     Win Rate: {wr_val:.1%}")
        print(f"     Profit Factor: {pf_val:.2f}")
        print(f"     Total PNL (OOS): {pnl_val:.1f}%")
        print(f"     Number of Trades: {nt_val}")
        
        self.logger.info(f"Backtest Results: Sharpe={sharpe_val:.2f}, "
                        f"DD={dd_val:.2%}, "
                        f"PNL={pnl_val:.1f}%")
        
        # Track best metrics
        pnl = results.get('total_pnl_oos', 0) or 0
        sharpe = results.get('sharpe_oos', 0) or 0
        
        if pnl > self.best_pnl:
            self.best_pnl = pnl
            print(f"     🏆 NEW BEST PNL: {self.best_pnl:.1f}%")
        
        if sharpe > self.best_sharpe:
            self.best_sharpe = sharpe
            print(f"     🏆 NEW BEST SHARPE: {self.best_sharpe:.2f}")
    
    # ─────────────────────────────────────────────────────────────────────────
    # CEO DECISION LOGGING
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_ceo_decision(self, decision: Dict[str, Any]):
        """
        Log CEO's strategic decision.
        
        Decision should contain:
        - approved: bool
        - proceed_to_validation: bool
        - priority_fix: str
        - feedback_to_strategy: str
        - strategy_direction: str (continue/stop/pivot)
        """
        print(f"\n  🤖 CEO DECISION:")
        
        approved = decision.get('approved', False)
        proceed = decision.get('proceed_to_validation', False)
        
        if approved:
            print(f"     ✅ APPROVED! Ready for Phase 2 validation")
            self.approved_count += 1
        else:
            print(f"     ❌ REJECTED - Back to drawing board")
        
        print(f"     💡 Feedback: {decision.get('priority_fix', 'N/A')}")
        print(f"     📋 Next Step: {decision.get('strategy_direction', 'continue')}")
        
        self.logger.info(f"CEO Decision: approved={approved}, proceed={proceed}, "
                        f"feedback='{decision.get('priority_fix', 'N/A')}'")
        
        return approved and proceed
    
    # ─────────────────────────────────────────────────────────────────────────
    # REAL-TIME STATUS UPDATES
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_status_update(self, 
                         agent_working: str = "",
                         agent_step: str = "",
                         phase: str = ""):
        """
        Log real-time execution status for monitoring.
        Updates status.jsonl file.
        """
        elapsed = (datetime.now() - self.start_time).total_seconds() / 60
        
        progress = (self.current_iteration - 1) / self.max_iterations * 100
        
        # Estimate remaining time (rough: 5 min per iteration)
        remaining_iterations = (self.max_iterations - self.current_iteration + 1)
        est_remaining = remaining_iterations * 5
        
        status = ExecutionStatus(
            phase=phase or "ITERATION_LOOP",
            current_iteration=self.current_iteration,
            max_iterations=self.max_iterations,
            progress_pct=progress,
            agent_currently_working=agent_working,
            agent_step=agent_step,
            total_approved_strategies=self.approved_count,
            best_pnl_so_far=self.best_pnl,
            best_sharpe_so_far=self.best_sharpe,
            estimated_time_remaining_min=est_remaining,
            elapsed_time_min=elapsed
        )
        
        status_json = json.dumps(asdict(status), ensure_ascii=False, indent=None)
        self._append_to_file(self.status_file, status_json)
    
    # ─────────────────────────────────────────────────────────────────────────
    # ITERATION COMPLETION
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_iteration_complete(self, 
                              approved: bool,
                              proceed_to_validation: bool = False):
        """Log end of iteration with outcome"""
        duration = (datetime.now() - self.iteration_start_time).total_seconds()
        
        if approved and proceed_to_validation:
            msg = f"\n  ✅ ITERATION {self.current_iteration} — APPROVED & PROCEEDING TO VALIDATION"
            print(msg)
            self.logger.info(f"Iteration {self.current_iteration}: APPROVED + VALIDATION")
            return "validation"
        
        elif approved:
            msg = f"\n  ✅ ITERATION {self.current_iteration} — APPROVED (but not proceeding)"
            print(msg)
            self.logger.info(f"Iteration {self.current_iteration}: APPROVED")
            return "approved"
        
        else:
            msg = f"\n  ⏳ ITERATION {self.current_iteration} — REJECTED, trying next iteration ({duration:.0f}s)"
            print(msg)
            self.logger.info(f"Iteration {self.current_iteration}: REJECTED (duration: {duration:.0f}s)")
            return "rejected"
    
    # ─────────────────────────────────────────────────────────────────────────
    # MISSION SUMMARY
    # ─────────────────────────────────────────────────────────────────────────
    
    def log_mission_summary(self, final_status: str):
        """
        Log final mission summary.
        
        final_status: "SUCCESS", "FAILED", "MAX_ITERATIONS_REACHED"
        """
        total_time = (datetime.now() - self.start_time).total_seconds() / 60
        
        msg = f"\n{'='*70}\n"
        msg += f"  🏁 MISSION SUMMARY — {final_status}\n"
        msg += f"{'='*70}\n"
        msg += f"  ⏱️  Total Time: {total_time:.1f} minutes\n"
        msg += f"  🎯 Asset: {self.asset} {self.timeframe}\n"
        msg += f"  📊 Approved Strategies: {self.approved_count}\n"
        msg += f"  🏆 Best PNL: {self.best_pnl:.1f}%\n"
        msg += f"  📈 Best Sharpe: {self.best_sharpe:.2f}\n"
        msg += f"{'='*70}\n"
        
        print(msg)
        self.logger.info(f"═"*70)
        self.logger.info(f"MISSION COMPLETE: {final_status}")
        self.logger.info(f"Total Time: {total_time:.1f}m | Approved: {self.approved_count} | "
                        f"Best PNL: {self.best_pnl:.1f}% | Best Sharpe: {self.best_sharpe:.2f}")
        self.logger.info(f"Full logs: {self.main_log_file}")
        self.logger.info(f"Detailed: {self.iterations_file}")
    
    # ─────────────────────────────────────────────────────────────────────────
    # UTILITY METHODS
    # ─────────────────────────────────────────────────────────────────────────
    
    @staticmethod
    def _append_to_file(filepath: Path, content: str):
        """Append JSON line to file"""
        with open(filepath, 'a', encoding='utf-8') as f:
            f.write(content + '\n')
    
    def print_status_banner(self):
        """Print current status banner"""
        elapsed = (datetime.now() - self.start_time).total_seconds() / 60
        progress = (self.current_iteration - 1) / self.max_iterations * 100
        
        msg = f"""
╔═══════════════════════════════════════════════════════════════╗
║                    🤖 LIVE EXECUTION STATUS                   ║
├───────────────────────────────────────────────────────────────┤
║  Asset:            {self.asset} {self.timeframe:<45}║
║  Iteration:        {self.current_iteration}/{self.max_iterations} (Progress: {progress:>5.1f}%)         ║
║  Elapsed Time:     {elapsed:>5.1f} minutes                           ║
║  Approved:         {self.approved_count} strategies                          ║
║  Best Metrics:     PNL: {self.best_pnl:>6.1f}% | Sharpe: {self.best_sharpe:>5.2f}     ║
╚═══════════════════════════════════════════════════════════════╝
"""
        print(msg)


# ═══════════════════════════════════════════════════════════════════════════════
# LIVE LOG MONITOR (run in separate terminal to watch logs in real-time)
# ═══════════════════════════════════════════════════════════════════════════════

def monitor_live(asset: str = "MSFT"):
    """
    Real-time log monitor.
    Run in separate terminal: python -c "from engine.logger import monitor_live; monitor_live('MSFT')"
    """
    import time
    
    status_file = Path("logs/status.jsonl")
    last_line_count = 0
    
    print(f"\n🔍 Monitoring live logs for {asset}...")
    print(f"   Reading from: {status_file}\n")
    
    while True:
        if status_file.exists():
            with open(status_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if len(lines) > last_line_count:
                # Show new status updates
                for line in lines[last_line_count:]:
                    status = json.loads(line)
                    
                    progress = status['progress_pct']
                    iteration = status['current_iteration']
                    agent = status['agent_currently_working']
                    step = status['agent_step']
                    
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] "
                          f"Iter {iteration}/{status['max_iterations']} ({progress:.0f}%) | "
                          f"{agent} → {step} | "
                          f"Best PNL: {status['best_pnl_so_far']:.1f}%")
                
                last_line_count = len(lines)
        
        time.sleep(5)
