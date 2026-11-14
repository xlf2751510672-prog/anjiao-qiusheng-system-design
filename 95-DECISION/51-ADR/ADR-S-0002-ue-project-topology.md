# ADR-S-0002 · UE 工程拓扑与模块形态 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0002" kind="adr" status="已接受" max_lines="120"
  upstream="INT-GAME-DAY INT-SAVE INT-DIE-ROLL INT-WEIGHT-CAP"
  req_src="需/PROJECT-BRIEF.md 需/01-IMPACT.md"
  provides="ARC-TOPOLOGY" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP 10-ARCH/11-process-topology.md"
  blocks="-"
-->

**状态**：已接受（用户 2026-11-10 指示"两条 ADR 都按推荐实现"） ｜ **日期**：2026-11-10 ｜ **执行**：助手

## 背景

`01-MODULE-MAP` 的 13 个逻辑模块落到 UE5 C++ 必须有物理形态，否则跨模块调用方式各写一套。用户实况（2026-11-10 口述，2026-11-14 改判）：**原 MacBook 只处理文档、家里 Windows 写代码；现家里 Windows 文档与代码都可处理**，技术栈按 Windows 定，工具链 = 虚幻引擎 5 + Visual Studio。

## 备选与否决

| 方案 | 否决/采纳理由 |
|---|---|
| A 单体 Module | 依赖方向只能靠 code review 守，`INV-01`/`INV-02`（随机与伤害不旁路）失去编译期保障 → **否** |
| B 每模块一 Module（13 个） | 边界最硬但构建图复杂、双端配置成本高，对单人项目过重 → **否** |
| **C 分层分块（5 + 1 个 Module）** | 模块数适中，**依赖方向由 `.Build.cs` 在编译期强制**，且第四层持久化有唯一挂载块 → **采** |
| D 每模块一插件 | 与单机小项目不匹配，打包与热重载成本最高 → **否** |

## 结论（定案）

### 1. 版本钉子（Windows 侧，全部具名）

| 件 | 钉值 | 依据 |
|---|---|---|
| 引擎 | **UE 5.8**（`.uproject` `EngineAssociation = "5.8"`），两台机器同一小版本 | Epic 官方 5.8 支持表；UE 5.8 于 2026-06 发布 |
| IDE | ~~Visual Studio 2022 17.14+（首发推荐）~~ → **Visual Studio 2026 18.0+**（用户 2026-11-13 拍板改判，见 `ADR-S-0024`；原"入门建议 VS 2022 plug and play"留痕作废） | 官方文档列 5.8 支持 VS 2022 17.14+ / 2026 18.0+（`Windows_SDK.json` `MinimumVisualStudio2026Version=18.0`）；本机 VS 2026 18.11 + MSVC 14.50.35717 已落首选区间 |
| 工具集 | **MSVC v14.50** + **Windows SDK 10.0.26100+** | 官方 Setting Up Visual Studio 推荐值 |
| 交付平台 | Windows 64-bit，Development Editor + Development/Shipping Game | 单人搜刮生存，无需跨平台首发 |

> 钉子是本层自有的**技术选择**，不属于需求层数值（L1 例外）；换版本必须新立 `ADR-S-*`，不得在代码或本文以外处另写版本判断。

### 2. Module 划分（编译期依赖方向 = 本 ADR 的核心产出）

| Module | 类型 | 承载 | 允许依赖 | 禁止 |
|---|---|---|---|---|
| `AnjiaoCore` | Runtime | `TYP-*` 枚举/结构体、`RUN-*` 数据形状、**全部 API/EVT 接口的抽象声明**（骰子服务、伤害管线、定价查询等） | `Core` `CoreUObject` `Engine` | 任何 Actor 逻辑、任何 UI、任何实现细节 |
| `AnjiaoSim` | Runtime | 11 个逻辑模块（WRL CHR CHT MGC CLS BLD FOOD ECO ITEM ECON DUN）的 `Subsystem` / `Service` 实现；`ARC-RNG` 与伤害管线的唯一实现处 | `AnjiaoCore` `Engine` `NavigationSystem` | `Slate` `SlateCore` `UMG` `EnhancedInput` —— **出现即视为破约** |
| `AnjiaoSave` | Runtime | `MOD-SAV`：`RUN-*` ↔ 存档文件、版本号与迁移（`INV-07`） | `AnjiaoCore` `Engine` | 依赖 `AnjiaoSim`（存档不认识系统实现，只认数据形状） |
| `AnjiaoPresentation` | Runtime | `MOD-UI` + `MOD-INP` + Actor/Component 装配 + 反馈 | `AnjiaoCore` `Engine` `UMG` `EnhancedInput` | 直接 include `AnjiaoSim` 内部头（只能通过 Core 接口 + EVT） |
| `AnjiaoGame` | Runtime | 项目主 Module：World/GameMode/装配根、把 Sim 实现注入 Core 接口 | 以上全部 | 写业务规则（只做装配） |
| `AnjiaoEditor` | Editor | 导入与校验工具：需求层 `30-DATA` → DataTable 导入、资产台账校验、`docs/` 检查脚本入口 | `AnjiaoCore` `UnrealEd` | 进 Shipping 构建 |

**为什么"接口声明在 Core、实现在 Sim"**：这样表现层能编译通过而不知道实现是谁，模拟层永远不可能反向依赖 UI ——需求层担心的"改 A 崩 B"在本层变成链接期错误，不靠自觉。

### 3. 工程与目录

```
<工程根>/Anjiao.uproject            EngineAssociation = "5.8"
      /Source/AnjiaoCore|AnjiaoSim|AnjiaoSave|AnjiaoPresentation|AnjiaoGame|AnjiaoEditor
      /Content/{Placeholder,Art,Audio,UI,Data}/   ← 见 ADR-S-0007 资产策略
      /Config/{DefaultGame,DefaultInput,DefaultEngine}.ini
      /docs/design-requirements/     ← P4 时迁入现需求库（39 份）
      /docs/system-design/           ← P4 时迁入本库（现 53 份）
```
`.gitignore` 必排：`Binaries/ Intermediate/ DerivedDataCache/ Saved/ Build/ .vs/ *.sln`；`.uasset/.umap/.fbx/.png/.wav` 一律 Git LFS（见 `ADR-S-0005` 工具链）。

### 4. 不改动项（明确留痕）

- 13 个 `MOD-*` 节点本身不变：一个 Module 装多个模块是物理打包，不是逻辑合并；`03-TRACEABILITY` 的映射照旧。
- `MOD-SAV` 从"横切"升格为独立 Module：因为它是第四层的唯一接口方。
- 工程名 `Anjiao` 是**可改的外观**：改名只动 `.uproject` 与 Module 前缀，不影响任何节点 ID（L10 ID 永不重编号）。

## 影响面

- 本层：`10-ARCH/11-process-topology.md`（已按本 ADR 写实）、`10-ARCH/12-runtime-objects.md`、`10-ARCH/13-tick-scheduling.md` 的 `JOB-*` 宿主选择、`60-DATA-MODEL/*` 的归属 Module、`04-BACKLOG` B1 结清、B2 起解除阻塞
- 上游：`INV-01` `INV-02` `INV-07` `INT-GAME-DAY` `INT-SAVE` `INT-DIE-ROLL`
- 待用户后续确认（不阻塞 B2）：~~VS 2022 还是 VS 2026~~（已决：VS 2026，`ADR-S-0024`）、工程名是否叫 `Anjiao`
