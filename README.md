# Agent Pipeline

A multi-agent workflow built step by step with LangGraph, to learn state, orchestration and failure handling.

## What works today
- A shared state passed between nodes
- A linear pipeline: planner → worker → judge
- A simple rule-based judge that checks the worker's result
- Three workers running in parallel
- Failure handling: retries and honest partial results

The agents are plain Python functions, so the wiring can be tested first.

## Run it (Windows, Python 3.12)
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python pipeline.py fail
```

## What I learned
- Each node returns only what it changes, and the graph merges it into the state.
- A function must be added as a node before an edge can use it.
- Judging success by searching for a word is not really a guarantee.
- Parallel workers writing to the same key need a reducer to combine their results.
- Retries help with temporary faults, but need a limit so a permanent fault can't stall the pipeline.

## Live mode
`python pipeline.py live` uses Gemini for the planner, workers and judge's report. It needs `GEMINI_API_KEY` in a `.env` file.

## Known limitations
- COMPLETE means every worker returned, not that the task was achieved.
- The planner can create subtasks that depend on each other, although workers run in parallel.
- Workers cannot browse the web.
- The model-based judge can overstate how well unverified results answer the task.