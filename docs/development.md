# Development and verification

`.github/scripts/run_checks.py` is the executable owner for reusable local check
selection, command bodies, and ordering. Workflows own matrix-only platform, packaging,
audit, and publication gates; they consume the executable owner for shared sets.
Use the [operator guide](run-gates.md) for checkout and invocation instructions.

## Named sets

| Set | Purpose | Prerequisites and interpretation |
|---|---|---|
| `rust` | Formatting, lint, feature-complete and no-default tests, crate allowlist | Stable Rust with rustfmt and clippy |
| `python` | Locked environment, formatting, lint, strict types, unit tests | A supported Python interpreter |
| `scripts` | Formatting, lint, types, and unit tests for repository helpers | The Python development lock installed |
| `ts` | Locked install, formatting, lint, types, build, tests, resolver checks | A supported Node/npm pair |
| `cross` | Seeded Rust/Python/ESM/CommonJS differential | Builds TypeScript itself when `ts` was not selected |
| `all` | Every set in dependency-safe order | Runs `cross` only after the TypeScript set |

Inspect the current inventory without executing it:

```console
python3 .github/scripts/run_checks.py --list
```

Run one or more sets by name, or use `all`:

```console
python3 .github/scripts/run_checks.py rust
python3 .github/scripts/run_checks.py python scripts
python3 .github/scripts/run_checks.py all
```

Each command is an independent leaf. The owner continues after a leaf failure and exits
nonzero after reporting per-set totals. It never repairs failures. Compare repository
status before and after; untracked build output is expected, but a check-created tracked
change must be reported and not silently reverted.

## Selecting verification

- Package-internal change: run that package set and focused tests.
- Shared encode/decode, validation, error, fixture, or shared-path refactor: run `all`.
- Fixture-affecting change: regenerate to a temporary path, compare byte-for-byte, then
  run all consumers.
- Error-message, validation-order, account-name, surrogate, or host-number change: also
  compare the paired Python/TypeScript adversarial coverage.
- Documentation or configuration change: run repository-script and relevant structural
  checks plus any package whose published README or artifact changed.

Chromium runtime checks require a once-per-host Playwright installation. The bundled
Hermes executable targets x64; another architecture supplies `HERMES_BINARY`. CI adds
platform and artifact checks beyond the reusable local sets.

## Python dependency audits

`requirements-dev.txt` supplies the test and packaging tools on Python 3.10–3.14.
`requirements-audit.txt` runs on Python 3.12 in a separate environment because the
auditor's patched filelock dependency requires Python 3.11 or later. The per-change and
weekly workflows audit both committed locks, including the auditor's dependencies.

```bash
audit_dir="$(mktemp -d "$WORKDIR/keyless-audit.XXXXXXXX")"
python3.12 -m venv "$audit_dir/venv"
TMPDIR="$audit_dir" PIP_CACHE_DIR="$WORKDIR/cache/trevokeyless/pip" \
  "$audit_dir/venv/bin/python" -m pip install --require-hashes -r keyless-python/requirements-audit.txt
TMPDIR="$audit_dir" "$audit_dir/venv/bin/python" -B .github/scripts/audit_python_dependencies.py
```

## AI configuration

The deterministic neutral owner is:

```console
python3 -B .github/scripts/check_ai_config.py --scope core
```

Initialize the policy submodule as described in the
[root router](../AGENTS.md#prepare-the-checkout-before-launching-an-agent).
Core verifies the policy checkout against the indexed gitlink and checks the
required AI inventory, frontmatter and links.

GitHub CI runs the core check and `--scope secrets` to scan AI configuration for secret
or transcript material. Run `--scope adapters` locally for installed adapter contracts or
`--scope all --workdir "$WORKDIR"` for the combined local verdict. Use the standing approved
absolute workdir outside Git repositories. The combined check prepares an isolated checkout
from local Git objects, applies tracked and non-ignored untracked changes, checks out the
indexed policy pin, removes installed adapters and their external shims, and reruns core.
Run repository-script unit tests through the
`scripts` set. Each adapter's README gives its local static and mutation checks and its
live-smoke procedure.
Live records are required even when a probe cannot run: use `NOT_RUN` with a concise reason.
Each record's SHA-256 input binding covers the policy gitlink, canonical routers and skills plus the adapter's
manifest, mechanics, smoke procedure, and external shims. Changing any input makes
the record stale until it is deliberately refreshed.

## CI overview

- Package workflows consume their matching shared set and add version/platform matrices,
  audits, packaging, README, and publication-dry-run coverage.
- `check-cross-language.yml` supplies scheduled versus pull-request seed/case values to
  the shared cross set.
- `fuzz.yml` consumes `.github/scripts/run_fuzz.py` for pinned fuzz mechanics.
- `check-docs.yml` covers generated freshness, links, release metadata, skills, and AI
  configuration. See [Private policy checkout](#private-policy-checkout) for CI access.
- Publish workflows re-run package, docs, and differential gates before external action.

### Private policy checkout

Set the Actions repository secret `TREVO_POLICIES_TOKEN` in `trevokeyless` to a
fine-grained token with read-only Contents access to `trevofinance/trevokeyless`
and `trevofinance/trevo-code-policies`. The same checkout fetches both repositories.
Rotate the secret before the token expires.

`agent-config.yml`, `check-docs.yml` and the `lock-and-scripts` job in
`check-python.yml` use the token only for checkout. Publish workflows pass the
secret explicitly to the reusable checks. Keep repository secrets unavailable
to untrusted pull requests. Without the secret, the policy checkout fails,
including on fork and Dependabot pull requests under default settings.
