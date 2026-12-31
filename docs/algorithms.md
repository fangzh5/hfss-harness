# HFSS 优化算法选型与配置

运行一次全波求解如果需要几分钟，先决定最多能接受多少次求解，再选搜索方法。当前 `opt` 支持 **5 类算法**。JADE 是差分进化的一种策略，配置时使用 `method="de"` 和 `strategy="jade"`。

| 你的任务 | 推荐起点 | 配置选项 | 额外依赖 |
| --- | --- | --- | --- |
| 只有一个综合评分，想先在较宽范围内搜索 | 差分进化 DE | `strategy` 可选 `jade`（默认）、`best1bin`、`rand1bin` | 无 |
| 每个点都很贵，变量较少，或有可复用的历史曲线 | 贝叶斯优化 BO | `strategy` 可选 `tr`（默认信赖域）、`global` | `bo` |
| 已有较好的连续参数组合，想进一步微调 | 协方差矩阵自适应进化策略 CMA-ES | `mode` 可选 `local`（默认）、`global` | `cmaes` |
| 希望比较多粒子协同探索的效果 | 粒子群 PSO | `method="pso"`，用 `population_size` 指定粒子数 | 无 |
| 在最差匹配和平均匹配等目标间取舍，需要多个备选解 | 非支配排序遗传算法 NSGA-II | `constraint_strategy` 可选 `constraint_domination`（默认）、`lexicographic_feasible_first` | 无 |

额外依赖只列出优化器所需的包。实际运行 HFSS 还需要 `hfss` 依赖、可用的 AEDT 和授权。固定点复验用 `val`，已知要计算哪些点时用 `sweep`，这两种任务均无需选择优化器。

## 先算清楚预算

假设最多能接受 **9 次求解**，其中 1 次留给最终复验。可以将 `algorithm.max_simulations` 设成 8，`optimization.save_interval` 设成 0，并打开 `optimization.save_best_on_exit`。这样搜索最多启动 8 次求解，有可导出的设计且时间允许时才进行最终复验。若开启周期保存，还需给每次复验预留求解时间。

| 问题 | 配置或结果字段 | 计数规则 |
| --- | --- | --- |
| 一共试过多少候选？ | `optimization.max_attempts` / `attempts` | 包含约束拒绝和命中缓存的候选 |
| 新启动了多少次搜索求解？ | `algorithm.max_simulations` / `solve_attempts` | 已启动但失败的求解也占预算，导入历史和命中缓存不占 |
| 有多少次新求解可以评价？ | `valid_simulations` | 只计有效的新搜索结果 |
| 为保存模型额外求解了几次？ | `export_verification_solve_attempts` | 周期和最终复验单独计数 |
| 这次实际启动了多少次求解？ | `total_solve_attempts` | 搜索求解加上导出复验 |

`max_iterations` 限制迭代。种群方法每代通常要评价多个候选，BO 每次提出一个候选。预算小于一个种群时，搜索可能在首批结束前停止。要比较算法，至少给种群方法留出更新种群和评价下一批的预算。

## 从能运行的模板开始

复制 [template_opt.json](../configs/template_opt.json) 到同一目录，修改任务名，核对工程、变量、求解设置与目标。下面每段 JSON 都是**顶层字段**。用整段 `algorithm` 替换模板的同名字段，避免混入另一种方法的参数。NSGA-II 示例还需替换 `target`。示例保留了固定随机种子，便于对照试验。

### DE

`jade` 在搜索中调整变异和交叉参数。`best1bin` 从当前最优点附近生成试验点，`rand1bin` 使用随机基向量。前两者至少需要 3 个个体，`rand1bin` 至少需要 4 个。

```json
{
  "algorithm": {
    "method": "de", "strategy": "jade", "population_size": 8,
    "max_iterations": 8, "max_simulations": 32, "advanced": {"seed": 42}
  }
}
```

### BO

`tr` 限制下一步在信赖域内搜索，`global` 使用整个参数范围。给定初始点且 `optimization.seed_initial_point=true` 时，有效初始点也计入 `n_initial`。初始观测不足时通过 Sobol 序列补点，随后拟合高斯过程，用 `log_ei` 选择下一点。若预算只够收集初始观测，就看不到模型引导的搜索。

```json
{
  "algorithm": {
    "method": "bo", "strategy": "tr", "n_initial": 4,
    "max_iterations": 16, "max_simulations": 12, "advanced": {"seed": 42}
  }
}
```

