"""
Engine Module - Multi-Agent Trading System Core

Exports:
  - config: Global configuration registry
  - agents: All 15 trading agents
  - schema: Typed data structures for agent communication
  - llm_client: Unified LLM interface
  - orchestrator: CEO-coordinated workflow
  - main: Main execution loop
"""

from .config import cfg, ASSETS, MODELS, PerformanceTargets, BacktestConfig, AssetConfig, OrchestratorConfig
from .agents import (
    StrategyAgent, CoderAgent, TesterAgent, CEOAgent, ReporterAgent,
    RiskManagerAgent, DataQualityAgent, MarketRegimeDetector, 
    ParameterOptimizer, PerformanceTracker, StrategyExplainabilityAgent,
    EnsembleAgent, SentimentAnalysisAgent, LiveTradingMonitor, 
    GeneticAlgorithmOptimizer
)
from .schema import StrategySpec, CodeResult, BacktestResult, CEODecision, to_json
from .llm_client import LLMClient, extract_code_block, extract_json_block
from .orchestrator import create_autonomous_orchestrator, run_continuous_scanning

__all__ = [
    'cfg', 'ASSETS', 'MODELS',
    'StrategyAgent', 'CoderAgent', 'TesterAgent', 'CEOAgent', 'ReporterAgent',
    'RiskManagerAgent', 'DataQualityAgent', 'MarketRegimeDetector',
    'LLMClient', 'extract_code_block', 'extract_json_block',
    'StrategySpec', 'CodeResult', 'BacktestResult', 'CEODecision', 'to_json',
    'create_autonomous_orchestrator', 'run_continuous_scanning',
]
