"""
Tools Module - Helper Utilities for Trading System

Exports:
  - data_loader: Load market data from CCXT or CSV
  - strategy_validator: Out-of-sample testing on 2025 data
  - strategy_report: Generate Tailwind CSS reports
  - dashboard: Real-time performance visualization
"""

from .data_loader import load_data, load_data_ccxt, load_data_csv, split_data
from .strategy_validator import validate_strategy_2025, delete_failed_strategy, save_validation_result
from .strategy_report import generate_strategy_report, save_strategy_report
from .dashboard import generate_dashboard, save_dashboard, load_iterations

__all__ = [
    'load_data', 'load_data_ccxt', 'load_data_csv', 'split_data',
    'validate_strategy_2025', 'delete_failed_strategy', 'save_validation_result',
    'generate_strategy_report', 'save_strategy_report',
    'generate_dashboard', 'save_dashboard', 'load_iterations',
]
