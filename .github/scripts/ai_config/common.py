"""Shared path, parsing, and process helpers for AI configuration checks."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import Any, cast

import tomllib

SKILL_FIELD = re.compile(r"([a-z][a-z0-9_-]*):(?: +(\S.*))?")
SKILL_METADATA_FIELD = re.compile(r"""  ([a-z][a-z0-9_-]*): +(?P<quote>["']?)([a-z][a-z0-9-]*)(?P=quote)""")


def git(root: Path, *arguments: str, data: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(  # noqa: S603
        ["git", "--no-optional-locks", *arguments],
        cwd=root,
        input=data,
        capture_output=True,
        check=False,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1"},
    )


def load_toml(path: Path, label: str) -> tuple[dict[str, Any] | None, list[str]]:
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle), []
    except (OSError, tomllib.TOMLDecodeError) as error:
        return None, [f"{label} is missing or invalid TOML: {error}"]


def repository_paths(root: Path, *, include_untracked: bool = True) -> tuple[PurePosixPath, ...]:
    arguments = ["git", "ls-files", "--cached"]
    if include_untracked:
        arguments.extend(("--others", "--exclude-standard"))
    arguments.append("-z")
    result = subprocess.run(  # noqa: S603
        arguments, cwd=root, capture_output=True, check=False
    )
    if result.returncode == 0:
        return tuple(PurePosixPath(os.fsdecode(value)) for value in result.stdout.split(b"\0") if value)
    ignored = {".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".venv", "__pycache__"}
    return tuple(
        sorted(
            PurePosixPath(path.relative_to(root).as_posix())
            for path in root.rglob("*")
            if path.is_file() and not ignored.intersection(path.relative_to(root).parts)
        )
    )


def normalized_path(value: object, field: str) -> PurePosixPath:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a non-empty repository-relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        raise ValueError(f"{field} must be normalized and repository-relative: {value}")
    return path


def frontmatter(path: Path) -> tuple[dict[str, str | dict[str, str]], str] | None:
    """Read the scalar fields and the block metadata map of the local skill profile."""
    lines = path.read_text(encoding="utf8").splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        return None
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.rstrip("\r\n") == "---")
    except StopIteration:
        return None
    return skill_fields(lines[1:end], path), "".join(lines[end + 1 :])


def skill_fields(lines: list[str], path: Path) -> dict[str, str | dict[str, str]]:
    fields: dict[str, str | dict[str, str]] = {}
    metadata: dict[str, str] | None = None
    for raw_line in lines:
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if metadata is not None and line[0].isspace():
            item = SKILL_METADATA_FIELD.fullmatch(line)
            if item is None:
                raise ValueError(f"canonical skill metadata must be a block string map: {path}")
            key, _, value = item.groups()
            if key in metadata:
                raise ValueError(f"duplicate skill metadata key {key}: {path}")
            metadata[key] = value
            continue

        field = SKILL_FIELD.fullmatch(line)
        if field is None:
            raise ValueError(f"unsupported skill frontmatter syntax: {path}")
        key, value = field.groups()
        if key in fields:
            raise ValueError(f"duplicate frontmatter key {key}: {path}")
        metadata = None
        if key == "metadata":
            if value is not None:
                raise ValueError(f"canonical skill metadata must be a block string map: {path}")
            metadata = {}
            fields[key] = metadata
        else:
            fields[key] = value or ""
    return fields


def run_python_help(root: Path, path: PurePosixPath) -> list[str]:
    result = subprocess.run(  # noqa: S603
        [sys.executable, os.fspath(root / path), "--help"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        suffix = f": {detail[-1]}" if detail else ""
        return [f"skill entrypoint --help failed ({path}){suffix}"]
    return []


def sorted_unique_strings(value: object, field: str, *, allow_empty: bool = False) -> tuple[str, ...]:
    if not isinstance(value, list) or (not value and not allow_empty):
        raise ValueError(f"{field} must be {'a' if allow_empty else 'a non-empty'} list")
    if any(not isinstance(item, str) or not item for item in value):
        raise ValueError(f"{field} entries must be non-empty strings")
    strings = cast("list[str]", value)
    if strings != sorted(set(strings)):
        raise ValueError(f"{field} must be sorted and duplicate-free")
    return tuple(strings)
