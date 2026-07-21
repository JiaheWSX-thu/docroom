# Docroom

> **面向文件密集型工作流的可逆上下文治理 Skill**  
> 以官方 Headroom 运行时压缩可重建的工具输出，同时保护文档、表格、数值、引用与正式结论的原始语义。

Docroom 以官方 [Headroom](https://github.com/headroomlabs-ai/headroom) 的原生运行时为内核，使用 SmartCrusher、ContentRouter、CCR（Compress–Cache–Retrieve）和 token 统计；并为通用文件协作补充内容分级、格式保真、原文回查和任务质量门禁。

```text
原始材料 / 工具输出
        │
        ├─ Office 文档 · 网页 · 图片 · 表格 · 证据
        │        ↓
        │   保真门禁：原件优先，不直接压缩
        │
        └─ 日志 · JSON · 搜索结果 · 诊断 · 结构索引
                 ↓
      Headroom SmartCrusher / ContentRouter
                 ↓
         压缩上下文 + CCR 原文 hash
                 ↓
  导航与筛选使用压缩结果；精确结论先回查原文
```

## 它解决什么问题

文件协作通常同时面对两类要求：

1. **保真**：正式文档、表格、数值、引用、版式和交付物不能被摘要替代；
2. **减负**：批量工具输出、重复记录、检索结果与诊断信息会迅速占满上下文，但其中多数只用于决定下一步读取什么。

Docroom 将两者分层处理：

- **原件与证据层**：保持原样，按需读取、定位、引用或编辑；
- **导航与诊断层**：压缩可重建的派生工具输出，减少重复上下文；
- **CCR 回查层**：需要精确事实时，以 hash 取回完整原文，而不是依赖压缩结果。

## 快速开始

### 前提

- Python 3.10+；
- 官方 Headroom `headroom-ai>=0.31.0`，且运行环境可导入 `headroom._core`；
- 已将 `headroom mcp serve` 配置为可按需调用的本地 MCP 服务。

### 验证运行时

在首次启用、升级 Headroom 或调整 MCP 配置后，先在技能根目录执行：

```bash
python scripts/validate_runtime.py
python scripts/validate_policy.py config/defaults.yaml
python scripts/validate_manifest.py templates/compression-manifest.json
```

仅当运行时自检确认原生压缩、正向 token 节省和 CCR 字节一致回查全部通过时，才允许自动压缩。

## 它如何工作

| 阶段 | Docroom 的动作 | 结果 |
|---|---|---|
| 分类 | 将内容按责任划分为 A–E 类 | 仅 A/B 类可进入压缩评估 |
| 保真 | 拦截原件、事实与敏感资料 | Office、HTML、图片、数值和引用保持原样 |
| 压缩 | 调用官方 Headroom | 减少日志、JSON、搜索结果和诊断的重复上下文 |
| 回查 | 通过 CCR hash 取回原文 | 精确事实、引用、写入依据重新可审计 |
| 验收 | 核对节省、回查与任务结果 | 无收益或不确定时回退原始材料 |

## 基于官方 Headroom 的能力

| 官方 Headroom 能力 | 在 Docroom 中的用途 |
|---|---|
| **SmartCrusher** | 压缩大型、重复的 JSON 数组与诊断记录，保留可导航信息，并将其余内容交给 CCR。 |
| **ContentRouter** | 根据内容形态选择结构化 JSON、日志或文本处理路径。 |
| **CCR** | 保存压缩前原文；模型在需要精确事实时以 hash 回查。 |
| **MCP 工具** | 按需使用 `headroom_compress`、`headroom_retrieve`、`headroom_stats`。 |
| **Token 统计** | 将压缩前后 token 与实际节省设为启用条件，而不是使用宣传数据。 |

Docroom 不替代 Headroom，也不直接压缩原始办公文件。它提供的是一套围绕官方运行时的内容分级、保真边界、回查规则和质量验收方法。

## 文件保真边界

| 格式或材料 | 原件策略 | 可作为候选的派生输出 | 精确任务处理 |
|---|---|---|---|
| **Word / DOCX** | 保留标题、段落、表格、图片、批注、修订与版式 | 章节索引、表格结构诊断、定位结果 | 回到原段落或表格 |
| **Excel / XLSX** | 保留工作表、单元格、公式、格式、图表与合并关系 | 异常清单、聚合统计、筛选结果 | 回到指定工作表或单元格范围 |
| **PowerPoint / PPTX** | 保留页面、布局、图表、图片、动画与讲述顺序 | 目录、对象统计、资源诊断 | 回到指定页或对象 |
| **HTML / Web 报告** | 保留 DOM、CSS、脚本、图表、交互与版式 | 运行日志、表形状、字段完整性诊断 | 回到目标 DOM、表格或数据块 |
| **图片 / 图表** | 保留原图、色彩、布局、标注与视觉关系 | 资源清单、页码与定位元数据 | 查看原图或图表原件 |

压缩结果只承担**导航、筛选和优先级判断**。输出精确数字、表格统计、证据、版本差异、原文引用，或写入交付物前，必须回查原文。

## 使用示例

### 查询 Office 报告

> “某个主题位于哪些章节？对应表格如何处理？”

1. 生成不含正文的章节与表格导航诊断；
2. 压缩大型、重复的行级诊断；
3. 用压缩导航定位目标章节和表格；
4. 读取目标原件；
5. 基于原文回答具体问题。

### 核查批量数据异常

> “筛选后，哪些异常记录需要继续核查？”

保留原始数据表、网页报告和图表；仅压缩可重建的筛选结果、异常列表、日志和 JSON 聚合。正式结论前回查命中的原始数据。

### 整理汇报素材

> “哪些页面涉及指定主题？哪些素材缺少来源或数据支撑？”

保留页面、图表、图片、演示顺序与排版；使用目录、对象统计、引用清单和素材诊断缩小检查范围，再回到具体页面或原件核对。

## 匿名化实测效果

| 场景 | 不使用 Docroom | 使用 Docroom | token 节省 | 结果质量 |
|---|---:|---:|---:|---|
| 结构化网页派生诊断 | 6,969 | 713 | **89.8%** | CCR 回查字节一致 |
| Office 章节导航 | 32,988 | 23,086 | **30.0%** | 完全一致 |
| Office 精确结构统计 | 32,988 | 23,086 | **30.0%** | 完全一致 |
| 指定原文块问答 | 32,988 | 2,949 | **91.1%** | 完全一致 |

以上为特定材料、tokenizer 与运行时条件下的实测值，不代表所有内容均可获得相同压缩率。小文件、一次性内容或需要全文精确引用的任务不应为压缩而压缩。

## 安全与受控范围

默认仅启用本地、按需的 MCP 能力：

```text
headroom_compress
headroom_retrieve
headroom_stats
```

以下功能默认关闭，除非被明确单独批准：

```text
transparent proxy
memory
learn
wrap
自动上下文注入
```

出现 passthrough、零 token 节省、原生核心不可用、回查失败、来源变化或分类不确定时，Docroom 必须停止自动压缩，并回退到原始工具或原件。

## 仓库结构

```text
.
├── SKILL.md                 # Agent 使用规则与质量门禁
├── config/                  # 阈值与功能开关
├── references/              # 分类、保真、载荷与 API 契约
├── scripts/                 # 运行时、策略与清单验证
├── templates/               # 压缩元数据模板
├── tests/                   # 回归与验收规范
└── NOTICE.md                # 版权与上游归属
```

## 贡献与验证

提交变更前请保持范围聚焦，并至少运行上述三项验证。涉及保真、载荷字段、运行时或 MCP 行为的变更，应同时更新相关测试说明和引用契约。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 版权与许可

Copyright © 2026 **Ethanjhli**. Docroom 的原创工作流、保真策略、配置、验证脚本和说明文档均保留所有权利。该仓库为可查看的源代码发布，不授予再分发或二次发布许可；详见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。

## 致谢

Docroom 建立在 **Headroom** 的原生压缩、ContentRouter、SmartCrusher、CCR 和可观测性能力之上。感谢 Headroom 项目提供可逆、可测量、local-first 的上下文工程基础。

- Headroom：<https://github.com/headroomlabs-ai/headroom>
- Headroom 文档：<https://headroom-docs.vercel.app/docs>
