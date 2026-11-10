<!--HEAD id="DOC-CHANGELOG-S" kind="map" status="框架已定" max_lines="400"
  upstream="INT-SAVE"
  req_src="需/50-DECISION/53-CHANGELOG.md"
  provides="-" consumes="-"
  load_with="00-ENTRY" blocks="-"
-->

# 98-CHANGELOG-S · 本层变更流水（新行在上）

> 格式与需求层 `53-CHANGELOG` 同构：日期 ｜ 批次 ｜ 触碰节点 ｜ 改了啥 ｜ 上游锚点 ｜ 追溯回执。**三份回执缺一不可**（L8）。

| 日期 | 批次 | 触碰节点 | 改动 | 上游锚点 | 追溯回执 |
|---|---|---|---|---|---|
| 2026-11-10 | **B1 补批：`OPEN-0218`/`0219` 闭环对齐** | `TYP-ASSET-*` `ARC-ASSET` `ADR-S-0007` `DOC-ENTRY` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-GLOSSARY` | 需求层同用户裁决 → `ADR-0026` 新立第八类表 **`TAB-ASSETS`**（并回改三处幽灵列）。本层据此把"过渡实现"转**正式派生**：`64-asset-binding` 由 `[设计中]` 升 **`[契约已定]`**，绑定行改为**一行 = 一个业务行 × 一个呈现槽**（前 6 列与 `TAB-ASSETS` 一对一，后 8 列为本层 `[技术值]`），`TYP-ASSET-ID` 命名规则改从需求层 `ASSET_<域>_<row_ref>_<槽>`，第 3 节七行 `⛔OPEN-0218` **全部撤除**，新增 GWT-ABIND-05（重复槽行即导入失败）；`18-asset-pipeline` ⑤⑥ 环改为"改需求层那一行的 `final`/`status` → 重新生成 `DT_AssetBinding`"；`ADR-S-0007` 遗留前提清零；`97-OPEN-S`/`04-BACKLOG`/`00-ENTRY`/`91-GLOSSARY` 同步 | `需/ADR-0026` · `需/30-DATA/30-SCHEMA.md`（v2 `TAB-ASSETS`）· 用户 2026-11-10 授权（"按推荐处理，我给予你授权修"） | 见下「B1 补批三份回执」 |
| 2026-11-10 | **B1 架构 + 技术栈 + 资产** | `ARC-TOPOLOGY` `ARC-OWNERSHIP` `ARC-TOOLCHAIN` `ARC-ASSET` `TYP-ASSET-*` `ADR-S-0005` `ADR-S-0006` `ADR-S-0007` + `DOC-MODULE-MAP` `DOC-BACKLOG` `97-OPEN-S` `91-GLOSSARY` `DOC-ENTRY` | ① `11-process-topology` 由骨架升 `[契约已定]`：单进程、**6 个 C++ Module 的边界规则表 B-1…B-5**（含"`AnjiaoSim` 依赖表不含 UMG/Slate/EnhancedInput"）、3 个构建目标、World 切分与 `ULevelStreamingDynamic` 房间预制、插件白名单、World Partition 关闭 + 重开触发、唯一装配根。② `12-runtime-objects` `[契约已定]`：五级宿主表、GameInstance 只准放三样、GC 引用规则（`TObjectPtr`/`TWeakObjectPtr`/`TSoftObjectPtr`/行 ID+`TMap`）、生成权唯一写入方表、销毁与存档归属。③ 新增 `17-workstation-toolchain`：Mac 只管文档、Windows 只管代码，**Windows 技术栈钉值**（UE 5.8 / VS 2022 17.14+ / MSVC v14.50 / Win11 SDK 10.0.26100+）+ 装机校验命令 + 仓库初始化 + 日常命令。④ 新增 `18-asset-pipeline`：六阶段资产流水线、导入设置、**空槽兜底规则表（空槽永不崩）**、主材质 `M_AnjiaoStandard`、替换波次 W1–W6。⑤ 新增 `64-asset-binding` `[设计中]`：`TYP-ASSET-BINDING` 14 字段契约 + 7 类需求表→绑定键映射，每行标 `⛔OPEN-0218`。⑥ 三条 ADR 落 `已接受`：`0005` 工具链、`0006` 持久化（**无数据库**：`USaveGame` 版本化槽 + 逐级纯函数迁移 + 原子写 + `.bak`；SQLite 列为有触发条件的未来路径）、`0007` 资产策略（灰盒先行 + `asset_id` 绑定 + 台账驱动替换 + 9 项收货验收单） | `需/20-SYSTEM/21-building`（设施生成权）· `需/30-DATA/30-SCHEMA`（7 类表列契约）· `需/40-INTERFACE.md` `INT-SAVE`/`INT-SLOT`/`INT-BODY-SIZE` · `需/50-DECISION/52-OPEN.md`（`OPEN-0218`/`0219`）· 用户 2026-11-10 指令（Windows 技术栈 + 默认方块 + 后期逐个替换） | 见下「B1 三份回执」 |
| 2026-11-10 | **B0 建档** | `DOC-ENTRY` `DOC-MODULE-MAP` `DOC-CONTRACT-REGISTRY` `DOC-TRACEABILITY` `DOC-BACKLOG` `90-LAYER-RULES` `91-GLOSSARY` `ADR-S-0001` `ADR-S-0002` + 44 份骨架 | 建立系统设计层库：目录分区、L1–L10 派生规则、ID 命名空间、施工包预算、自足头格式、`tools/check.py`；模块清单从需求层 11 模块码派生并补 `UI/INP/SAV`；契约注册表覆盖需求层 41 个活接口（含 7 个 `[待立项]`） | `需/90-DOC-RULES.md`（R1/R3/R4/R11/R12/R13）· `需/01-IMPACT.md` 依赖图 · `需/40-INTERFACE.md` 接口全集 · `需/PROJECT-BRIEF.md` 方向三 | 本次**零数值写入**：本层不含任何需求值，只建锚点。已按 `01-MODULE-MAP` 依赖图复查 13 模块的上游 INT-*，逐个对照 `02-CONTRACT-REGISTRY` 分组，无遗漏、无重复定义。`⛔` 缺口 12 项已镜像进 `97-OPEN-S` |

## B1 补批三份回执（L8）

**回执一 · 变更流水**：本层触碰 **8 份文件** = 内容件 3（`60-DATA-MODEL/64` 升 `[契约已定]` 并改行形状、`10-ARCH/18` ⑤⑥ 环与影响面、`ADR-S-0007` 前提清零）+ 治理件 5（`00-ENTRY`、`04-BACKLOG`、`97-OPEN-S`、`91-GLOSSARY`、本文件）。**未新建任何文件、未删除任何文件**；需求层侧的 `TAB-ASSETS` 与三处幽灵列回改由**需求库会话**完成（`ADR-0026`），本层只承接、不代改需求库。

**回执二 · 待决状态迁移**：本层不自立待决编号（L10），故本批**零新增、零关闭**（本层视角）；镜像表 `97-OPEN-S` 第一章两行由 ⏳/待修复 → **✅已闭**（真源仍是需求层 `52-OPEN`：179 条 / ✅142 / ❌7 / ⏳30，需用户拍板仅剩 `OPEN-0179`）。`blocks` 字段本批从 `ADR-S-0007`、`ARC-ASSET`、`TYP-ASSET-*` 三处清零 → **本层当前无任何被 OPEN 卡住的已开工节点**。

**回执三 · 影响检查**：
1. **数值面**：零改动。本批未写任何 `[技术值]` 数字，`10-ARCH/17` 的"帧预算暂不定义（等 `ADR-S-0004`）"保持不变。
2. **接口面**：未新增 `INT-*`（L10）；`02-CONTRACT-REGISTRY` 覆盖度未动（需求层活接口 51 / 覆盖 51）。
3. **命名与形状**：`TYP-ASSET-BINDING` 行形状由"一行四槽列"改为"**一行一槽 + `SlotKind`**"，`AssetId` 命名规则改从需求层 `ASSET_<域>_<row_ref>_<槽>`，`Mesh`/`Icon`/`Sound`/`Vfx` 四个类型化列合并为一对 `FSoftObjectPath`（`Placeholder`/`Final`）+ 按槽 cast 的访问器，`Domain` 字段取消（由 `AssetId` 域段解析）。**影响面**：`18-asset-pipeline` ⑤⑥ 环（已同步）、B6 的 DataTable 生成器（尚未开工，无返工）、`GWT-ABIND-01~05`（已重写）。改形的唯一理由 = 与需求层权威表**一对一**，避免同一事实两种形状（L1）。
4. **追溯面**：`64-asset-binding` 的 `upstream` 新增 `TAB-ASSETS`（需求层已存在，`X-UNKNOWN` 通过），追溯矩阵重生成后 `TAB-ASSETS` 有唯一下游落点，无反复登记。
5. **状态词**：`TYP-ASSET-*` `设计中`→`契约已定`（L7 合法词），意味着该件**可交实装**；其余文件状态词不变。
6. **机械检查**：`tools/check.py --trace` 重生成 + `tools/check.py` 复跑，退出码 0（结果见提交说明）。
7. **边界守恒**：本批只引用需求层新表，未在本层复制 `TAB-ASSETS` 的行内容；`exposure_delta` 一类**作废留痕列仍不实现**（与需求层 `ADR-0006`/`0007`/`0012` 一致）。

## B1 三份回执（L8）

**回执一 · 变更流水**：上表 B1 行即完整流水（4 份 `10-ARCH` + 1 份 `60-DATA-MODEL` + 3 份 ADR 新建或升档，5 份治理/入口文件同步）。触碰节点全部为**架构与工程侧**，未写任何模块契约正文（`20-MODULE`/`30-CONTRACT`/`40-STATE`/`50-SEQ` 一律留 `[未开工]`，交 B2 起）。

**回执二 · 待决状态迁移**：本批**未关闭任何 OPEN**，也未在本层自创裁决。L4 三步回流 **2 条**（提出方 = 系统设计层，已登记进需求层 `52-OPEN` P 组，需求层计数 177→**179** / 开放 30→**32**）：
- `OPEN-0218` 内容表缺"资产绑定列"归属 → 需求层 `30-SCHEMA` 七表无承载列，本层 `64-asset-binding` 只能以 `⛔` 接缝过渡。**状态 ⏳需用户拍板**（推荐 A：新立 `TAB-ASSETS`）。
- `OPEN-0219` `TAB-FACILITIES` 幽灵列 `exposure_delta`（`INT-EXPOSURE` ❌作废）与 `wear_layer`（`ADR-0006` 已取消 L1）。**状态 `[待修复 · 非拍板]`**，等授权后回需求层改表头。
本层 `97-OPEN-S` 镜像同步，两条均标"不阻塞 B2"。`ADR-S-0003`（UI/INP 开工前提）、`ADR-S-0004`（帧预算/性能门槛）仍 `未立`，属后续批次。

**回执三 · 影响检查**：
1. **数值面**：本批零需求数值复述（L1）。技术栈版本号（5.8 / 17.14 / v14.50 / 10.0.26100+）是**工程选型事实**，不属需求层数值；`RUN-SAVE-HEADER.schema_version` 起始 1 标 `[技术值]`；帧预算**故意不写数字**（依赖 `ADR-S-0004`）。
2. **接口面**：本层**未新增任何 `INT-*`**（L10），`02-CONTRACT-REGISTRY` 覆盖度未动。
3. **引用面**：`18-asset-pipeline` / `64-asset-binding` 对 `TAB-ITEMS`/`TAB-RECIPES` 等只引行 ID 与列名，不复制内容；`10-ARCH/12` 的生成权条款全部指向 `MOD-BLD`/`MOD-ECO`/`MOD-DUN`/`MOD-ITEM` 现有模块码。
4. **实物面**：MacBook 侧只落文档，未安装 UE、未触碰任何 `.uasset`；装机清单与仓库初始化为 Windows 侧待办（批次 B18），交由用户在 Windows 执行并回填实测版本。
5. **向下影响**：`ADR-S-0006`（无数据库）与 `ADR-S-0007`（灰盒 + `asset_id`）会决定第四层存档 schema 与实装期的目录结构，二者已 `[契约已定]`，B2 起所有模块契约必须按 6-Module 边界与两词引用规则书写；违反视为编译期错误，不需再开评审。
6. **机械校验**：`tools/check.py --trace` 重生成追溯矩阵，`tools/check.py` 退出码 0（见提交前实测输出）。

## 沿革注记（不是变更，是决策留痕）

- **为什么不并入需求库**：需求库 18365 行、39 份文件，是"规则事实源"。本层是它的**派生物**，混库会让"规则"与"程序怎么长"互相污染，且需求库已有自己的 R 系列宪法与批次记账（`ADR-0002` 文档体系 v1）。分库 = 分层，两库各守一条派生方向。
- **为什么不复用需求层的 `INT-*` 当本层契约 ID**：`INT-*` 是**字段级语义**（负重上限是多少），`API-*` 是**调用级契约**（谁能查、返回什么、失败怎样）。混用会让 L3（不许在需求缺口处自创）失去机械可判定性。
- **为什么模块清单是 13 而不是 11**：`MOD-UI` / `MOD-INP` 需求层无系统稿，但"可运行"离不开输入与反馈 → 标 `↑可运行必需`（L2 例外档），且必须补 `ADR-S-0003` 才准开工。`MOD-SAV` 从 `INT-SAVE` 独立成模块，因为它是第四层的接口方。
- **本层唯一"框架已定"的东西是结构与规则**；44 份骨架文件全部 `[未开工]`，`[契约已定]` 为 0 —— 这是有意的：**结构先定，内容按批次填**，避免一次写完再返工。
