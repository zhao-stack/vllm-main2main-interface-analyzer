# vLLM Interface Compatibility

**Result: BREAKS FOUND**

- vLLM range: `0a94d85a66499cad8297ead86a470967de5c0212` -> `e2e335334669d1c94c7351937474c0104dcbfdfb`
- vllm-ascend baseline: `f258cbbd898f2b05f38d96b20d1530d5e10f7923`
- Scope: downstream imports, overrides, and direct upstream-call contracts
- Monkey patches, inheritance-only findings, generator reviews, and historical incompatibilities are intentionally excluded.
- Exact new deltas masked by historical incompatibilities are retained as review input.
- Introduced breaks: 1
- Root causes: 1
- Review findings: 5
- Review root causes: 4

## Introduced breaks

### 1. P1 direct_call / call_arguments

- Upstream: `vllm/v1/worker/gpu/model_runner.py:sort_batch_req_ids`
- Downstream: `vllm_ascend/worker/v2/model_runner.py:299`
- Change: callable parameter contract changed
- Suggested action: 同步下游调用参数或返回值消费方式，并为该调用点补充接口级回归测试。

## Review findings

### 1. P2 override / call_arguments

- Upstream: `vllm/v1/attention/backends/mla/sparse_swa.py:DeepseekV4SWACache.__init__`
- Downstream: `vllm_ascend/models/deepseek_v4.py:181`
- Review reason: optional contract delta without a proven new upstream call-and-dispatch path
- Change: callable runtime signature contract changed
- Suggested action: 保留接口同步审视；当前只证明下游严格替换契约未承接新增可选参数，尚未同时证明本区间上游传参和调用分派会到达该下游实现。

### 2. P2 override / call_arguments

- Upstream: `vllm/v1/worker/gpu/input_batch.py:InputBatch.make_dummy`
- Downstream: `vllm_ascend/worker/v2/input_batch.py:76`
- Review reason: optional contract delta without a proven new upstream call-and-dispatch path
- Change: callable runtime signature contract changed
- Suggested action: 保留接口同步审视；当前只证明下游严格替换契约未承接新增可选参数，尚未同时证明本区间上游传参和调用分派会到达该下游实现。

### 3. P2 override / call_arguments

- Upstream: `vllm/v1/worker/gpu/cudagraph_utils.py:CudaGraphManager.__init__`
- Downstream: `vllm_ascend/worker/v2/spec_decode/eagle/aclgraph.py:36`
- Review reason: optional contract delta without a proven new upstream call-and-dispatch path
- Change: callable runtime signature contract changed
- Suggested action: 保留接口同步审视；当前只证明下游严格替换契约未承接新增可选参数，尚未同时证明本区间上游传参和调用分派会到达该下游实现。

### 4. P2 override / call_arguments

- Upstream: `vllm/v1/worker/gpu/cudagraph_utils.py:ModelCudaGraphManager.__init__`
- Downstream: `vllm_ascend/worker/v2/aclgraph_utils.py:71`
- Review reason: new exact delta masked by a preexisting incompatibility
- Change: callable runtime signature contract changed
- Suggested action: 本次上游又引入了新的精确参数差异，但下游在 old 已存在其他不兼容；作为独立 review 核对本次增量，不直接归入升级修复清单。

### 5. P2 override / call_arguments

- Upstream: `vllm/v1/worker/gpu/cudagraph_utils.py:CudaGraphManager.__init__`
- Downstream: `vllm_ascend/worker/v2/spec_decode/dflash/aclgraph.py:27`
- Review reason: new exact delta masked by a preexisting incompatibility
- Change: callable runtime signature contract changed
- Suggested action: 本次上游又引入了新的精确参数差异，但下游在 old 已存在其他不兼容；作为独立 review 核对本次增量，不直接归入升级修复清单。
