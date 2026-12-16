"""Read metadata from a JSON settings or config file without decoding the rest.

Only the keys on the requested path, and the strings of a requested array, are
decoded. Every other value (an `env` block, headers, tokens) is skipped
character by character: never decoded, stored, or returned. Comments and
trailing commas are accepted, as in JSONC files. Standard library only.
"""

from __future__ import annotations

import json

CLOSERS = {"{": "}", "[": "]"}


class ScanError(ValueError):
    """The file is not a JSON object this scanner can read safely."""


# Everything a scan can raise on malformed input; callers catch these together.
SCAN_ERRORS = (ValueError, IndexError)


def skip_space(text: str, i: int) -> int:
    """Index of the next character that is not whitespace or a comment."""
    n = len(text)
    while i < n:
        if text[i] in " \t\r\n﻿":
            i += 1
        elif text.startswith("//", i):
            end = text.find("\n", i)
            i = n if end < 0 else end + 1
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0:
                raise ScanError("unclosed comment")
            i = end + 2
        else:
            break
    return i


def string_end(text: str, i: int) -> int:
    """Index just after the string starting at i, without decoding it."""
    if i >= len(text) or text[i] != '"':
        raise ScanError("expected a string")
    i += 1
    while i < len(text):
        if text[i] == "\\":
            i += 2
        elif text[i] == '"':
            return i + 1
        else:
            i += 1
    raise ScanError("unclosed string")


def value_end(text: str, i: int) -> int:
    """Index just after the value starting at i, checking brackets but decoding nothing."""
    if i >= len(text):
        raise ScanError("expected a value")
    if text[i] == '"':
        return string_end(text, i)
    if text[i] in CLOSERS:
        stack: list[str] = []
        while i < len(text):
            char = text[i]
            if char == '"':
                i = string_end(text, i)
                continue
            if text.startswith(("//", "/*"), i):
                i = skip_space(text, i)
                continue
            if char in CLOSERS:
                stack.append(CLOSERS[char])
            elif char in "}]":
                if not stack or stack.pop() != char:
                    raise ScanError("mismatched bracket")
                if not stack:
                    return i + 1
            i += 1
        raise ScanError("unclosed bracket")
    end = i
    while end < len(text) and text[end] not in ",}] \t\r\n/":
        end += 1
    if end == i:
        raise ScanError("expected a value")
    return end


def members(text: str, start: int) -> list[tuple[str, int, int]]:
    """(key, value start, value end) for each member of the object at start. Keys only are decoded."""
    if text[start] != "{":
        raise ScanError("expected an object")
    found: list[tuple[str, int, int]] = []
    i = skip_space(text, start + 1)
    while text[i] != "}":
        key_end = string_end(text, i)
        key = json.loads(text[i:key_end])
        i = skip_space(text, key_end)
        if text[i] != ":":
            raise ScanError("expected ':'")
        value_start = skip_space(text, i + 1)
        end = value_end(text, value_start)
        found.append((key, value_start, end))
        i = skip_space(text, end)
        if text[i] == ",":
            i = skip_space(text, i + 1)
        elif text[i] != "}":
            raise ScanError("expected ',' or '}'")
    return found


def root_span(text: str) -> tuple[int, int]:
    """Span of the top-level object; the whole file must be that one object."""
    start = skip_space(text, 0)
    if start >= len(text) or text[start] != "{":
        raise ScanError("expected a top-level object")
    end = value_end(text, start)
    if skip_space(text, end) != len(text):
        raise ScanError("text after the top-level object")
    return start, end


def find(text: str, path: tuple[str, ...]) -> tuple[int, int] | None:
    """Span of the value at path, or None when a key on the path is missing."""
    span = root_span(text)
    for key in path:
        if text[span[0]] != "{":
            return None
        # A repeated key keeps its last value, as JSON parsers do.
        matches = [(s, e) for k, s, e in members(text, span[0]) if k == key]
        if not matches:
            return None
        span = matches[-1]
    return span


def object_keys(text: str, path: tuple[str, ...]) -> list[str]:
    """Keys of the object at path; [] when it is missing or not an object."""
    span = find(text, path)
    if span is None or text[span[0]] != "{":
        return []
    return [key for key, _, _ in members(text, span[0])]


def array_items(text: str, start: int) -> list[tuple[int, int]]:
    """(start, end) of each element of the array at start."""
    items: list[tuple[int, int]] = []
    i = skip_space(text, start + 1)
    while text[i] != "]":
        end = value_end(text, i)
        items.append((i, end))
        i = skip_space(text, end)
        if text[i] == ",":
            i = skip_space(text, i + 1)
        elif text[i] != "]":
            raise ScanError("expected ',' or ']'")
    return items


def string_items(text: str, path: tuple[str, ...]) -> list[str]:
    """The string elements of the array at path; [] when it is missing or not an array."""
    span = find(text, path)
    if span is None or text[span[0]] != "[":
        return []
    return [json.loads(text[s:e]) for s, e in array_items(text, span[0]) if text[s] == '"']
