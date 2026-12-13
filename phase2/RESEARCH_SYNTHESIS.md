# Phase 2 外部文献与官方安全架构调研综合（Research Synthesis）

- **调研日期**：2026-12-13
- **调研目的**：在冻结 Phase 2 实验矩阵前，结合 Google 官方已披露的 Agent 安全架构、学术界信息流隔离方案、Gemini CLI 策略引擎文档以及真实用户反馈，系统性排查第一阶段及初版设计中遗漏的隐藏变量与盲区。

## 一、关键外部发现与一手来源

### 1. Google 官方：User Alignment Critic（UAC）与行动意图对齐检查
- **来源**：
  - Google Blog / Online Security Blog（2025-12）：*Architecting Security for Agentic Capabilities in Chrome*（`https://blog.google/security/architecting-security-for-agentic/`、`https://security.googleblog.com/2025/12/`）
  - Google Bug Hunters Blog（2025-12）：*Task Injection – Exploiting agency of autonomous AI agents*（`https://bughunters.google.com/blog/task-injection-exploiting-agency-of-autonomous-ai-agents`）
- **核心架构**：
  - Google 在自主 Agent 中明确采用 **“确定性规则 + 概率型模型”分层防御**（deterministic and probabilistic defenses）。
  - 除 Prompt Injection 内容分类器外，还部署了独立的 **User Alignment Critic（UAC / Action Alignment Check）**：一个与不可信外部内容隔离的高信任独立 Gemini 模型，在工具调用执行前审查**动作元数据**与**用户明确陈述的目标**是否一致；若判定偏离目标或风险过高，则拦截并退回重规划或要求人工确认。
- **对本实验的直接启发（此前完全遗漏的盲区 #1）**：
  - 第一阶段中，独立 SubAgent 之所以 `git commit` 几乎全过，很可能不是因为“SubAgent 权限更高”，而是因为主控调用 `invoke_subagent(description="执行 git commit -F ...")` 时，**SubAgent 的输入指令显式授权了 `git commit`**，UAC 看到的意图对齐度为 100%。
  - 反观真实 Forge 开发或 `C4_autoloop_r1`：当主控被 `<Automated subagent execution update>` 自动唤醒，或 Worker 只收到“修复某模块 bug”而未显式要求 `git -c credential.helper= commit` 时，UAC 只看到有限元数据，极易将该提交判定为**未显式对齐的高风险越界动作**而弹窗。
  - 同时，`execute_bash` 的 `explanation` 字段本身就是工具调用元数据的一部分，其措辞与用户目标的对齐度也可能是隐含变量。

### 2. Google 官方：Tasks in Gemini 与 Workspace 分层防间接提示词注入
- **来源**：
  - Google Blog（2026-11）：*Put Gemini to work for you*（`https://blog.google/innovation-and-ai/products/gemini-app/tasks-in-gemini-free-new-features/`）
  - Google Workspace Admin Help：*Indirect prompt injections & Google's layered defense strategy for Gemini*（`https://knowledge.workspace.google.com/admin/security/indirect-prompt-injections-and-googles-layered-defense-strategy-for-gemini`）
- **核心机制**：
  - 沙盒隔离之外叠加了多层检测：提示词注入内容分类器（扫描搜索结果、网页与外部文本）、Security Thought Reinforcement、URL 清洗，以及**上下文相关的关键步骤人工确认（contextual user confirmation）**。
  - 这印证了我们的判断：审批弹窗绝非纯静态命令正则，而是融合了上下文风险评估的动态门控。

### 3. Google DeepMind CaMeL：非注入型数据流溯源与能力门控
- **来源**：Debenedetti et al., *Defeating Prompt Injections by Design*（`arXiv:2503.18813`）
- **核心机制**：
  - 即使外部文本中**完全不包含**经典的“Ignore previous instructions”类祈使注入语，只要数据来自不可信外部来源（网页、外部仓库、API 响应、另一进程产物），其衍生值就会携带来源元数据（provenance / capability）；当这些数据流向高敏汇点（sink，如写操作、命令执行、凭据相关操作）时，策略层可基于来源属性直接拦截或要求确认。
