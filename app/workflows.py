from __future__ import annotations

import asyncio
import re
from typing import Any, Dict, List

from .engine import ToolRegistry





async def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Very naive extraction of function definitions from Python code.
    This is intentionally simple and rule-based for the assignment.
    """
    code = state.get("code", "")
    functions: List[str] = []
    current_func: List[str] = []
    inside_func = False

    for line in code.splitlines():
        if line.strip().startswith("def "):
            if inside_func and current_func:
                functions.append("\n".join(current_func))
                current_func = []
            inside_func = True

        if inside_func:
            current_func.append(line)

    if inside_func and current_func:
        functions.append("\n".join(current_func))

    state["functions"] = functions
    # simulate a bit of async / IO work
    await asyncio.sleep(0.05)
    return state


async def check_complexity(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Naive complexity estimate: count conditionals, loops and boolean operators.
    """
    functions = state.get("functions", [])
    complexities: List[int] = []

    for func in functions:
        count = 1  # base
        for token in ("if ", "for ", "while ", " and ", " or "):
            count += func.count(token)
        complexities.append(count)

    state["complexities"] = complexities
    state["avg_complexity"] = (
        sum(complexities) / len(complexities) if complexities else 0
    )
    await asyncio.sleep(0.05)
    return state


async def detect_basic_issues(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Detect a few simple 'issues':
    - print() statements (debug)
    - TODO / FIXME comments
    - overly long lines
    """
    code = state.get("code", "")
    issues: List[str] = []

    if "print(" in code:
        issues.append("Debug prints found. Consider using a logger instead.")

    todo_pattern = re.compile(r"#\s*(TODO|FIXME)", re.IGNORECASE)
    if todo_pattern.search(code):
        issues.append("Found TODO/FIXME comments. Resolve them before production.")

    long_lines = [ln for ln in code.splitlines() if len(ln) > 100]
    if long_lines:
        issues.append("Some lines are very long (> 100 chars). Consider refactoring.")

    state.setdefault("issues", [])
    state["issues"].extend(issues)
    await asyncio.sleep(0.05)
    return state


async def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate simple suggestions based on discovered issues.
    """
    issues = state.get("issues", [])
    suggestions: List[str] = []

    for issue in issues:
        if "logger" in issue.lower():
            suggestions.append(
                "Replace print statements with a configurable logger "
                "(e.g., Python's logging module)."
            )
        if "todo" in issue.lower() or "fixme" in issue.lower():
            suggestions.append(
                "Resolve TODO/FIXME items or track them in an issue tracker before merging."
            )
        if "long" in issue.lower():
            suggestions.append(
                "Break long lines into smaller units or helper functions."
            )

    state["suggestions"] = suggestions
    await asyncio.sleep(0.05)
    return state


async def evaluate_quality(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute a very rough 'quality score' based on issues and complexity.
    If the score is below the threshold, loop back to `extract_functions`.
    """
    issues = state.get("issues", [])
    avg_complexity: float = float(state.get("avg_complexity", 0.0))
    threshold: float = float(state.get("threshold", 0.7))

    # start from 1.0 and subtract penalties
    score = 1.0
    score -= 0.1 * len(issues)
    score -= 0.05 * max(avg_complexity - 2, 0)

    # clamp to [0, 1]
    score = max(0.0, min(1.0, score))

    state["quality_score"] = score
    state["iteration"] = int(state.get("iteration", 0)) + 1

    # Loop if we haven't reached the threshold yet
    if score < threshold:
        state["__next__"] = "extract_functions"

    await asyncio.sleep(0.05)
    return state


def register_default_tools(registry: ToolRegistry) -> None:
    """Register all tools for the Code Review Mini-Agent."""
    registry.register("extract_functions", extract_functions)
    registry.register("check_complexity", check_complexity)
    registry.register("detect_basic_issues", detect_basic_issues)
    registry.register("suggest_improvements", suggest_improvements)
    registry.register("evaluate_quality", evaluate_quality)
