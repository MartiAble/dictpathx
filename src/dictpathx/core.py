from __future__ import annotations

from typing import Any, List, Sequence, Union

from .exceptions import PathConflictError, PathSyntaxError

Segment = Union[str, int]


def parse_path(path: str) -> List[Segment]:
    """Parse a dotted path like ``user.profile.tags[0]`` into segments.

    Escaping is supported for ``.``, ``[``, ``]`` and ``\\`` inside keys.
    """
    if not isinstance(path, str) or not path:
        raise PathSyntaxError("path must be a non-empty string")

    segments: List[Segment] = []
    token: List[str] = []
    i = 0
    length = len(path)
    expecting_segment = True

    while i < length:
        char = path[i]

        if char == "\\":
            i += 1
            if i >= length:
                raise PathSyntaxError("path ends with a dangling escape")
            token.append(path[i])
            expecting_segment = False
        elif char == ".":
            if token:
                segments.append("".join(token))
                token = []
                expecting_segment = True
            elif expecting_segment:
                raise PathSyntaxError("empty path segment")
        elif char == "[":
            if token:
                segments.append("".join(token))
                token = []
            elif not segments:
                raise PathSyntaxError("path cannot start with an index segment")

            end = path.find("]", i + 1)
            if end == -1:
                raise PathSyntaxError("unclosed index segment")

            index_text = path[i + 1 : end]
            if not index_text or not index_text.isdigit():
                raise PathSyntaxError("index segments must contain digits only")

            segments.append(int(index_text))
            i = end
            expecting_segment = False
        elif char == "]":
            raise PathSyntaxError("unexpected closing bracket")
        else:
            token.append(char)
            expecting_segment = False
        i += 1

    if token:
        segments.append("".join(token))
    elif expecting_segment:
        raise PathSyntaxError("path cannot end with a separator")

    if not segments:
        raise PathSyntaxError("path must contain at least one segment")

    return segments


def get_value(data: Any, path: str, default: Any = None) -> Any:
    current = data
    for segment in parse_path(path):
        try:
            if isinstance(segment, int):
                if not isinstance(current, Sequence) or isinstance(current, (str, bytes, bytearray)):
                    return default
                current = current[segment]
            else:
                if not isinstance(current, dict):
                    return default
                current = current[segment]
        except (IndexError, KeyError, TypeError):
            return default
    return current


def has_value(data: Any, path: str) -> bool:
    sentinel = object()
    return get_value(data, path, sentinel) is not sentinel


def _next_container(next_segment: Segment) -> Any:
    return [] if isinstance(next_segment, int) else {}


def _ensure_list_size(items: list, index: int, filler_factory) -> None:
    while len(items) <= index:
        items.append(filler_factory())


def set_value(data: Any, path: str, value: Any) -> Any:
    segments = parse_path(path)
    if not isinstance(data, (dict, list)):
        raise PathConflictError("root data must be a dict or list")

    current = data
    for position, segment in enumerate(segments[:-1]):
        next_segment = segments[position + 1]

        if isinstance(segment, str):
            if not isinstance(current, dict):
                raise PathConflictError(f"expected dict at segment {segment!r}")
            if segment not in current:
                current[segment] = _next_container(next_segment)
            elif not isinstance(current[segment], (dict, list)):
                raise PathConflictError(f"cannot descend through scalar at segment {segment!r}")
            current = current[segment]
        else:
            if not isinstance(current, list):
                raise PathConflictError(f"expected list at index {segment}")
            _ensure_list_size(current, segment, lambda: _next_container(next_segment))
            if not isinstance(current[segment], (dict, list)):
                raise PathConflictError(f"cannot descend through scalar at index {segment}")
            current = current[segment]

    final_segment = segments[-1]
    if isinstance(final_segment, str):
        if not isinstance(current, dict):
            raise PathConflictError(f"expected dict for final segment {final_segment!r}")
        current[final_segment] = value
    else:
        if not isinstance(current, list):
            raise PathConflictError(f"expected list for final index {final_segment}")
        _ensure_list_size(current, final_segment, lambda: None)
        current[final_segment] = value
    return data


def delete_value(data: Any, path: str) -> bool:
    segments = parse_path(path)
    current = data

    for segment in segments[:-1]:
        try:
            current = current[segment] if isinstance(segment, int) else current[segment]
        except (KeyError, IndexError, TypeError):
            return False

    final_segment = segments[-1]
    try:
        if isinstance(final_segment, int):
            if not isinstance(current, list):
                return False
            current.pop(final_segment)
        else:
            if not isinstance(current, dict):
                return False
            del current[final_segment]
    except (KeyError, IndexError, TypeError):
        return False
    return True
