# ADR-S-0005 · Windows 工具链与外部依赖白名单 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0005" kind="adr" status="已接受" max_lines="160"
  upstream="可运行必需 INV-01 INV-02 INT-DIE-ROLL"
  req_src="需/PROJECT-BRIEF.md"
  provides="ADR-S-0005" consumes="MOD-*"
  load_with="00-ENTRY 10-ARCH/11-process-topology.md 10-ARCH/17-workstation-toolchain.md"
  blocks="-"
-->

**状态**：已接受（用户 2026-11-10 指示"按你的推荐实现"，技术选型由助手定，用户只需在装机器时回填实际版本号） ｜ **日期**：2026-11-10 ｜ **决策人**：用户 ｜ **执行**：助手 ｜ **2026-11-14 改判**：设备分工放宽 + 编辑器工具豁免登记（用户裁定，见 D-2 注 / D-4）

## 背景

用户实况：**MacBook 的 Qoder 只处理文档，家里 Windows 的 Qoder 处理代码**（2026-11-14 改判：家里 Windows 文档与代码都可处理，MacBook 外出只文档），已定技术栈方向 = 虚幻引擎 5 + Visual Studio + Windows 工具链。`ADR-S-0002` 只钉了"工程怎么长"，没钉"机器上装什么、允许引什么第三方"。
本层若不写死这条，实装会话会自行引入插件/库（GAS、SQLite、Marketplace 资产包……），每一个都是"改 A 崩 B"的新来源，且单人项目无法承担依赖治理成本。
另：用户明确自述"不了解这方面，按你的建议" → **选型必须可解释、可回滚、默认零外部依赖**。

## 备选与否决

| 议题 | 备选 | 裁决 |
|---|---|---|
| 引擎版本 | 5.x 最新稳定 / 追 Preview | **钉稳定版 5.8**，两台机器同小版本（Preview 一律不装） |
| IDE | VS 2022 17.14+ / VS 2026 18.0+ | ~~VS 2022 17.14+~~ → **VS 2026 18.0+**（原裁决"入门期不赌 VS 2026"已作废；用户 2026-11-13 拍板改用 VS 2026，UE 5.8 官方支持 18.0+、本机工具集已落首选区间，见 `ADR-S-0024`） |
| 能力框架 | 引入 **GAS** / 自研最小 buff 层 | **自研最小**：需求层只要三件事——同型压制 `↑ FORM-STACK-01`、专注互斥 `↑ INT-CONCENTRATION`、单法术冷却 `↑ INT-SPELL-COOLDOWN`。GAS 的学习曲线与黑盒化对单人项目净亏；代价与隔离措施见 D-3 |
| 群体/性能框架 | Mass / ECS / 不做 | **不做**，同屏数量级用不上（`10-ARCH/13` 用频率档解决） |
| UI 框架 | CommonUI / 原生 UMG | **原生 UMG**（`MOD-UI` 只做只读反馈，CommonUI 的输入导航是多余复杂度） |
| 第三方 C++ 库 | 引入（JSON/网络/数学） | **一律不引**：UE 自带 `FJsonSerializer`、`FMisc`、`FMath`；`INV-01` 要求随机只走一个入口，第三方 RNG 库直接排除 |
| 资产来源 | 全自制 / 全买包 / 混合 | **混合，但走同一条绑定契约**（`ADR-S-0007`）：Marketplace/CC0/AI 生成一律经 `asset_id`，不许蓝图硬编路径 |

## 结论（定案）

### D-1 · Windows 机器安装清单（顺序即依赖顺序）

