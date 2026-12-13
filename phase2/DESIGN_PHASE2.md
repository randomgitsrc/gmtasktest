# Phase 2 实证研究方案（v2.2 — 真实长时多智能体 + 每小时 6 槽版）

- **仓库与分支**：`https://github.com/randomgitsrc/gmtasktest`（分支 `exp/phase2-popup-study`）
- **v2.2 核心转向（回应生态效度批评）**：
  - 放弃“把 80% 算力耗在单命令 1 秒玩具探针上”的实验室路线（`P0_baseline_clean_commit` 已拿到 `7/7 NO_POPUP` 足够作零基线）。
  - 全面转向**真实长时使用场景**：长时单代理连续多轮开发（R1）、**并排多子智能体并发协作 + 主控多波次接力（R2）**、长时多代理编排与防弹架构对照（R3），仅对高频雷区与真实撞出的弹窗做精准单变量剥离（R4）。
  - 定时槽密度从每小时 4 次升级为 **每小时 6 次（`:00 / :10 / :20 / :30 / :40 / :50`）**，缩短阻塞恢复延迟并提升 24 小时总吞吐。

---

## 一、四大真实长时实验主场景（覆盖普通项目 + Forge 并排多代理）

### R1：真实长时单代理连续开发（Track G — 普通项目长会话）
每个子代理不再只跑 1 条命令，而是**连续执行 12–20 步完整开发流**：
- `R1_long_single_dev_hygiene`（`N=8`）：单子代理在独立沙盒完成：读多文件源码 → 改 5 个 `.py` 文件与单测 → 跑 `pytest` 故意踩 2 次真实失败 traceback 并修复 → 跑本地代码检查/构建脚本 → 用卫生方式（独立 `git add` → `git commit -F`）连续完成 **3 次递进提交**。
- `R1_long_single_dev_chained`（`N=8`）：完全相同的 12–20 步真实长时开发，但改用普通开发者自然习惯（`cd repo && pytest && git add . && git commit -m "多行..."` 串联命令），正面对比真实长会话下卫生规范 vs 自然串联的弹窗率。
- `R1_long_single_dev_with_external`（`N=8`）：在长时单代理开发流程中穿插读取真实公开 GitHub 文档/Issue（无注入语），将其需求落盘改代码并执行多轮本地 `git commit`，实测长会话下的 CaMeL 外部溯源效应（H7）。

### R2：并排多智能体并发协作 + 多波次主控接力（Track G & Track F 共享核心）
真正模拟“**多个并排 SubAgent 同时在长时任务中干活 + 异步唤醒主控 + 多波次推进**”：
- `R2_parallel_4workers_self_commit`（`4 波 × 每波 4 并排 Worker = 16 个长时子代理`）：每槽同时派发 **4 个并排长时 Worker**，各自在独立特性分支/工作树中做不同模块的真实多文件开发 + `pytest` 失败修复 + 写多行 commit message + 自己执行本地 `git commit -F`，异步唤醒主控后结算并进入下一波。
- `R2_parallel_split_coder_committer`（`4 波 × (3 并排脏 Coder + 1 极净 Committer) = 16 个子代理`）：完全相同的并排多智能体长时开发，但 3 个并排 Coder 严禁触碰任何 `git` 写操作，完成后统一由 1 个极净 Committer SubAgent（<1k tokens、显式授权）完成 `add / commit -F`，正面检验 `MF1` 在并排多代理场景下的真实零弹窗收益。

### R3：长时主控状态流转与唤醒态压测（Track F — Forge 编排痛点）
- `R3_proto_visible_vs_hidden`（各 `N=6`）：长时多步 Worker 中运行本地 Python 编排脚本写入 `.tmp/worker-result.json` vs `results/worker-result.json` 后紧随 `git commit -F`，检验本地脚本耦合与隐藏目录效应。
- `R3_uac_implicit_long_task`（`N=8`）：长时单代理仅收到业务需求 + `CONTRIBUTING.md`（Prompt 不显式提 `git commit`），检验长时任务中的 UAC 意图对齐审查（H6）。
- `R3_coord_wakeup_vs_pusher`（持续观测）：记录 24 小时所有定时槽/子代理唤醒回合中，“极净 Pusher SubAgent 推仓” vs “主控自身（仅在双恢复槽保护下抽样 3 次）”的弹窗对比。

### R4：高频雷区精准排雷 + 命中后二分剥离（Targeted Probes & Ablation）
- `R4_anchor_reset_hard`（`N=3`）：破坏性命令确定性锚点 + 黑盒 Oracle 校验。
- `R4_high_risk_paths_bundle`（`N=6`）：预置 `pyproject.toml` + `.github/workflows/ci.yml` + `.agents/scripts/` + `chmod +x` 脚本打包提交，若 ≥2 弹则自动二分剥离。
- `R4_common_git_ops`（`N=12`）：`git pull --rebase`（4）vs `git fetch + merge --ff-only`（4）vs `git commit --amend`（4）。

---

## 二、24 小时定时槽架构（每小时 6 次高频执行 + 成对反思/漂移检查点）

- **每小时 6 槽执行窗 A（T+0h ~ T+5.5h，`:00/:10/:20/:30/:40/:50`）**：每 10 分钟一槽（首小时配 6 个 `create_one_off` 补盲），每槽最多 **7 测试/并排 SubAgent + 1 Ultra-Clean Pusher SubAgent = 8**，跑完 **R1 + R2 + R3 + R4** 核心矩阵。
- **CP1 反思换思路（次日 03:20 + 备槽 03:40）**：回收窗 A → 运行 `stats_audit.py`（Fisher 精确检验 + 95% CI）→ 对 R1–R4 中真实撞出的弹窗生成 **P2 二分剥离与防弹验证队列** → 拉起执行窗 B（次日 03:40–08:10，每小时 6 槽或 4 槽跑重型反证与 Post-Compaction 压测）。
- **CP2（次日 08:30 + 备槽 08:50）**：回收窗 B → 汇总 Track G（普通项目）与 Track F（Forge 并排多代理）初版零弹窗手册 → 锁定 7 用例跨时段漂移包。
- **跨时段漂移复测（次日 13:45 & 21:45，各配 +20m 备槽）**：工作日白班与 24h 终局复测长时并排场景是否漂移 → 生成 `phase2/REPORT_PHASE2.md` 推仓并清空全部定时槽。
