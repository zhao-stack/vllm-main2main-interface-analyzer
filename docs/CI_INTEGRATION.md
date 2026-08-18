# CI integration

## Recommended job contract

一个上游 PR job 应固定四类输入：PR base SHA、PR head SHA、vllm-ascend baseline SHA、分析器版本/commit。运行完成后：

- Job log：安装、checkout、能力状态、控制台短摘要；
- Annotation/Summary：`vllm-interface-pr-summary.md`；
- Artifacts：JSON、CSV、Markdown、metadata；
- Exit status：`--fail-on introduced` 控制 check 通过/失败。

不要把完整 JSON 打进日志。它可能很大，而且日志截断会丢证据。

## GitHub Actions example

```yaml
name: vLLM interface compatibility

on:
  pull_request:

jobs:
  vllm-interface:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout vLLM PR
        uses: actions/checkout@v4
        with:
          fetch-depth: 0
          path: vllm

      - name: Checkout analyzer
        uses: actions/checkout@v4
        with:
          repository: zhao-stack/vllm-main2main-interface-analyzer
          path: analyzer

      - name: Checkout pinned vllm-ascend
        uses: actions/checkout@v4
        with:
          repository: vllm-project/vllm-ascend
          ref: <PINNED_ASCEND_SHA>
          path: vllm-ascend

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install analyzer
        run: python -m pip install -e analyzer

      - name: Analyze PR range
        env:
          PR_BASE_SHA: ${{ github.event.pull_request.base.sha }}
          PR_HEAD_SHA: ${{ github.event.pull_request.head.sha }}
          ASCEND_SHA: <PINNED_ASCEND_SHA>
        run: |
          git -C vllm checkout --detach "$PR_HEAD_SHA"
          vllm-main2main analyze-range \
            --vllm-root vllm \
            --ascend-root vllm-ascend \
            --old "$PR_BASE_SHA" \
            --new "$PR_HEAD_SHA" \
            --expect-ascend-sha "$ASCEND_SHA" \
            --scenario vllm-interface \
            --fail-on introduced \
            --output-dir reports

      - name: Add report to job summary
        if: always()
        run: test ! -f reports/vllm-interface-pr-summary.md || cat reports/vllm-interface-pr-summary.md >> "$GITHUB_STEP_SUMMARY"

      - name: Upload reports
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: vllm-interface-compatibility
          path: reports/
```

生产环境应将 analyzer checkout 固定到 release tag 或 commit，而不是浮动 main。

## Buildkite example

见 [`examples/buildkite-step.yml`](../examples/buildkite-step.yml)。核心步骤与 GitHub Actions 相同：显式 checkout 三个 SHA、运行窄场景、用 artifact uploader 保存报告，并把 Markdown 作为 annotation。

## Capability lines in logs

建议在日志中打印所选 plan 的能力状态：

```text
inheritance_mro=prerequisite
override=analyzed
direct_import=analyzed
direct_call=analyzed
monkey_patch=skipped
generator_findings=skipped
```

`prerequisite` 表示该能力仅用于建立 override/调用解析需要的 MRO，本身不产生 findings；`skipped` 是场景设计选择，不是执行故障。完整 main2main 中 monkey patch 会显示为 `analyzed`。

## Gate policy

- 上游 PR：建议 `vllm-interface + --fail-on introduced`；
- 定期全量：建议 `main2main + --fail-on never`，由维护者审视所有类型；
- 规则自测或高严格度实验：可用 `--fail-on unresolved`，但不建议直接作为默认 PR 门禁。
