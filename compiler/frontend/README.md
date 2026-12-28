# Frontend

Coordinates language selection, source input, compilation options, diagnostics, and stage orchestration. Contract: accept source plus explicit language/target configuration; return structured diagnostics and an artifact or typed failure. Avoid global mutable compiler state.
