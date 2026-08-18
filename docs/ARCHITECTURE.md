# Architecture

## Data flow

```text
vllm-ascend HEAD + vLLM new HEAD
        |
        v
consumer-first AST discovery
  patch / inheritance / override / import / direct call
        |
        v
combined repository index + exact MRO/binding evidence
        |
        +-------------------+
        |                   |
        v                   v
vLLM old Git snapshot   vLLM new Git snapshot
        |                   |
        +---------+---------+
                  v
      presence/signature/call/return comparison
                  |
                  v
      actionability gates + range attribution
                  |
                  v
        JSON / CSV / Markdown reports
```

## Modules

- `generator.py`: repository indexes, import/binding resolution, patch/inheritance/override discovery, mapping serialization entry point.
- `call_contracts.py`: direct-call discovery, call shape and return-use models.
- `range_analysis.py`: Git snapshots, old/new endpoint comparison, classification, actionability and report writers.
- `analysis_plans.py`: reviewed scenario combinations. Low-level phases are not exposed as arbitrary CLI switches because inheritance/MRO is required by override and inherited-call resolution.
- `models.py` and `schema.py`: shared evidence and serialization types.
- `cli.py`: stable commands and input SHA verification.

## Why the new checkout must be HEAD

The dependency graph is generated from the actual new vLLM tree plus the pinned downstream tree. Old/new endpoint bodies are then read lazily with `git show`. Requiring HEAD to equal new prevents current-index evidence from being mixed with a different snapshot.

## Deleted target recovery

Pure new-first discovery would lose a downstream call if the upstream member no longer existed at new. The analyzer retains conservative historical candidates from the downstream call/MRO shape. Range analysis promotes one only when the same lookup root resolves exactly at old and is provably absent at new. It does not build a second complete old repository index.

## Evidence and fail-closed behavior

Every actionable finding must pass relation-specific gates such as verified relationship, contract delta, runtime reachability and version-lane match. Ambiguity becomes review/unresolved. This intentionally trades some recall for higher CI signal.

## Independent coverage auditor

`tests/e2e/vllm_interface/audit_interface_boundary_coverage.py` builds a smaller, independent AST candidate index for patch, direct inheritance and verified override shapes. Its role is to detect discovery coverage regressions; it deliberately does not reuse the production generator.
