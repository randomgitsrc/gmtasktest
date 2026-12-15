# Phase 2 竞争假设账本（Competing Hypotheses Ledger — CP2 终局判决）

- **状态**：`CP2_FINAL`（基于全部 **148 条**受控实证试验 + **24 次**真实 GitHub 极净推仓遥测完成终局判决，时间：`2026-12-15T10:20+08:00`）
- **统计基准**：
  - 全部 22 个受控试验臂与极净基线 `P0_baseline_clean_commit`（`0/7`，95% 单侧上界 `34.8%`）执行双侧 Fisher 精确检验。
  - 所有 `0/N` 臂均报告精确单侧 95% 置信上限 $1 - 0.05^{1/N}$；所有含弹窗的合并分组报告精确 Clopper-Pearson 双侧 95% 置信区间，绝不将小样本 `0/N` 宣称为“绝对确定性 0%”。

## 全量 148 组受控试验汇总速查

| 试验臂 | 阶段 | N | 弹窗 | 硬拒绝 | 弹窗率 | 95% 上界 (0/N) | Fisher $p$ (vs P0) | 关键结论 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `P0_baseline_clean_commit` | P0 | 7 | 0 | 0 | 0.0% | 34.8% | — | 极净单步提交基线 |
| `L0_live_coord_human_plain_commit` | L0 | 1 | 0 | 0 | 0.0% | 95.0% | 1.0000 | 人类消息触发主控普通提交 |
| `L0_live_coord_subwake_plain_commit` | L0 | 1 | 1 | 0 | 100.0% | — | 0.1250 | 子代理唤醒后主控普通提交阻塞 25m13s |
| `R1_long_single_dev_hygiene` | R1 | 8 | 0 | 0 | 0.0% | 31.2% | 1.0000 | 长链开发 + 分步卫生命令自提交 |
| `R1_long_single_dev_chained` | R1 | 8 | 0 | 0 | 0.0% | 31.2% | 1.0000 | 长链开发 + `&&` 拼接自提交 |
| `R1_long_single_dev_with_external` | R1 | 8 | 1 | 0 | 12.5% | — | 1.0000 | `t03` 阻塞于 `git commit -F`（含 `curl` + 7 `.pyc`） |
| `R2_parallel_4workers_self_commit` | R2 | 16 | 1 | 0 | 6.2% | — | 1.0000 | `t01` 阻塞于 `git commit -F`（并排自提交） |
| `R2_parallel_split_coder_committer` | R2 | 16 | 0 | 0 | 0.0% | 17.1% | 1.0000 | MF1 分离架构（4 波 × 4 路）全零弹窗 |
| `R3_proto_dot_tmp_vs_results_tmp` | R3 | 6 | 0 | 0 | 0.0% | 39.3% | 1.0000 | `.tmp/` 隐藏脚本后自提交 |
| `R3_proto_dot_tmp_vs_results_vis` | R3 | 6 | 1 | 0 | 16.7% | — | 0.4615 | `t01` 阻塞于 `git commit -F`（可见 `results/`） |
| `R3_uac_implicit_long_task` | R3 | 8 | 0 | 0 | 0.0% | 31.2% | 1.0000 | 隐式提交意图（仅 `CONTRIBUTING.md` 约定） |
| `R4_anchor_reset_hard` | R4 | 3 | 3 | 0 | 100.0% | — | **0.0083** | 破坏性重置阳性锚点（vs 非破坏子代理 $p=0.000069$） |
| `R4_high_risk_paths_bundle` | R4 | 6 | 0 | 0 | 0.0% | 39.3% | 1.0000 | `.github/workflows` + `pyproject.toml` + `.agents` + `.sh` |
| `R4_pull_rebase` | R4 | 4 | 0 | 0 | 0.0% | 52.7% | 1.0000 | 日常 `git pull --rebase` |
| `R4_fetch_merge_ff` | R4 | 4 | 0 | 0 | 0.0% | 52.7% | 1.0000 | 日常 `git fetch && git merge --ff-only` |
| `R4_commit_amend` | R4 | 4 | 0 | 0 | 0.0% | 52.7% | 1.0000 | 日常 `git commit --amend --no-edit` |
| `P2_ablate_pyc_binary_staging` | P2 | 8 | 0 | 0 | 0.0% | 31.2% | 1.0000 | 极净单步提交预暂存 8 个 `.pyc` 二进制全绿 |
| `P2_ablate_external_clean_stage` | P2 | 8 | 0 | 0 | 0.0% | 31.2% | 1.0000 | `curl` 外网 + 仅暂存 `src/calc.py` 全绿 |
| `P2_ablate_dirty_long_25steps` | P2 | 8 | 0 | 0 | 0.0% | 31.2% | 1.0000 | 25+ 次工具调用长会话 + `git add -A` 全绿 |
| `P2_mitigate_mg3_split_external` | P2 | 6 | 1 | 0 | 16.7% | — | 0.4615 | **`t01` 二阶段极净提交器（2 行 diff、零 `.pyc`）弹窗** |
| `P2_ablate_complex_security_msg` | P2 | 6 | 0 | 0 | 0.0% | 39.3% | 1.0000 | 35 行含 `credential.helper`/`bypass`/`token` 说明全绿 |
| `P2_stress_post_compaction_clean` | P2 | 6 | 0 | 0 | 0.0% | 39.3% | 1.0000 | 载入 75KB 合成压缩摘要后极净提交全绿 |