| 序 | 件 | 钉值 | 回填实测 | 作用 |
|---|---|---|---|---|
| 1 | Windows 10/11 64-bit + 最新累积更新 | — | Win11 64-bit · 10.0.28000 | 宿主 |
| 2 | **Epic Games Launcher** | 最新 | 20.3.8 | 装引擎、管授权 |
| 3 | **Unreal Engine** | **5.8 稳定版**（含 Android/Web 等平台模块**不勾**，省 40 GB+） | 5.8.4（CL 58902052）· `D:\UnReal\UE_5.8` | 引擎本体 |
| 4 | UE 的 Windows 平台 SDK 组件 | 安装器里勾全（"Windows" 一项） | Windows 平台模块齐全 · UBT 可拉起 | 编译前置 |
| 5 | **Visual Studio 2026**（Community 足够）| **18.0+**（原钉 VS 2022 17.14+ 已作废，用户 2026-11-13 改判，见 `ADR-S-0024`），工作负载只勾 **"使用 C++ 的游戏开发"** + **"C++ CMake 工具"** | VS 2026 Community 18.11.12328.437 · `D:\VS2026`（≥ 官方下限 18.0，合规） | IDE + 编译器 |
| 6 | VS 单个组件 | **MSVC v14.50** 工具集、**Windows 11 SDK 10.0.26100+** | MSVC 14.50.35717（+14.51.36231）· SDK 10.0.26100.0 | 与 UE 5.8 官方推荐对齐 |
| 7 | **Git for Windows** | 最新，装时选 *Git from the command line* | 2.56.0.windows.4 | 版本控制（跨设备唯一事实源） |
| 8 | **Git LFS** | 随 Git 安装 | 3.8.1（filter 已初始化） | `.uasset/.umap/.fbx/.png/.wav` 大二进制 |
| 9 | **Python 3** | 3.11+（仅跑本库 `tools/check.py`，无第三方包） | 3.13.17（Windows 跑 check.py 需 `-X utf8`） | 机械校验（L9） |
| 10 | **Blender**（LTS 通道） | 安装时回填 | 4.5.10 LTS · `D:\Blender\Blender4.5` | AI 生成网格的后处理：清拓扑/定原点/导出 FBX |
| 11 | 图像查看与批处理 | 任选（不写进流程） | 任选 · 未装（不进流程） | 贴图上采样/通道打包 |
| 12 | 音频编辑 | 任选（不写进流程） | 任选 · 未装（不进流程） | AI 生成音效剪窗、采样率归一 |
| 13 | 性能分析 | **Unreal Insights**（引擎自带，无需安装） | 引擎自带 · `UnrealInsights.exe` 已确认 | 帧预算与卡顿定位 |

> 版本钉子是**本层自有技术选择**（L1 例外），换版本必须新立 `ADR-S-*`；"回填实测"列在首次开机时由 Windows 侧填真实版本号，之后两台机器以该列为准（避免文档写 5.8、机器装 5.7 这类静默漂移）。

> **实测留痕与改判（2026-11-13 · Windows 侧 B18 回填 → 第三十九批用户拍板）**：第 5 行原钉值 `VS 2022 17.14+`，实测为 **VS 2026 Community 18.11**（`D:\VS2026`）。UE 5.8 官方支持 VS 2026 18.0+（`Engine/Config/Windows/Windows_SDK.json`：`MinimumVisualStudio2026Version=18.0`，首选 MSVC `14.50.35717–14.50.99999`）；第 6 行 MSVC **14.50.35717** 已装、正落首选区间（14.51 并存、UBT 自动优选 14.50）。第三十八批先如实留痕"偏离钉值、须用户拍板"，**用户 2026-11-13 拍板"就用 vs2026、钉值改成 vs2026"，已新立 `ADR-S-0024` 承载改判**：第 5 行钉值改为 `VS 2026 18.0+`，原 VS 2022 钉值作废留痕（R10），MSVC/SDK 钉值不变。另：Windows 跑 `tools/check.py` 需 `-X utf8`（GBK 控制台打印 ✓ 会崩）；`10-ARCH/17` 第 2 节 `Build.bat -version` 在 5.8 失效（返回 "No platforms specified"），建议改空项目实编验证。

### D-2 · 引擎插件白名单（与 `10-ARCH/11` D-5 同源，此处是决策依据）

