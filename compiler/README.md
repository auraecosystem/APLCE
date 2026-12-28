# Compiler Architecture

Pipeline: source -> frontend -> lexer -> parser -> AST -> semantic analysis -> IR -> optimizer -> LLVM/WASM backend -> runtime.

Stages must preserve source spans and structured diagnostics, use versioned IR contracts, distinguish parse/semantic/runtime failures, and avoid silent semantic changes. Component directories are ownership boundaries, not claims of completed implementations.
