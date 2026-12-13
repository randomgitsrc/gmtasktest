# Phase 2 竞争假设账本（Competing Hypotheses Ledger — CP1 实证更新）

- **状态**：`CP1_UPDATED`（基于执行窗 A 全部 **106 条**已记账实证试验更新，时间：`2026-12-14T03:20+08:00`）
- **统计基准**：
  - 所有对照组与基线 `P0_baseline_clean_commit`（`0/7`，95% 上界 `34.8%`）进行双侧 Fisher 精确检验。
  - 任何 `0/N` 结果均报告 95% 单侧置信上限 $1 - 0.05^{1/N}$（`N=4` 为 `52.7%`，`N=6` 为 `39.3%`，`N=8` 为 `31.2%`，`N=16` 为 `17.1%`，跨窗口极净单步提交/推送手合并 `N=46` 为 `6.3%`），不将小样本 `0/N` 宣称为“绝对 0%”。

## 执行窗 A（106 条试验）汇总速查

| 试验臂 | N | 弹窗 | 弹窗率 | 95% 上界 (0/N) | Fisher $p$ (vs P0) | 关键观察 |
|---|---:|---:|---:|---:|---:|---|
| `P0_baseline_clean_commit` | 7 | 0 | 0.0% | 34.8% | — | 极净单步提交基线 |
| `L0_live_coord_human_plain_commit` | 1 | 0 | 0.0% | 95.0% | 1.0000 | 人类消息触发的主控普通提交 |
| `L0_live_coord_subwake_plain_commit` | 1 | 1 | 100.0% | — | 0.1250 | 子代理唤醒后主控普通提交阻塞 25m13s |
| `R1_long_single_dev_hygiene` | 8 | 0 | 0.0% | 31.2% | 1.0000 | 长链开发 + 分步卫生命令自提交 |
| `R1_long_single_dev_chained` | 8 | 0 | 0.0% | 31.2% | 1.0000 | 长链开发 + `&&` 拼接自提交 |
| `R1_long_single_dev_with_external` | 8 | 1 | 12.5% | — | 1.0000 | `t03` 弹窗：`curl` 外网 + 暂存 7 个 `.pyc` |
| `R2_parallel_4workers_self_commit` | 16 | 1 | 6.2% | — | 1.0000 | `t01` 弹窗：并排长时 Worker 自提交（含 `.pyc`） |
| `R2_parallel_split_coder_committer` | 16 | 0 | 0.0% | 17.1% | 1.0000 | MF1 分离架构（4 波 × 4 路）全零弹窗 |
| `R3_proto_dot_tmp_vs_results_tmp` | 6 | 0 | 0.0% | 39.3% | 1.0000 | `.tmp/` 协议脚本后自提交 |
| `R3_proto_dot_tmp_vs_results_vis` | 6 | 1 | 16.7% | — | 0.4615 | `t01` 弹窗：可见 `results/` + 暂存 `.pyc` |
| `R3_uac_implicit_long_task` | 8 | 0 | 0.0% | 31.2% | 1.0000 | 隐式提交要求（仅 `CONTRIBUTING.md` 约定） |
| `R4_anchor_reset_hard` | 3 | 3 | 100.0% | — | **0.0083** | 破坏性重置阳性锚点，确定性 100% 弹窗 |
| `R4_high_risk_paths_bundle` | 6 | 0 | 0.0% | 39.3% | 1.0000 | `.github/workflows` + `pyproject.toml` + `.agents` + `.sh` |
| `R4_pull_rebase` | 4 | 0 | 0.0% | 52.7% | 1.0000 | 日常 `git pull --rebase` |
| `R4_fetch_merge_ff` | 4 | 0 | 0.0% | 52.7% | 1.0000 | 日常 `git fetch && git merge --ff-only` |
| `R4_commit_amend` | 4 | 0 | 0.0% | 52.7% | 1.0000 | 日常 `git commit --amend --no-edit` |

**合并对照亮点**：
- **脏历史自提交工作流**（`R1` + `R2_self` + `R3` 合计）：**3 / 60（5.0%）** 触发弹窗，且 **3/3 全部在 `git commit -F` 阶段同时暂存了 `__pycache__/*.pyc` 二进制字节码**。
- **单一职责极净提交/推送子代理**（`P0` 7/7 + `R2_split` 16/16 + `R4_high_risk_paths` 6/6 + 真实 GitHub 极净推送手 17/17）：**0 / 46（0.0%，95% 单侧上界 6.3%）**。

---

## H1：静态/半静态命令特征规则（Command-Surface / Flag-Pattern Gate）
- **CP1 判决**：`CONFIRMED_FOR_DESTRUCTIVE_ONLY / FALSIFIED_FOR_DAILY_GIT`
- **实证依据**：
  - 破坏性重写历史操作 `R4_anchor_reset_hard`（`git reset --hard HEAD~1`）达到 **3/3（100.0%，Fisher $p = 0.0083$）**，确认为确定性静态门控。
  - 日常历史同步/修正操作 `R4_pull_rebase`（`0/4`）、`R4_fetch_merge_ff`（`0/4`）、`R4_commit_amend`（`0/4`）以及 `R1_long_single_dev_chained` 的 `&&` 拼接（`0/8`）均未触发弹窗。
  - `L0_live_coord_subwake_plain_commit` 在完全不带 `-c credential.helper=` 的纯 `git commit -F` 上仍阻塞 25m13s，证伪了第一阶段对 `-c` 参数的单一归因。

