# dictpathx

Tiny Python helpers for reading and mutating nested `dict`/`list` structures with dot-and-index paths.

`dictpathx` is meant for boring-but-common jobs: config payloads, JSON responses, job metadata, nested form state, and test fixtures.

## Why this package

When you need to work with nested structures, a tiny utility is often enough. The MVP goal here is:

- read values with a compact path syntax
- write values while auto-creating missing containers
- delete values safely
- keep the API small and dependency-free

## Install

```bash
pip install dictpathx
```

## Quick start

```python
from dictpathx import delete_value, get_value, has_value, set_value

payload = {}
set_value(payload, "jobs[0].meta.status", "queued")

assert payload == {"jobs": [{"meta": {"status": "queued"}}]}
assert get_value(payload, "jobs[0].meta.status") == "queued"
assert has_value(payload, "jobs[0].meta.status") is True
assert delete_value(payload, "jobs[0].meta.status") is True
```

## Path syntax

- `.` separates object keys
- `[0]` addresses list indexes
- escape `.`, `[`, `]`, and `\\` inside key names with `\\`

Example:

```python
from dictpathx import parse_path

assert parse_path(r"services.api\.v2.endpoints[1].name") == [
    "services",
    "api.v2",
    "endpoints",
    1,
    "name",
]
```

## API

### `parse_path(path: str) -> list[str | int]`

Parses a path string into path segments. Raises `PathSyntaxError` on invalid syntax.

### `get_value(data, path, default=None)`

Returns the value at `path`, or `default` if the path does not exist or cannot be traversed.

### `has_value(data, path) -> bool`

Returns `True` if the path exists.

### `set_value(data, path, value)`

Writes a value into nested structures and creates missing `dict` / `list` containers on the way.

Raises `PathConflictError` if traversal collides with an incompatible scalar value.

### `delete_value(data, path) -> bool`

Deletes a dict key or list index. Returns `True` on success and `False` if the path does not exist.

## DX and architecture

### Developer experience

- single import surface
- no runtime dependencies
- predictable return values
- strict syntax errors for malformed paths
- safe defaults for reads and deletes

### Package structure

```text
src/dictpathx/
  __init__.py
  core.py
  exceptions.py
tests/
```

## Release checklist

- [x] Choose one strong MVP instead of broad helpers
- [x] Define path syntax and public API
- [x] Implement core read/write/delete helpers
- [x] Add tests for parsing, traversal, creation, conflict handling, and deletion
- [x] Write English README with examples and limitations
- [x] Add GitHub Actions CI for supported Python versions
- [ ] Publish to PyPI

## Limitations

Current MVP intentionally does **not** include:

- wildcard paths
- negative list indexes
- tuple / custom mapping support
- automatic cleanup of empty parent containers after deletion
- a merge/update batch API

## CI

GitHub Actions runs `pytest` on Python 3.9–3.12.

## License

MIT
