# Documentation conventions

Keep one full source of truth per concept and link to it elsewhere. Provider-specific
discovery and invocation mechanics stay in the relevant adapter.

| Surface | Owns |
|---|---|
| Root/package README | Published purpose, installation, API, and executable examples |
| Root/package `AGENTS.md` | Compact scope identity and resolver activation only |
| `docs/*-implementation.md` | Package file ownership and implementation invariants |
| Cross-language/conformance docs | Shared observable behavior and fixture lifecycle |
| [Development](development.md) | Check selection, prerequisites, and interpretation |
| [Gate operator guide](run-gates.md) | Local gate invocation and results |
| Fuzz and release docs | Fuzz and release verification procedures |
| Executable scripts/workflows | Current command bodies and ordering |
| [Pinned AI bundle](../.agents/vendor/trevo-code-policies/ai-policies/AI-CONFIG.md) | Shared provider-neutral configuration policy |
| [Pinned general policies](../.agents/vendor/trevo-code-policies/README.md) | Shared gate runner, workdir, terminology, testing scope and language rules |
| `AI-AGENT-GUIDE.md` | Current repository AI operating contract |
| `DECISIONS.md` | Accepted repository-specific bindings and non-goals |
| [Policy gaps](policy-gaps.md) | Accepted exceptions to shared policy |
| Adapter README | Provider mechanics, limitations, and diagnosis only |

## Provider-neutral semantics

Canonical project prose remains meaningful without knowing the active provider. Shared
documents must not import, link to, or require a concrete adapter. Adapter documentation
may link toward shared content.

The immutable AI policy documents use provider-comparative metadata where comparison is
their purpose. That permits provider names in prose, not a machine-resolvable dependency
from core to adapter.

Public package documentation is self-contained because it ships to registries. Internal
implementation motivation belongs in the applicable implementation or contract document;
source comments should explain only the local seam and link to a canonical owner when
more context is needed. Generated material is changed only through the writer named in
`generated-files.md`.

Create optional documentation or configuration surfaces only when they contain a real
contract and consumer. Do not create empty reference-architecture placeholders.
