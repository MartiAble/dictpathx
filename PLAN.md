# Product / Spec Notes

## Chosen stack

Python

## Chosen package idea

**dictpathx** — a tiny dependency-free helper for reading and mutating nested `dict` / `list` structures using `foo.bar[0].baz` style paths.

## Why this idea won

- useful in many Python codebases
- small enough for a polished one-run MVP
- easy to document and test well
- package value is clear from the name and examples

## MVP scope

- parse dotted/indexed paths
- `get_value`
- `has_value`
- `set_value` with missing-container creation
- `delete_value`
- custom exceptions for syntax and type conflicts
- tests + README + CI

## Non-goals for v0.1.0

- wildcards
- negative indexes
- tuple support
- bulk patch operations
- recursive cleanup after deletes

## README structure

1. What the package does
2. Installation
3. Quick start
4. Path syntax
5. API reference
6. DX + architecture
7. Release checklist
8. Limitations
9. License

## Repository structure

- `src/dictpathx/` package code
- `tests/` pytest coverage
- `.github/workflows/ci.yml` CI
- `README.md` public-facing docs
- `pyproject.toml` packaging metadata
