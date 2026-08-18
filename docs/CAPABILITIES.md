# 能力与边界

## 分析关系

### Monkey patch

`main2main` 场景识别直接赋值、字面量 `setattr`、函数作用域内 patch 和可证明别名。它比较 patch 目标是否仍存在、是否仍可调用、替换函数签名是否能满足上游契约。上游 new 删除目标时，consumer-first 候选仍会被保留并与 old 对比。

不猜测动态字符串、运行时拼接目标、外部注册器内部行为或任意容器传播。

### Inheritance 与 MRO

分析器组合 vLLM、vllm-ascend 和可选 external roots 的类图，计算 C3 MRO，确认方法的有效 owner。继承关系也是 override 和 `self`/`super` 调用解析的前置条件。

MRO 不完整、条件绑定冲突或基类无法唯一解析时输出 review/unresolved，而不是选择一个看似可能的基类。

### Override

只有下游方法能通过组合 MRO 追溯到精确上游 owner 时才被认定为 override。比较包括：

- 目标是否存在且仍为 callable；
- descriptor 形态；
- 参数种类、必需性、位置与关键字绑定；
- 下游多级子类的可证明传递影响；
- 窄范围返回协议。

上游只新增可选参数时，默认保留 review；只有在本区间变化文件中找到精确传参，并证明虚调用/注册分派能到达该下游实现时，才提升为 `modify`。

### Direct import

比较下游 `from vllm... import ...` 等直接依赖在 old/new snapshot 中的解析结果，可识别模块/符号删除及可证明的 callable 根变化。星号导入、动态 import 和复杂 `__getattr__` 不做推断。

### Direct call

从下游调用点解析精确上游 callable，将实际位置参数/关键字参数绑定到 old/new 签名。可识别：

- 上游 callable 删除或变为 non-callable；
- 新增必需参数；
- 参数删除/重命名/种类变化；
- 下游 `self.method()` 或 `super().method()` 指向的上游继承方法删除；
- 精确 constructor 和 imported callable；
- Triton `kernel[grid](...)`。

Triton 规则只接受唯一解析、且 decorator 精确为 `vllm.triton_utils.triton.jit` 的 kernel。普通 `mapping[key](...)` 不会被当成 kernel。

### Return protocol

当前是局部协议比较，不是通用数据流分析。支持的高信号模式包括：

- 固定 tuple 与 `tuple[T, ...]`；
- 直接解包、部分索引/迭代使用；
- 可证明的 transparent `return super().same_method(...)`；
- 一些直接 annotation/return expression 形态。

复杂变量传播、跨函数别名、容器嵌套变换和运行时类型收窄通常会进入 review/unresolved。

## 场景差异

| 能力 | `main2main` | `vllm-interface` |
| --- | --- | --- |
| Inheritance/MRO | 分析并报告 | 仅作 override 前置 |
| Override | 是 | 是 |
| Monkey patch | 是 | 否 |
| Direct import | 是 | 是 |
| Direct call | 是 | 是 |
| Generator findings | 是 | 否 |
| 报告目标 | 完整升级适配 | 上游 PR 新增影响 |

## 优先级不是严重度的绝对保证

- `P0`：常用于可证明的 patch 目标删除等高确定性阻断；
- `P1`：可执行、建议修改的新增 break；
- `P2`：人工审视或证据不足。

优先级由静态证据和关系类型生成。真实业务严重度还取决于运行路径、模型和部署配置。

## 明确不覆盖

- 任意运行时 monkey patch/插件注册器的内部语义；
- 字段/属性生命周期和一般对象属性数据流；
- C/C++/Triton 之外的跨语言 ABI；
- 通用返回值和类型数据流；
- 配置文件、模型权重、设备算子实现、性能或数值正确性；
- 只有运行特定模型/特性才出现的行为错误。

发现不覆盖的真实漏报时，请提交最小复现：old/new 上游片段、下游依赖片段、预期分类和实际输出。规则必须同时加入正例与负例，避免扩大误报面。
