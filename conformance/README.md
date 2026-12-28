# APLCE Mathematics & Functional Conformance

**Specification:** APLCE-STD-MATH  
**Version:** 4.0.0  
**Canonical suite:** [math_v4.scm](./math_v4.scm)  
**Target runtimes:** LMLM, KIBS, Aura Scheme

## Status and scope

Version 4.0.0 is the canonical, implementation-independent mathematics and
functional-runtime test specification. It does not delete or rewrite historical
artifacts: math_v3.scm and the v3.0.0 suite under Apl/ remain available.

The repository does not currently expose a confirmed LMLM/Scheme executable
or a documented command that evaluates this test dialect. The included GitHub
Actions check therefore validates source structure, metadata, balanced
delimiters, and the named test inventory. **It does not claim that the runtime
passes these tests.** Runtime execution becomes a separate CI job when a
supported runner/adapter and invocation contract are committed.

## Normative semantics

An implementation claiming conformance must document and satisfy these
contracts:

- / performs numeric division; integer-only truncating division is div.
  div truncates toward zero (div(-9, 2) = -4).
- = compares numeric values across supported numeric representations;
  equal? compares compound structures recursively.
- approx= uses |a-b| <= EPSILON * max(1, |a|, |b|).
- Trigonometric functions consume radians.
- round resolves exact half-way values away from zero.
- solve-linear(a,b) solves a*x = b; a zero coefficient must raise the
  documented domain/indeterminate-equation condition.
- Polynomial coefficient lists are ordered highest-degree first.
  poly-integral uses zero as its integration constant.
- sample-variance divides by n-1; population-variance divides by n.
  sample-stddev is the square root of sample variance.
- Graph fixtures are deterministic adjacency lists. BFS/DFS preserve adjacency
  order; Dijkstra returns a minimum-cost path for nonnegative edge weights.
- Randomized property tests require a reproducible seed mechanism in the
  runtime adapter before they can be a release gate.

## Deliberate exclusions

- Benchmarks are reports, not pass/fail tests. Store runtime, compiler,
  hardware, warm-up, iteration, and measurement metadata; avoid unstable
  wall-clock thresholds in conformance.
- P vs NP is not a runtime boolean. Tests may verify a proposed SAT/TSP
  certificate, but must not assert P = NP or P != NP.
- AES is excluded until the runtime specifies an authenticated mode, nonce
  requirements, key handling, and published known-answer vectors. A simple
  encrypt/decrypt round trip is not a security proof.
- SHA-256 uses the complete known digest for UTF-8 hello.
- Cryptographic tests are correctness checks, not a security certification.

## Test inventory

The suite covers numeric equality, arithmetic, powers and roots, rounding,
algebra, trigonometry, calculus, number theory, probability, statistics,
linear algebra, complex numbers, sets, graphs, functional programming, types
and destructuring, recursion, lazy sequences, pattern matching, continuations,
randomized properties, exceptions, and cryptography.

The structural validator prints the exact number of groups and named cases.
No unverified “250+ tests” claim is made.

## CI contract

.github/workflows/aplce-math-conformance.yml runs
tools/validate_math_conformance.py on pushes and pull requests targeting main.
The validator is intentionally a source-integrity check, not an interpreter.
A future runtime adapter should add a distinct job and retain this check.
