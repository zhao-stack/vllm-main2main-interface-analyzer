# 完整使用手册

## 1. 输入模型

一次区间分析需要三个明确节点：

1. `old`：升级前 vLLM commit；
2. `new`：升级后 vLLM commit，同时必须是 vLLM 工作区当前 HEAD；
3. `ascend`：用于判断兼容性的固定 vllm-ascend commit，同时必须是下游工作区当前 HEAD。

工具以 `new + ascend` 构建当前依赖图，再用 Git snapshot 在 `old/new` 两端比较接口。对于 new 已删除的方法，会从下游历史候选和 old 精确解析恢复依赖，因此删除类 break 不依赖 new 端仍存在索引项。

## 2. 安装

### 可编辑安装（推荐）

```bash
git clone https://github.com/zhao-stack/vllm-main2main-interface-analyzer.git
cd vllm-main2main-interface-analyzer
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
vllm-main2main --help
```

PowerShell：

```powershell
git clone https://github.com/zhao-stack/vllm-main2main-interface-analyzer.git
Set-Location vllm-main2main-interface-analyzer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
vllm-main2main --help
```

运行期无第三方 Python 依赖。开发测试依赖通过 `python -m pip install -e ".[dev]"` 安装。

## 3. 准备源码

```bash
git clone https://github.com/vllm-project/vllm.git ../vllm
git clone https://github.com/vllm-project/vllm-ascend.git ../vllm-ascend
git -C ../vllm fetch origin
git -C ../vllm-ascend fetch origin
git -C ../vllm checkout --detach <NEW_SHA>
git -C ../vllm-ascend checkout --detach <ASCEND_SHA>
git -C ../vllm rev-parse HEAD
git -C ../vllm-ascend rev-parse HEAD
```

`old` 不必 checkout，但必须存在于 vLLM 本地对象库中，而且是 `new` 的祖先。浅克隆缺少 old 时先 fetch 对应历史。

## 4. `analyze-range`

### 完整 main2main

```bash
vllm-main2main analyze-range \
  --vllm-root ../vllm \
  --ascend-root ../vllm-ascend \
  --old <OLD_SHA> \
  --new <NEW_SHA> \
  --expect-ascend-sha <ASCEND_SHA> \
  --scenario main2main \
  --profile exact-contracts \
  --fail-on introduced \
  --output-dir reports/main2main
```

PowerShell 使用反引号换行：

```powershell
vllm-main2main analyze-range `
  --vllm-root ..\vllm `
  --ascend-root ..\vllm-ascend `
  --old <OLD_SHA> `
  --new <NEW_SHA> `
  --expect-ascend-sha <ASCEND_SHA> `
  --scenario main2main `
  --profile exact-contracts `
  --fail-on introduced `
  --output-dir reports\main2main
```

### 上游 PR 门禁

```bash
vllm-main2main analyze-range \
  --vllm-root ../vllm \
  --ascend-root ../vllm-ascend \
  --old "$PR_BASE_SHA" \
  --new "$PR_HEAD_SHA" \
  --expect-ascend-sha "$ASCEND_SHA" \
  --scenario vllm-interface \
  --profile exact-contracts \
  --fail-on introduced \
  --output-dir reports/vllm-interface
