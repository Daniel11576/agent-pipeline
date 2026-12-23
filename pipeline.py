import operator
import time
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

def make_worker(name):
    def worker(state: State):
        time.sleep(2)  # pretend this is slow work
        return {"results": [{"worker": name, "status": "success"}]}
    return worker

def judge(state: State):
    good = [r for r in state["results"] if r["status"] == "success"]
    return {"verdict": f"{len(good)} of {len(state['results'])} workers succeeded"}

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