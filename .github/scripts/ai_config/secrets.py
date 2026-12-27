"""Reject credential and transcript material from tracked AI configuration surfaces."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

from .common import repository_paths
from .policy_tree import indexed_policy_pin, verified_policy_files

TEXT_SUFFIXES = {".json", ".jsonl", ".md", ".toml", ".yaml", ".yml"}
SENSITIVE_NAME = re.compile(r"(?i)^(?:auth|credential|oauth|secret|token)s?(?:\..+)?$")
TRANSCRIPT_NAME = re.compile(r"(?i)(?:^|[-_.])(?:audit|conversation|session|transcript)s?(?:[-_.]|$)")
ASSIGNMENT = re.compile(
    r"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|refresh[_-]?token)"
    r"[\"']?\s*[:=]\s*[\"'][A-Za-z0-9_+/=.-]{16,}[\"']"
)
BEARER = re.compile(r"(?i)authorization[\"']?\s*[:=]\s*[\"']bearer\s+[A-Za-z0-9_+/=.-]{16,}")
KEY_PREFIX = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")
PRIVATE_KEY = re.compile(r"-{5}BEGIN (?:EC |OPENSSH |RSA )?PRIVATE KEY-{5}")
TRANSCRIPT_BODY = re.compile(r"[\"'](?:conversation|messages|turns)[\"']\s*:\s*\[")


def ai_owned(path: PurePosixPath, roots: set[str]) -> bool:
    return bool(path.parts) and (path.parts[0] == ".agents" or path.parts[0] in roots)


def suspicious_name(path: PurePosixPath) -> bool:
    if path.name == ".env.example":
        return False
    if path.name == ".env" or path.name.startswith(".env."):
        return True
    if SENSITIVE_NAME.fullmatch(path.name):
        return True
    return any(TRANSCRIPT_NAME.search(part) for part in path.parts)


def suspicious_text(path: Path) -> bool:
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return False
    try:
        text = path.read_text(encoding="utf8")
    except (OSError, UnicodeDecodeError):
        return False
    return any(pattern.search(text) for pattern in (ASSIGNMENT, BEARER, KEY_PREFIX, PRIVATE_KEY, TRANSCRIPT_BODY))


def validate_secret_boundaries(root: Path) -> list[str]:
    roots = {path.parent.name for path in root.glob("*/adapter.toml") if path.is_file()}
    errors: list[str] = []
    policy_files: tuple[PurePosixPath, ...] = ()
    try:
        has_policy = indexed_policy_pin(root) is not None
    except ValueError as error:
        return [str(error)]
    if has_policy or (root / ".agents/ai-config.toml").is_file():
        policy_files, errors = verified_policy_files(root)
    for relative in (*repository_paths(root), *policy_files):
        if not ai_owned(relative, roots):
            continue
        if suspicious_name(relative):
            errors.append(f"AI configuration contains credential or transcript path: {relative}")
        elif suspicious_text(root / relative):
            errors.append(f"AI configuration contains credential or transcript content: {relative}")
    return errors
