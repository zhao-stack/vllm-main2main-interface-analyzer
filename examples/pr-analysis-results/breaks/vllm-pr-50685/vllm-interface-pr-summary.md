# vLLM Interface Compatibility

**Result: BREAKS FOUND**

- vLLM range: `1be36283678a9a94fc8fdaad6c95c2896d6b4015` -> `c05d75aaa95cf89f547503044c1921625905085d`
- vllm-ascend baseline: `f258cbbd898f2b05f38d96b20d1530d5e10f7923`
- Scope: downstream imports, overrides, and direct upstream-call contracts
- Monkey patches, inheritance-only findings, generator reviews, and historical incompatibilities are intentionally excluded.
- Exact new deltas masked by historical incompatibilities are retained as review input.
- Introduced breaks: 3
- Root causes: 1
- Review findings: 0
- Review root causes: 0

## Introduced breaks

### 1. P1 direct_call / call_target_presence

- Upstream: `vllm/model_executor/models/qwen3_next.py:_all_gather_hidden_and_residual`
- Downstream: `vllm_ascend/patch/worker/patch_qwen3_5.py:52`
- Change: upstream symbol was removed
- Suggested action: 同步下游调用参数或返回值消费方式，并为该调用点补充接口级回归测试。

### 2. P1 direct_call / call_target_presence

- Upstream: `vllm/model_executor/models/qwen3_next.py:_all_gather_hidden_and_residual`
- Downstream: `vllm_ascend/patch/worker/patch_qwen3_5.py:203`
- Change: upstream symbol was removed
- Suggested action: 同步下游调用参数或返回值消费方式，并为该调用点补充接口级回归测试。

### 3. P1 direct_import / symbol_presence

- Upstream: `vllm/model_executor/models/qwen3_next.py:_all_gather_hidden_and_residual`
- Downstream: `vllm_ascend/patch/worker/patch_qwen3_5.py:25`
- Change: import module or symbol was removed
- Suggested action: 更新下游依赖目标；若上游已删除该能力，需要移除 patch/继承并补充替代实现。

## Review findings

No exact optional-contract or masked-delta review was found.