"""Prove that the complete working patch keeps the neutral core adapter-independent."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

from .adapters import Adapter, discover_adapters
from .common import git, normalized_path
from .policy_tree import POLICY_PATH, POLICY_URL, overrides_policy_path, require_policy_pin, verified_policy_files


def copy_untracked(root: Path, checkout: Path) -> list[str]:
    checkout = checkout.resolve()
    result = git(root, "ls-files", "--others", "--exclude-standard", "-z")
    if result.returncode:
        return ["core independence could not enumerate untracked working-patch files"]
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        relative = PurePosixPath(os.fsdecode(raw))
        source = root / relative
        target = checkout / relative
        if target.parent.resolve() != target.parent or target.exists() or target.is_symlink():
            return [f"core independence untracked file collides with the tracked patch: {relative}"]
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(source.readlink())
        elif source.is_file():
            shutil.copy2(source, target)
        else:
            return [f"core independence cannot copy untracked path: {relative}"]
    return []


def overlay_working_patch(root: Path, checkout: Path) -> list[str]:
    patch = git(
        root,
        "diff",
        "--binary",
        "--full-index",
        "--no-ext-diff",
        "--no-textconv",
        "--ignore-submodules=none",
        "HEAD",
        "--",
        ".",
        f":(exclude,literal){POLICY_PATH}",
    )
    if patch.returncode:
        return ["core independence could not capture the complete tracked working patch"]
    if patch.stdout:
        applied = git(checkout, "apply", "--binary", "--whitespace=nowarn", "-", data=patch.stdout)
        if applied.returncode:
            return ["core independence could not apply the tracked working patch in isolation"]
    return copy_untracked(root, checkout)


def adapter_owned_paths(adapter: Adapter) -> tuple[PurePosixPath, ...]:
    paths = [adapter.root]
    external = adapter.document.get("external_owned_paths")
    if isinstance(external, list):
        for value in external:
            try:
                relative = normalized_path(value, "external_owned_paths entry")
            except ValueError:
                continue
            if not overrides_policy_path(relative):
                paths.append(relative)
    return tuple(sorted(set(paths)))


def remove_path(root: Path, relative: PurePosixPath) -> None:
    path = root / relative
    if path.parent.resolve() != path.parent:
        raise ValueError(f"core independence cannot remove an adapter path through a symlink: {relative}")
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def remove_adapters(checkout: Path, adapters: list[Adapter]) -> None:
    for relative in sorted(
        {path for adapter in adapters for path in adapter_owned_paths(adapter)},
        key=lambda path: (len(path.parts), path.as_posix()),
        reverse=True,
    ):
        remove_path(checkout, relative)


def approved_workdir(workdir: Path | None) -> Path:
    if workdir is None or not workdir.is_absolute() or not workdir.is_dir():
        raise ValueError("core independence requires --workdir with an approved existing absolute directory")
    directory = workdir.resolve()
    if git(directory, "rev-parse", "--git-dir").returncode == 0:
        raise ValueError("core independence --workdir must be outside Git repositories")
    return directory


def checkout_local_commit(source: Path, checkout: Path, pin: str) -> None:
    """Create an independent object store using only the requested local commit."""
    checkout.mkdir(parents=True, exist_ok=True)
    for arguments in (
        ("init", "--quiet", "--template="),
        (
            "-c",
            "protocol.allow=never",
            "-c",
            "protocol.file.allow=always",
            "fetch",
            # Record the boundary even when the source is a shallow CI checkout.
            "--depth=1",
            "--no-tags",
            "--no-recurse-submodules",
            os.fspath(source),
            pin,
        ),
        ("-c", "core.hooksPath=/dev/null", "checkout", "--quiet", "--detach", "--no-recurse-submodules", pin),
    ):
        if git(checkout, *arguments).returncode:
            raise ValueError(f"core independence could not prepare local commit {pin} from {source}")


def prepare_patch(root: Path, checkout: Path, pin: str) -> list[str]:
    head = git(root, "rev-parse", "--verify", "HEAD")
    if head.returncode:
        return ["core independence requires a Git working tree with a committed HEAD"]
    checkout_local_commit(root, checkout, head.stdout.decode("ascii").strip())
    errors = overlay_working_patch(root, checkout)
    if errors:
        return errors

    policy = checkout / POLICY_PATH
    checkout_local_commit(root / POLICY_PATH, policy, pin)
    remote = git(policy, "remote", "add", "origin", POLICY_URL)
    indexed = git(checkout, "update-index", "--add", "--cacheinfo", f"160000,{pin},{POLICY_PATH}")
    if remote.returncode or indexed.returncode:
        return [f"core independence could not register isolated policy commit {pin}"]
    return []


def check_isolated_core(checkout: Path, scratch: Path) -> list[str]:
    adapters, errors = discover_adapters(checkout)
    if errors:
        return errors
    remove_adapters(checkout, adapters)
    result = subprocess.run(
        [sys.executable, "-B", ".github/scripts/check_ai_config.py", "--scope", "core"],
        cwd=checkout,
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "TMPDIR": os.fspath(scratch), "TMP": os.fspath(scratch), "TEMP": os.fspath(scratch)},
    )
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        suffix = f": {detail[-1]}" if detail else ""
        return [f"provider-neutral core fails with installed adapters removed{suffix}"]
    return []


def validate_core_independence(root: Path, workdir: Path | None = None) -> list[str]:
    try:
        directory = approved_workdir(workdir)
        root = root.resolve()
        pin = require_policy_pin(root)
        _, errors = verified_policy_files(root)
        if errors:
            return errors
        with tempfile.TemporaryDirectory(prefix="ai-core-independence-", dir=directory) as scratch:
            checkout = Path(scratch) / "checkout"
            errors = prepare_patch(root, checkout, pin)
            return errors or check_isolated_core(checkout, Path(scratch))
    except (OSError, ValueError) as error:
        return [str(error)]
