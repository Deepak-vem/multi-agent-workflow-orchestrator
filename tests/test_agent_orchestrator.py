from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import unittest
from agent_orchestrator import Orchestrator, Task, reviewer_gate
class TestOrchestrator(unittest.TestCase):
    def test_dependencies(self):
        o=Orchestrator(); o.add(Task("b","writer",lambda s:s["a"]+1,("a",))); o.add(Task("a","planner",lambda s:1))
        self.assertEqual(o.run().completed,["a","b"])
    def test_retry(self):
        calls={"n":0}
        def flaky(s):
            calls["n"]+=1
            if calls["n"]<2: raise ValueError("temporary")
            return "ok"
        o=Orchestrator(); o.add(Task("x","agent",flaky,retries=1)); self.assertEqual(o.run().outputs["x"],"ok")
    def test_gate(self): self.assertEqual(reviewer_gate(0.5),"needs_revision")
if __name__=="__main__": unittest.main()
