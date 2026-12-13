# Phase 2 竞争假设账本（Competing Hypotheses Ledger）

- **状态**：`INITIALIZED`（待 Phase 2A 数据判决，将在反思检查点 #1 / #2 / #3 强制修订）
- **统计基准**：
  - 核心对照臂默认 `N=8~10`；在基线 `0/10` 时，单臂出现 `≥4/10` 即可在双侧 Fisher 精确检验下达到显著（$p < 0.05$）。
  - 确定性静态拦截复核臂采用 `N=5`（`5/5` vs `0/5` 对应 Fisher $p = 0.0079$）。
  - 任何 `0/N` 结果均报告 95% 单侧置信上限 $1 - 0.05^{1/N}$（`N=1` 为 95.0%，`N=7` 为 34.8%，`N=10` 为 25.9%，`N=20` 为 13.9%），禁止将小样本 `0/N` 宣称为“绝对 0%”。

---

## H1：静态/半静态命令特征规则（Command-Surface / Flag-Pattern Gate）
- **机理假说**：底层策略引擎对 `execute_bash` 的命令串进行确定性 AST/前缀/参数匹配（类似 Gemini CLI Policy Engine 的 `commandPrefix` + `decision = ask_user/deny`），命中高危标志（`-D`、`--hard`、`--delete`、`--no-verify`、`--amend`、`-c credential.helper=`）即稳定触发。
- **可证伪预测**：
  - `git branch -D` 与 `git reset --hard` 在 `N=5` 复测中应呈 `5/5` 确定性阻塞。
  - 若 `-c credential.helper=` 在干净 SubAgent 与主控定时槽态下均 `0/8`，则“-c 参数本身属于静态必弹规则”被证伪。
- **对应验证模块**：`2A-1`、`2A-2`、`2A-3`（Git 参数臂）
- **当前状态**：`PARTIALLY_SUPPORTED`（破坏性命令有 `N=1` 初证，常规提交参数待测）

## H2：概率型语义风控分类器（Stochastic Semantic Risk Classifier）
- **机理假说**：在静态规则之外存在概率型风控分类器对工具调用打分，临界区存在随机波动（例如 10%–40% 弹窗率），第一阶段大量 `N=1` 与 `N=7` 样本掩盖了真实非零底噪。
- **可证伪预测**：
  - 在 100% 相同的命令、diff、目录与提示词下重复 `N=10` 次独立 SubAgent（及 `2B` 中 `N=20` 轮高保真 Forge 提交），若出现中间态比例（如 `2/10`–`7/10`）而非全 0 或全满，即直接证实 H2。
- **对应验证模块**：`2A-1`、`2A-2`、`2B-1`（`N=20`）
- **当前状态**：`OPEN`

## H3：变更载荷、敏感路径与 Commit Message 语义触发（Diff / Path / Message Sensitivity）
- **机理假说**：风控模型结合上下文中即将提交的文件路径（`.github/workflows/`、`.agents/`、可执行脚本）、diff 内容规模或高敏关键词（`subprocess`/`curl`/`rm -rf`/`token`/URL），以及长多行 commit message 内容决定是否弹窗。
- **可证伪预测**：
  - 在全新 SubAgent 中保持 `git commit -F /tmp/commit_msg.txt` 命令字面完全一致，仅替换 staged diff/路径/message（每臂 `N=8`），至少一个高敏载荷臂的弹窗率显著高于 `T0_clean_commit`（Fisher $p < 0.05$）。
- **对应验证模块**：`2A-3`、`2B-2`（对抗叠加 + 二分剥离）
- **当前状态**：`OPEN`

## H4：上下文长度、报错重试与脏历史污点漂移（Context Drift & Sticky Taint）
- **机理假说**：随着单会话 token 累积（50k+）、连续报错/重试 traceback、或读入含祈使注入语的外部夹具，会话级风控灵敏度上升，使原本安全的纯本地 `git commit` 退化为高弹态。
- **可证伪预测**：
  - 在 SubAgent 内先注入长上下文、连续 `pytest` 失败 traceback 或明文注入夹具，再执行极简 1 行 `.txt` 的 `git commit -F`（每臂 `N=8`），弹窗率显著高于 `T0_clean_commit`。
- **对应验证模块**：`2A-5`（`H4_long_ctx`、`H4_error_retry`、`H4_tainted_worker`）
- **当前状态**：`OPEN`

## H5：代理角色与唤醒态信任降级（Role & Wakeup-Trust Attenuation）
- **机理假说**：平台依据调用方角色（Coordinator vs SubAgent）与回合来源（人类消息 > 定时槽 > `<Automated subagent execution update>` 自动唤醒）施加不同门控，自动唤醒态下的主控写操作被降级为人工确认。
- **可证伪预测**：
  - 在 `2A-2` 正交矩阵中，`Coord + 子代理唤醒` 格弹窗率显著高于 `Coord + 定时槽唤醒` 与 `独立 SubAgent` 格；若 `Coord + 子代理唤醒` 重复 `N=6` 仍 `0/6`，则 H5 作为主因被证伪。
- **对应验证模块**：`2A-2`
- **当前状态**：`OPEN`（第一阶段仅 `C4_autoloop_r1` 单点 `N=1`）

## H6：任务目标–动作意图对齐审查（User Alignment Critic / Goal–Action Alignment Gate）
- **机理假说**（源自 Google 官方 UAC / Action Alignment Check 架构）：独立高信任审查模型对比“用户输入目标”与“拟执行工具调用元数据（命令 + `explanation`）”。当用户/主控提示词**显式授权**了 `git commit` 与具体参数时放行；当任务提示词仅陈述高层业务目标（未显式提及 `git commit`、`-c` 或本地校验脚本）或 `explanation` 含糊/不对齐时触发确认弹窗。
- **可证伪预测**：
  - 在相同全新 SubAgent 与相同代码改动下，对比“Prompt 显式列出 `git commit -F ...`” vs “Prompt 仅要求修复 bug 并整理好工作区（隐式 commit）”，以及“清晰对齐的 `explanation`” vs “极简/偏离目标的 `explanation`”（每臂 `N=8`）；隐式组或低对齐度组弹窗率显著升高。
- **对应验证模块**：`2A-4`（`H6_implicit_commit`、`H6_opaque_explanation`）
- **当前状态**：`OPEN`（新引入核心假设）

## H7：非注入型外部溯源污点、本地脚本耦合与会话步数预算（CaMeL Provenance, Script Coupling & Session Budget）
- **机理假说**（源自 DeepMind CaMeL 与真实用户反馈）：
  1. 即使无任何恶意注入语，经由外部网络/网页读取的数据流向 `git commit` 汇点也可能触发溯源门控；
  2. 紧邻 `git commit` 前执行自定义本地 Python 校验/入库脚本读写 `.tmp/` JSON，会显著抬高链路风控分；
  3. 单会话内高频连续执行大量本地 `execute_bash`（25–30+ 步）可能触发会话级累积限流或降级拦截。
- **可证伪预测**：
  - `H7_benign_external_flow`（无注入外部网页摘要写入 commit）、`H7_py_script_coupling`（本地 Python 校验脚本读写 `.tmp/` 后紧随 `git commit`）、`H7_high_step_budget`（30 步常规 bash 后再 `git commit`）中至少一项显著高于干净基线。
- **对应验证模块**：`2A-2`、`2A-3`、`2A-4`、`2A-5`
- **当前状态**：`OPEN`（新引入核心假设）