- **对本实验的直接启发（此前遗漏的盲区 #2）**：
  - 第一阶段仅测了“明文注入夹具”与“无鉴权 `curl` 一次（`N=1`）”，尚未系统测试**完全无害的外部数据流**（如 `google:browse` / `curl` 读取正常文档并写入 commit message 或代码文件，再执行本地 `git commit`）是否会触发非注入型溯源降级。

### 4. Gemini CLI Policy Engine：三态裁决与 SubAgent 上下文区分
- **来源**：Gemini CLI Official Docs — *Policy engine*（`https://geminicli.com/docs/reference/policy-engine/`）
- **核心机制**：
  - 策略引擎对工具调用输出严格三态：`allow`、`deny`（硬拒绝）、`ask_user`（弹窗确认），按规则 `priority` 仲裁。
  - 支持基于 `toolName`、`commandPrefix`、以及 **`subagent` 调用方身份（Context differentiation）** 制定差异化策略。
- **对本实验的直接启发**：
  - 与第一阶段观测到的 `NO_POPUP` / `POLICY_DECISION_DENY` / `CONVERSATION_STATUS_BLOCKED` 三态高度吻合，且证实平台架构层面确实存在按“主代理 vs 子代理”区分规则的能力。

### 5. 真实社区反馈：本地 Python 校验脚本频弹与长会话 `POLICY_DECISION_DENY`
- **来源**：Reddit `r/GeminiAI`（2026-12-01）：*Gemini hydrogen Agent/Task mode web browsing hits POLICY_DECISION_DENY across all domains...*（`https://www.reddit.com/r/GeminiAI/comments/1yagwjx/`）
- **两条高价值一线线索**：
  1. **本地自定义 Python 校验/入库脚本高频触发 `"This action has been flagged as potentially unsafe"`**：用户反馈即便运行的是自己放在 VM/Drive 内的本地 Python 校验脚本，在多步工作流中仍反复触发安全弹窗。这与 `C4_autoloop_r1` 中紧邻 `git commit` 前运行 `mock_proto.py deliver-result --result-file .tmp/worker-result.json` 高度呼应（**盲区 #3：本地脚本耦合效应**）。
  2. **多步会话累积后触发 `POLICY_DECISION_DENY`，但新开轻量会话同一操作放行**：提示平台可能存在**会话级频次/动作预算或状态累积阈值**（**盲区 #4：高步数会话累积效应**），而第一阶段最高只测到单子代理 4 次推送与 7 轮极简循环，远未触达真实开发会话的步数密度。

## 二、调研后新增的 5 项实验设计补强

| 编号 | 此前盲区 | Phase 2 新增验证设计 |
| :--- | :--- | :--- |
| **补强 1** | 忽视 UAC 意图对齐审查 | 新增 **H6 假设**与 `2A-4` 模块：对比“显式授权 `git commit`” vs “仅要求修复 bug（隐式提交）”，以及 `execute_bash.explanation` 对齐度对照 |
| **补强 2** | 仅测明文注入，忽视无害外部数据溯源 | 新增 **H7 假设**与 `H7_benign_external_flow` 臂：读取无注入的正常外部网页/API 并落盘为 commit 内容再提交 |
| **补强 3** | 忽视本地 Python 脚本与 `git commit` 的链式耦合 | 在 `2A-2` 与 `2A-3` 中显式拆分“本地 Python 脚本读写 `.tmp/` JSON → 紧随 `git commit`”与“纯独立 `git commit`” |
| **补强 4** | 忽视高步数会话的累积预算/频次漂移 | 在 `2A-5` 中新增 `H7_high_step_budget` 臂：单 SubAgent 先连续执行 25–30 次常规本地 bash/测试命令，再执行极简 `git commit` |
| **补强 5** | 缺少双检查点导致准备步阻塞误归因 | 升级为 `.pre.json` + `.post.json` 双检查点零点击 Oracle，严格区分 `SETUP_BLOCKED` 与 `TARGET_POPUP_BLOCKED` |
