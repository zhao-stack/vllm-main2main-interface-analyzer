# vLLM Interface Compatibility

**Result: BREAKS FOUND**

- vLLM range: `ce29c26b31d432b1b4bc028c46bb2c3b07a667d8` -> `c7560af42487b1570c4e6f4cea5df1605a4d59fc`
- vllm-ascend baseline: `60f0238b0eec4c91fe466497ae8862daf521aecc`
- Scope: downstream imports, overrides, and direct upstream-call contracts
- Monkey patches, inheritance-only findings, generator reviews, and historical incompatibilities are intentionally excluded.
- Exact new deltas masked by historical incompatibilities are retained as review input.
- Introduced breaks: 1
- Root causes: 1
- Review findings: 0
- Review root causes: 0

## Introduced breaks

### 1. P1 direct_call / call_target_presence

- Upstream: `vllm/v1/core/sched/interface.py:SchedulerInterface._get_routed_experts`
- Downstream: `vllm_ascend/core/recompute_scheduler.py:907`
- Change: upstream symbol was removed
- Suggested action: 同步下游调用参数或返回值消费方式，并为该调用点补充接口级回归测试。

## Review findings

No exact optional-contract or masked-delta review was found.