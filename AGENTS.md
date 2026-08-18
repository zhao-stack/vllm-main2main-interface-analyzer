# Agent guide

This repository is a conservative, AST-only compatibility analyzer for exact vLLM old/new ranges against one pinned vllm-ascend checkout.

## Read order

1. `README.md`
2. `docs/AI_PLAYBOOK.md`
3. `docs/CAPABILITIES.md`
4. `docs/ARCHITECTURE.md`
5. `tools/vllm_interface_contracts/analysis_plans.py`
6. `tools/vllm_interface_contracts/cli.py`

## Repository map

- `tools/vllm_interface_contracts/`: production engine and CLI.
- `tests/e2e/vllm_interface/generator_tests/`: synthetic regression suite.
- `tests/e2e/vllm_interface/audit_interface_boundary_coverage.py`: independent mapping-coverage backstop.
- `docs/ENGINE_HISTORY.md`: accuracy changes and exact replay evidence.
- `examples/`: portable wrappers and CI snippets.

## Safe analysis workflow

- Never infer SHAs. Resolve and record exact commits with `git rev-parse`.
- The vLLM checkout HEAD must equal `--new`.
- Pass the exact vllm-ascend HEAD through `--expect-ascend-sha`.
- Use `--scenario main2main` for full upgrade analysis, including monkey patches and inheritance findings.
- Use `--scenario vllm-interface` only for the intentionally narrower upstream-PR gate.
- Read `introduced-breaks.csv` first. Treat `review` and `analysis_unresolved` as manual-review inputs, not proven breaks.
- Confirm every proposed change against the source locations and evidence in JSON.
- Do not modify either analyzed repository as part of an analysis-only request.

## Development commands

```bash
python -m pip install -e ".[dev]"
ruff check tools tests
pytest
python -m tools.vllm_interface_contracts --help
```

Changes to discovery or compatibility rules require focused positive and negative regression tests. Prefer exact proof and fail closed when bindings, decorators, aliases, MRO, return shape, or runtime dispatch cannot be established statically.
