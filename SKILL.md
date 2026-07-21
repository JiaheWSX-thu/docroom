---
name: docroom
description: "This skill should be used when file-heavy work produces large, repeated, or structured tool output and the agent needs to reduce context use with the official Headroom runtime without degrading correctness. It applies local Headroom MCP compression, native SmartCrusher, CCR retrieval, token measurement, content classification, fidelity protection, and quality gates for Office files, HTML, images, citations, source facts, and sensitive materials."
agent_created: true
---

# Docroom

> Copyright © 2026 Ethanjhli. Docroom 的原创适配内容保留所有权利；详见 [NOTICE.md](NOTICE.md)。

## 定位

以官方 Headroom 为压缩引擎，而不是以摘要替代原文。调用本地 MCP 的 `headroom_compress`、`headroom_retrieve`、`headroom_stats`，使用其原生 SmartCrusher、内容路由、CCR 原文缓存和 token 统计；增加通用文件工作流所需的保真边界、触发决策与质量验收。

固定运行时基线为 `headroom-ai>=0.31.0`，并要求可导入 `headroom._core`。不启用透明 proxy、memory、learn、wrap 或自动上下文注入。

## 何时启用

在以下候选出现时加载：

- 批量日志、错误堆栈、异常条目、重复事件流；
- 搜索、目录枚举、接口或 JSON 返回、分页数据、批量筛选结果；
- 从原始材料提取出的可重建数据诊断、统计索引、字段完整性检查或结构盘点；
- 会在长会话中反复引用、但不承担最终结论或文件格式保真的中间工具输出。

不要仅因内容很长就启用。读取、编辑、引用或交付 Word、Excel、PPT、HTML、图片、表格、公式、数值结论和原始论证时，优先相关专用工具与原件。

## 先决条件：验证官方 Headroom 运行时

在会话首次自动压缩前，以及 Headroom、Python、MCP 配置或运行环境改变后，执行：

```bash
python scripts/validate_runtime.py
```

在目标环境中安装官方 Headroom `headroom-ai>=0.31.0`，并确保 `headroom` 命令与 `headroom._core` 原生模块可用。

仅在自检通过时允许自动压缩。自检必须验证：

1. 官方版本至少为 `0.31.0`；
2. `headroom._core` 原生模块可导入；
3. 合成 JSON 工具输出发生真实的原生 SmartCrusher 压缩；
4. 输入/输出 token 可计量，且节省大于 0；
5. 压缩后的 CCR hash 能在同一会话中完整取回字节一致的原文。

自检失败时，停用自动压缩；使用分页、缩小读取范围、确定性去重或原样保留。不得把 MCP 工具存在、返回 hash 或静默 passthrough 视为压缩成功。

## 决策流程

### 1. 先分类，再决定压缩资格

读取 `references/classification-matrix.md`，按信息责任分为 A–E：

- **A 可压缩工具输出**：结构化、重复、可重新取得，只用于导航或初步判断；
- **B 派生中间材料**：来源明确、可再生成、不作为最终证据的中间汇总；
- **C 源事实**：精确数值、原始需求、规则、逐字引用、版本和证据；
- **D 结构敏感材料**：Word、Excel、PPT、HTML 的原生结构、图片、图表、公式、DOM、CSS 和版式；
- **E 敏感/受限材料**：个人信息、凭据、秘密或无缓存授权材料。

只有 A/B 类可以进入下一步。分类不确定时升级为 C/D/E，不压缩。

### 2. 通过保真门禁

读取 `references/fidelity-policy.md`。以下内容必须原样保留，不得提交给 `headroom_compress`：

- 原始论证、条件、结论、精确数值和版本差异；
- Word 段落、标题层级、表格、图片、样式；Excel 单元格、公式、格式；PowerPoint 页面与版式；HTML DOM、CSS、脚本和可视版式；
- 最终交付、原样搬运、精确引用、文件修改或外部操作所依据的内容。

允许把 D 类原件转化为**不含正文的 A/B 类派生诊断**，例如记录数量、字段完整性、不可逆指纹、资源定位或异常分布。该诊断只能用于决定下一步读取什么，不能替代原件。

### 3. 满足收益门槛

读取 `config/defaults.yaml`。仅在以下条件同时满足时调用官方 Headroom：

1. 运行时自检已通过；
2. 内容属于 A/B 类，有来源定位和版本或指纹；
3. 内容达到单次、累计或上下文压力阈值；
4. 内容不是一次性小输出，且会在后续推理中复用；
5. 会话压缩预算未耗尽。

阈值只代表“值得评估”，不代表必须压缩。

### 4. 结构裁剪后调用官方 MCP

读取 `references/payload-contract.md`。调用 `headroom_compress` 前，无损保留：来源工具、请求摘要、资源定位、版本或内容指纹、实体 ID、字段名、URL、错误码、分页边界、记录数、截断状态、异常、关键标签和证据定位。

仅裁剪重复模板、无意义空白、已被来源定位覆盖的无关字段和完全重复记录。不得删除唯一 ID、字段语义、结构边界、异常条件、版本信息或证据。

通过 `headroom_compress` 压缩。记录 hash、压缩前后 token、节省率、变换名称、来源指针和失效时间。出现 CCR marker 时，不能把内联记录视为完整集合。

### 5. 用 CCR 保护任务正确性

在以下情况，先调用 `headroom_retrieve(hash)` 回查完整原文，再回答、引用、改文件或做决策：

- 输出精确数值、字段值、ID、URL、日期、版本、逐字引文或表格统计；
- 写入 Office/HTML 文件，修改配置，或执行外部操作；
- 用户要求原文、核对、定位、原样展示或可审计证据；
- 压缩结果出现 CCR marker、歧义、冲突或信息不足。

带 query 的回查未命中时，先以相同 hash 执行无 query 的完整回查，再在原文中定位。没有取回验证的原文时，不得将压缩结果用作精确事实。

### 6. 验证收益和质量

压缩后调用 `headroom_stats`，并检查：

- `tokens_saved > 0` 且压缩后 token 更少；
- 必要元数据、来源定位和受保护记录仍可回查；
- `retrieve` 原文与压缩前输入字节一致；
- 压缩只承担导航或筛选，精确结论均由原文回查得出；
- C/D/E 类误压缩为零。

不满足任一条件时，丢弃压缩结果并回退源工具或原件，不扩大自动压缩范围。

## 默认关闭

禁止自动开启：透明 proxy、memory、learn、wrap、自动上下文注入，以及任何凭据或上下文文件迁移功能。

## 资源

- `README.md`：能力说明、安装验证、示例与实测收益；
- `NOTICE.md`：版权与上游归属说明；
- `CONTRIBUTING.md`：变更与验证要求；
- `references/`：分类、保真、运行时和载荷契约；
- `config/defaults.yaml`：阈值、预算、TTL、运行时门禁与功能开关；
- `scripts/`：运行时、策略与清单校验；
- `tests/TEST_PLAN.md`：回归与验收规范。
