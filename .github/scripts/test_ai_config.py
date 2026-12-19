"""Regression tests for provider-neutral AI configuration conformance."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

import check_ai_config
from ai_config import core

ROOT = Path(__file__).resolve().parents[2]


class CoreConformanceTests(unittest.TestCase):
    def test_committed_core_conforms(self) -> None:
        self.assertEqual(check_ai_config.validate("core"), [])

    def test_immutable_policy_mutation_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in core.POLICY_HASHES:
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, destination)
            changed = root / "docs/AI-CONFIG.md"
            changed.write_text(changed.read_text() + "\nmutation\n")
            errors = core.validate_policy(root)
        self.assertTrue(any("immutable policy file changed" in error for error in errors))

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


if __name__ == "__main__":
    unittest.main()
