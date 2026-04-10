"""
Strategy Validator — Out-of-Sample Testing on 2025 Data
========================================================
Takes a successful strategy and validates it on fresh 2025 data.
If PNL < 120%, deletes strategy and reports failure.
"""

import json
import pandas as pd
from pathlib import Path
from datetime import datetime


def validate_strategy_2025(iteration: int, strategy_code: str, backtest_cfg) -> dict:
    """
    Validate strategy on 2025 data (out-of-sample).
    Returns validation result: {passed: bool, pnl_2025: float, analysis: str}
    """
    print(f"\n{'='*60}")
    print(f"  🔍 VALIDATOR — Testing Strategy {iteration} on 2025 Data")
    print(f"{'='*60}")
    
    try:
        # Load 2025 data
        from .data_loader import load_data
        print(f"\n  📥 Loading 2025 validation data...")
        data_2025 = load_data(
            symbol=backtest_cfg.symbol,
            timeframe=backtest_cfg.timeframe,
            start_date="2025-01-01",
            end_date="2025-12-31",
            source="ccxt"
        )
        
        if len(data_2025) < 50:
            print(f"  ⚠️  Insufficient 2025 data ({len(data_2025)} candles)")
            return {"passed": False, "pnl_2025": 0.0, "analysis": "Insufficient 2025 data"}
        
        print(f"  ✓ Loaded {len(data_2025)} candles for 2025")
        
        # Execute strategy on 2025 data
        print(f"\n  ▶️  Executing strategy on 2025 data...")
        namespace = {}
        exec(strategy_code, namespace)
        
        if "backtest" not in namespace:
            return {"passed": False, "pnl_2025": 0.0, "analysis": "backtest() function not found"}
        
        backtest_func = namespace["backtest"]
        results_2025 = backtest_func(data_2025)
        
        pnl_2025 = float(results_2025.get("total_pnl_oos", 0))
        
        print(f"\n  📊 2025 Validation Results:")
        print(f"     PNL OOS: {pnl_2025:.2f}")
        print(f"     Target:  > 120%")
        
        # Check if passes validation (PNL >= 120%)
        passed = pnl_2025 >= 120.0
        
        if passed:
            print(f"\n  ✅ PASSED! Strategy validated for 2025 with PNL={pnl_2025:.1f}%")
            return {
                "passed": True,
                "pnl_2025": pnl_2025,
                "analysis": f"Strategy successfully validated on 2025 data. PNL: {pnl_2025:.1f}%"
            }
        else:
            print(f"\n  ❌ FAILED! PNL {pnl_2025:.1f}% < 120% target")
            return {
                "passed": False,
                "pnl_2025": pnl_2025,
                "analysis": f"Strategy failed 2025 validation. PNL: {pnl_2025:.1f}% < 120%"
            }
    
    except Exception as e:
        error_msg = str(e)[:200]
        print(f"\n  ❌ Validation Error: {error_msg}")
        return {
            "passed": False,
            "pnl_2025": 0.0,
            "analysis": f"Validation error: {error_msg}"
        }


def delete_failed_strategy(iteration: int):
    """Delete iteration folder if validation failed"""
    strategy_dir = Path(f"backtests/iter_{iteration:03d}")
    if strategy_dir.exists():
        import shutil
        shutil.rmtree(strategy_dir)
        print(f"  🗑️  Deleted: backtests/iter_{iteration:03d}/")
        return True
    return False


def save_validation_result(iteration: int, validation_result: dict):
    """Save validation result"""
    result_file = Path(f"backtests/iter_{iteration:03d}/validation_2025.json")
    result_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(result_file, "w", encoding="utf-8") as f:
        json.dump({
            "iteration": iteration,
            "timestamp": datetime.now().isoformat(),
            **validation_result
        }, f, indent=2)


if __name__ == "__main__":
    print("Strategy Validator Module Loaded")
