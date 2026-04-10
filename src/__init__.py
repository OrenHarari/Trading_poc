# Trading Stock Package
"""
Autonomous Trading Strategy Orchestrator
Multi-Agent system for strategy discovery, validation, and optimization
"""

__version__ = "1.0.0"
__author__ = "Trading Team"

# Import main modules (for convenience)
try:
    from agents import (
        StrategyAgent, CoderAgent, TesterAgent, CEOAgent, ReporterAgent,
        RiskManagerAgent, DataQualityAgent, MarketRegimeDetector
    )
    from config import cfg, ASSETS, MODELS
    from schema import StrategySpec, CodeResult, BacktestResult, CEODecision
    from orchestrator import create_autonomous_orchestrator, run_continuous_scanning
except ImportError:
    # If running from src/ subdirectory
    from .agents import (
        StrategyAgent, CoderAgent, TesterAgent, CEOAgent, ReporterAgent,
        RiskManagerAgent, DataQualityAgent
    )
    from .config import cfg, ASSETS, MODELS
    from .schema import StrategySpec, CodeResult, BacktestResult, CEODecision
    from .orchestrator import create_autonomous_orchestrator, run_continuous_scanning

__all__ = [
    "cfg", "ASSETS", "MODELS",
    "StrategyAgent", "CoderAgent", "TesterAgent", "CEOAgent", "ReporterAgent",
    "RiskManagerAgent", "DataQualityAgent",
    "StrategySpec", "CodeResult", "BacktestResult", "CEODecision",
    "create_autonomous_orchestrator", "run_continuous_scanning",
]
