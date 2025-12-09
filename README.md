
#  AI Workflow Engine  
A minimal, production-style workflow/graph execution engine inspired by LangGraph.  
Built as part of the Deccan AI Engineering Intern Case Study.

---

## Overview
This project implements a simplified agent workflow engine capable of:

- Defining workflow **nodes** (Python functions)
- Passing and modifying a shared workflow **state**
- Connecting nodes using **edges**
- Supporting **branching** and **looping**
- Executing workflows step-by-step
- Returning logs, intermediate snapshots, and final output
- Running workflows synchronously or asynchronously
- Streaming logs over **WebSockets**

This engine powers a sample **Code Review Agent** workflow that evaluates Python code, detects issues, suggests improvements, and loops until the code quality reaches a desired threshold.

---

#  Project Structure

```

ai-workflow-engine/
│
├── app/
│   ├── **init**.py
│   ├── main.py              # FastAPI entrypoint (APIs, WebSockets, async tasks)
│   ├── engine.py            # Core graph execution engine
│   ├── workflows.py         # Predefined node functions (Code Review Agent)
│   ├── storage.py           # In-memory graph + run storage
│   ├── models.py            # Pydantic request/response models
│
├── requirements.txt
└── README.md

````

---

#  Features

##  1. Minimal Graph Engine
Supports:
- Nodes → Python functions operating on shared state  
- Edges → Node execution order mapping  
- Branching → e.g., check score and jump  
- Looping → repeat node execution until condition met  
- Execution logs → track each step  

Example edge structure:

```json
{
  "extract_functions": "check_complexity",
  "check_complexity": "detect_basic_issues",
  "detect_basic_issues": "suggest_improvements",
  "suggest_improvements": "evaluate_quality"
}
````

---

##  2. Tool Registry

Each node in the workflow corresponds to a registered tool.

```python
TOOLS = {
    "extract_functions": extract_functions,
    "check_complexity": check_complexity,
    "detect_basic_issues": detect_basic_issues,
    "suggest_improvements": suggest_improvements,
    "evaluate_quality": evaluate_quality
}
```

---

## 3. FastAPI Endpoints

### **POST /graph/create**

Create a workflow graph.
Returns a `graph_id`.

### **POST /graph/run**

Run a graph with an initial state.
Returns:

* `run_id`
* full execution logs
* final state

### **GET /graph/state/{run_id}**

Retrieve the current state and logs of an existing run.

---

#  Optional Enhancements (Implemented)

##  **Async Node Execution**

Nodes can be executed using async tasks.

## **Background Task Workflow Execution**

Non-blocking execution using `BackgroundTasks`.

##  **WebSocket Log Streaming**

Real-time workflow updates:

`ws://127.0.0.1:8000/ws/logs/{run_id}`

This greatly enhances observability and agent-style design.

---

# 🤖 Sample Workflow: Code Review Agent

Steps implemented:

1. Extract functions from input Python code
2. Analyze complexity
3. Detect TODO/FIXME and debug prints
4. Suggest improvements
5. Loop until:

```
quality_score >= threshold
```

This exactly mirrors the assignment’s **Option A: Code Review Mini-Agent**.

---

# ▶ How to Run the Project

### **1. Create and activate a virtual env**

```bash
python3 -m venv venv
source venv/bin/activate
```

### **2. Install dependencies**

```bash
pip install -r requirements.txt
```

### **3. Start the server**

```bash
uvicorn app.main:app --reload
```

### **4. Open Swagger UI**

 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

# 🧪 Example Test Flow

### **Create Graph**

POST `/graph/create`

### **2️Run Workflow**

POST `/graph/run`

Response includes:

* `run_id`
* Execution logs
* Final state
* Status: `COMPLETED`

### **3️Check Run State**

GET `/graph/state/{run_id}`

---

# What I Would Improve With More Time

* Add persistent storage (Postgres/SQLite instead of in-memory)
* Add authentication for multi-user graph creation
* Add DAG validation and cycle detection
* Add node-level timeouts and failure recovery
* Containerize the engine using Docker
* Expand WebSocket into full agent-streaming architecture (like LangGraph)

---

#  Final Notes

This submission is intentionally clean, modular, and production-oriented — focusing on:

* Code quality
* State transitions
* Clarity of workflow logic
* Async + streaming capabilities
* API design best practices

It demonstrates the ability to design systems similar to real agent frameworks like LangGraph, AutoGen, and CrewAI.

