# PR analysis result bundle

这里保存近期已完成的 vLLM 单 PR replay 原始结果，供人和 AI 对照学习报告语义、验证 CI 展示或开发回归规则。每个案例都固定了 vLLM base/head、vllm-ascend baseline 和引擎版本。

这些文件是历史分析快照，不代表 PR 或下游仓库的当前状态。重新判断时应使用当前引擎和明确 SHA 再跑一次。

## 分类

### `breaks/`：发现可执行的新增 break

| PR | vLLM 区间 | vllm-ascend baseline | 结果 | 主要根因 |
| --- | --- | --- | --- | --- |
| [#39568](https://github.com/vllm-project/vllm/pull/39568) | `ce29c26b` → `c7560af4` | `60f0238b` | 1 location / 1 root | 下游继承调用仍依赖已删除的 `_get_routed_experts` |
| [#47808](https://github.com/vllm-project/vllm/pull/47808) | `0a94d85a` → `e2e33533` | `f258cbbd` | 1 location / 1 root，另有 5 review | `sort_batch_req_ids` 调用参数契约变化 |
| [#50685](https://github.com/vllm-project/vllm/pull/50685) | `1be36283` → `c05d75aa` | `f258cbbd` | 3 locations / 1 root | `_all_gather_hidden_and_residual` 删除，同时影响 import 和调用点 |

上述 CI 结果应为 `BREAKS FOUND`，使用 `--fail-on introduced` 时退出码为 1。

### `no-breaks/`：本场景未发现新增 break

| PR | vLLM 区间 | vllm-ascend baseline | 结果 |
| --- | --- | --- | --- |
| [#50620](https://github.com/vllm-project/vllm/pull/50620) | `c05d75aa` → `653cc6fa` | `f258cbbd` | 0 break / 0 review |

`no-breaks` 的精确含义是：在固定 SHA 和 `vllm-interface` 场景覆盖的 direct import、override、exact direct call 内，没有发现可执行新增 break。它不是“运行时绝对没有问题”的证明。

### `scope-limitations/`：报告为 PASS，但已知问题超出 PR 门禁范围

| PR | vLLM 区间 | 当次报告 | 为什么不能归入 no-break |
| --- | --- | --- | --- |
| [#40172](https://github.com/vllm-project/vllm/pull/40172) | `85959567` → `b730c463` | 0 break | 已知实际影响依赖 monkey-patch/patch 生效关系；`vllm-interface` 场景有意跳过 monkey patch |
| [#44493](https://github.com/vllm-project/vllm/pull/44493) | `b4b4aaa7` → `1bdc60ed` | 0 break | 已知实际影响依赖 patch 后的类型/行为假设，不属于当前窄 PR 门禁的精确 import/override/call 契约 |

这两个案例用于说明：`PASS` 只能按报告中的 capability scope 解读。完整 main2main 升级复查应使用 `--scenario main2main`，并结合 UT/E2E/Nightly。

## 每个案例包含什么

- `vllm-interface-pr-report.json`：完整机器可读 findings、evidence、gates 和元数据；
- `vllm-interface-pr-summary.md`：适合 CI Annotation/人工阅读；
- `vllm-interface-introduced-breaks.csv`：只包含可执行新增 break；
- `vllm-interface-analysis-metadata.json`：轻量 SHA 和数量摘要。

归档只把换行统一为 LF，JSON/CSV/Markdown 的字段和值没有改写。

根目录的 [`manifest.json`](manifest.json) 是统一机器入口；[`SHA256SUMS.txt`](SHA256SUMS.txt) 用于校验原始产物未被修改。

## AI 读取顺序

1. 读取 `manifest.json`，确认 `classification`、三个 SHA 和引擎版本；
2. 读取案例的 metadata，确认与 manifest 一致；
3. 读取 introduced CSV 判断是否有修改项；
4. 读取 JSON 中每条 finding 的 `compatibility`、`gates`、`evidence`；
5. 用 Markdown 学习用户可见的 CI 表述；
6. 不要把 `review` 当成已证实 break，也不要把 scope-limitation 的 PASS 当成真实无问题。