短流程可直接运行 [example_patch_bo.json](../configs/example_patch_bo.json)。它使用 2 个初始观测，搜索求解上限为 4 次。

**遇到重复候选时**，BO 先按采集值检查同一轮的其他候选。若所有局部最优点均不可用，再在当前搜索范围内生成一组 Sobol 点，用同一个模型批量评分。仍找不到新点时才重试或随机补点。可以在看板或 `opt_history.csv` 的 `bo_diagnostics` 字段核对来源。字段 `candidate_source` 为 `bo_sobol` 表示经模型选出的补点，`fallback_random` 表示没有模型预测的随机补点。

**复用真实观测**时，在顶层加上下面的 `history`，将路径改成已有的、可信的运行目录。没有可用历史时可以省略整个字段。

```json
{
  "history": {
    "mode": "manual",
    "sources": ["D:/hfss-runs/patch/20260101_100000"]
  }
}
```

每个来源需保留 `execution_manifest.json` 和 `cases.jsonl`。导入时核对工程与求解上下文指纹，再逐点检查求解来源、参数、范围、约束和原始结果，去重后按当前目标重新评分。请在 `history_import_summary.json` 检查导入和拒绝数量。历史点可用于训练及结果复用。新建议仍须经过实际评价，不能将预测值当作实测指标。

### CMA-ES

`local` 和 `global` 的默认初始步长分别是归一化范围的 0.10 和 0.25。可通过 `algorithm.advanced.sigma0` 覆盖。两种模式都应先检查 `optimization.initial_point` 是否位于有效区域。另见 [CMA-ES 模板](../configs/template_cmaes.json)。

```json
{
  "algorithm": {
    "method": "cmaes", "mode": "local",
    "max_iterations": 8, "max_simulations": 30, "advanced": {"seed": 42}
  }
}
```

### PSO

每个粒子根据自身最好位置和群体最好位置调整速度。粒子数越多，完成一轮通常需要的求解越多。若制造精度较粗，留意量化后重复点的比例。

```json
{
  "algorithm": {
    "method": "pso", "population_size": 8,
    "max_iterations": 8, "max_simulations": 32, "advanced": {"seed": 42}
  }
}
```

### NSGA-II

下面的例子同时最小化 59–61 GHz 内最差和平均 S11。默认的约束支配优先考虑可行解，再比较 Pareto 支配关系。若要按目标先后次序比较可行解，可将 `target.multi_objective.constraint_strategy` 改成 `lexicographic_feasible_first`。先确定目标顺序，再使用字典序。

```json
{
  "algorithm": {
    "method": "nsga2", "population_size": 8,
    "max_iterations": 8, "max_simulations": 32, "advanced": {"seed": 42}
  },
  "target": {
    "freq_band": [59, 61], "s11_threshold": -10,
    "multi_objective": {
      "enabled": true, "constraint_strategy": "constraint_domination",
      "objectives": [{"type": "s11_worst"}, {"type": "s11_avg"}]
    }
  }
}
```

完成后查看 `opt_pareto_front.json` 中的备选解及其来源。最终导出的模型对应选出的代表点。半批停止时，已经评价的有效候选仍可参与选点，但这一批不会作为完整一代提交。

## 如何比较两次运行

1. 固定源工程、变量范围、`resolution`、目标频带、扫频采样和初始点。记录方法、种子、依赖版本、是否导入历史和是否提前达标停止。
2. 以相同的新搜索求解预算比较，用 `optimization_summary.json` 核对实际次数。另列导出复验和总耗时。要比较搜索效果，可用多个随机种子，报告达标率和带内最差 S11 的中位数。
3. 打开 `opt_report.md` 核对最终选点、评价依据和停止原因。`Stopped` 可能只表示预算用尽。是否满足目标看 `target_met`，是否完成独立复验还需检查导出事件和文件。
4. 打开看板逐点读频率和门限。目标为 S11 ≤ −10 dB 时，带内最差值取所有带内采样的最大值。即使谐振点为 −25 dB，只要带边有 −8 dB，整段仍未达标。

## 兼容名称与边界

- DE 的 `current-to-pbest/1/bin` 和 `current_to_pbest_1_bin` 都指向 JADE。
- NSGA-II 的 `s11_feasible_first`、`feasible_first` 对应约束支配，`lexicographic` 对应可行优先的字典序。
- `surrogate` 已退出配置入口。需用高斯过程选择候选时使用 `bo`。Sobol、采集函数和重复点过滤都是优化流程中的步骤。

更多配置、故障记录和输出文件见[任务参考](agent-reference.md)。
