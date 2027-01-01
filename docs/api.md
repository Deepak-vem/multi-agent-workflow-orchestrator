# API contract — Multi-Agent Workflow Orchestrator

Base URL (local): `http://127.0.0.1:8000`

## GET /health
```json
{"status": "ok", "service": "multi-agent-workflow-orchestrator", "version": "1.0.0"}
```

## GET /api/info
Returns service name, version and the endpoint list.

## POST /api/run
Request body: JSON payload — see [`../examples/sample_input.json`](../examples/sample_input.json).

Success (`200`):
```json
{"ok": true, "result": { "...": "service-specific result object" }}
```

Errors (structured JSON):
| Status | `error` | Meaning |
|---|---|---|
| 400 | `invalid_json` | Body is not valid JSON |
| 400 | `validation_error` | Payload failed validation; `detail` names the field |
| 404 | `not_found` | Unknown route |
| 413 | `payload_too_large` | Body exceeds `MAX_PAYLOAD_BYTES` |
| 500 | `internal_error` | Unexpected failure (details in server logs) |

## CLI equivalent
```bash
multi-agent-workflow-orchestrator run --input examples/sample_input.json --output result.json
```
Exit codes: `0` success, `2` invalid input/file, `1` other failure.
