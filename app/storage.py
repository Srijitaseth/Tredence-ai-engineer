from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import uuid4

from .models import GraphCreateRequest, RunStatus, StepLog


@dataclass
class GraphDefinition:
    """In-memory representation of a workflow graph."""

    id: str
    name: str
    nodes: Dict[str, str] 
    edges: Dict[str, Optional[str]]
    start_node: str


@dataclass
class RunRecord:
    """In-memory record of a single workflow run."""

    id: str
    graph_id: str
    state: Dict[str, Any] = field(default_factory=dict)
    logs: List[StepLog] = field(default_factory=list)
    status: RunStatus = RunStatus.PENDING
    step: int = 0


class InMemoryStorage:
    """Very simple in-memory storage for graphs and runs."""

    def __init__(self) -> None:
        self.graphs: Dict[str, GraphDefinition] = {}
        self.runs: Dict[str, RunRecord] = {}

   
    def create_graph(self, payload: GraphCreateRequest) -> str:
        graph_id = str(uuid4())

        nodes = {n.name: n.tool for n in payload.nodes}
        graph = GraphDefinition(
            id=graph_id,
            name=payload.name,
            nodes=nodes,
            edges=payload.edges,
            start_node=payload.start_node,
        )
        self.graphs[graph_id] = graph
        return graph_id

    def get_graph(self, graph_id: str) -> GraphDefinition:
        if graph_id not in self.graphs:
            raise KeyError(f"Graph {graph_id} not found")
        return self.graphs[graph_id]

    def create_run(self, graph_id: str, initial_state: Dict[str, Any]) -> str:
        if graph_id not in self.graphs:
            raise KeyError(f"Graph {graph_id} not found")

        run_id = str(uuid4())
        record = RunRecord(
            id=run_id,
            graph_id=graph_id,
            state=dict(initial_state),
            logs=[],
            status=RunStatus.PENDING,
            step=0,
        )
        self.runs[run_id] = record
        return run_id

    def get_run(self, run_id: str) -> RunRecord:
        if run_id not in self.runs:
            raise KeyError(f"Run {run_id} not found")
        return self.runs[run_id]

    def save_run(self, run: RunRecord) -> None:
        self.runs[run.id] = run



storage = InMemoryStorage()
