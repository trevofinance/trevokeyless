# Shared policy gaps

## Local adapter checks

Claude and Codex adapter contracts run locally. The hosted agent configuration
workflow runs the neutral core and secret checks. The accepted exception and
its scope are recorded in [DECISIONS.md](DECISIONS.md#core-first-adapter-boundary).
The shared requirement is in the
[AI validation policy](../.agents/vendor/trevo-code-policies/ai-policies/policies/VALIDATION.md#d-core-independence-and-adapter-contracts).
