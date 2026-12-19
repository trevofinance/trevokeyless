"""Regression tests for the Python lock audit entry point."""

from __future__ import annotations

import sys
import unittest
from subprocess import CompletedProcess
from unittest.mock import call, patch

import audit_python_dependencies


class TestAuditPythonDependencies(unittest.TestCase):
    def test_audits_each_lock_even_when_one_fails(self) -> None:
        for statuses in ((0, 0), (1, 0), (0, 1), (1, 1)):
            with (
                self.subTest(statuses=statuses),
                patch(
                    "audit_python_dependencies.subprocess.run",
                    side_effect=[CompletedProcess(args=[], returncode=status) for status in statuses],
                ) as run,
            ):
                self.assertEqual(audit_python_dependencies.main(), int(any(statuses)))
                self.assertEqual(
                    run.call_args_list,
                    [
                        call(
                            [sys.executable, "-m", "pip_audit", "--disable-pip", "-r", lock],
                            cwd=audit_python_dependencies.PACKAGE_ROOT,
                            check=False,
                        )
                        for lock in ("requirements-dev.txt", "requirements-audit.txt")
                    ],
                )
