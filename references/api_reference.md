# Headroom MCP 接口边界

本技能仅使用已连接 Headroom MCP 暴露的按需工具；不配置或启动透明代理。

## `headroom_compress(content)`

- 输入：已通过 A/B 分类、保真门禁和载荷契约的文本。
- 输出：压缩结果及用于回查原文的 hash。
- 约束：不得提交 C/D/E 类内容；不得将输出视为源事实或原件替代品。

## `headroom_retrieve(hash, query?)`

- 输入：压缩阶段返回的 hash，及可选的字段、实体、条件或证据范围查询。
- 用途：在精确事实、引用、ID、URL、数值、写入操作或歧义场景中回查原文。
- 约束：回查结果须结合来源定位和完整性标记验证；不能替代原始文件的格式读取。若带 `query` 的请求未命中，先以同一 hash 不带 `query` 完整回查，再在原文中定位；不要把子查询未命中当作原文缺失。

## `headroom_stats()`

- 用途：在压缩发生后或会话评估点记录调用量、token 节省与检索情况。
- 约束：无基线数据时，不得以公开压缩率宣称实际收益。

## 运行时前提

普通安装者无需手动运行验证脚本。实际使用时，只有 `headroom._core` 可用、压缩产生正向 token 节省且 CCR 能回查原文，Docroom 才会采用压缩结果；否则保留原始工具输出并停止自动压缩。

**维护者或升级 Headroom、Python、MCP 配置后**，应运行 `scripts/validate_runtime.py`，确认 `headroom._core`、JSON 结构压缩和正向 token 节省仍然可用。

## 版本原则

本策略的验证基线为官方 PyPI Headroom `0.31.0` Windows 原生 wheel。升级 Headroom 或改变 MCP 接口前，重新验证原生核心、接口行为、缓存语义、Windows 兼容性和本技能的保真红线。