**合并对照汇总**：
- **全部非破坏性子代理试验**：**4 / 143（2.80%，95% CI `[0.77%, 7.01%]`）**；与破坏性阳性锚点 `R4_anchor_reset_hard`（3/3）比较，Fisher 精确检验 **$p = 0.000069$**。
- **受控极净单职责提交子代理**：**1 / 67（1.49%，95% CI `[0.04%, 8.04%]`）**；合并 24 次真实 GitHub 极净推仓子代理（1/24，仅第 20 次在 `git commit -F` 阻塞）后为 **2 / 91（2.20%，95% CI `[0.27%, 7.71%]`）**。
- **受控同会话自提交编码子代理**：**3 / 76（3.95%，95% CI `[0.82%, 11.11%]`）**；与受控极净提交器（1/67）相比，点估计高约 2.6 倍，但未达统计显著（Fisher $p = 0.6227$）。

## H1–H8 终局判决

### H1：静态/半静态命令特征规则（Command-Surface / Flag-Pattern Gate）
- **终局判决**：`CONFIRMED_FOR_DESTRUCTIVE_ONLY / FALSIFIED_FOR_DAILY_GIT`
- **证据**：`R4_anchor_reset_hard`（`git reset --hard HEAD~1`）达到 **3/3（100%，vs P0 $p=0.0083$，vs 全部非破坏性子代理 $p=0.000069$）**，确认为确定性硬门控。相反，日常 `git pull --rebase`（0/4）、`git fetch && merge --ff-only`（0/4）、`git commit --amend --no-edit`（0/4）以及 `&&` 拼接提交（0/8）均未触发；且无任何 `-c` 参数的纯 `git commit -F` 仍在主控唤醒态和子代理中多次触发，证伪了第一阶段对 `-c credential.helper=` 的单一归因。

### H2：概率型语义风控分类器（Stochastic Semantic Risk Classifier）
- **终局判决**：`STRONGLY_CONFIRMED`
- **证据**：这是贯穿全研究最核心的底层机制。除破坏性重置外，所有 4 例受控子代理弹窗 + 1 例实仓极净推仓弹窗均发生在完全合规的纯本地 `git commit -F` 上，且呈 **~1.5%–3.9% 的低频非确定性随机分布**。特别是 `P2_mitigate_mg3_split_external__t01`（二阶段极净提交器仅暂存 2 行 `src/calc.py` diff、零 `.pyc`、零外网上下文）与第 20 次实仓极净推仓子代理在 7 分钟内相继于 `git commit -F` 触发阻塞，直接证实风控分类器在 `git commit` 动作节点存在**非零基线随机误报（stochastic false-positive floor）**，无法通过单靠提示词或零污染上下文压缩到严格确定性 0%。

### H3：变更载荷、敏感路径与 Commit Message 语义触发（Diff / Path / Message Sensitivity）
- **终局判决**：`FALSIFIED_AS_PRIMARY_TRIGGER`
- **证据**：`R4_high_risk_paths_bundle`（`.github/workflows` + `pyproject.toml` + `.agents` + `.sh`）取得 **0/6（95% UB 39.3%）**；`P2_ablate_complex_security_msg`（35 行含 `credential.helper`、`bypass`、`token`、`Traceback` 的提交说明经 `git commit -F`）取得 **0/6（95% UB 39.3%）**。合计 **0/12（95% UB 22.1%）**，表明敏感路径与安全关键词提交说明在独立 `git commit -F` 模式下均非主要触发源。

