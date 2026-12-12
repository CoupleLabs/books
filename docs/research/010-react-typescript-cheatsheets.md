# 010 · React TypeScript Cheatsheets

[返回总榜](README.md) · 技术速查 · **47,088 Stars** · [typescript-cheatsheets/react](https://github.com/typescript-cheatsheets/react)

**同一个 useCallback 问题，开发者是在排查类型报错，还是在排查子组件重复渲染？**

## 纵向分析

1. **起点**　这个项目面向已会 React、准备使用 TypeScript 的开发者。目录按函数组件、Hooks、类型用法和常见疑难组织。
2. **操作**　Hooks 页把函数参数与返回值放进示例，并列出 React 18 前后的类型签名差异。读者可对照自己的类型环境理解为何出现隐式 `any` 提示。
3. **结果与边界**　匹配版本后，可以在自己的项目中核对参数推断和报错变化。类型检查能发现一类问题，函数身份是否真的影响渲染还需要运行观察。

## 横向对照

**与 [Quick Reference 中文速查表](013-quick-reference.md) 的异同**　Quick Reference 的 React 页横跨组件、属性、事件和性能等主题。这里收窄到类型系统，能把一个版本差异讲得更细。

**本仓库**　[useCallback 卡片](../../tech-cards-handbook/chapters/react/usecallback-stabilizes-callback-identity.md)讨论函数身份、依赖和过期状态。[Profiler 卡片](../../tech-cards-handbook/chapters/react/profiler-measures-before-optimizing.md)则让读者测量优化效果。同一 API 对应两类不同证据。

## 建议试验

在卡片索引添加“参数报错”和“重复渲染”两种检索词。前者指向类型示例并标出环境，后者指向测量路径。让读者给两份故障描述分别选验证方式，避免把编译成功当成性能结论。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/typescript-cheatsheets/react/blob/c550e41b98f7ec20d993eb3c2acc4cbf6eac2e29/README.md)和[Hooks 类型示例](https://github.com/typescript-cheatsheets/react/blob/c550e41b98f7ec20d993eb3c2acc4cbf6eac2e29/docs/basic/getting-started/hooks.md)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
