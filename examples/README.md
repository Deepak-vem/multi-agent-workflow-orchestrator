# Examples — Multi-Agent Workflow Orchestrator

`sample_input.json` is a ready-to-run payload for both entry points:

```bash
multi-agent-workflow-orchestrator run --input examples/sample_input.json
curl -X POST http://127.0.0.1:8000/api/run -H "Content-Type: application/json" --data @examples/sample_input.json
```

Copy the file, replace the sample values with your own data, and keep the same
JSON shape. Invalid payloads return structured validation errors (CLI exit
code 2 / HTTP 400) describing exactly which field is wrong. Sample data is
illustrative only — no real customer, company, or personal data is included.
