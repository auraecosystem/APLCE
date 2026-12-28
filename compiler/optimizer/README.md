# Optimizer

Contains semantics-preserving transformations over documented IR. Each pass needs preconditions, invalidation rules, equivalence tests, and a debug disable switch. Never optimize across observable effects without a defined effect model.
