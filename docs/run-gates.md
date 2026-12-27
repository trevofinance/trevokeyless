# Run Keyless checks

## Gates

`.github/scripts/run_checks.py` owns the named sets and their current inventory.
Use `--list` to inspect them and [development.md](development.md) to choose a set.
Keyless gates run without a live chain. AI configuration uses the separate
validator described in [development.md](development.md#ai-configuration).

## Host requirements

Install Git and the language runtimes and toolchains required by the selected set.
Use a dedicated Python virtual environment for `python` and `scripts`. Those sets
install the hash-locked development tools and the local package. See the
[development prerequisites](development.md#named-sets) for other tooling.

## Machine paths

```bash
WORKDIR=/absolute/operator-approved/workdir
KEYLESS_REPO=/absolute/path/to/prepared/keyless
```

Use a disposable Keyless checkout inside the approved workdir for sets that
install or build. Initialize the policies before using the checkout.

## Run parameters

```bash
KEYLESS_CHECK_SET=scripts
```

## Run

```bash
(
  cd "$KEYLESS_REPO" || exit
  git submodule update --init --checkout -- .agents/vendor/trevo-code-policies || exit
  TMPDIR="$WORKDIR" PIP_CACHE_DIR="$WORKDIR/cache/trevokeyless/pip" \
    python3 .github/scripts/run_checks.py "$KEYLESS_CHECK_SET"
)
```

Pass a named set or `all` to select every set. Use the same prepared checkout
for the AI validator. Its combined scope takes `--workdir "$WORKDIR"`.

## Results

The runner executes the selected checks in order and streams their output.
It reports each result and prints the pass count for each set. Exit status is
nonzero if any check failed. Build and test files can remain inside the checked
out tree. Clean up the task's disposable checkout and temporary files according
to the [workdir policy](../.agents/vendor/trevo-code-policies/general-policies/workdir/WORKDIR-POLICY.md).

## Outside the runner

The release workflows own credentialed publication and hosted signing or
provenance. Platform-specific jobs own Windows and macOS checks. Provider
live-smoke probes require a fresh authenticated client session.

## Current runner limits

The [shared runner policy](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md)
specifies a different runner interface. Keyless currently uses
`run_checks.py` with positional set names, `--list`, `--dry-run` and cross-language
seed and case controls. It uses the caller's checkout and environment, including
for dirty trees, and can write builds and caches there. It lacks per-gate
resource checks, isolated run directories, parallel scheduling, timeouts,
periodic status, gate logs and `summary.txt` / `results.json`. Some Linux
checks, including AI configuration and documentation checks, have separate
executable owners and are outside its selection.

Full alignment requires a separate runner change. Agree on the transition of
the public CLI, then migrate the existing check selection to the shared
parameter, isolation and result contracts while retaining its leaf checks.
