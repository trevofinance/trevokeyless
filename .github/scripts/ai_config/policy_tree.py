"""Read and verify the shared policy package selected by the consumer index."""

from __future__ import annotations

import os
import stat
from pathlib import Path, PurePosixPath

from .common import git

POLICY_PATH = PurePosixPath(".agents/vendor/trevo-code-policies")
POLICY_URL = "git@github.com:trevofinance/trevo-code-policies.git"
POLICY_ROOTS = ("ai-policies", "general-policies")


def overrides_policy_path(path: PurePosixPath) -> bool:
    return path == PurePosixPath(".gitmodules") or path.is_relative_to(POLICY_PATH) or POLICY_PATH.is_relative_to(path)


def indexed_policy_pin(root: Path) -> str | None:
    result = git(root, "ls-files", "--stage", "-z")
    if result.returncode:
        return None
    pin = None
    for entry in result.stdout.split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, oid, stage = metadata.split()
        path = os.fsdecode(raw_path)
        if mode == b"160000" and path != POLICY_PATH.as_posix():
            raise ValueError(f"unexpected gitlink in AI configuration checkout: {path}")
        if path == POLICY_PATH.as_posix():
            if mode != b"160000" or stage != b"0":
                raise ValueError(f"policy path requires a resolved mode-160000 gitlink: {POLICY_PATH}")
            pin = oid.decode("ascii")
    return pin


def require_policy_pin(root: Path) -> str:
    pin = indexed_policy_pin(root)
    if pin is None:
        raise ValueError(f"missing policy gitlink in the index: {POLICY_PATH}")
    modules = root / ".gitmodules"
    if modules.is_symlink() or not modules.is_file():
        raise ValueError(f".gitmodules must register policy gitlink {POLICY_PATH} at {pin}")
    section = f"submodule.{POLICY_PATH}"
    paths = git(root, "config", "--file", ".gitmodules", "--null", "--get-regexp", r"^submodule\..*\.path$")
    registrations = [entry.partition(b"\n") for entry in paths.stdout.split(b"\0") if entry]
    keys = [key for key, _, path in registrations if path == os.fsencode(POLICY_PATH)]
    if paths.returncode or keys != [f"{section}.path".encode()]:
        raise ValueError(f".gitmodules must register {POLICY_PATH} once as {section}.path for {pin}")
    url = git(root, "config", "--file", ".gitmodules", "--get-all", f"{section}.url")
    if url.returncode or url.stdout.splitlines() != [POLICY_URL.encode()]:
        raise ValueError(f".gitmodules must register {section}.url as {POLICY_URL} for {pin}")
    return pin


def policy_checkout(root: Path, pin: str) -> Path:
    checkout = root.resolve() / POLICY_PATH
    top_level = git(checkout, "rev-parse", "--show-toplevel") if checkout.is_dir() else None
    if (
        top_level is None
        or top_level.returncode
        or checkout.resolve() != checkout
        or Path(os.fsdecode(top_level.stdout.rstrip(b"\n"))).resolve() != checkout
    ):
        raise ValueError(
            f"policy checkout {POLICY_PATH} is missing at required SHA {pin}; "
            f"run git submodule update --init --checkout -- {POLICY_PATH}"
        )
    kind = git(checkout, "cat-file", "-t", pin)
    if kind.returncode or kind.stdout.strip() != b"commit":
        raise ValueError(f"policy commit object {pin} is unavailable in {POLICY_PATH}")
    head = git(checkout, "rev-parse", "--verify", "HEAD")
    if head.returncode or head.stdout.strip() != pin.encode():
        actual = head.stdout.decode(errors="replace").strip() or "unavailable"
        raise ValueError(f"policy checkout {POLICY_PATH} must be at {pin}; found {actual}")
    return checkout


def tree_entries(checkout: Path, pin: str) -> dict[PurePosixPath, tuple[bytes, bytes, bytes]]:
    tree = git(checkout, "ls-tree", "-r", "-t", "-z", pin, "--", *POLICY_ROOTS)
    if tree.returncode:
        raise ValueError(f"cannot read policy tree for {pin} in {POLICY_PATH}")
    entries = {}
    for entry in tree.stdout.split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            mode, kind, oid = metadata.split()
            entries[PurePosixPath(os.fsdecode(name))] = (mode, kind, oid)
    return entries


def checkout_entries(checkout: Path, relative: PurePosixPath) -> dict[PurePosixPath, int]:
    path = checkout / relative
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return {}
    entries = {relative: mode}
    if stat.S_ISDIR(mode):
        for child in path.iterdir():
            entries.update(checkout_entries(checkout, relative / child.name))
    return entries


def check_tree_entry(
    checkout: Path, path: PurePosixPath, actual: int, expected: tuple[bytes, bytes, bytes], pin: str
) -> str | None:
    mode, kind, oid = expected
    if kind == b"tree" and stat.S_ISDIR(actual):
        return None
    actual_mode = b"100755" if actual & stat.S_IXUSR else b"100644"
    if kind != b"blob" or not stat.S_ISREG(actual) or mode != actual_mode:
        return f"policy path has an invalid type or mode at {pin}: {path}"
    blob = git(checkout, "cat-file", "blob", oid.decode("ascii"))
    if blob.returncode:
        return f"policy object for {path} is unavailable at {pin}"
    if (checkout / path).read_bytes() != blob.stdout:
        return f"policy file differs from pinned tree {pin}: {path}"
    return None


def verified_policy_files(root: Path) -> tuple[tuple[PurePosixPath, ...], list[str]]:
    try:
        pin = require_policy_pin(root)
        checkout = policy_checkout(root, pin)
        expected = tree_entries(checkout, pin)
        actual = {}
        for name in POLICY_ROOTS:
            directory = PurePosixPath(name)
            if directory not in expected or expected[directory][1] != b"tree":
                return (), [f"required policy directory missing from pinned tree {pin}: {directory}"]
            actual.update(checkout_entries(checkout, directory))
        errors = [f"policy path missing from checkout at {pin}: {path}" for path in sorted(expected.keys() - actual)]
        errors.extend(
            f"unexpected policy path in checkout at {pin}: {path}" for path in sorted(actual.keys() - expected)
        )
        for path in sorted(expected.keys() & actual.keys()):
            error = check_tree_entry(checkout, path, actual[path], expected[path], pin)
            if error:
                errors.append(error)
    except (OSError, ValueError) as error:
        return (), [str(error)]
    files = tuple(POLICY_PATH / path for path, entry in sorted(expected.items()) if entry[1] == b"blob")
    return ((), errors) if errors else (files, [])