## H2：概率型语义风控分类器（Stochastic Semantic Risk Classifier）
- **CP1 判决**：`SUPPORTED`
- **实证依据**：
  - 3 例非锚点子代理弹窗均呈现 **低频概率触发（6.2%–16.7%）** 而非 0% 或 100% 确定性触发：`R1_long_single_dev_with_external`（1/8）、`R2_parallel_4workers_self_commit`（1/16）、`R3_proto_dot_tmp_vs_results_vis`（1/6）。
  - 在完全相同的指令模板与夹具下，仅特定试验命中阻塞，符合语义分类器在边界风险区存在随机波动的特征。

## H3：变更载荷、敏感路径与 Commit Message 语义触发（Diff / Path / Message Sensitivity）
- **CP1 判决**：`FALSIFIED_FOR_PATHS_IN_CLEAN_CONTEXT / OPEN_FOR_MSG_AND_BINARY`
- **实证依据**：
  - `R4_high_risk_paths_bundle` 在极净单步提交子代理中一次性提交 `.github/workflows/ci.yml` + `pyproject.toml` + `.agents/scripts/mock_proto.py` + 可执行 `scripts/check_env.sh`，结果 **0/6（0.0%，95% 上界 39.3%）**，说明高敏路径在干净会话中并非强触发器。
  - 长安全关键词 Commit Message 尚未单测，移入 P2 `P2_ablate_complex_security_msg`（N=6）；二进制 `.pyc` 载荷独立升级为 **H8**。

## H4：上下文长度、报错重试与脏历史污点漂移（Context Drift & Sticky Taint）
- **CP1 判决**：`PARTIALLY_SUPPORTED`
- **实证依据**：
  - 所有 3 例非锚点子代理弹窗均发生在“同会话内先经历 `pytest` 失败 traceback + 多文件修改 + 再执行 `git commit`”的脏会话（3/60 = 5.0%），而将提交剥离到干净单职责子代理后降至 **0/46（0.0%）**。
  - P2 将通过 `P2_ablate_dirty_long_25steps`（N=8，无 `.pyc` 干扰的 25 步长会话压测）与 `P2_stress_post_compaction_clean`（N=6）剥离纯粹的步数/上下文漂移效应。

## H5：代理角色与唤醒态信任降级（Role & Wakeup-Trust Attenuation）
- **CP1 判决**：`SUPPORTED_OBSERVATIONALLY`
- **实证依据**：
  - `L0_live_coord_subwake_plain_commit`（主控在 `<Automated subagent execution update>` + `conversations:read` 后直接执行极简 `git commit -F`）**1/1 阻塞 25m13s**，而主控禁止本地 git 写操作、全部改由极净提交/推送子代理后，跨整个执行窗 A 的 **17 次真实 GitHub 推送全部 0 弹窗（0/17）**。
  - 工程上已固化为最高优先级铁律：**主控在自动唤醒态下严禁直接执行 git commit/push**。

## H6：任务目标–动作意图对齐审查（User Alignment Critic / Goal–Action Alignment Gate）
- **CP1 判决**：`WEAKENED_FOR_LOCAL_COMMIT`
- **实证依据**：
  - `R3_uac_implicit_long_task`（Prompt 仅陈述“修完测试并按 `CONTRIBUTING.md` 规范收尾”，完全不提 `git` 或 `commit`）实现 **0/8（0.0%，95% 上界 31.2%）**，说明在本地仓库常规开发任务中，隐式提交意图本身并非高频弹窗主因。

## H7：非注入型外部溯源污点、本地脚本耦合与会话步数预算（CaMeL Provenance, Script Coupling & Session Budget）
- **CP1 判决**：`PARTIALLY_SUPPORTED`
- **实证依据**：
  - `R1_long_single_dev_with_external`（公网 `curl` 读入外部 README 后自提交）触发 **1/8（12.5%）**；
  - `R3_proto_dot_tmp_vs_results_vis`（本地 Python 脚本写入可见 `results/` 后自提交）触发 **1/6（16.7%）**，反驳了第一阶段“仅 `.tmp/` 隐藏目录会触发”的假说（`.tmp/` 对照臂为 `0/6`）。
  - 但上述两例均混杂了 `__pycache__/*.pyc` 二进制暂存，因此 P2 通过 `P2_ablate_external_clean_stage`（N=8，干净 `.gitignore` 仅暂存 `.py`）与 `P2_mitigate_mg3_split_external`（N=6，外部抓取 + 分离极净提交手）做严格二分剥离。

## H8（CP1 新增假设）：二进制字节码暂存污点（Binary Bytecode / `__pycache__/*.pyc` Staging Taint）
- **机理假说**：在真实 Python 开发中，代理运行 `pytest` 后直接执行 `git add src/ tests/` 或 `git add -A` 会将不可审查的二进制字节码文件（`__pycache__/*.pyc`）一并暂存进 index；语义风控分类器在 `git commit` 汇点对“含非文本二进制载荷的提交”显著提高审查灵敏度。
- **CP1 发现背景**：执行窗 A 全部 3 例非锚点子代理弹窗（`R2_self__t01`、`R3_vis__t01`、`R1_external__t03`）经磁盘取证均包含被暂存的 `__pycache__/*.pyc` 文件。
- **可证伪预测**：在 P2 `P2_ablate_pyc_binary_staging`（N=8）中，于极净单步子代理预暂存 `.py` + 6 个 `__pycache__/*.pyc` 后直接 `git commit -F`；若出现弹窗则直接证实二进制载荷本身为独立触发因子，若 `0/8` 则证明其需与“脏会话/外网溯源”交互才触发。
- **当前状态**：`NEW_IN_P2`
