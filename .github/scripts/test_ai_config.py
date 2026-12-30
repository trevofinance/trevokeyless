"""Regression tests for provider-neutral AI configuration conformance."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path, PurePosixPath

import check_ai_config
from ai_config import core
from ai_config.evidence import evidence_digest
from ai_config.independence import checkout_local_commit, prepare_patch
from ai_config.policy_tree import POLICY_PATH, require_policy_pin
from ai_config.secrets import validate_secret_boundaries

ROOT = Path(__file__).resolve().parents[2]


class CoreConformanceTests(unittest.TestCase):
    def test_committed_core_conforms(self) -> None:
        self.assertEqual(check_ai_config.validate("core"), [])

    def test_manifest_missing_owner_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / ".agents/ai-config.toml"
            manifest.parent.mkdir(parents=True)
            shutil.copy2(ROOT / ".agents/ai-config.toml", manifest)
            for field in ("bootstrap_owner", "validation_owner", "validation_guidance", "decision_log"):
                value = core.EXPECTED_MANIFEST[field]
                assert isinstance(value, str)  # noqa: S101
                path = root / value
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("owner\n")
            for field in ("context_resolution_skill", "review_guard_skill"):
                value = core.EXPECTED_MANIFEST[field]
                assert isinstance(value, str)  # noqa: S101
                path = root / ".agents/skills" / value / "SKILL.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("skill\n")
            (root / "docs/DECISIONS.md").unlink()
            errors = core.validate_manifest(root)
        self.assertTrue(any("decision_log" in error for error in errors))

    def validate_example_skill(self, fields: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / ".agents/skills/example"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(f"---\nname: example\ndescription: Example.\n{fields}---\n")
            return core.validate_skill(root, skill)

    def test_valid_skill_metadata_block(self) -> None:
        fields = 'metadata:\n  authority: review-only\n  review_guard: "required-at-top-level"\n'
        self.assertEqual(self.validate_example_skill(fields), [])

    def test_invalid_skill_metadata_is_rejected(self) -> None:
        valid = "metadata:\n  authority: authoring\n  review_guard: none\n"
        cases = (
            ("", "must declare metadata"),
            ("model: provider\n" + valid, "unsupported frontmatter"),
            ("name: other\n" + valid, "duplicate frontmatter key"),
            (valid + "metadata:\n  authority: authoring\n", "duplicate frontmatter key"),
            (valid + "  authority: review-only\n", "duplicate skill metadata key"),
            (valid + "  model: provider\n", "metadata fields are invalid"),
            (valid.replace("authoring", "privileged"), "authority is invalid"),
            (valid.replace("none", "optional"), "review_guard is invalid"),
            (valid.replace("authoring", "review-only"), "requires a top-level guard"),
            (valid.replace("authoring", "[authoring]"), "block string map"),
            (valid.replace("  review_guard", "    review_guard"), "block string map"),
            (valid.replace("none", "123"), "block string map"),
            ('metadata: {"authority":"authoring","review_guard":"none"}\n', "block string map"),
        )
        for fields, message in cases:
            with self.subTest(fields=fields):
                self.assertTrue(
                    any(message in error for error in self.validate_example_skill(fields)),
                    message,
                )


class PolicyTreeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.directory / "repo"
        self.root.mkdir()
        self.git(self.root, "init", "--quiet")
        self.git(self.root, "config", "user.email", "test@example.invalid")
        self.git(self.root, "config", "user.name", "Test")
        shutil.copy2(ROOT / ".gitmodules", self.root / ".gitmodules")
        self.policy = self.root / POLICY_PATH
        self.pin = require_policy_pin(ROOT)
        self.stage_pin(self.pin)

    def git(self, root: Path, *args: str) -> str:
        return subprocess.run(  # noqa: S603
            ["git", *args], cwd=root, capture_output=True, text=True, check=True
        ).stdout.strip()

    def stage_pin(self, pin: str) -> None:
        self.git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{pin},{POLICY_PATH}")

    def prepare_policy(self) -> None:
        checkout_local_commit(ROOT / POLICY_PATH, self.policy, self.pin)

    def test_reports_required_pin_when_checkout_is_missing(self) -> None:
        self.assert_policy_error("policy checkout", "is missing", self.pin)

    def test_reports_required_pin_when_object_is_missing(self) -> None:
        self.prepare_policy()
        missing = "1" * len(self.pin)
        self.stage_pin(missing)
        self.assert_policy_error("policy commit object", "is unavailable", missing)

    def test_rejects_checkout_head_different_from_index_pin(self) -> None:
        self.prepare_policy()
        actual = self.advance_policy()
        self.assert_policy_error(f"must be at {self.pin}", actual)

    def test_detects_changed_policy_bytes(self) -> None:
        self.prepare_policy()
        path = self.root / core.AI_ENTRY
        path.write_bytes(path.read_bytes() + b"\nmutation\n")
        self.assert_policy_error("policy file differs from pinned tree", "AI-CONFIG.md")

    def test_detects_missing_extra_and_replaced_policy_files(self) -> None:
        self.prepare_policy()
        path = self.root / core.AI_ENTRY
        extra = path.with_name("extra.md")
        path.rename(extra)
        self.assert_policy_error("policy path missing", "AI-CONFIG.md")
        self.assert_policy_error("unexpected policy path", "extra.md")
        path.symlink_to(extra.name)
        self.assert_policy_error("invalid type or mode", "AI-CONFIG.md")

    def test_rejects_unexpected_gitlink(self) -> None:
        self.git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{self.pin},.agents/vendor/unregistered")
        self.assert_policy_error("unexpected gitlink", "unregistered")

    def test_rejects_missing_registration(self) -> None:
        (self.root / ".gitmodules").unlink()
        self.assert_policy_error(".gitmodules must register", self.pin)

    def test_secrets_scans_verified_policy_files(self) -> None:
        self.prepare_policy()
        path = self.policy / "general-policies" / "example.md"
        field = "api_" + "key"
        value = "sensitive" * 4
        path.write_text(f'{field} = "{value}"\n')
        self.git(self.policy, "add", str(path))
        self.commit_policy("new policy file")
        self.stage_pin(self.git(self.policy, "rev-parse", "HEAD"))
        errors = validate_secret_boundaries(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn(path.relative_to(self.root).as_posix(), errors[0])
        self.assertNotIn(value, errors[0])

    def test_link_closure_and_anchors(self) -> None:
        entry = core.AI_ENTRY
        companion = entry.parent / "policies/ADAPTERS.md"
        errors = core.validate_policy_links(
            {
                entry: "# Overview\n[valid](policies/ADAPTERS.md#present)\n"
                "[bad anchor](policies/ADAPTERS.md#absent)\n[escape](../README.md)\n",
                companion: "# Present\n[back](../AI-CONFIG.md#overview)\n",
            }
        )
        self.assertEqual(len(errors), 2)
        self.assertIn("no matching heading", errors[0])
        self.assertIn("leaves the required inventory", errors[1])

    def test_staged_pin_drives_isolated_checkout_and_evidence_even_with_identical_bytes(self) -> None:
        self.prepare_policy()
        self.assertEqual(self.git(self.policy, "rev-list", "HEAD"), self.pin)
        self.git(self.root, "add", ".gitmodules")
        self.git(self.root, "commit", "-qm", "initial pin")
        selectors = {
            "skill_source": ".agents/skills",
            "live_evidence": ".demo/live-smoke-evidence.toml",
        }
        previous = evidence_digest(self.root, PurePosixPath(".demo"), selectors)
        candidate = self.advance_policy()
        self.stage_pin(candidate)
        self.assertEqual(self.git(self.policy, "diff", "--name-only", self.pin, candidate), "")
        self.assertNotEqual(evidence_digest(self.root, PurePosixPath(".demo"), selectors), previous)

        checkout = self.directory / "isolated"
        self.assertEqual(prepare_patch(self.root, checkout, candidate), [])
        self.assertEqual(require_policy_pin(checkout), candidate)
        self.assertEqual(self.git(checkout / POLICY_PATH, "rev-parse", "HEAD"), candidate)
        self.assertEqual(core.validate_policy(checkout), [])

    def advance_policy(self) -> str:
        self.commit_policy("same tree, new commit")
        return self.git(self.policy, "rev-parse", "HEAD")

    def commit_policy(self, message: str) -> None:
        self.git(self.policy, "config", "user.email", "test@example.invalid")
        self.git(self.policy, "config", "user.name", "Test")
        self.git(self.policy, "commit", "--allow-empty", "-qm", message)

    def assert_policy_error(self, *strings: str) -> None:
        errors = core.validate_policy(self.root)
        self.assertTrue(any(all(value in error for value in strings) for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
