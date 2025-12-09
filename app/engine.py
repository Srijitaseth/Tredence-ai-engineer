from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable, Dict, Optional

from .models import RunStatus, StepLog
from .storage import InMemoryStorage, RunRecord


ToolFunc = Callable[[Dict[str, Any]], Awaitable[Dict[str, Any]]]


class ToolRegistry:
    """Registry of callable tools (nodes)."""

    def __init__(self) -> None:
        self._tools: Dict[str, ToolFunc] = {}

    def register(self, name: str, func: ToolFunc) -> None:
        if name in self._tools:
            raise ValueError(f"Tool {name} already registered")
        self._tools[name] = func

    def has(self, name: str) -> bool:
        return name in self._tools

    async def call(self, name: str, state: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self._tools:
            raise KeyError(f"Tool {name} not found")
        tool = self._tools[name]
        
        return await tool(state)


class WorkflowEngine:
    """
    Minimal workflow / graph execution engine.

    - Uses a ToolRegistry to find tools by name
    - Uses InMemoryStorage for graphs and runs
    - Supports branching via `state["__next__"]`
    - Supports looping until conditions are satisfied
    """

    def __init__(self, registry: ToolRegistry, storage: InMemoryStorage) -> None:
        self.registry = registry
        self.storage = storage

    async def run(self, run_id: str) -> None:
        """
        Execute a workflow run until completion or failure.
        This mutates the RunRecord stored in `storage`.
        """
        run: RunRecord = self.storage.get_run(run_id)
        graph = self.storage.get_graph(run.graph_id)

        run.status = RunStatus.RUNNING
        self.storage.save_run(run)

        current_node: Optional[str] = graph.start_node
        step = 0
        MAX_STEPS = 100  

        try:
            while current_node is not None and step < MAX_STEPS:
                step += 1
                run.step = step

                if current_node not in graph.nodes:
                    raise RuntimeError(f"Node {current_node} not defined in graph")

                tool_name = graph.nodes[current_node]
               
                new_state = await self.registry.call(tool_name, dict(run.state))
                
                next_node_override = new_state.pop("__next__", None)

               
                log = StepLog(step=step, node=current_node, state_snapshot=dict(new_state))
                run.logs.append(log)

               
                run.state = new_state
                self.storage.save_run(run)

                
                if next_node_override is not None:
                    current_node = next_node_override
                else:
                    current_node = graph.edges.get(current_node)

                
                await asyncio.sleep(0)

            run.status = RunStatus.COMPLETED
            self.storage.save_run(run)

        except Exception:
            run.status = RunStatus.FAILED
            self.storage.save_run(run)
            raise
