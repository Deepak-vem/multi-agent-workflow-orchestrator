# Changelog

All notable changes to Multi-Agent Workflow Orchestrator are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning follows [SemVer](https://semver.org/).

## [1.0.0] - 2027-01-01
### Added
- Professional service layer with validated JSON payloads and structured errors
- CLI (`health`, `demo`, `run`, `serve`) and console-script entry point
- Stdlib HTTP API (`/health`, `/api/info`, `/api/run`) with size limits
- Environment/JSON configuration and structured JSON logging
- Docker image (non-root, healthcheck) and Docker Compose service
- Examples with sample data, architecture/API documentation, terminal preview asset
- Expanded test suite: config, service, CLI and HTTP integration tests
- Cross-platform CI (Windows/macOS/Linux × Python 3.10–3.12) plus Docker build

## [0.1.0]
### Added
- Initial deterministic core, demo and unit tests
