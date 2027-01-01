"""Dependency-aware multi-agent workflow orchestration."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable
@dataclass
class Task:
    name:str; agent:str; action:Callable[[dict],object]; depends_on:tuple[str,...]=(); retries:int=0
@dataclass
class WorkflowResult:
    outputs:dict=field(default_factory=dict); completed:list[str]=field(default_factory=list); attempts:dict=field(default_factory=dict)
class Orchestrator:
    def __init__(self): self.tasks={}
    def add(self,task:Task):
        if task.name in self.tasks: raise ValueError("duplicate task")
        self.tasks[task.name]=task
    def run(self,state:dict|None=None)->WorkflowResult:
        state=dict(state or {}); result=WorkflowResult(); pending=set(self.tasks)
        while pending:
            ready=[n for n in pending if set(self.tasks[n].depends_on)<=set(result.completed)]
            if not ready: raise ValueError("circular or missing dependency")
            for name in sorted(ready):
                task=self.tasks[name]; last=None
                for attempt in range(task.retries+1):
                    result.attempts[name]=attempt+1
                    try:
                        output=task.action(state); break
                    except Exception as exc: last=exc
                else: raise RuntimeError(f"task {name} failed") from last
                state[name]=output; result.outputs[name]=output; result.completed.append(name); pending.remove(name)
        return result
def reviewer_gate(score:float, threshold:float=0.8)->str:
    return "approved" if score>=threshold else "needs_revision"
