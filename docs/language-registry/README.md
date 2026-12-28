# APLCE Universal Language & Format Registry

This is the source-aware catalog for language technologies, grammar definitions, query systems, modeling formats, intermediate representations, and Aura-defined language projects.

**An extension is not a language identity.** Multiple tools use the same suffix. The registry intentionally permits collisions and records ambiguity rather than guessing.

## Canonical data
- [Machine-readable registry](../../registry/languages.json)
- [JSON Schema](../../registry/language-registry.schema.json)
- [CSV export](../../registry/languages.csv)
- [Extension ambiguity register](EXTENSION-AMBIGUITIES.md)
- [Aura language inventory](AURA-LANGUAGE-INVENTORY.md)

## Status
- `verified`: established language/format mapping.
- `provisional`: candidate requires qualification.
- `project-defined`: Aura/project entry; implementation must be checked against source.
- `format`: interchange or binary/text format rather than a general-purpose language.

A catalog entry does not claim that APLCE implements its parser, compiler, runtime, or backend.

## Contributing
Add a stable ID, canonical name, category, suffixes, status, and evidence/qualification. Never delete a colliding extension entry. Run `python scripts/validate_language_registry.py`.
