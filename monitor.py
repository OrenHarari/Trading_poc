#!/usr/bin/env python
"""
Live Execution Monitor
======================
Watch the MSFT 1H strategy discovery mission in real-time.

Usage:
    python monitor.py
    
Or with specific asset:
    python monitor.py MSFT
"""

import json
import time
import sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict


def clear_screen():
    """Clear terminal"""
    import os
    os.system('cls' if os.name == 'nt' else 'clear')


def human_time(seconds: float) -> str:
    """Convert seconds to human-readable time"""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        return f"{seconds/60:.1f}m"
    else:
        return f"{seconds/3600:.1f}h"


def print_header():
    """Print monitor header"""
    print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              🤖 TRADING STRATEGY DISCOVERY — LIVE MONITOR                  ║
║                                                                            ║
║  Watch CEO coordinate agents in real-time as they search for profitable   ║
║  trading strategies. All actions logged automatically.                     ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
""")


def monitor_live(asset: str = "MSFT"):
    """
    Real-time live monitor of strategy discovery process.
    """
    print_header()
    
    status_file = Path("logs/status.jsonl")
    iterations_file = Path(f"backtests/{asset}/logs/iterations.jsonl")
    
    if not status_file.exists():
        print("⏳ Waiting for logs to be created...\n")
    
    last_status_line = 0
    last_iteration_line = 0
    agent_actions = defaultdict(list)
    
    print(f"📂 Status file: {status_file}")
    print(f"📂 Details file: {iterations_file}\n")
    print("=" * 80)
    
    try:
        while True:
            # Read status updates
            if status_file.exists():
                try:
                    with open(status_file, 'r', encoding='utf-8') as f:
                        status_lines = f.readlines()
                    
                    if len(status_lines) > last_status_line:
                        latest_status = json.loads(status_lines[-1])
                        
                        # Print latest status
                        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 📊 STATUS UPDATE:")
                        print(f"  Iteration:        {latest_status['current_iteration']}/{latest_status['max_iterations']}")
                        print(f"  Progress:         {latest_status['progress_pct']:.0f}%")
                        print(f"  Phase:            {latest_status['phase']}")
                        print(f"  Agent Working:    {latest_status['agent_currently_working']}")
                        print(f"  Current Step:     {latest_status['agent_step']}")
                        print(f"  Elapsed Time:     {human_time(latest_status['elapsed_time_min'] * 60)}")
                        print(f"  Est. Remaining:   {human_time(latest_status['estimated_time_remaining_min'] * 60)}")
                        print(f"  Strategies Approved: {latest_status['total_approved_strategies']}")
                        print(f"  Best PNL:         {latest_status['best_pnl_so_far']:.1f}%")
                        print(f"  Best Sharpe:      {latest_status['best_sharpe_so_far']:.2f}")
                        print("  " + "─" * 75)
                        
                        last_status_line = len(status_lines)
                
                except (json.JSONDecodeError, KeyError, IndexError) as e:
                    pass
            
            # Read iteration details
            if iterations_file.exists():
                try:
                    with open(iterations_file, 'r', encoding='utf-8') as f:
                        iteration_lines = f.readlines()
                    
                    if len(iteration_lines) > last_iteration_line:
                        for line in iteration_lines[last_iteration_line:]:
                            action = json.loads(line)
                            
                            agent = action.get('agent_name', 'Unknown')
                            step = action.get('step', '?')
                            status = action.get('status', '?')
                            reason = action.get('reason', '')
                            duration = action.get('duration_sec', 0)
                            
                            status_emoji = {
                                'in_progress': '⏳',
                                'completed': '✅',
                                'failed': '❌'
                            }.get(status, '❓')
                            
                            print(f"\n  {status_emoji} {agent} — {step}")
                            if duration > 0:
                                print(f"     ⏱️  Duration: {duration:.1f}s")
                            if reason:
                                print(f"     📌 {reason[:70]}")
                            
                            # Show metrics if backtest results available
                            details = action.get('details', {})
                            if 'sharpe_oos' in details:
                                print(f"     📈 Sharpe: {details.get('sharpe_oos', 'N/A')}")
                                print(f"     💰 PNL: {details.get('total_pnl_oos', 'N/A')}%")
                                print(f"     🎯 Win Rate: {details.get('win_rate', 'N/A')}")
                        
                        last_iteration_line = len(iteration_lines)
                
                except (json.JSONDecodeError, KeyError, IndexError) as e:
                    pass
            
            time.sleep(2)  # Update every 2 seconds
    
    except KeyboardInterrupt:
        print("\n\n👋 Monitor stopped by user")
        sys.exit(0)


if __name__ == "__main__":
    asset = sys.argv[1] if len(sys.argv) > 1 else "MSFT"
    monitor_live(asset)
