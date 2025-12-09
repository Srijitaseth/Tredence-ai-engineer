from __future__ import annotations

import asyncio
from typing import Dict

from fastapi import (
    BackgroundTasks,
    FastAPI,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.middleware.cors import CORSMiddleware

from .engine import ToolRegistry, WorkflowEngine
from .models import (
    GraphCreateRequest,
    GraphCreateResponse,
    GraphRunRequest,
    GraphRunResponse,
    GraphStateResponse,
    RunStatus,
)
from .storage import storage
from .workflows import register_default_tools


app = FastAPI(title="AI Workflow Engine", version="1.0.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



registry = ToolRegistry()
register_default_tools(registry)
engine = WorkflowEngine(registry=registry, storage=storage)


@app.get("/")
async def root() -> Dict[str, str]:
    return {"message": "AI Workflow Engine is up."}





@app.post("/graph/create", response_model=GraphCreateResponse)
async def create_graph(payload: GraphCreateRequest) -> GraphCreateResponse:
  
    node_names = {node.name for node in payload.nodes}
    for src, dest in payload.edges.items():
        if src not in node_names:
            raise HTTPException(status_code=400, detail=f"Unknown node in edges: {src}")
        if dest is not None and dest not in node_names:
            raise HTTPException(status_code=400, detail=f"Unknown target node: {dest}")

    if payload.start_node not in node_names:
        raise HTTPException(status_code=400, detail="start_node must be in nodes")

    
    for node in payload.nodes:
        if not registry.has(node.tool):
            raise HTTPException(
                status_code=400,
                detail=f"Tool '{node.tool}' for node '{node.name}' is not registered.",
            )

    graph_id = storage.create_graph(payload)
    return GraphCreateResponse(graph_id=graph_id)





@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(payload: GraphRunRequest) -> GraphRunResponse:
    try:
        run_id = storage.create_run(payload.graph_id, payload.initial_state)
    except KeyError:
        raise HTTPException(status_code=404, detail="Graph not found")

    if payload.async_run:

        asyncio.create_task(engine.run(run_id))
        run = storage.get_run(run_id)
        return GraphRunResponse(
            run_id=run_id,
            final_state=run.state,
            logs=run.logs,
            status=run.status,
        )

    
    await engine.run(run_id)
    run = storage.get_run(run_id)
    return GraphRunResponse(
        run_id=run_id,
        final_state=run.state,
        logs=run.logs,
        status=run.status,
    )





@app.post("/graph/run/async", response_model=GraphRunResponse)
async def run_graph_async(payload: GraphRunRequest, bg: BackgroundTasks) -> GraphRunResponse:
    """
    Variant of /graph/run that always runs in the background.

    This is mainly to demonstrate background task wiring.
    """
    try:
        run_id = storage.create_run(payload.graph_id, payload.initial_state)
    except KeyError:
        raise HTTPException(status_code=404, detail="Graph not found")

    async def _runner(rid: str) -> None:
        await engine.run(rid)

    def _background_wrapper(rid: str) -> None:
        asyncio.run(_runner(rid))

   
    bg.add_task(_background_wrapper, run_id)

    run = storage.get_run(run_id)
    return GraphRunResponse(
        run_id=run_id,
        final_state=run.state,
        logs=run.logs,
        status=RunStatus.PENDING,
    )





@app.get("/graph/state/{run_id}", response_model=GraphStateResponse)
async def get_run_state(run_id: str) -> GraphStateResponse:
    try:
        run = storage.get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Run not found")

    return GraphStateResponse(
        run_id=run.id,
        graph_id=run.graph_id,
        state=run.state,
        logs=run.logs,
        status=run.status,
    )


# ---------- WebSocket: Live Log Streaming (EXTRA) ----------


@app.websocket("/ws/logs/{run_id}")
async def websocket_logs(websocket: WebSocket, run_id: str) -> None:
    """
    Streams logs for a given run_id in (almost) real-time.

    The client will receive each StepLog as JSON as soon as it's written.
    """
    await websocket.accept()

    try:
        last_index = 0
        while True:
            try:
                run = storage.get_run(run_id)
            except KeyError:
                await websocket.close(code=1008)
                return

           
            new_logs = run.logs[last_index:]
            for log in new_logs:
                await websocket.send_json(log.model_dump())
            last_index += len(new_logs)

            if run.status in {RunStatus.COMPLETED, RunStatus.FAILED}:
               
                await websocket.send_json(
                    {"event": "finished", "status": run.status.value}
                )
                await websocket.close()
                return

            await asyncio.sleep(0.25)

    except WebSocketDisconnect:
    
        return
