# APLCE Mathematics & Functional Conformance

**Specification:** APLCE-STD-MATH  
**Version:** 4.0.0  
**Canonical suite:** [math_v4.scm](./math_v4.scm)  
**Target runtimes:** LMLM, KIBS, Aura Scheme

## Status and scope

Version 4.0.0 is the canonical, implementation-independent mathematics and
functional-runtime test specification. Historical v3 artifacts remain available.

The repository does not currently expose a confirmed LMLM/Scheme executable
or a documented command that evaluates this test dialect. GitHub Actions
therefore validates source structure, metadata, balanced delimiters, and the
named test inventory. It does not claim that the runtime passes these tests.
Runtime execution requires a supported runner/adapter and invocation contract.

## Normative semantics

- / performs numeric division; div truncates toward zero.
- = compares supported numeric values; equal? compares compound structures.
- approx= uses |a-b| <= EPSILON * max(1, |a|, |b|).
- Trigonometric functions consume radians; round resolves half-way values away
  from zero.
- Polynomial coefficients are highest-degree first; polynomial integration
  uses zero as its integration constant.
- Sample variance divides by n-1; population variance divides by n.
- Graph traversal preserves fixture adjacency order; Dijkstra uses nonnegative
  edge weights.
- Randomized property tests require a reproducible seed mechanism before
  becoming a release gate.

## Deliberate exclusions

- Benchmarks are reports, not pass/fail tests.
- P vs NP is not a runtime boolean. The separate complexity theory suite
  records P subset NP as established, while both P = NP and P != NP evaluate
  to UNKNOWN. SAT tests verify supplied assignments; they do not claim to find
  satisfying assignments or resolve P vs NP.
- AES is excluded until authenticated mode, nonce, key handling, and published
  known-answer vector contracts are specified.
- Cryptographic correctness tests are not a security certification.

## Complexity theory suite

**Specification:** APLCE-STD-COMPLEXITY  
**Version:** 1.0.0  
**Suite:** [complexity_theory_v1.scm](./complexity_theory_v1.scm)

The suite defines three-valued semantic results: TRUE (established), FALSE
(refuted), and UNKNOWN (neither truth value established). It uses
class-subset?, class-equal?, and class-separate? so complexity-class inclusion
is not confused with ordinary finite-set inclusion. SAT verification checks a
concrete formula against a supplied assignment in polynomial time in the
encoded formula size.

## Test inventory

The mathematics suite covers arithmetic, algebra, trigonometry, calculus,
number theory, probability, statistics, linear algebra, complex numbers,
sets, graphs, functional programming, types, recursion, lazy sequences,
pattern matching, continuations, randomized properties, exceptions, and
cryptography.

The complexity suite covers three-valued semantics, class relations, and SAT
certificate verification. Validators report exact group and case counts.
Neither structural validation nor SAT certificate checking proves P = NP or
P != NP.

## CI contract

.github/workflows/aplce-math-conformance.yml runs
tools/validate_math_conformance.py against both specifications on pushes and
pull requests targeting main. The validator checks source integrity, not an
interpreter. A future runtime adapter should add a distinct execution job.