```

`vllm-interface` 有意排除 monkey patch、纯继承和 generator findings。它不是完整 main2main 的替代品，而是低噪声 PR check。

### 参数说明

| 参数 | 含义 |
| --- | --- |
| `--vllm-root` | 本地 vLLM Git 仓库 |
| `--ascend-root` | 本地 vllm-ascend Git 仓库 |
| `--old`, `--new` | 可解析为 commit 的 revision；old 必须是 new 祖先，HEAD 必须等于 new |
| `--expect-ascend-sha` | 预期下游 HEAD；不一致立即失败 |
| `--scenario` | `main2main` 或 `vllm-interface` |
| `--profile` | `exact-contracts`（默认、推荐）或保留更多语义表的 `expanded` |
| `--fail-on` | `never`、`introduced`、`unresolved` |
| `--output-dir` | 报告目录 |
| `--external-root` | 可重复：`PACKAGE=PATH`，为额外源码包建立解析根 |
| `--expect-external-sha` | 可重复：`PACKAGE=SHA`，必须与 external root 一一对应 |

### 退出码

- `0`：命令成功，且没有触发所选门禁；
- `1`：命令成功但 `--fail-on` 条件命中；
- `2`：参数、Git 节点、SHA 校验或文件系统错误。

推荐 CI 用 `--fail-on introduced`。`--fail-on unresolved` 更严格，可能因静态证据不足阻断构建。

## 5. 报告语义

### main2main 输出

- `main2main-range-report.json`：完整证据、端点、兼容状态、gates、引擎版本和耗时；
- `main2main-range-report.md`：完整人工报告；
- `main2main-introduced-breaks.csv`：`introduced_break + modify`；
- `main2main-all-findings.csv`：全部结果。

### vllm-interface 输出

- `vllm-interface-pr-report.json`；
- `vllm-interface-pr-summary.md`；
- `vllm-interface-introduced-breaks.csv`；
- `vllm-interface-analysis-metadata.json`。

### Classification

- `introduced_break`：old 可兼容、new 不兼容，且可执行性 gate 满足；
- `preexisting`：old 与 new 都不兼容，不归因于本次区间；
- `analysis_unresolved`：绑定、MRO、签名或其他必要证据无法静态证明。

### Action

- `modify`：有足够证据建议修改下游；
- `review`：需要人工确认，不应机械改代码；
- 其他非修改动作会保留在完整报告中。

## 6. `validate`

`validate` 检查当前 HEAD 对，不做 old/new 归因：

```bash
vllm-main2main validate \
  --vllm-root ../vllm \
  --ascend-root ../vllm-ascend \
  --expect-ascend-sha <ASCEND_SHA> \
  --scenario main2main \
  --output reports/current.json
```

适合规则开发、当前代码体检和快速核对，但不能回答“问题是否由本次升级新引入”。

## 7. `generate`

```bash
vllm-main2main generate \
  --vllm-root ../vllm \
  --ascend-root ../vllm-ascend \
  --expect-vllm-sha <VLLM_SHA> \
  --expect-ascend-sha <ASCEND_SHA> \
  --output reports/interface-boundaries.jsonl \
  --unresolved-output reports/interface-boundaries.unresolved.jsonl \
  --report reports/interface-boundaries.report.json
```

可选 `--compare-with <OLD_MAPPING.jsonl>` 对映射进行比较。JSONL 第一行是版本元数据，后续是带 occurrence/evidence 的关系记录。

## 8. 便捷脚本

```bash
./examples/run-main2main.sh ../vllm ../vllm-ascend <OLD_SHA> <NEW_SHA> reports/main2main
```

```powershell
.\examples\run-main2main.ps1 -VllmRoot ..\vllm -AscendRoot ..\vllm-ascend `
  -Old <OLD_SHA> -New <NEW_SHA> -OutputDir reports\main2main
```

脚本会读取当前 vllm-ascend HEAD 并作为 expected SHA，但仍要求 vLLM HEAD 已经是 new。

## 9. 常见问题

**为什么运行较慢？** 主要成本是扫描下游 Python、构建组合索引/MRO，以及按需读取 old/new Git snapshot。CPU 单核性能、磁盘和仓库规模比 NPU 型号更相关。

**vllm-ascend 不变时能缓存吗？** 当前 CLI 每次独立构建依赖图，尚未提供持久化缓存。CI 可复用 Git checkout，但不要复用不同 SHA 的报告元数据。

**为什么有上下游签名不一致却只报 review？** 例如上游新增可选参数时，接口替换契约严格看是不一致，但若无法证明上游实际传入该参数并分派到这个下游实现，工具不会把它升级为确定 break。

**能保证零漏报吗？** 不能。动态注册、反射、运行时字符串、复杂容器传播、跨语言调用和通用返回值数据流超出当前精确模型。应与 UT/E2E/Nightly 配合。
