import operator
import time
import sys
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    task: str
    results: Annotated[list, operator.add]
    verdict: str

def planner(state: State):
    print("Planner: splitting the task")
    return {}

MAX_ATTEMPTS = 3

def do_work(name, attempt):
    if name == "analysis":
        if "fail" in sys.argv:
            raise TimeoutError("API timeout")
        if "flaky" in sys.argv and attempt == 1:
            raise TimeoutError("API timeout")
    time.sleep(2)
    return f"{name} findings"

def make_worker(name):
    def worker(state: State):
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                output = do_work(name, attempt)
                return {"results": [{"worker": name, "status": "success",
                                     "output": output, "attempts": attempt}]}
            except TimeoutError as error:
                print(f"{name}: attempt {attempt} failed ({error})")
                last_error = str(error)
        return {"results": [{"worker": name, "status": "failed",
                             "error": last_error, "attempts": MAX_ATTEMPTS}]}
    return worker

def judge(state: State):
    missing = [r["worker"] for r in state["results"] if r["status"] == "failed"]
    if missing:
        return {"verdict": f"INCOMPLETE: missing {', '.join(missing)}"}
    return {"verdict": "COMPLETE"}
graph = StateGraph(State)
graph.add_node("planner", planner)
graph.add_node("judge", judge)
graph.add_edge(START, "planner")

workers = ["research", "analysis", "verification"]
for name in workers:
    graph.add_node(name, make_worker(name))
    graph.add_edge("planner", name)

graph.add_edge(workers, "judge")  # wait for all three
graph.add_edge("judge", END)

app = graph.compile()
start = time.time()
print(app.invoke({"task": "compare Python courses", "results": []}))
print(f"Took {time.time() - start:.1f} seconds")