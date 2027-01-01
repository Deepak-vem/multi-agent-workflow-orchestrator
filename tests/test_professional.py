"""Professional-layer tests: config, service, CLI and HTTP API."""
from pathlib import Path
import json, sys, tempfile, threading, unittest, urllib.request, urllib.error
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from http.server import ThreadingHTTPServer
from agent_orchestrator.api import health, make_handler
from agent_orchestrator.cli import SAMPLE, main
from agent_orchestrator.config import Settings
from agent_orchestrator.service import ValidationError, run_payload

class TestConfig(unittest.TestCase):
    def test_defaults(self):
        s = Settings(); self.assertEqual(s.port, 8000); self.assertEqual(s.log_level, "INFO")
    def test_from_env(self):
        s = Settings.from_env({"MULTI_AGENT_WORKFLOW_ORCHESTRATOR_PORT": "9001", "MULTI_AGENT_WORKFLOW_ORCHESTRATOR_LOG_LEVEL": "debug"})
        self.assertEqual((s.port, s.log_level), (9001, "DEBUG"))
    def test_invalid_port_rejected(self):
        with self.assertRaises(ValueError): Settings(port=70000).validate()
        with self.assertRaises(ValueError): Settings.from_env({"MULTI_AGENT_WORKFLOW_ORCHESTRATOR_PORT": "abc"})
    def test_from_file_and_unknown_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"port": 8123}), encoding="utf-8")
            self.assertEqual(Settings.from_file(path).port, 8123)
            path.write_text(json.dumps({"nope": 1}), encoding="utf-8")
            with self.assertRaises(ValueError): Settings.from_file(path)

class TestServiceAndCli(unittest.TestCase):
    def test_sample_payload_runs(self):
        result = run_payload(json.loads(json.dumps(SAMPLE)))
        self.assertIsInstance(result, dict); self.assertTrue(result)
    def test_invalid_payload_rejected(self):
        with self.assertRaises((ValidationError, ValueError, TypeError)):
            run_payload({"__invalid__": True})
    def test_cli_health_and_demo(self):
        self.assertEqual(main(["health"]), 0)
        self.assertEqual(main(["demo"]), 0)
    def test_cli_run_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "in.json", Path(tmp) / "out.json"
            src.write_text(json.dumps(SAMPLE), encoding="utf-8")
            self.assertEqual(main(["run", "--input", str(src), "--output", str(dst)]), 0)
            self.assertIsInstance(json.loads(dst.read_text(encoding="utf-8")), dict)
    def test_cli_missing_file_exit_code(self):
        self.assertEqual(main(["run", "--input", "does-not-exist.json"]), 2)

class TestHttpApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Settings(port=0)))
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close()
    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as r:
            return r.status, json.loads(r.read())
    def test_health_endpoint(self):
        status, body = self._get("/health")
        self.assertEqual(status, 200); self.assertEqual(body["status"], "ok")
        self.assertEqual(health()["service"], "multi-agent-workflow-orchestrator")
    def test_run_endpoint_and_errors(self):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/run",
            data=json.dumps(SAMPLE).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            body = json.loads(r.read())
        self.assertTrue(body["ok"]); self.assertIn("result", body)
        bad = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/run",
            data=b"not-json", headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(bad, timeout=5)
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/missing")
        self.assertEqual(ctx.exception.code, 404)

if __name__ == "__main__":
    unittest.main()
