# Agent Pipeline

A multi-agent workflow built step by step with LangGraph, to learn state, parallel execution, failure handling and human approval.

## How it works
planner → approval (optional) → research → (analysis + verification in parallel) → judge

## Features
- LLM planner, workers and judge using Gemini (live mode)
- Up to 3 attempts for timeouts, busy servers and rate limits
- Dependent workers are skipped if research fails
- Code checks for missing work; the model judges quality
- Human approval of the plan before any work starts

## Run it (Windows, Python 3.12)
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

| Command | What it shows |
|---|---|
| `python pipeline.py` | A successful run with test functions |
| `python pipeline.py flaky` | A temporary fault fixed by a retry |
| `python pipeline.py fail` | A permanent fault and a partial result |
| `python pipeline.py review` | Approval before the work starts |
| `python pipeline.py live` | Real Gemini calls |

Modes can be combined, for example `live review`. Live mode needs `GEMINI_API_KEY` in a `.env` file.

## Known limitations
- Workers cannot browse the web, so live results are not verified facts.
- The model judge can overstate results, and its verdict can vary between runs.
- The task is fixed in the code.
- Checkpoints are kept in memory and lost when the program stops.

## What I learned
- Each node returns only what it changes, and the graph puts them together into the state.
- Parallel workers writing to the same key need a reducer.
- Retries need a limit to avoid permanent fault that can stall the pipeline.
- A failed step should stop the steps that depend on it.
- Code should check facts whereas a model can judge quality.