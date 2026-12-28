# APLCE Architecture

APLCE (Aura Programming Languages & Compiler Engineering) is organized around shared compiler infrastructure and multiple language surfaces.

```text
Language source -> frontend and grammar -> lexer -> parser -> AST
  -> semantic analysis -> intermediate representation -> optimizer
  -> LLVM or WebAssembly backend -> runtime and host capabilities
```

Workbook-oriented languages additionally use workbook/worksheet document models. Serialization formats remain distinct from evaluation semantics.

## Principles
1. Language contracts first: syntax, semantics, diagnostics, and compatibility are documented before support is claimed.
2. Shared infrastructure: frontends reuse compiler stages where semantics permit.
3. Explicit effects: filesystem, network, ledger, AI, and host operations are capability-gated.
4. Reproducibility: grammar generation and builds pin toolchain versions.
5. Evidence-based status: scaffold, experimental, partial, and stable are distinct.
6. No false execution claims: structural validation is not runtime conformance.

See [repository layout](docs/architecture/repository-layout.md). Existing content is retained; this is an additive organization layer.
