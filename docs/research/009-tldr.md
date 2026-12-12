# 009 · tldr pages

[返回总榜](README.md) · 技术速查 · **64,408 Stars** · [tldr-pages/tldr](https://github.com/tldr-pages/tldr)

**已经知道命令名、只想回忆一种用法的人，要读多少内容才能开始？**

## 纵向分析

1. **起点**　读者可用终端客户端或支持离线访问的网页查命令。仓库按平台和语言管理帮助页，客户端负责把它们呈现给使用者。
2. **操作**　tar 页面开头用短句说明命令用途并链接手册。接下来每项只写一个意图和一条示例，文件、目录等可替换值使用统一标记。
3. **结果与边界**　用户可对照普通归档和压缩归档的差异，替换自己的参数。示例解决常见用法，遇到环境差异还需核对本机帮助及执行结果。

## 横向对照

**与 [30 seconds of code](002-30-seconds-of-code.md) 的异同**　两者都把常见问题拆成短单元。按命令名查 tldr 更直接，30 seconds of code 可以从描述或主题集合进入，适合尚未选定实现的人。

**本仓库**　[Agent 样本决策表](../../tech-cards-handbook/samples/ai-agent-proof-to-preflight-decision-table.md)按当前验证缺口决定下一份输入。这里最短的有用单元是一个带前提的判断，省掉前提会让读者误选模板。

## 建议试验

在“检查脚本只覆盖改动文件”的场景试写三行摘要，依次列触发条件、下一步和停止条件，链接全量基线模板。让读者在半分钟内选出正确动作，并解释为何此时不能宣称全量通过。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/tldr-pages/tldr/blob/6784e8f8d8b1559968caf7ca454b1bc1d08f56a6/README.md)和[tar 命令页](https://github.com/tldr-pages/tldr/blob/6784e8f8d8b1559968caf7ca454b1bc1d08f56a6/pages/common/tar.md)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
