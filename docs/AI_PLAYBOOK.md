# AI 分析手册

本页给下载本仓库的 AI Agent 一套可重复、可审计的执行协议。

## 必需输入

在运行前向用户确认或从仓库精确解析：

- vLLM 仓库路径；
- vllm-ascend 仓库路径；
- vLLM old SHA；
- vLLM new SHA；
- vllm-ascend baseline SHA；
- 目标是完整 main2main，还是上游单 PR CI。

不要用“最新”代替已经确认的 SHA。用户确认节点后，即使远端继续更新，也应基于已确认节点完成同一次分析。

## 执行协议

1. 只读检查两个仓库的 `git status --short`、remote 和 HEAD；不要清理用户改动。
2. 确认 old/new 都能被 `git rev-parse <rev>^{commit}` 解析，old 是 new 的祖先。
3. 确认 vLLM HEAD 等于 new，vllm-ascend HEAD 等于 baseline。
4. 完整升级使用 `--scenario main2main --profile exact-contracts`。
5. 上游 PR 门禁使用 `--scenario vllm-interface`，并明确说明 monkey patch 未包含。
6. 使用独立新目录写报告，保留控制台原始输出。
7. 先验证 JSON `metadata` 中的三个 SHA 与输入一致。
8. 先读 introduced CSV；按 root upstream endpoint 合并根因，但保留所有下游影响位置。
9. 对每个 `modify` 打开 old/new 上游定义和下游源码行，检查 evidence/gates。
10. 对 `review` 只给人工核对建议，不声称一定会 break。
11. 对可能的漏报，结合升级适配 PR 实际改动、运行缺陷和测试差异检查；不要仅以“PR 改了”证明工具漏报。

## 标准命令

```bash
python -m tools.vllm_interface_contracts analyze-range \
  --vllm-root <VLLM_ROOT> \
  --ascend-root <ASCEND_ROOT> \
  --old <OLD_SHA> \
  --new <NEW_SHA> \
  --expect-ascend-sha <ASCEND_SHA> \
  --scenario main2main \
  --profile exact-contracts \
  --fail-on never \
  --output-dir <OUTPUT_DIR>
```

分析阶段建议 `--fail-on never`，这样即使找到 break 也能完整产出报告；CI 门禁再用 `--fail-on introduced`。

## 输出结论模板

```text
输入节点
- vLLM: <old> -> <new>
- vllm-ascend: <sha>
- scenario/profile: <...>

脚本原始汇总
- relations: N
- direct-call dependencies: N
- introduced break: N locations / N root causes
- review: N
- unresolved: N

逐项结论
1. <root upstream endpoint>
   - 下游影响位置：...
   - old/new 契约：...
   - 为什么是 introduced/preexisting/review：...
   - 建议：...

准确度复核
- 与实际适配修改一致：...
- 合理未报：...
- 疑似漏报：...
- 疑似误报：...
- 超出模型：...
```

## 禁止事项

- 不要把 `review` 自动改成 `introduced_break`；
- 不要只根据类型注解变化推断运行时一定 break；
- 不要在没有分派证据时声称上游新增可选参数一定传到下游 override；
- 不要把 preexisting 问题归因给本区间；
- 不要修改被分析仓库，除非用户另行明确要求修复；
- 不要省略原始 SHA、场景、profile 和报告文件路径。
