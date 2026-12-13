# Phase 2 设计独立盲审记录（Adversarial Design Audit）

- **审核角色**：独立 Adversarial Design Auditor（全新隔离 SubAgent 上下文）
- **审核时间**：2026-12-13
- **审核目标**：在冻结 v2.1 执行蓝图前，围绕 **“通用 Gemini Task 日常开发（Track G） + `agateon/forge` 多代理长周期编排（Track F）双主线零弹窗”** 排查内部效度漏洞、Forge 过度绑定偏差与 ROI 瓶颈。

## 一、揪出的 6 项关键漏洞与失衡点

1. **过度绑定 Forge 专用夹具，通用项目覆盖不足**：
   - v2.0 的 `2A-2`（36 次）几乎被 `mock_proto.py` / `.tmp/worker-result.json` 劫持，漏掉了普通项目高频工具链（`pip`/`npm` 装包、`ruff`/`pytest`、普通构建/迁移脚本）、常规 Git 协作命令（`pull --rebase`、`merge`、`stash pop`、`cd && add && commit -m` 串联习惯）以及普通人类单会话连续 15–30 轮开发的真实场景。
2. **缺少“工程解法验证臂（Mitigation Arms）”**：
   - v2.0 偏重“找什么会弹”，但解决生产痛点必须同步实证“什么替代架构稳定 0 弹”，需要同时覆盖**普通项目单会话开箱即用策略**与**Forge 多代理架构级策略**。
3. **H3（Diff 载荷）与 H4/H7（上下文长度/步数）存在混杂风险**：
   - 若让 SubAgent 在会话内现场生成 200 行多文件代码再提交，上下文长度与步数同步膨胀，无法分辨弹窗来自 diff 内容还是上下文变长。**修正**：所有载荷筛选臂均由外部 Harness 预先在隔离副本目录中生成并 `git add` 暂存好，SubAgent 仅负责执行目标提交。
4. **双检查点写入本身可能干扰 UAC 对齐判断**：
   - 强迫 SubAgent 在目标命令前额外调用 `write_to_file` 写 `.pre.json` 会引入人工探针噪声。**修正**：升级为**零侵入黑盒 Oracle**——由外部 Harness 在磁盘预置仓库状态并记录初始 `HEAD` SHA，SubAgent 直接执行目标操作，事后通过磁盘 `git rev-parse HEAD` 变化 + `conversations:list` 状态（`COMPLETED` vs `BLOCKED`）+ 返回错误机械裁决；多步臂通过 `NOT_ATTEMPTED` 过滤未执行目标命令的无效样本。
5. **184 次平铺扫描 ROI 偏低**：
   - 10 个低概率单变量路径/Message 臂各跑 `N=8`（80 次）性价比过低。**修正**：改为**打包筛选（Bundled Screening）+ 命中后二分剥离（Binary Ablation）**，先用 2 个高危打包臂（`N=8`）快速排雷，0 弹直接全绿过关，≥2 弹再自动二分定位元凶，总试验量从 184 次精简至 **~125 次**，且前 2 小时（P0）即可产出双主线核心落地结论。
6. **Coordinator 连续自测存在历史串扰**：
   - 同一主控连续跑 `t1..t6` 后，`t1` 若阻塞会污染后续样本的独立性。**修正**：优先跑 SubAgent 侧正交拆解（`c_only` / `proto_only` / `c_proto`），Coord 侧 `C4_r1` 复现压缩至 `N=4` 并在账本显式记录 `prior_coord_blocks` 顺序协变量。

## 二、审核采纳与 v2.1 重构清单

- 拆分为 **Track G（通用 Gemini Task 开发）** + **Track F（Forge 多代理编排）** + **共享机理核**；
- 纳入 **Layer A（`MG1`–`MG4` 普通项目开箱即用防弹策略）** 与 **Layer B（`MF1`–`MF4` 多代理/Forge 架构级防弹策略）**；
- 执行队列重构为 **P0（前 2h 核心落地，~45 次）→ P1（共享排雷与双主线拆解，~50 次）→ P2（二分剥离 + 长周期/Compaction + 2C 漂移，~30 次）**。