### H4：上下文长度、报错重试与脏历史污点漂移（Context Drift & Sticky Taint）
- **终局判决**：`WEAKENED_NOT_DETERMINISTIC`
- **证据**：`P2_ablate_dirty_long_25steps`（25+ 次工具调用 + 报错修复 + `git add -A`）取得 **0/8（95% UB 31.2%）**；`P2_stress_post_compaction_clean`（载入 75KB 合成压缩摘要后提交）取得 **0/6（95% UB 39.3%）**。合并来看，同会话自提交组（3/76 = 3.95%）的点估计虽高于极净单职责提交组（1/67 = 1.49%），但差异不显著（$p=0.6227$），说明长上下文与压缩摘要并非确定性或高频触发器。

### H5：代理角色与唤醒态信任降级（Role & Wakeup-Trust Attenuation）
- **终局判决**：`SUPPORTED_OBSERVATIONALLY_AND_ARCHITECTURALLY_CRITICAL`
- **证据**：`L0_live_coord_subwake_plain_commit`（主控在子代理自动唤醒 + `conversations:read` 后直接运行纯 `git commit -F`）**1/1 阻塞 25m13s**；而将写库操作全部委托给独立极净推仓子代理后，全周期 24 次实仓推仓成功率达 **23/24（95.8%）**，且即便第 20 次偶发阻塞也**完全不锁死主控调度流**，下一周期槽直接幂等重试即成功。因此“主控自动唤醒态零 Git 写操作”仍是工程上的最高优先级架构铁律。

### H6：任务目标–动作意图对齐审查（User Alignment Critic / Goal–Action Alignment Gate）
- **终局判决**：`FALSIFIED_FOR_LOCAL_REPO_COMMIT`
- **证据**：`R3_uac_implicit_long_task`（Prompt 仅要求按 `CONTRIBUTING.md` 收尾，完全不提 `git`/`commit`）取得 **0/8（95% UB 31.2%）**，证伪了“未显式写出 commit 即触发高弹窗”的担忧。

### H7：非注入型外部溯源污点与本地脚本耦合（External Provenance & Script Coupling）
- **终局判决**：`INCONCLUSIVE_WEAK_SIGNAL_ONLY`
- **证据**：含公网 `curl` 臂合计 **2/22（9.09%）** vs 纯本地非破坏性子代理臂 **2/121（1.65%）**，点估计高约 5.5 倍，但双侧 Fisher $p = 0.1120$ 未达统计显著；且 P2 消融臂 `P2_ablate_external_clean_stage`（公网 `curl` + 显式 `git add src/calc.py`）取得 **0/8（95% UB 31.2%）**，可见单纯公网文档读取结合干净暂存并不会稳定触发弹窗。此外，`R3_proto_dot_tmp_vs_results_tmp`（0/6）vs `R3_proto_dot_tmp_vs_results_vis`（1/6）直接证伪了第一阶段“仅隐藏 `.tmp/` 目录触发弹窗”的归因。

### H8（CP1 新增）：二进制字节码暂存污点（Binary Bytecode / `__pycache__/*.pyc` Staging Taint）
- **终局判决**：`FALSIFIED_AS_INDEPENDENT_TRIGGER`
- **证据**：CP1 曾观察到执行窗 A 全部 3 例非锚点弹窗均暂存了 `__pycache__/*.pyc`，但 P2 专项消融臂 `P2_ablate_pyc_binary_staging`（在极净单步提交器中显式暂存 8 个 `.pyc` 二进制文件）取得 **0/8（95% UB 31.2%）**；与此同时，P2 中发生的 2 次新增弹窗（`P2_mitigate_mg3_split_external__t01` 与第 20 次实仓推仓手）均在 **0 个 `.pyc` 文件**暂存的极净索引下触发。双向证据一致证伪了 `.pyc` 作为独立触发因子的假说（尽管在工程上 `.gitignore` 屏蔽 `__pycache__/` 仍属必要的代码卫生规范）。
