"""
Orchestrator Wrapper - Redirects to engine.orchestrator

The actual implementation is in engine/orchestrator.py

New directory structure:
  - engine/: All core modules (agents, config, schema, llm_client, orchestrator)
  - tools/: Helper utilities (data_loader, validators, reporters, dashboard)
  - data/: Market data organized by asset (ETH/, MSFT/)
  - backtests/: Results organized by asset
"""

import sys
import io
from pathlib import Path

# Fix encoding for Windows
if sys.stdout.encoding is None or sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Ensure engine is importable
sys.path.insert(0, str(Path(__file__).parent))

# Re-export from engine.orchestrator
from engine.orchestrator import create_autonomous_orchestrator

if __name__ == "__main__":
    print("🚀 Starting Autonomous Strategy Orchestrator...\n")
    
    # STEP 0: Always run setup first
    print("PHASE 1: INFRASTRUCTURE SETUP")
    print("-" * 60)
    setup_result = create_autonomous_orchestrator()
    
    if setup_result and setup_result["status"] == "INFRASTRUCTURE_READY":
        print("\n✅ Infrastructure Ready!")
        print("\n" + "="*60)
        print("PHASE 2: STRATEGY SCANNING (Optional)")
        print("="*60)
        print("\nTo run continuous scanning, execute:")
        print("  python main.py  (or use --run-scan flag)")
