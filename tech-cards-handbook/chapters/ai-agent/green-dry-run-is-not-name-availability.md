# 绿色 dry-run 不等于名字可发布，服务器端校验要单独取证

**问题**：包管理器的 dry-run（`dart pub publish --dry-run`、`npm publish --dry-run` 等）本地全绿，Agent 为什么不能据此把发布报告写成“发布就绪，只剩授权”？因为名字占用等服务器端约束在本地校验范围之外，dry-run 绿灯只证明本地打包合规，不证明发布前置条件全部关闭。

**要点**：

- 先把发布前置条件拆成两层：**本地可验证层**（格式、静态分析、测试、打包内容、归档契约）和**服务器端校验层**（名字唯一性、账号权限、平台政策）。dry-run 只覆盖前者。
- 名字占用是硬阻断：包名在中心仓库全局唯一（如 pub.dev），无论版本号，重名包不可能发布。这类约束只能向仓库本身取证，本地命令探测不到。
- 取证方法要能自证有效：用同一方法探测一个已知被占的名字作为正对照——例如在临时 probe 项目里 `dart pub get <candidate>`，返回 "could not find package" 判定自由；同法探测被占名字能成功解析，证明探针本身可靠。没有正对照的“查无此包”可能只是探针失效。
- 发现阻断后，把事实写进发布清单而不是绕开它：占用详情（包名、版本、上传者是否可核）、候选名的预验证结果、重命名需联动更新的文件清单（`pubspec.yaml`、README、example imports、CHANGELOG），让 owner 的重命名决定变成“三选一”而不是“重新调研”。
- 每 Green 一层，就问下一层在哪：本地六命令全绿之后，发布就绪还差什么？这道题的答案必须来自对发布通道的真实探测，不能来自 dry-run 的退出码。

**示例**：

```text
Observation:
pub_kit 计划发布 0.0.1。本地六命令复验全绿：format 0 changed、
16 tests passed、analyze No issues found!、example 输出精确匹配、
dry-run "Package has 0 warnings."。

Hypothesis:
dry-run 绿灯是否覆盖名字可用性？

Verification:
web 搜索 pub.dev 包页面：pub_kit 已被无关包占用（0.0.1，约 2024）。
对已被占名字重跑 dry-run 仍报 0 warnings——证明该盲区真实存在，
且此前 10-16 的验证记录同样带着这个盲区。
临时 probe 项目用 dart pub get 探测三个候选名均返回
"could not find package"；同法探测 pub_kit 成功解析出占用包，
验证探针有效。

Decision:
发布阻断成立。把占用详情、dry-run 盲点、三个预验自由的候选名、
重命名联动文件清单写入 RELEASE_CHECKLIST.md 的
"Name availability" 节；等待事项从“0.0.1 发布授权”
升级为“重命名决定 + 发布授权”二合一。

Handoff:
owner 选定名字后，联动更新 pubspec/README/example/CHANGELOG，
重跑全部六命令，再走发布授权流程。
```

**反例 / 修正做法**：

```text
反例：dry-run 报 "Package has 0 warnings."，Agent 在发布清单里
写“所有本地验证通过，等待用户授权发布”——隐含前提是本地验证
等于发布前置条件，名字被占这一硬阻断对 owner 不可见。

修正：发布前置条件分层列出；本地全绿只声明本地层。凡服务器端
校验（名字、权限、政策）未单独取证的，明确写“未验证”而不是
默认通过。首次取证后把该维度加入复验清单，防止下一轮又拿
旧绿灯当新证据。
```

**坑**：

- **把 dry-run 当发布闸门**：dry-run 只跑本地打包与静态检查，退出码 0 与“名字可发布”没有因果关系；把两者写成同一个绿灯，等于用本地结论覆盖服务器端约束。
- **把“查无此包”直接当成自由**：没有正对照的探针失效和真的可用长得很像，"could not find package" 也可能来自网络或认证问题。
- **改了名字但漏改联动文件**：只改 `pubspec.yaml` 而漏掉 README、example imports、CHANGELOG，重命名后本地 example 与文档示例同时失配。
- **绕过阻断继续发布**：发现占用后改用近义名但不更新发布清单，下一轮又拿旧的"本地全绿"当新证据。

**检查**：

发布前逐条回答：dry-run 之外，服务器端校验（名字唯一性、账号权限、平台政策）哪几项已单独取证；探针是否有"已知被占名字"的正对照；候选名的预验证结果是否记录在发布清单里；重命名需要联动更新的文件清单是否完整；未取证的服务器端项是否明确写成"未验证"而不是默认通过。

**关联**：[已部署不等于公开 GO](deployed-is-not-public-go.md)（同为“绿灯状态 ≠ 发布许可”的状态拆分）；[先确认 Green Baseline，再切换资产任务](green-baseline-before-asset-switch.md)（Green baseline 的边界：它证明验证层，不证明发布层）。
