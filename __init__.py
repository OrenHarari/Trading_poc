"""
Trading Stock - Autonomous Multi-Agent Trading Strategy Orchestrator

New Directory Structure:
├── engine/          ← Core orchestration (agents, config, schema, llm_client, main)
├── tools/           ← Helper modules (data_loader, validators, reporters, dashboard)
├── data/            ← Market data storage (ETH/, MSFT/, etc.)
└── [root]           ← Wrapper files & documentation

Import from this module or use directly:
    from engine.agents import StrategyAgent
    from tools.data_loader import load_data
"""

# Make engine and tools importable
__all__ = [
    'engine',
    'tools',
]
