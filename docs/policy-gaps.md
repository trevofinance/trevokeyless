# Shared policy gaps

## Accepted exceptions

### Local adapter checks

Claude and Codex adapter contracts run locally. The hosted agent configuration
workflow runs the neutral core and secret checks. The accepted exception and
its scope are recorded in [DECISIONS.md](DECISIONS.md#core-first-adapter-boundary).
The shared requirement is in the
[AI validation policy](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#d-core-independence-and-adapter-contracts).

## Open deviations

### Gate runner

- **RUN-01 — Entry point and catalog.** [run_checks.py](../.github/scripts/run_checks.py) is the
  single reusable entry point. Its filename and set-scoped labels differ from the shared entry point
  and gate naming, and its catalog omits purpose, live status, memory, disk and default selection per
  gate. Verify that the root router points to the expected filename and that the list exposes one
  complete catalog.
  [runner policy §1](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#1-one-runner-own-gates-only)

- **RUN-02 — Linux gate coverage.** The runner omits Linux-capable checks for
  [AI configuration](../.github/workflows/agent-config.yml),
  [documentation and metadata](../.github/workflows/check-docs.yml), the
  [Rust feature and toolchain matrix](../.github/workflows/check-rust.yml),
  [Python artifacts and lock freshness](../.github/workflows/check-python.yml),
  [TypeScript packed-consumer, README and platform smokes](../.github/workflows/check-ts.yml),
  [dependency audits](../.github/workflows/audit.yml), and [fuzzing](../.github/workflows/fuzz.yml).
  [Development guidance](development.md) and [fuzz guidance](fuzzing.md) also expose stand-alone
  commands. Verify that the runner can select the Linux checks, with fixed tool inputs where it
  installs them. List OS-specific and authenticated checks with reasons in the operator guide.
  [runner policy §1](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#1-one-runner-own-gates-only) ·
  [runner policy §4](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#4-pinned-revisions-and-source-checks)

- **RUN-03 — Parameters and preflight errors.** [run_checks.py](../.github/scripts/run_checks.py)
  accepts positional sets, implicit selection, and default cross-language seed and count. It lacks
  standard applicable controls and permits abbreviated, equals-form and repeated single-value options.
  Help and list can be combined with other arguments. The differential helper validates seeds and
  stricter count bounds downstream. The fuzz helper also uses flags, defaults and a relative
  reproducer path. Verify strict parsing and combined diagnostics before any setup, including the real
  CLI of invoked helpers.
  [runner policy §2](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#2-parameters)

- **RUN-04 — Environment and test configuration.** [run_checks.py](../.github/scripts/run_checks.py)
  passes the inherited environment to each leaf.
  [Rust](../keyless-rust/src/tests/tests_conformance.rs) and
  [Python](../keyless-python/tests/test_conformance.py) consume skip/require variables,
  [TypeScript platform checks](../keyless-ts/scripts/check-platforms.mjs) read a Hermes executable
  override, and [release checks](../.github/scripts/release_metadata.py) read CI settings directly.
  Verify the allowed child environment and explicit check configuration while preserving the
  intentional fixture-availability assertions.
  [runner policy §3](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#3-environment-variables)

- **RUN-05 — Source revision preflight.** [run_checks.py](../.github/scripts/run_checks.py) executes
  from the current checkout, accepts dirty tracked files and gives no warning for untracked files. The
  root source-revision file is absent. Verify tests against committed HEAD, refuse dirty tracked
  input, warn on non-ignored untracked files and provide the root pin file with an empty
  related-repository map for the current topology. The policy gitlink has its own integrity contract.
  [runner policy §4](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#4-pinned-revisions-and-source-checks)

- **RUN-06 — Host checks and run isolation.** [The runner](../.github/scripts/run_checks.py) writes
  through its leaves in the supplied checkout and uses caller-provided installations.
  [The operator guide](run-gates.md#machine-paths) shifts copy and virtual environment setup to the
  caller. Verify preflight of tools, workdir placement and capacity, and per-gate resource admission.
  A prepared run must use its own pinned checkout and provision its dependencies inside the approved
  workdir, leaving source and host configuration untouched.
  [runner policy §5](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#5-machine-checks) ·
  [runner policy §6](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#6-preparing-the-environment)

- **RUN-07 — Reusable build cache.** [The runner](../.github/scripts/run_checks.py) leaves reusable
  build output to tools in the checkout or host environment. Verify reuse of applicable fixed-input
  builds under the workdir cache with revision or version and variant keys, exclusive creation and
  atomic publication. Verify that runs preserve existing cache entries.
  [runner policy §7](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#7-build-cache)

- **RUN-08 — Execution, progress and results.** [The runner](../.github/scripts/run_checks.py)
  executes serially with shared writable setup, streams child output and prints per-set totals. It
  lacks per-gate isolation and timeouts, run identity and periodic progress, process cleanup and
  interruption handling, and retained gate logs and structured results. Exercise concurrency, timeout,
  failure and signals. Check resource-blocked gates, retention and cleanup failure, logged progress,
  the full verdict set and exit codes, and matching console, summary and JSON results.
  [runner policy §8](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#8-running-gates) ·
  [runner policy §9](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#9-progress-output) ·
  [runner policy §10](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#10-cleanup) ·
  [runner policy §11](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#11-result)

- **RUN-09 — Additional runner modes.** [The runner](../.github/scripts/run_checks.py) has a command
  preview through `--dry-run`. [The separate fuzz entry point](../.github/scripts/run_fuzz.py) adds
  direct execution, preview and lock-only modes. Retention of each additional interface requires an
  explicit operator decision. Verify that the resulting exposed interfaces match those decisions and
  the shared contract.
  [runner policy §12](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#12-simplicity)

- **RUN-10 — Runner contract tests.** [Runner unit tests](../.github/scripts/test_run_checks.py) cover
  set selection and setup order. They do not exercise the public parameter contract, scheduling,
  cleanup, summaries, guide/catalog agreement or forbidden environment reads. Cover each through the
  runner test gate, using the real parser for guide examples.
  [runner policy §13](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#13-tests-of-the-runner)

- **RUN-11 — Operator guide.** [The guide](run-gates.md) has the required location and root pointer.
  It lacks per-gate durations and live status, disk and memory requirements, the complete parameter
  and all-gates invocation, cache removal and structured result guidance. Its outside-runner list also
  omits specific platform checks and their reasons. Verify the ordered operator sections, host
  assumptions, catalog and commands from arbitrary working directories.
  [runner policy §14](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#14-the-run-gatesmd-file)

- **RUN-12 — Shared policy integrity gate.** [The AI core](../.github/scripts/ai_config/core.py)
  compares [policy paths, types and bytes](../.github/scripts/ai_config/policy_tree.py) with the
  indexed gitlink. There is no runner gate for this check or mechanism to verify the pinned policy
  tree in runner-prepared copies. Test a prepared copy at the revision under test and reject missing,
  extra or changed policy files there.
  [runner policy §15](../.agents/vendor/trevo-code-policies/general-policies/gate-runner/GATE-RUNNER-POLICY.md#15-shared-policy-files)

### Working directory

- **WD-01 — Fuzz artifacts and tool installs.** [The local fuzz procedure](fuzzing.md) invokes
  [the helper](../.github/scripts/run_fuzz.py) in the source tree, with corpus and artifact output
  there and optional tool installs using the caller's Cargo and Rustup locations. Verify that builds,
  writable corpus, artifacts, temporaries and tool installs stay inside an approved per-run directory
  or approved cache.
  [Workdir policy §§1–2](../.agents/vendor/trevo-code-policies/general-policies/workdir/WORKDIR-POLICY.md#1-obtain-the-working-directory)

- **WD-02 — Auxiliary outputs in local guidance.**
  [The verification skill](../.agents/skills/verify/SKILL.md) gives an unqualified temporary-directory
  command and redirects generator output without isolating builds.
  [The Python audit example](development.md#python-dependency-audits) sets the temporary directory
  after environment creation. [The runner guide](run-gates.md#run) redirects only pip and temporary
  paths, and [Linux package smoke jobs](../.github/workflows/check-ts.yml) use a fixed scratch path.
  Check that preparation and every child write stay in the approved area, with unique scratch for
  concurrent runs.
  [Workdir policy §§1–2](../.agents/vendor/trevo-code-policies/general-policies/workdir/WORKDIR-POLICY.md#1-obtain-the-working-directory)

### AI configuration

- **AI-MAN — Manifest-driven validation.** [Core validation](../.github/scripts/ai_config/core.py)
  hardcodes the selected profile values, policy version and resolver path alongside
  [the manifest](../.agents/ai-config.toml). [Configuration ownership guidance](ai-configuration.md)
  also leaves the status of concrete authored, linked and pinned surfaces implicit. Verify selected
  owners and version from manifest bindings and inventory the file ownership and derivation.
  [Profile selection](../.agents/vendor/trevo-code-policies/ai-policies/policies/PROFILES.md#repository-conformance-selection) ·
  [File classification](../.agents/vendor/trevo-code-policies/ai-policies/policies/PROFILES.md#generated-versus-authored-files) ·
  [Validation A](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#a-schema-and-manifest-validation)

- **AI-PIN — Hosted policy checkout.** The [AI](../.github/workflows/agent-config.yml),
  [documentation](../.github/workflows/check-docs.yml) and
  [Python helper](../.github/workflows/check-python.yml) workflows request a private submodule with
  default checkout access. [Development guidance](development.md#ci-overview) documents the token
  scope, and the policy adoption commit recorded a hosted checkout failure. Demonstrate access to the
  exact pin before checks consume it on each supported hosted path, including applicable PR trust
  boundaries.
  [Shared package profile](../.agents/vendor/trevo-code-policies/ai-policies/policies/PROFILES.md#multi-repository-and-organization-wide-configuration)

- **AI-CTX — Context brief and routing coverage.**
  [The resolver](../.agents/skills/context-resolve/scripts/resolve_context.py) emits a flat mandatory
  list without the must-read and index tiers, reading units or revision-bound ownership.
  [Routing data](../.agents/skills/context-resolve/context-map.toml) omits path-only AI automation
  routing and relevant product and terminology owners. In
  [fixtures](../.agents/skills/context-resolve/fixtures.toml), an AI task alias masks the path gap
  and a cross-scope example uses a missing TypeScript path. Verify exact routes, reachable documents
  and failure handling for the real CLI and both tiers, including phase and scope changes and former
  ownership.
  [Context contract](../.agents/vendor/trevo-code-policies/ai-policies/policies/CONTEXT-RESOLUTION.md#bootstrap-and-context-resolution) ·
  [Validation G](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#g-context-routing-skill-coverage)

- **AI-GUARD — Review guard ownership and ref scope.**
  [Verification](../.agents/skills/verify/SKILL.md), [gates](../.agents/skills/gates/SKILL.md),
  [gate-set](../.agents/skills/gate-set/SKILL.md), [fuzz](../.agents/skills/fuzz/SKILL.md) and
  [parity review](../.agents/skills/parity-review/SKILL.md) describe guard reuse but use the old
  metadata. [The guard](../.agents/skills/review-guard/scripts/review_guard.py) compares all refs
  without a scoped ref decision in [the ledger](DECISIONS.md). Validate explicit direct and delegated
  owner, guard and lifecycle bindings. Verify scoped blocking and reporting behavior for refs.
  [Delegation contract](../.agents/vendor/trevo-code-policies/ai-policies/policies/SKILLS-AND-DELEGATION.md#agent-roles-and-subagents)

- **AI-SKILL — Portable skill checks.** [Core validation](../.github/scripts/ai_config/core.py) checks
  selected frontmatter fields and runs script help. The
  [documentation job](../.github/workflows/check-docs.yml) adds the standard package validator. The
  combination leaves provider-only body syntax, invalid arguments and side-effect-free help uncovered,
  and the local script schema only supports entrypoints. Validate those contracts and support declared
  helpers and tests when introduced.
  [Script contract](../.agents/vendor/trevo-code-policies/ai-policies/policies/SKILLS-AND-DELEGATION.md#scripts) ·
  [Validation B](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#b-agent-skills-validation)

- **AI-EVAL — Workflow risk and evaluations.** [The registry](../.agents/workflow-risk.toml) and
  [checker](../.github/scripts/ai_config/evaluations.py) use schema 1 and local JSONL suites. They
  lack the shared taxonomy, exact classification of direct participants versus references and guards,
  and validated activation and side-effect assertions in the prescribed suite format. Check the
  inventory against canonical skill sources and suites in both directions, then record the separate
  behavioral runs on the repository's selected cadence.
  [Corpus contract](../.agents/vendor/trevo-code-policies/ai-policies/policies/SKILLS-AND-DELEGATION.md#skill-evaluation-corpus) ·
  [Validation L](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#l-high-risk-workflow-and-skill-local-evaluations)

- **AI-ADAPTER — Workflow support declarations.** The installed provider manifests use four generic
  capability labels under [the current schema](../.github/scripts/ai_config/adapters.py). Verify a
  status and mechanism for each exposed workflow, including any equivalent fallback and explicit stop
  for limited support.
  [Adapter contract](../.agents/vendor/trevo-code-policies/ai-policies/policies/ADAPTERS.md#additional-provider-adapter-contract)

- **AI-LIVE — Live-smoke evidence contract.**
  [The validator](../.github/scripts/ai_config/evidence.py) checks a single configuration digest and
  fixed shared probes. The installed contracts omit expected client identity and version, declared
  adapter and canonical selectors, separate digests, probe schema and native probe IDs, explicit
  invalidation triggers and enforcement of unavailable-client results. Verify invalidation against
  both current input sets and recorded client identity, and require fresh sessions per executed probe.
  The tracked probes remain unexecuted.
  [Live evidence policy](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#provider-live-smoke-evidence)

- **AI-BOUND — Dependency and independence enforcement.**
  [The boundary checker](../.github/scripts/ai_config/boundaries.py) checks inline links, imports in
  prose and symlinks. Its coverage omits executable imports, known configuration path fields and
  external shim targets. [The hosted workflow](../.github/workflows/agent-config.yml) runs core,
  secrets and regression tests without a boundary gate or
  [provider-free core run](../.github/scripts/ai_config/independence.py). Verify these against the
  complete current patch and keep the local adapter contract exception scoped to installed adapters.
  The local aggregate validates adapter metadata and boundaries but does not execute the declared
  static and mutation commands. Verify both commands through the aggregate as scoped by the exception.
  [Validation C](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#c-dependency-direction-validation) ·
  [Validation D](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#d-core-independence-and-adapter-contracts)

- **AI-LINK — Link and path validation.** [Core validation](../.github/scripts/ai_config/core.py)
  checks the pinned AI bundle and selected code-span paths.
  [Hosted Markdown link validation](../.github/workflows/check-docs.yml) does not provide complete
  script, asset, glob and symlink integrity for AI inputs. Verify exact case, existing in-repository
  targets and fragments, including declared symlinks and non-Markdown configuration paths.
  [Validation H](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#h-link-and-path-integrity)

- **AI-DUP — Duplicate policy and command detection.**
  [The duplicate detector](../.github/scripts/ai_config/core.py) hashes whole top-level documentation
  files. Verify normalized policy paragraph and command contract duplication across canonical docs,
  skills, routers and adapters with the policy's provenance and activation exemptions.
  [Validation I](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#i-duplicate-content-detection)

- **AI-SECRET — Secret and transcript scan coverage.**
  [The scan](../.github/scripts/ai_config/secrets.py) is limited to AI-owned roots and selected text
  suffixes. It omits tracked layers including workflows, source files and external instruction shims.
  Verify filename and content checks across all tracked layers with path-only diagnostics.
  [Validation M](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#m-secret-scanning)

### Terminology

- **TERM-01 — TypeScript typed decoder examples.** [The package README](../keyless-ts/README.md)
  labels decoded pairs as a single number or name. [The typed decoders](../keyless-ts/src/keyless.ts)
  return Workspace ID with either numbered subaccount ID or account name. Verify both labels against
  the fields in the installed package and distinguish them from full classification.
  [vocabulary](../.agents/vendor/trevo-code-policies/general-policies/terminology/VOCABULARY.md#workspace-and-accounts)

- **TERM-02 — Named tuple comments.**
  [The Python encoding tests](../keyless-python/tests/test_encoding.py) describe named field access
  with an account-kind label in both typed decoder tests. Verify that both comments describe access by
  field name in the returned named tuples.
  [vocabulary](../.agents/vendor/trevo-code-policies/general-policies/terminology/VOCABULARY.md#usage-rules)

- **TERM-03 — Account name, subaccount number and raw account ID.**
  [Rust encoding tests](../keyless-rust/src/tests/tests_encoding.rs),
  [Python encoding tests](../keyless-python/tests/test_encoding.py),
  [TypeScript encoding](../keyless-ts/tests/encoding.test.ts),
  [SS58](../keyless-ts/tests/ss58.test.ts) and
  [property tests](../keyless-ts/tests/properties.test.ts), the
  [TypeScript platform smoke](../keyless-ts/scripts/check-platforms.mjs) and the
  [differential harness](../.github/scripts/check_cross_language.py) conflate inputs or use variant
  labels as account nouns. Verify that each description identifies the exact name, Workspace-scoped
  number or complete raw account ID it handles. The named subaccount is specified by Workspace ID and
  name.
  [vocabulary](../.agents/vendor/trevo-code-policies/general-policies/terminology/VOCABULARY.md#workspace-and-accounts)

- **TERM-04 — Workspace, its ID and its primary account.**
  [TypeScript documentation](../keyless-ts/src/keyless.ts) uses Workspace for the input ID and for the
  primary account's address. [README examples](../keyless-ts/README.md) also name local ID values as
  the Workspace. [Rust encoding assertions](../keyless-rust/src/tests/tests_encoding.rs) omit the
  Workspace qualification in descriptions of its primary account. Verify the distinction between the
  unit, its ID and the address derived from that ID alone.
  [vocabulary](../.agents/vendor/trevo-code-policies/general-policies/terminology/VOCABULARY.md#workspace-and-accounts)

- **TERM-05 — Execution network name.** [The account model](keyless-model.md#terms),
  [Rust SS58 docs](../keyless-rust/src/ss58.rs), and the [Python](../keyless-python/README.md) and
  [TypeScript](../keyless-ts/README.md) READMEs use abbreviated or miscapitalized execution network
  descriptions for SS58 format 5335. Verify use of Trevo Asset Hub where the network is meant,
  retaining the protocol name Trevo and the exact format constant.
  [vocabulary](../.agents/vendor/trevo-code-policies/general-policies/terminology/VOCABULARY.md#network-and-business-model)

- **TERM-06 — Account classification and decoded data.**
  [Python](../keyless-python/trevokeyless/keyless.py), [Rust](../keyless-rust/src/types.rs) and
  [TypeScript](../keyless-ts/src/keyless.ts) describe decoded account information as identity,
  verification or address type. Verify that documentation describes the account classification and its
  available identifiers consistently with the [account model](keyless-model.md#account-types) and
  [decoding guarantees](security-model.md#what-decoding-guarantees).
  [vocabulary](../.agents/vendor/trevo-code-policies/general-policies/terminology/VOCABULARY.md#workspace-and-accounts)
