# ⚠️ PROJECT MIGRATION IN PROGRESS

## File Location Notice

**Current Status:** Files are in root directory for backward compatibility.

**Future Structure:** 
```
src/agents.py, src/config.py, ... (will be moved here)
```

**Imports Work Both Ways:**
```python
# These both work during transition:
from agents import StrategyAgent
from src.agents import StrategyAgent
```

## Directory Cleanup Map

**Original Structure:**
```
Trading-Stock/
├── agents.py              ← Source code (root)
├── config.py              ← Source code (root)
├── main.py                ← Source code (root)
├── orchestrator.py        ← Source code (root)
└── ...
```

**Recommended Future Structure:**
```
Trading-Stock/
├── src/                   ← All source code here
│   ├── agents.py
│   ├── config.py
│   ├── main.py
│   └── ...
├── docs/                  ← ✅ Documentation (DONE)
├── config_templates/      ← ✅ Config examples (DONE)
├── backtests/             ← ✅ Results
└── README.md              ← ✅ Main guide
```

## Next Steps (If You Want to Reorganize)

1. Move all `.py` files to `src/` folder
2. Update import paths in Python files
3. Update entry points (`python -m src.orchestrator`)
4. Clean up root directory

**Currently:** Everything still works from root. ✅

---

*See docs/DIRECTORY_STRUCTURE.md for full details*
