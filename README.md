# hfss-harness

用 Python 和 PyAEDT 驱动 Ansys HFSS，在工程副本上验证参数、扫描设计空间或搜索满足目标的尺寸。也可沿路径布置过孔、导出 Gerber，或从加工包重建几何与材料。

**第一次使用**建议先[安装依赖](#安装与依赖)，再用随附的 [patch 模型](hfss/patch.aedt) 跑一次单点验证。模型使用 AEDT 2023 R2（2023.2）。求解需要本机的 AEDT/HFSS 和授权。

```powershell
uv run python -m optimizer.cli configs/example_patch_val.json
```

通过 wheel 安装时，在生成的工作目录中将 `uv run python` 换成 `python`。打开 `runs/example_patch_val/<时间戳>/val_report.md`，检查 59–61 GHz 内最差的 S11。有效案例即使没有达到 −10 dB，也可以用来评估下一步该改哪些尺寸。

| 接下来想做什么 | 从这里开始 | 优先查看 |
| --- | --- | --- |
| 比较三个 `patch_x` 尺寸 | [三点扫参](configs/example_patch_sweep.json) | `sweep_report.md` 和 `sweep_summary.png` |
| 用少量求解探索两个尺寸 | [短预算 BO](configs/example_patch_bo.json)，需 `bo` 依赖 | `opt_report.md` 和历史曲线 |
| 在较宽范围内搜索 | [DE / JADE 模板](configs/template_opt.json) | `optimization_summary.json` 和独立复验记录 |
| 选择算法、设置预算或做多目标优化 | [五类算法与可运行配置](docs/algorithms.md) | 求解次数、目标达成情况和 Pareto 前沿 |
| 复盘任务或导出可离线打开的看板 | [输出与 Dashboard](#输出与-dashboard) | 最终选点、S11 余量和停止原因 |
| 创建过孔或处理 PCB 加工包 | [过孔规划](docs/via-planning.md) 和 [PCB 工作流](docs/pcb-stackup.md) | 层叠、孔层对和几何核验 |

当前源码版本为 `0.3.0`。从 0.2.0 升级时，请保留旧配置和运行目录，先看[更新日志](CHANGELOG.md#030)。更早版本的字段变化见[迁移说明](docs/migration-0.2.0.md)。

**复核旧结果**　如果旧任务用 Hz 读取频率并在频带边缘接近门槛，请先用保存的原始曲线核对带内点数和两端的 S11。0.3.0 修正了单位换算后遗漏端点的问题。旧报告不会自动重算。

## 安装与依赖

基础要求：

- Python `>=3.11,<3.14`。
- 推荐使用 `uv` 管理环境。
- 需要已安装并授权的 Ansys Electronics Desktop / HFSS。
- 本版真实验证环境：Windows、AEDT 2023.2、PyAEDT 0.18.1、COM、non-GUI。其他 AEDT 版本、gRPC 和共享桌面复用尚未验证。

### 从源码安装

```powershell
git clone https://github.com/fangzh5/hfss-harness.git
cd hfss-harness
uv sync --extra hfss --extra cmaes
```

以上依赖可以运行本文的单点验证、扫参和 CMA-ES 示例。按需增加其他依赖：

```powershell
# 增加 PCB 导出与重建
uv sync --extra hfss --extra cmaes --extra cam

# 同时安装 BO 和开发依赖
uv sync --extra hfss --extra cmaes --extra cam --extra bo --extra dev
```

| Extra | 用途 |
| --- | --- |
| `hfss` | PyAEDT / AEDT 自动化 |
| `cmaes` | CMA-ES 优化 |
| `bo` | BoTorch Bayesian Optimization |
| `cam` | Gerbonara/Shapely，Gerber、板框和钻孔解析 |
| `dev` | pytest 等开发依赖 |

每次 `uv sync` 都列出本次需要的 extras。DE、JADE、PSO 和 NSGA-II 使用基础数值依赖。

### 从 wheel 安装

可以在源码根目录用 `uv build --wheel` 生成 wheel。进入 `dist`，或进入保存了对应版本 wheel 的文件夹，在选好的 Python 环境中执行以下命令。

```powershell
python -m pip install "./hfss_harness-0.3.0-py3-none-any.whl[hfss,cmaes,cam]"
python -m optimizer.scaffold my_hfss_project
cd my_hfss_project
```

`scaffold` 会复制模板、标准模型、文档和五项公开 skills，遇到同名文件拒绝覆盖。安装包工作目录使用 `python -m optimizer.cli <config>`；下面源码示例中的 `uv run python` 相应改为 `python` 即可。

## 运行示例

### 方式 A：用 Codex 发起任务

在源码仓库或 `scaffold` 创建的目录中打开 Codex，可以直接说：

```text
先检查 hfss/patch.aedt，再执行一次单点验证（val）任务。
我要对 hfss/patch.aedt 执行一次扫参（sweep）任务。
我要对 hfss/patch.aedt 执行一次优化（opt）任务。
```

也可以换成自己的工程路径。如果没有自动匹配 skill，可以显式调用：

```text
$hh-sim，我要对 <你的 .aedt 文件路径> 执行一次优化（opt）任务。
```

`hh-sim` 会先读取工程信息，只询问仍缺失的参数、范围、目标和预算；已有明确授权可直接复用。启动前汇总具体配置，运行后检查实际结果、恢复和终态。

### 方式 B：手动运行标准示例

先只读预检，不求解、不保存原工程：

```powershell
uv run python -m optimizer.inspect_aedt hfss/patch.aedt --design base --setup Setup1 --sweep Sweep --aedt-version 2023.2 --temp-root temp --runs-root runs/inspection
```

对自己的工程，可以先省略未知的 design/setup/sweep，查看清单后再明确选择；缺选择返回 `needs_input`，不是已完成仿真。

建议先跑一次验证，确认变量写入、扫频范围和结果读取均正常，再选择扫参或优化。以下命令各自启动独立的 HFSS 任务。

```powershell
# 固定一组尺寸，核对带内 S11
uv run python -m optimizer.cli configs/example_patch_val.json

# 固定 patch_y 为 1.50 mm，比较 patch_x 为 1.08、1.11、1.14 mm 的结果
uv run python -m optimizer.cli configs/example_patch_sweep.json

# 验证 CMA-ES、达标停止及模型导出，需要 cmaes 依赖
uv run python -m optimizer.cli configs/example_patch_opt.json

# 用 2 个初始观测启动 BO，最多进行 4 次搜索求解，需要 bo 依赖
uv run python -m optimizer.cli configs/example_patch_bo.json
```

CMA-ES 示例从 `patch_x=1.12 mm`、`patch_y=1.51 mm` 开始。在本版测试环境中，该点已达到目标。由于启用了 `stop_on_target`，首个点就可能结束搜索。希望观察多轮更新时，请参考[算法与预算](docs/algorithms.md)。

**只想先看看界面？** 在源码目录执行 `uv run python -m optimizer.dashboard.serve_dashboard`，打开终端打印的地址，选择“示例预览”。示例数据仅供体验图表操作，不会启动 HFSS。也可查看 [0.2.0 示例任务截图](docs/assets/example_patch_opt_dashboard_target_reached.png)。

### 用自己的模型

按任务复制对应模板，再修改配置：

| 任务 | 模板 | 主要字段 |
| --- | --- | --- |
| 优化 | `template_opt.json`、`template_bo.json`、`template_cmaes.json` | `parameters`、`target`、`algorithm` |
| 扫参 | `template_sweep.json` | `study.mode`、`study.variables` 或 `study.cases`，以及 `study` 内的评价设置 |
| 验证 | `template_val.json` | `cases`、`target`、`evaluation_mode` |

例如：

```powershell
Copy-Item configs/template_val.json configs/my_val.json
uv run python -m optimizer.cli configs/my_val.json
```

复制后先改工程路径、design/setup/sweep、实际变量名、取值、频带和目标，再运行。相对的 `simulator.hfss.project_path` 从配置文件所在目录解析，`optimization.work_dir` 和 `output.output_dir` 从源工程所在目录解析。多个位置有同名配置时，请写明路径。完整字段见[任务参考](docs/agent-reference.md)。

## 任务类型

### 优化（opt）

优化参数建议使用连续范围加量化精度：

```json
{"name": "var_a", "min": 0.5, "max": 1.5, "unit": "mm", "resolution": 0.01}
```

配置 `algorithm` 中的算法、迭代/搜索求解预算；可用带时区的 `optimization.end_at` 限制后续案例启动。时间限制在案例之间检查，不保证强制中断正在进行的求解。

### 扫参（sweep）

- `oat`：逐个扫描变量，其他变量保持基线；默认模式。
- `grid`：扫描所有变量取值的笛卡尔积。
- `explicit`：直接给出 `study.cases` 中的参数组合。

OAT/grid 使用 `study.variables` 的 `name/start/stop/step`；explicit 使用 `study.cases`。`study.max_cases` 限制点数，每个案例完成后恢复基线。示例与规则见[任务参考](docs/agent-reference.md)。

### 单点验证（val）

固定参数组合不执行搜索：

```json
{"name": "case_001", "params": {"var_a": "1.0mm"}}
```

默认 `evaluation_mode="solve"` 在受保护副本上求解。`existing_results` 只读已有结果，不赋值、不求解、不保存，要求现有参数与结果一致，并保留可读的求解缓存。只含模型的 best 文件需要先独立求解。

## 文件保护与 best 保存

- 原始 `.aedt` 作为源文件保留，任务在唯一的 `temp/<task>/<timestamp>/` 副本中运行。
- 日志、曲线、评价和模型快照保存在 `runs/<task>/<timestamp>/`，不覆盖旧任务。
- `optimization.save_interval` 默认 10，按新搜索仿真计数保存当时的 best；0 关闭周期保存，缓存命中不计数。每次保存包含独立复验，复验求解单独记录。
- `save_best_on_exit=true` 控制结束时保存最终 best；最终导出后不再恢复或保存 temp 模型。best 是独立模型快照，不包含整份求解缓存。
- 确认拥有的会话关闭后默认清理工作副本。需要稍后读取已有结果时，才设置 `optimization.keep_working_copy=true`，读取或归档后再清理。
- 重新启动优化使用新任务目录。复用 `input_config.json` 前，检查工程路径，移除固定的 `optimization.run_stamp` 并更新已过期的 `end_at`。`config.json` 记录本次运行展开后的路径。
- 要复现实验，可把 `algorithm.advanced.seed` 设为整数，例如 `2026`。固定种子可在相同依赖和评价输入下复现搜索序列。求解器版本、网格和计算环境仍会影响仿真结果。

实际 `variation`、单位、频带覆盖或必需指标不完整时，案例会失败，不填零或切换到其他 sweep。`valid=false` 与 `target_met=false` 的含义不同：前者数据/评价不可用，后者可以是有效但未达标的结果。

## PCB 导出与重建

`hh-via` 沿指定线条自动布置过孔，`hh-export-pcb` 从 AEDT 工程导出 PCB 加工包，`hh-rebuild-pcb` 根据加工包重建 AEDT 模型：

```text
$hh-via，沿模型中的指定路径创建过孔。
$hh-export-pcb，将这个 AEDT 模型导出为 PCB 加工包。
$hh-rebuild-pcb，根据这个 Gerber/Drill 和叠层信息重建 AEDT 模型。
```

导出内容包括实际铜层 Gerber、介质外框 GKO、Excellon 钻孔，以及 `stackup.json` 和叠层说明。已分类的 copper/PEC 圆柱孔默认按金属化处理，明确标注优先；不按对象名称猜角色，也不把任意金属实体当作钻孔。缺层角色、材料、Z 范围或孔层对时先确认。

重建使用叠层中的材料、厚度和孔层对；各部分按来源着色，透明度默认 0.7。当前完成几何与材料重建，不自动恢复端口、边界或求解设置，不直接代表电磁等价。

当前支持范围、映射格式、公共命令和缺项处理见[PCB 工作流](docs/pcb-stackup.md)。未支持的圆弧/槽孔/复杂拓扑明确拒绝，不静默丢失几何。组装不属于本版新增功能。

## 输出与 Dashboard

每次运行都有独立的 `runs/<任务名>/<时间戳>/` 目录。先看结论，再按需要查证原始记录。

| 想确认的内容 | 对应文件 |
| --- | --- |
| 目标是否达到、选中哪些尺寸、实际求解几次 | 优化看 `opt_report.md`，验证看 `val_report.md`，扫参看 `sweep_report.md` |
| 逐点曲线、失败原因、导出复验及任务终态 | `cases.jsonl` 和各任务的 `*_data.jsonl` |
| 复现实验所需的参数、工程和求解上下文 | `input_config.json`、`config.json` 和 `execution_manifest.json` |
| 继续检查最终模型 | 成功导出后的 `*_best.aedt`，仅包含模型，重新读取场或曲线需要求解 |

启动新任务时，可用 `--dashboard --dashboard-browser` 打开实时看板，`--no-dashboard-browser` 仅启动服务，`--no-dashboard` 关闭服务。也可单独查看已有的运行目录。将下面的 `$run` 换成实际目录，两条命令按需选择。

```powershell
$run = 'runs/example_patch_opt/20260101_100000'

# 导出独立的交互式 HTML 文件。文件名必须尚未使用
uv run python -m optimizer.dashboard.serve_dashboard --task-dir $run --export-html patch-review.html

# 在本机启动服务，按终端打印的地址打开
uv run python -m optimizer.dashboard.serve_dashboard --task-dir $run
```

**看板读法**　先核对算法及停止原因。`Stopped` 可能只表示搜索已用完预算，设计是否达标看 `target_met`。再区分最近一次曲线、历史最佳和最终复验曲线。带内余量等于门限减去 S11，负值表示至少有一个采样点超限。门限随频率变化时，最小余量的位置可能与最差 S11 的位置不同。

**比较每次求解**　单目标优化的实线显示历史最低分。点击“叠加逐次评分”可查看每个候选的实际评分，判断最优值不再变化时其他点的表现。在 S11 图上点击曲线或用方向键移动滑块，可在同一频率比较两次结果。选择“最小余量处”可跳回最接近门限或超限最多的采样点。

**离线复盘**　双击导出的 HTML 即可检查数据，文件保留导出时的状态，关闭轮询和停止控制。导出文件包含任务名、参数和曲线，分享前请检查项目数据是否适合外发。

`hfss-harness <config>` 和源码形式 `python optimizer/cli.py <config>` 使用同一 CLI；新任务不使用 `optimizer/main.py` 或 `optimizer/run_optimizer.py`。

## 目录结构与 Skills

- `optimizer/`：任务、算法、HFSS adapter、metrics、Dashboard 和 PCB 模块。
- `configs/`：公开模板与标准优化示例。
- `hfss/patch.aedt`：带过孔的标准测试工程。
- `docs/`：任务参考、过孔、PCB、迁移说明及示例截图。
- `.agents/skills/`：五项公开工作流，不是 Python 运行时依赖。
- `scripts/create_vias_safely.py`：过孔建模配套入口。

| Skill | 用途 |
| --- | --- |
| `hh-sim` | 预检模型，准备并运行优化、扫参和单点验证 |
| `hh-iter` | 分析已完成优化轮次，草拟下一轮配置 |
| `hh-via` | 沿指定线条自动布置和核验过孔 |
| `hh-export-pcb` | 导出 Gerber/GKO/Drill 与叠层信息 |
| `hh-rebuild-pcb` | 按 PCB 加工包重建几何与材料 |

旧名称 `hh-pcb`、`hh-rebuild` 分别改为 `hh-export-pcb`、`hh-rebuild-pcb`。skills 不内置某个测试模型的对象名或加工参数。

`runs/`、`temp/`、`data/`、私有报告和其他用户工程不进入公开仓库。

## AI 辅助生成说明

本项目的部分代码、文档、配置模板、Codex skills 和示例整理过程使用了 AI 辅助生成。实际工程参数、仿真结果和加工决策仍应由使用者结合本机 Ansys 环境独立核验。

## License

MIT. See [LICENSE](LICENSE).
