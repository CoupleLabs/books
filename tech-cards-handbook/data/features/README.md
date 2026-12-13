# Elsewise 结构化特性数据

这里存放可被 Elsewise 构建脚本消费的跨语言特性数据。

维护规则：

- 每个文件代表一个跨语言 feature，文件名与 `id` 保持一致。
- `coverage.required` 表示这个 feature 首批必须同步覆盖的语言。
- required 语言必须有 `status: ready` 的 implementation；如果确实不适用，写入 `coverage.notApplicable` 并说明原因。
- 只有 `status: ready` 的 implementation 会导出到 `elsewise/src/data/idioms.json`。
- `sourceCard` 可指向 `chapters/<language>/<card>.md`，用于追踪对应手册卡片。
- Elsewise 构建前会运行 `npm run sync:tech-cards`，从这些 YAML 生成/覆盖同 ID 的网站数据；尚未迁移到这里的旧 Elsewise idiom 会被暂时保留。

映射与过滤可以逐语言提供 `shortForm`（速查表达式）、`alternativeCode`（基于同一组输入的替代片段）及 `pitfall`（使用注意事项）。主示例的 `code` 仍是完整代码，翻译在 Elsewise 维护。新增实现后检查 `coverage`，在 Elsewise 运行同步并核对输出。
