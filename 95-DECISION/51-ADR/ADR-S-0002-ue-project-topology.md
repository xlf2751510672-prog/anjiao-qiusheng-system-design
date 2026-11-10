# ADR-S-0002 · UE 工程拓扑与模块形态 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0002" kind="adr" status="提议" max_lines="100"
  upstream="可运行必需 INT-GAME-DAY INT-SAVE INT-DIE-ROLL"
  req_src="需/PROJECT-BRIEF.md 需/01-IMPACT.md"
  provides="ARC-TOPOLOGY" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP 10-ARCH/11-process-topology.md"
  blocks="-"
-->

**状态**：提议（**需用户拍板 + 需 UE 工程实况**） ｜ **日期**：2026-11-10 ｜ **提出方**：助手

## 背景

`01-MODULE-MAP` 给出 13 个逻辑模块与依赖方向，但"逻辑模块"落到 UE5 C++ 有若干种物理形态（同 Module 内目录 / 多 Module / 插件 / Subsystem vs Actor Component）。**形态决定**：构建目标、编译时长、跨模块调用是否合法、GC 边界、以及第四层存档 schema 的挂载点。
本 ADR 未定之前，B1 之后的所有批次都会各写各的调用方式——这正是需求层 R6 用 `INT-*` 消灭过的那类事故（"负重"四处引用、无人定义公式）。

## 需要用户提供的输入（缺这些只能停在提议）

1. UE 版本与工程名（需求层 R14 提过文档最终迁入 `<UE 工程>/docs/`，是否已建工程？）
2. 目标平台与是否单机单存档（影响 `MOD-SAV` 与 `MOD-DUN` 实例化策略）
3. 是否允许插件化（第三方插件会牵动构建依赖与 Windows/Mac 双端一致性）
4. 两位开发机（MacBook 文档 / Windows 实装）之间谁是"代码事实源"——本层已定"文档是事实源，代码偏离即 bug"，沿用需求层 6.3 节

## 备选（各写代价）

| 方案 | 物理形态 | 代价 |
|---|---|---|
| **A 单体 Module + 目录分区** | 一个 `Anjiao` Runtime Module，内部按 `Public/Private/<模块码>` 分目录 | 编译粒度粗，跨模块乱调无法用构建系统挡住；L1「随机/伤害不旁路」只能靠 code review 而非编译期约束 |
| **B 每模块一个 Module（13 个）** | 按需求层模块码 1:1 建 Module，依赖写进 `.Build.cs` | 前期配置成本高、循环依赖风险显式化（好事但会拖 B1）；小模块过多导致构建图复杂 |
| **C 三层分块（推荐候选）** | `AnjiaoCore`（TYP/RUN/枚举 + 数据管线）→ `AnjiaoSim`（WRL/CHR/CHT/MGC/CLS/BLD/FOOD/ECO/ITEM/ECON/DUN）→ `AnjiaoGame`（Actor/Component 装配）+ `AnjiaoUI/Inp` 表现块 + `AnjiaoSave` | 模块数适中且**编译期强制单向依赖**（模拟层不得引用 UI）；代价是 Sim 层 11 个系统同块，边界靠目录与本层契约守 |
| **D 插件化每模块** | 每模块一 Plugin | 与单机小型项目不匹配，热重载与打包复杂度最高 |

**推荐 C** 的理由（不作结论，等拍板）：它把需求层三条不变量变成编译期约束——`INV-01/02`（随机与伤害只走一个入口）可由"骰子/管线 API 只存在于 Core+Sim 的 CHT 目录"保证；表现层不得被模拟层依赖可由构建图直接挡死；第四层 `RUN-* → 存档` 有唯一挂载块。

## 结论

**未定**。本 ADR 保持 `提议`，`01-MODULE-MAP` 与 `10-ARCH/11`、`12` 的状态保持 `[未开工]`，直到用户拍板 + 给出工程实况。
拍板后动作：本 ADR 转 `已接受` → 填 `10-ARCH/11-process-topology.md` 与 `12-runtime-objects.md` → `01-MODULE-MAP` 的"UE 侧形态"列去掉待确认 → B2 起可开工。

## 影响面

- 本层：`ARC-TOPOLOGY` `ARC-OWNERSHIP` `JOB-*` 全部；`13-tick-scheduling` 的宿主对象选择；`60-DATA-MODEL` 的 `TYP-*` 归属 Module；`MOD-SAV` 与第四层的交接面
- 上游：`INV-01` `INV-02` `INV-07` `INT-GAME-DAY` `INT-SAVE` `INT-DIE-ROLL`
- 不触碰：需求层任何规则与数值
