from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    task: str
    plan: str
    result: str

def planner(state: State):
    return {"plan": f"Research: {state['task']}"}

def worker(state: State):
    return {"result": f"done -> {state['plan']}"}

class State(TypedDict):
    task: str
    plan: str
    result: str
    verdict: str

def judge(state: State):
    if "done" in state["result"]:
        return {"verdict": "Success"}
    return {"verdict": "Failed"}

graph = StateGraph(State)
graph.add_node("planner", planner)
graph.add_node("worker", worker)
graph.add_node("judge", judge)
graph.add_edge(START, "planner")
graph.add_edge("planner", "worker")
graph.add_edge("worker", "judge")
graph.add_edge("judge", END)

app = graph.compile()
print(app.invoke({"task": "compare Python courses"}))

