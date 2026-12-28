# Repository Layout

APLCE separates language definitions, compiler machinery, grammar sources, education, experiments, and website content.

| Area | Responsibility |
|---|---|
| languages/ | Language specifications, fixtures, and adapters |
| compiler/ | Shared compiler stages and backends |
| grammars/ | Grammar source organized by parser technology |
| docs/ | Normative and explanatory documentation |
| textbook/ | Structured compiler/language learning material |
| labs/ | Reproducible hands-on exercises |
| website/ | Public-facing site source and content |

This is additive: historical and experimental top-level material is retained.

## Status vocabulary
- **Scaffold:** ownership contract exists; no implementation implied.
- **Experimental:** code exists but APIs or behavior may change.
- **Partial:** a documented subset is implemented and tested.
- **Stable:** supported contract with maintained tests and compatibility policy.