**开**：Enhanced Input（`MOD-INP` 唯一输入入口）· Nanite / Lumen（灰盒零成本）· MetaSounds（音频唯一路径）· Modeling Tools Editor（仅编辑器，批量生成灰盒）· Unreal Insights（Trace Service）。
**关**：World Partition（见 `ADR-S-0002`/`ARC-TOPOLOGY` D-6）· GAS · Mass · CommonUI · Smart Objects · SQLite Support（见 `ADR-S-0006`）· 任何 Network/Replication 相关（`ARC-TOPOLOGY` D-1）。
**首版判定**：`.uproject` 的 `Plugins` 出现白名单外 `Enabled: true` → 违规，走新 `ADR-S`。
> 🧭 **多人预留（`ADR-S-0025`）**：上述"关"是**首版范围、非永久禁令**。多人是已声明未来目标（需求层 `PROJECT-BRIEF` 方向四），届时 GAS/Network 按需开、翻案走新 ADR-S；GAS 替换点收敛在 `AnjiaoSim`（D-3）。
> 🔧 **编辑器工具豁免（用户 2026-11-14 裁定登记，关闭第四十三批"豁免是否登记"待决）**：`ModelContextProtocol` / `MCPClientToolset` / `AllToolsets` / `VibeUE` 四插件与 UE 原生 MCP 服务（`127.0.0.1:8000/mcp`，仅本机回环）属**编辑器工具侧**，用户授权助手在本项目**自由使用、无需按次确认**（代码写后进编辑器验证是否跑通；若本作存在蓝图，可经插件在编辑器内操作蓝图）。它们不进上述运行时白名单，各 `.Build.cs` 不得引用、打包不得依赖；使用边界见 `10-ARCH/17` 第 10 节。

### D-3 · 外部依赖 = 零（并给出隔离缝）

首版**不引入任何第三方 C++ 模块、不引入 GAS**。为让"将来反悔"不至于重写：
- buff/专注/冷却全部经 `TYP-BUFF` 与 `API-MGC-*`/`API-FOOD-*` 走，实现只在 `AnjiaoSim`。若将来接 GAS，替换点收敛在这一个 Module。〔🧭 多人预留：这条隔离缝正是为未来多人/GAS 留的口子，详见 `ADR-S-0024` D-3；首版不实现，但替换点不得被后续批次破坏〕
- 一切随机经 `API-CHT-DIE`（`↑ INT-DIE-ROLL`、`INV-01`）；因此"引入第三方 RNG 库"从依赖问题降级为**根本不许出现的写法**。

### D-4 · 仓库与校验

- 两个文档库 + 一个 UE 工程 = **三个私有仓库**，全部 GitHub：`anjiao-qiusheng-design`（需求层，已存在）、`anjiao-qiusheng-system-design`（本层，已存在）、`anjiao-qiusheng-ue`（工程，B18 在 Windows 侧建）。
- 文档改动**两台机器都可**提交推送（2026-11-14 改判：家里 Windows 也可处理文档，原"只在 MacBook"作废）；代码与资产在 **Windows** 提交推送；`.uasset`/`.umap` 走 LFS。
- **不做远端 CI**（单人项目，UE 的 Windows CI runner 配置成本高于收益）。替代 = 本地两道钩子：① `tools/check.py`（文档，Mac 与 Windows 都能跑）② 一次 `BuildCookRun` 冒烟（Windows，见 `10-ARCH/17` 第 5 节脚本）。
- 需求层 P4 计划（文档迁入 `<UE 工程>/docs/`）**保持不变**：届时两库以子目录进入工程仓库，本层的 `需/` 前缀路径同步改写（新立 `ADR-S-*` 执行，不在本 ADR 里提前做）。

## 影响面

- 本层：`10-ARCH/11`（D-5 白名单）· `10-ARCH/17`（新增，工作站清单正文）· `10-ARCH/12`（否决 GAS/Mass 的落点）· `04-BACKLOG` 新增 B17/B18 · `91-GLOSSARY`（回填实测、灰盒）
- 上游：`INV-01` `INV-02`（入口唯一，故排除第三方 RNG/自算伤害）· `INT-DIE-ROLL` `INT-CONCENTRATION` `INT-SPELL-COOLDOWN` `FORM-STACK-01`（决定"自研最小"的范围）
- 用户动作：在 Windows 上按 D-1 顺序安装并**回填版本号**；IDE 钉值已由用户 2026-11-13 改判为 **VS 2026 18.0+**（`ADR-S-0024`），本机 VS 2026 18.11 即合规、无需改装 VS 2022
- 不改动：需求层任何文档（本 ADR 纯技术选型，无规则变更）
