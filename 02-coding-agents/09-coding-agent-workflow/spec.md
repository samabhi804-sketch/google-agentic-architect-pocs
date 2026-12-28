# Spec: pipeline-status API
Stdlib-only Python service exposing pipeline run status.
- GET /pipelines -> list all pipelines with status
- GET /pipelines/<name> -> one pipeline, 404 JSON error if unknown
- GET /health -> {"status": "ok"}
- Non-GET methods -> 405 JSON error
- All responses JSON. No external dependencies.
