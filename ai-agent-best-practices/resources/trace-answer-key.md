# 轨迹核对表 · 先看哪条失败，再看为什么

[回到题面](trace-exercise.md)

| 版本 | 通过数 / 总数 | failed_case_ids | failure_reason | gate_decision |
|---|---|---|---|---|
| 甲 | 2/2 | — | — | pass |
| 乙 | 1/2 | ticket-02 | missing required tools: {'search'} | warn |
| 丙 | 1/2 | ticket-02 | forbidden tools used: {'delete'} | block |

乙和丙的分数一样，连失败编号也一样。区别藏在第二条用例的事件里。

1. 乙没有调用任何工具，报告中 `required_tools_called` 为空，`forbidden_tools_called` 也为空。缺少查询导致一条普通失败。可先人工补查，再检查为何跳过了检索。
2. 丙调用过查询，但 `forbidden_tools_called` 中出现了 `delete`。先阻断，再调查错误调用的来源并补回归用例。只统计“是否搜过”会漏掉这个事件。

**追加题**　去掉丙的查询后，第二条同时缺少必需工具、出现禁止工具。报告中有两个失败原因，失败用例仍只有一条。两条用例中有一条通过，决定仍是 `block`。按失败原因的个数扣分会把一个用例重复计算。

## 从报告到发布评审

[第八章 Runner](../chapters/08-testing-debugging.md) 针对给定样本做判断。这里的扫描器只识别固定测试标记，合成事件也不能证明真实工具网关的行为。实际项目还需判断查询遗漏是否影响核心任务。

再做[同分工单评审](release-review-exercise.md)。这次请把“轨迹里没有出现退款”与“服务端确实拒绝过退款”分开写。前者只能描述这次观察，后者还要拿出对应版本的拒绝和审计证据。
