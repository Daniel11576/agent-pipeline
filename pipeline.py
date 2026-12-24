import operator
import sys
import time
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from llm import ask_llm

MAX_ATTEMPTS = 3

class State(TypedDict):
    task: str
    subtasks: list
    results: Annotated[list, operator.add]
    verdict: str
    report: str

def planner(state: State):
    subtasks = ["research", "analysis", "verification"]
    if "live" in sys.argv:
        try:
            reply = ask_llm("Split this task into exactly 3 short, independent "
                            f"subtasks, one per line, no numbering: {state['task']}")
            lines = [line.strip() for line in reply.splitlines() if line.strip()]
            if len(lines) >= 3:
                subtasks = lines[:3]
        except TimeoutError as error:
            print(f"planner failed ({error}), using default subtasks")
    return {"subtasks": subtasks}

def do_work(name, attempt, subtask):
    if name == "analysis":
        if "fail" in sys.argv:
            raise TimeoutError("API timeout")
        if "flaky" in sys.argv and attempt == 1:
            raise TimeoutError("API timeout")
    if "live" in sys.argv:
        return ask_llm("Complete this subtask briefly. You cannot browse the web, "
                       f"so say what needs checking: {subtask}")
    time.sleep(2)
    return f"{name} findings"

def make_worker(name, index):
    def worker(state: State):
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                output = do_work(name, attempt, state["subtasks"][index])
                return {"results": [{"worker": name, "status": "success",
                                     "output": output, "attempts": attempt}]}
            except TimeoutError as error:
                print(f"{name}: attempt {attempt} failed ({error})")
                last_error = str(error)
                if "live" in sys.argv and attempt < MAX_ATTEMPTS:
                    time.sleep(2 ** attempt)  # wait before retrying
        return {"results": [{"worker": name, "status": "failed",
                             "error": last_error, "attempts": MAX_ATTEMPTS}]}
    return worker

def judge(state: State):
    missing = [r["worker"] for r in state["results"] if r["status"] == "failed"]
    verdict = "INCOMPLETE" if missing else "COMPLETE"
    report = ""

    if "live" in sys.argv:
        try:
            reply = ask_llm(
                f"Task: {state['task']}\nResults: {state['results']}\n"
                "Do the results actually accomplish the task? On the first line "
                "write only COMPLETE, PARTIAL or INCOMPLETE. Then write a short "
                "answer stating what is missing or unverified.")
            first, _, report = reply.strip().partition("\n")
            first = first.strip(" *.").upper()
            if first not in ("COMPLETE", "PARTIAL", "INCOMPLETE"):
                first = "UNVERIFIED"
            verdict = first
        except TimeoutError as error:
            verdict, report = "UNVERIFIED", f"No report ({error})"

        if missing and verdict == "COMPLETE":
            verdict = "PARTIAL"  # code overrules the model

    if missing:
        verdict += f" (missing: {', '.join(missing)})"
    return {"verdict": verdict, "report": report.strip()}
graph = StateGraph(State)
graph.add_node("planner", planner)
graph.add_node("judge", judge)
graph.add_edge(START, "planner")

workers = ["research", "analysis", "verification"]
for index, name in enumerate(workers):
    graph.add_node(name, make_worker(name, index))
    graph.add_edge("planner", name)

graph.add_edge(workers, "judge")  # wait for all three
graph.add_edge("judge", END)

app = graph.compile()
start = time.time()
final = app.invoke({"task": "compare Python courses", "results": []})

print(f"\nSubtasks: {final['subtasks']}")
for r in final["results"]:
    print(f"{r['worker']}: {r['status']} after {r['attempts']} attempt(s)")
print(f"Verdict: {final['verdict']}")
if final["report"]:
    print(f"\n{final['report']}")
print(f"Took {time.time() - start:.1f} seconds")