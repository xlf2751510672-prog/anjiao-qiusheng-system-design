# 工作站与工具链：Windows 侧运行手册 + 双机分工 ｜ `ARC-TOOLCHAIN` 架构决定

<!--HEAD id="ARC-TOOLCHAIN" kind="arch" status="契约已定" max_lines="400"
  upstream="可运行必需 INT-SAVE"
  req_src="需/PROJECT-BRIEF.md"
  provides="ARC-TOOLCHAIN" consumes="MOD-*"
  load_with="00-ENTRY 10-ARCH/11-process-topology.md 95-DECISION/51-ADR/ADR-S-0005-windows-toolchain.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B1）。**选型与理由在 `ADR-S-0005`**，本文件只放**照着做就能跑起来**的部分：安装顺序、每步的验证命令、首次开机要回填的版本表、日常构建/校验脚本、故障定位入口。
> 目的：换设备/新会话不必重新研究工具链。本层规定"跑一次的判据"，不规定"你必须用哪个鼠标"。

## 1. 双机分工（2026-11-14 改判：Windows 全能）

| 机器 | 装什么 | 动什么 | 绝不动什么 |
|---|---|---|---|
| **MacBook（外出）** | Git + Python3 + 两个文档库 | 需求层与本层文档、`tools/check.py`、ADR/CHANGELOG | 不装 UE、不改 `.uasset`、不生成资产 |
| **家里 Windows** | `ADR-S-0005` D-1 全套 + UE 工程仓库 + 两个文档库 | **全部**：文档、C++、蓝图、DataTable、资产、构建与冒烟 | 无（原"不在 Windows 上手改设计文档"已由用户 2026-11-14 裁定作废） |

**判定**：UE 工程仓库的提交者只有 Windows 侧（Mac 不装 UE）；**文档两库两台机器都可实质改动并提交**（2026-11-14 改判，原"实质性改动只有 MacBook 侧"作废），跨设备唯一事实源是 Git——改前 fetch 比对、改后 commit + push。

## 2. 首次开机安装顺序与验证（Windows）

按 `ADR-S-0005` D-1 的序号装，每步的验证命令（PowerShell）：

| 步 | 装 | 验证 | 期望 |
|---|---|---|---|
| 2-3 | Launcher + UE 5.8 | 引擎目录存在 `Engine\Binaries\Win64\UnrealEditor.exe` | 存在 |
| 5-6 | VS 2026 + 工作负载（原 VS 2022 钉值已改判，`ADR-S-0024`） | `& "C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.Component.MSVC -property installationVersion` | ≥ 18.0 |
| 6 | MSVC / Windows SDK | VS Installer → 单个组件，勾选项状态为已安装 | 与 ADR D-1 第 6 行一致 |
| 7-8 | Git + LFS | `git --version` ; `git lfs version` | 均有版本输出 |
| 9 | Python 3 | `python --version` | ≥ 3.11 |
| 10 | Blender | `blender --version` | LTS 版 |
| — | 引擎命令行工具 | `& "$Env:UE\Engine\Build\BatchFiles\Build.bat" -version` | 输出 UBT 版本 |

**装完立刻做的一件事**：把实际版本号回填进 `ADR-S-0005` D-1 的"回填实测"列，然后提交。**这比任何"我记得我装的是 5.8"都可靠**。

## 3. 工程仓库初始化（B18 批次，Windows 侧执行）

```powershell
# 1) 用 UE 5.8 新建 C++ 空项目 Anjiao（Blank, C++, No Starter Content 的对照组见第 4 节）
# 2) 仓库化
git init ; git lfs install
git lfs track "*.uasset" "*.umap" "*.fbx" "*.png" "*.tga" "*.exr" "*.wav" "*.ogg" "*.mp3" "*.csv"
# 3) .gitignore 必排（ADR-S-0002 第 3 节）：Binaries/ Intermediate/ DerivedDataCache/ Saved/ Build/ .vs/ *.sln
# 4) 六个 Module 的 Source/ 目录与 .Build.cs（清单与依赖方向 = ADR-S-0002 结论 2）
# 5) 文档双库以子目录挂载（需求层 P4 计划前的过渡：git submodule 或直接 clone 到 docs/）
```
**判定**：`git status` 在编辑器保存一个关卡后**只**出现 `Content/**.uasset`，不出现 `Intermediate/` 等构建产物；克隆仓库后不打开 UE 就能 `Build.bat` 成功。

## 4. Starter Content 的用法（与 `ADR-S-0007` 灰盒的关系）

- 建项目时**勾上 Starter Content**，但只取两样：第三人称模板（`Manny` 骨架 + 模板动画，供 D-4 重定向用）与基础形状材质。
- **正式灰盒一律放 `Content/Placeholder/`**，不直接引用 Starter 资产（Starter 资产名会随引擎版本变，引用它 = 埋一个跨版本断链）。
- **判定**：grep `/Game/StarterContent/` 在 `Content/Placeholder/` 之外的命中 = 0。

## 5. 日常两条命令（Mac 一条，Windows 两条）

```bash
# Mac（文档，每次改完必跑，L9）
cd ~/Desktop/暗窖求生-系统设计文档库 && python3 tools/check.py --trace && python3 tools/check.py

# Windows（代码，提交前必跑）
& "$Env:UE\Engine\Build\BatchFiles\Build.bat" AnjiaoEditor Win64 Development -Project=".\Anjiao.uproject" -WaitMutex
& "$Env:UE\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project=".\Anjiao.uproject" -platform=Win64 `
    -clientconfig=Development -build -cook -stage -pak -archive -archivedirectory=".\_smoke"
