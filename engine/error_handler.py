"""
Error Detection & Auto-Fix System for Trading Strategy Orchestrator
====================================================================
When errors occur, automatically direct them to the right agent for fixing.
"""

import re
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class ErrorReport:
    """Structured error report"""
    timestamp: str
    iteration: int
    error_type: str
    error_message: str
    affected_agent: str
    root_cause: str
    suggested_fix: str
    priority: str  # CRITICAL, HIGH, MEDIUM, LOW
    code_location: Optional[str] = None
    related_file: Optional[str] = None


class ErrorDetector:
    """
    Detects and categorizes errors during strategy discovery.
    Provides intelligent routing for fixes.
    """
    
    # Error patterns and their solutions
    ERROR_PATTERNS = {
        "CodeResult.*split": {
            "error_type": "Type Mismatch",
            "affected_agent": "Coder Agent",
            "root_cause": "Code returned as CodeResult object instead of string",
            "suggested_fix": "In agents.py CodeResult should have .to_string() or code_str attribute",
            "priority": "CRITICAL",
            "files_to_check": ["engine/agents.py", "engine/schema.py"],
        },
        "no attribute.*sharpe": {
            "error_type": "Missing Attribute",
            "affected_agent": "Tester Agent",
            "root_cause": "BacktestResult missing sharpe_oos attribute",
            "suggested_fix": "Check schema.py BacktestResult dataclass has all required fields",
            "priority": "CRITICAL",
            "files_to_check": ["engine/schema.py", "engine/agents.py"],
        },
        "division by zero": {
            "error_type": "Math Error",
            "affected_agent": "Tester Agent",
            "root_cause": "No trades generated, dividing by 0",
            "suggested_fix": "Add check for num_trades > 0 before calculating metrics",
            "priority": "HIGH",
            "files_to_check": ["engine/agents.py"],
        },
        "not enough data": {
            "error_type": "Data Validation",
            "affected_agent": "Tester Agent",
            "root_cause": "Strategy produced too few data points",
            "suggested_fix": "Verify all calculations preserve DataFrame length",
            "priority": "HIGH",
            "files_to_check": ["engine/agents.py"],
        },
        "NaN": {
            "error_type": "Calculation Error",
            "affected_agent": "Tester Agent",
            "root_cause": "Indicators producing NaN values",
            "suggested_fix": "Check for divide by zero, missing data, or uninitialized values",
            "priority": "HIGH",
            "files_to_check": ["engine/agents.py"],
        },
    }
    
    def __init__(self, asset: str, max_iterations: int = 22):
        self.asset = asset
        self.max_iterations = max_iterations
        self.error_log_file = Path(f"backtests/{asset}/logs/errors.jsonl")
        self.error_summary_file = Path("logs/error_summary.md")
        
        # Ensure logging directory exists
        self.error_log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def detect_error(self, error_msg: str, iteration: int, agent: str = "Unknown") -> ErrorReport:
        """
        Detect error type and provide intelligent routing.
        
        Args:
            error_msg: Full error message/traceback
            iteration: Current iteration
            agent: Agent that failed
            
        Returns:
            ErrorReport with suggested fix
        """
        timestamp = datetime.now().isoformat()
        
        # Clean error message
        error_clean = error_msg.lower()
        
        # Try to match against known patterns
        best_match = None
        best_match_data = None
        
        for pattern, solution in self.ERROR_PATTERNS.items():
            if re.search(pattern.lower(), error_clean):
                best_match = pattern
                best_match_data = solution
                break
        
        if best_match_data:
            error_report = ErrorReport(
                timestamp=timestamp,
                iteration=iteration,
                error_type=best_match_data["error_type"],
                error_message=error_msg[:200],
                affected_agent=best_match_data["affected_agent"],
                root_cause=best_match_data["root_cause"],
                suggested_fix=best_match_data["suggested_fix"],
                priority=best_match_data["priority"],
                related_file=", ".join(best_match_data["files_to_check"]),
            )
        else:
            # Unknown error
            error_report = ErrorReport(
                timestamp=timestamp,
                iteration=iteration,
                error_type="Unknown Error",
                error_message=error_msg[:200],
                affected_agent=agent,
                root_cause="Could not match to known error pattern",
                suggested_fix="1. Check stack trace in logs\n2. Review agent code\n3. Verify data types",
                priority="MEDIUM",
            )
        
        return error_report
    
    def log_error(self, error_report: ErrorReport):
        """Log error to file"""
        error_json = json.dumps({
            "timestamp": error_report.timestamp,
            "iteration": error_report.iteration,
            "error_type": error_report.error_type,
            "error_message": error_report.error_message,
            "affected_agent": error_report.affected_agent,
            "root_cause": error_report.root_cause,
            "suggested_fix": error_report.suggested_fix,
            "priority": error_report.priority,
            "related_file": error_report.related_file,
        }, ensure_ascii=False, indent=None)
        
        with open(self.error_log_file, 'a', encoding='utf-8') as f:
            f.write(error_json + '\n')
    
    def print_ceo_alert(self, error_report: ErrorReport):
        """
        Print CEO alert with action items
        """
        emoji_priority = {
            "CRITICAL": "🚨",
            "HIGH": "⚠️",
            "MEDIUM": "⚠",
            "LOW": "ℹ️",
        }
        
        print(f"""
╔═══════════════════════════════════════════════════════════════╗
║           {emoji_priority.get(error_report.priority, '⚠️')} CEO ERROR ALERT — ITERATION {error_report.iteration}                 ║
╚═══════════════════════════════════════════════════════════════╝

🎯 ERROR TYPE:        {error_report.error_type}
⏱️  PRIORITY:           {error_report.priority}
👤 AFFECTED AGENT:    {error_report.affected_agent}
⚙️  ROOT CAUSE:        {error_report.root_cause}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 ERROR MESSAGE:
   {error_report.error_message}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 SUGGESTED FIX:
   {error_report.suggested_fix}

📁 FILES TO CHECK:
   {error_report.related_file}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏭️  ACTION:
   1. Review {error_report.related_file}
   2. Fix issue according to suggested fix
   3. Iteration {error_report.iteration + 1} will retry with fixed code

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
    
    def create_error_summary(self):
        """Create summary of all errors encountered"""
        if not self.error_log_file.exists():
            return
        
        # Read all errors
        errors = []
        with open(self.error_log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    errors.append(json.loads(line))
        
        # Group by error type
        by_type = {}
        for error in errors:
            error_type = error['error_type']
            if error_type not in by_type:
                by_type[error_type] = []
            by_type[error_type].append(error)
        
        # Create summary
        summary = f"""# 🚨 Error Summary Report

Generated: {datetime.now().isoformat()}
Asset: {self.asset}
Total Errors: {len(errors)}

## Errors by Type

"""
        for error_type, type_errors in by_type.items():
            summary += f"\n### {error_type} ({len(type_errors)} occurrences)\n\n"
            for error in type_errors:
                summary += f"- **Iteration {error['iteration']}**: {error['error_message'][:100]}\n"
                summary += f"  - Affected Agent: {error['affected_agent']}\n"
                summary += f"  - Root Cause: {error['root_cause']}\n"
                summary += f"  - Fix: {error['suggested_fix'][:100]}\n\n"
        
        summary += f"""
## Critical Errors (require immediate fix)

"""
        critical = [e for e in errors if e['priority'] == 'CRITICAL']
        if critical:
            for error in critical:
                summary += f"- Iteration {error['iteration']}: {error['error_message']}\n"
                summary += f"  Files: {error.get('related_file', 'N/A')}\n"
        else:
            summary += "None detected ✅\n"
        
        with open(self.error_summary_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        return summary


class CEOErrorHandler:
    """
    CEO-level error handling and decision making
    """
    
    def __init__(self, asset: str = "MSFT"):
        self.detector = ErrorDetector(asset)
        self.error_count_by_type = {}
        self.error_count_by_iteration = {}
    
    def handle_iteration_error(self, error_msg: str, iteration: int, agent: str = "Unknown") -> Tuple[bool, str]:
        """
        CEO decides how to handle iteration error.
        
        Returns:
            (should_continue, action_message)
        """
        # Detect error
        error_report = self.detector.detect_error(error_msg, iteration, agent)
        
        # Log it
        self.detector.log_error(error_report)
        
        # Track
        error_type = error_report.error_type
        self.error_count_by_type[error_type] = self.error_count_by_type.get(error_type, 0) + 1
        self.error_count_by_iteration[iteration] = self.error_count_by_iteration.get(iteration, 0) + 1
        
        # Print CEO alert
        self.detector.print_ceo_alert(error_report)
        
        # CEO decision logic
        if error_report.priority == "CRITICAL":
            if self.error_count_by_type[error_type] > 3:
                msg = f"❌ CRITICAL ERROR recurring 3+ times: {error_type}. STOPPING MISSION."
                print(f"\n{msg}\n")
                return False, msg
            else:
                msg = f"⚠️  CRITICAL but isolated. Continuing to iteration {iteration + 1}."
                print(f"\n{msg}\n")
                return True, msg
        
        elif error_report.priority == "HIGH":
            if self.error_count_by_iteration[iteration] > 2:
                msg = f"⚠️  Multiple errors in iteration {iteration}. Skipping and continuing."
                print(f"\n{msg}\n")
                return True, msg
            else:
                msg = f"ℹ️  HIGH priority error. Continuing to next iteration."
                print(f"\n{msg}\n")
                return True, msg
        
        else:
            msg = f"ℹ️  MEDIUM priority error. Continuing..."
            return True, msg
    
    def print_error_dashboard(self):
        """Print error dashboard at end of mission"""
        if not self.error_count_by_type:
            return
        
        print(f"""
╔═══════════════════════════════════════════════════════════════╗
║              📊 ERROR DASHBOARD — MISSION ANALYSIS             ║
╚═══════════════════════════════════════════════════════════════╝

ERRORS BY TYPE:
""")
        for error_type, count in sorted(self.error_count_by_type.items(), key=lambda x: -x[1]):
            print(f"  • {error_type}: {count} occurrences")
        
        print(f"""
ITERATIONS WITH MOST ERRORS:
""")
        for iteration, count in sorted(self.error_count_by_iteration.items(), key=lambda x: -x[1])[:5]:
            print(f"  • Iteration {iteration}: {count} errors")
        
        # Create summary
        self.detector.create_error_summary()
        print(f"""
📝 DETAILED ERROR SUMMARY: {self.detector.error_summary_file}

""")


# ═══════════════════════════════════════════════════════════════════════════════
# SPECIFIC FIXES FOR KNOWN ERRORS
# ═══════════════════════════════════════════════════════════════════════════════

def fix_coderesult_split_error():
    """
    Fix: 'CodeResult' object has no attribute 'split'
    
    SOLUTION:
    In engine/agents.py, change CodeResult to have a code_str property
    """
    with open("engine/schema.py", 'r', encoding='utf-8') as f:
        content = f.read()
    
    if "@dataclass\nclass CodeResult:" in content:
        return "CodeResult already defined. Need to verify it has code_str attribute."
    
    return "Fix not found. Review engine/schema.py CodeResult definition."


if __name__ == "__main__":
    # Test error detection
    detector = ErrorDetector("MSFT")
    
    test_error = "'CodeResult' object has no attribute 'split'"
    report = detector.detect_error(test_error, 19, "Tester Agent")
    
    print("Test Error Detection:")
    print(f"  Error Type: {report.error_type}")
    print(f"  Priority: {report.priority}")
    print(f"  Affected Agent: {report.affected_agent}")
    print(f"  Suggested Fix: {report.suggested_fix}")
