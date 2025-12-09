from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class NodeConfig(BaseModel):
    """Configuration for a single node in the workflow graph."""

    name: str = Field(..., description="Unique node name within the graph.")
    tool: str = Field(..., description="Registered tool name to execute for this node.")


class GraphCreateRequest(BaseModel):
    """Request body for /graph/create."""

    name: str
    nodes: List[NodeConfig]
    
    edges: Dict[str, Optional[str]]
    start_node: str


class GraphCreateResponse(BaseModel):
    graph_id: str


class StepLog(BaseModel):
    """Log for a single step in a workflow run."""

    step: int
    node: str
    state_snapshot: Dict[str, Any]


class RunStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]
    async_run: bool = False


class GraphRunResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any] = Field(default_factory=dict)
    logs: List[StepLog] = Field(default_factory=list)
    status: RunStatus


class GraphStateResponse(BaseModel):
    run_id: str
    graph_id: str
    state: Dict[str, Any]
    logs: List[StepLog]
    status: RunStatus