```
**冒烟判据**：编辑器启动无红错、`Automation List` 里本批新增的 GWT 用例存在且能跑、Shipping/Development 包启动进主界面。
**建议**：把上面两条写进 `Scripts/smoke.ps1`，并给文档库配一个 git pre-commit 钩子跑 `tools/check.py`（脚本非 0 即拒绝提交）——这样"跑脚本"不靠自觉。

## 6. 性能与调试工具（本层自有频率档/帧预算的取证手段）

| 用途 | 工具 | 触发时机 |
|---|---|---|
| 帧耗时/卡顿归因 | **Unreal Insights**（`Trace`，引擎自带） | 每次动 `10-ARCH/13` 的频率档之后 |
| 单帧内对象耗时 | `stat unit` / `stat game` / `stat gpu` | 掉帧时第一站 |
| 对象与内存 | `obj list` / `obj gc`、`memreport -full` | 排查"没被持有/被误持有"（`ARC-OWNERSHIP` D-3） |
| 蓝图/C++ 断点 | VS 调试附加 `UnrealEditor` | 日常 |
| 崩溃定位 | `Saved/Crashes/` + 保留 `.pdb`（Development 构建） | 每次崩溃必留一份 |
| 存档可读性 | `ADR-S-0006` D-1 的 JSON 导出 | 字段改动后 |

**帧预算已定档**：`ADR-S-0004`（频率档与帧预算基线，B2 立）给出 `T0~T4` 五档与各档 `[技术值]` 上限，模拟层总份额 = 16.67 ms 帧里的 **4 ms** `[技术值]`；本层**不在此文件重复其表**（L1/L5），Windows 侧实测请用第 6 节 `ProfileGPU` / `CsvProfile` 对照 `10-ARCH/13` 的 GWT-TICK-01 判据。

## 7. 外部内容生产工具（AI 资产链路，配合 `ADR-S-0007` D-5）

| 环节 | 用什么 | 归谁 |
|---|---|---|
| 概念图/贴图 | 用户侧任一 AI 图像工具 | 用户 |
| 白模/网格 | 用户侧任一 AI 三维工具，或 Marketplace | 用户 |
| 后处理（清拓扑/定原点/UCX 碰撞/导出 FBX） | **Blender** | 助手（Windows） |
| 导入与材质重建 | UE 导入器 + 引擎材质 | 助手（Windows） |
| 骨骼与动画重定向 | UE5 **IK Retargeter** + 模板骨架 | 助手（Windows） |
| 音效 | MetaSounds（引擎内）+ 任一音频编辑器 | 助手 |
| 图标/UI | 图像工具 → 图集（Paper2D 或 UMG Atlas） | 助手 |

**边界**：本层只承诺"喂进符合 `ADR-S-0007` D-5 清单的文件，我能入库"。工具选型不写死、不装进关键路径（用户换工具不影响任何契约）。

## 8. 落点与影响面

| 受影响节点 | 影响 | 下游 |
|---|---|---|
| `04-BACKLOG` | 新增 **B17**（资产替换队列）、**B18**（Windows 工作站与工程仓库落地） | 用户侧动作在 B18 |
| `10-ARCH/11` D-3/D-5 | 构建目标与插件白名单的执行入口即本文件第 3 节 | B18 |
| `10-ARCH/18` | 资产管线正文，本文件第 4/7 节是其工具侧 | 本批 |
| `90-LAYER-RULES` L9 | "跑脚本才算完成" 由本文件第 5 节给出可执行形式（含 pre-commit 建议） | 建议采纳，不强制 |

## 9. 可验证断言

- **GWT-TOOL-01**：Given 全新克隆的工程仓库（不含 `Intermediate/`），When 只跑第 5 节第一条命令，Then 编译成功。
- **GWT-TOOL-02**：Given `ADR-S-0005` D-1 的"回填实测"列任意为空，Then Windows 工作站准备视为**未完成**（B18 不结）。
- **GWT-TOOL-03**：Given 一次文档提交，When 未跑 `tools/check.py`，Then pre-commit 钩子拒绝（若采纳第 5 节建议）。
- **GWT-TOOL-04**：Given `Content/Placeholder/` 外任何资产引用了 `/Game/StarterContent/`，Then 判定违规（第 4 节）。

## 10. 编辑器工具链：MCP + VibeUE 使用授权（用户 2026-11-14 裁定）

**授权范围**：UE 原生 MCP 服务（`127.0.0.1:8000/mcp`，仅本机回环）与 `ModelContextProtocol` / `MCPClientToolset` / `AllToolsets` / `VibeUE` 四插件，助手可在本项目**自由使用、无需按次确认**（用户 2026-11-14 明确裁定；第四十三批"编辑器工具豁免是否登记"待决自此关闭，登记见 `ADR-S-0005` D-2 注）。

**两个用途**：
1. **代码写后验证**：每批代码写完后，经 MCP 进编辑器验证是否跑通（PIE 冒烟、自动化测试、截图、日志等）。这是**附加验证手段**，不替代收口三件（该批 GWT + `Build.bat` 编译 + 回执）。
2. **蓝图操作**：若本作存在蓝图，助手可经这些插件在编辑器内直接创建/修改/查询蓝图。蓝图仍须遵守既有架构：模拟/表现分离（`AnjiaoSim` 不含 UMG）、`ADR-S-0007` D-2 的 `asset_id` 绑定（不硬编资产路径）、不造第二份规则或数值源。

**边界不变**：编辑器工具属工具侧豁免，不进运行时插件白名单（`ADR-S-0005` D-2）；各 `.Build.cs` 不得引用、打包不得依赖；插件清单未经授权不得还原/擅自增删（第四十三批裁定）；不用 VibeUE 自带 `BuildAndLaunchGame.ps1`（会强杀全部虚幻进程并清空日志目录）；编译前先关编辑器或用编辑器内 Live Coding。
