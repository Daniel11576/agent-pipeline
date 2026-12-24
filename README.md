# Agent Pipeline

A multi-agent workflow built step by step with LangGraph, to learn state, orchestration and failure handling.

## What works today
- Pipeline: planner → research → (analysis + verification in parallel) → judge
- A shared state passed between nodes
- Failure handling: retries and honest partial results
- Live mode: Gemini plans the subtasks, does the work and judges the result
- Code checks for failed workers; the model judges quality

By default the agents are simple test functions, so the wiring can be checked without using an API.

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
- Workers cannot browse the web.
- The model-based judge can overstate how well unverified results answer the task.