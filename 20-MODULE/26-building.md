# 模块卡：设施实体与生产链调度 ｜ `MOD-BLD`

<!--HEAD id="MOD-BLD" kind="module" status="契约已定" max_lines="300"
  upstream="INT-FOOTPRINT INT-DURA-MODEL INT-DRIVE INT-TIER INT-CRAFT-MULT INT-SPOILAGE-MODEL INT-PROJECTILE INT-HUNGER INT-VIGOR INT-GAME-DAY INV-02 INV-04 INV-07 可运行必需"
  req_src="需/20-SYSTEM/21-building.md 第 1.3 节 第 3 节 第 3.5 节 第 3.6.2 节 第 4.0.5 节 第 4.2.1 节 第 4.10 节 第 5 节 第 6.3 节 第 8 节 需/20-SYSTEM/24-equip-item.md 第 3.4.1 节 第 3.4.2 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-BLD-001 API-BLD-002 API-BLD-003 API-BLD-004 API-BLD-005 API-BLD-006 API-BLD-007 API-BLD-008 API-BLD-009 API-BLD-010 API-BLD-011 API-BLD-012 API-BLD-013 API-BLD-014 API-BLD-015 API-BLD-016 API-BLD-017 API-BLD-018 API-BLD-019 API-BLD-020 API-BLD-DAILY API-BLD-DAILY-ASSESS EVT-BLD-001 EVT-BLD-002 EVT-BLD-003 EVT-BLD-004 RUN-FACILITY-INSTANCE RUN-FACILITY-SLOTS RUN-FACILITY-WEAR RUN-FACILITY-STORAGE TYP-FACILITY-STATE TYP-TEARDOWN-MODE TYP-WEAR-TRIGGER"
  consumes="MOD-ITEM MOD-FOOD MOD-CHR MOD-WRL MOD-CHT MOD-SAV MOD-UI MOD-ECON API-ITEM-001 API-ITEM-002 API-ITEM-014 API-ITEM-015 API-ITEM-018 API-CHR-006 API-CHR-008 API-CHR-009 API-WRL-001 API-WRL-007 API-WRL-011 EVT-WRL-004 INV-02 INV-04 INV-07 INT-FOOTPRINT INT-DRIVE INT-TIER INT-DURA-MODEL INT-CRAFT-MULT INT-SPOILAGE-MODEL"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md 60-DATA-MODEL/67-structs-facility.md 60-DATA-MODEL/61-enums.md 40-STATE/44-facility-equip-dura.md 50-SEQ/55-craft-flow.md 50-SEQ/53-daily-tick.md 10-ARCH/13-tick-scheduling.md"
  blocks="OPEN-0008"
-->

> 一句话身份：**全工程唯一的"哪一件设施、占哪些格、什么档、损耗层 L3 还剩多少"四问的权威，也是唯一的 Actor 生成方**——别的模块可以决定"该扣多少耗材、该给什么产能读数、袭击该砸哪一件"，只有本模块决定"设施实例的身份、占地的成立、档位与 L3 的当前值、生产周期的调度"。
> 状态：`[契约已定]`（2026-11-11 · B8）。⚠ **准入范围**：本模块**没有整条不准入实装的契约条**，只有**两条只准交一半**——`API-BLD-015` 只准交**来源行 ID 与宿主容器行的读写**（倍率值与作用轴零字段，✅已解除〔`ADR-0028`〕`OPEN-0231`/`OPEN-0232`；`SlowdownSourceRowId` 为空即无减缓 ⇒ 无仓储路径照常可跑），`API-BLD-020` 只准交**只读产能读数**（"解除中毒／疾病""疾病不扩散""消除疾病源"三类效果一律不实现，✅已解除〔`ADR-0028`〕`OPEN-0233`）。其余 18 条 `API-BLD-*` + 2 条日结算 + 4 条 `EVT-BLD-*` 可交实装。缺口关闭后**只填表**，签名与调用方一字不动。
> 🗂 **留痕**：`API-BLD-017`（弹药回收）曾被本卡与 `30-CONTRACT/36` 同批误判为"整条 `[设计中]`（⛔`OPEN-0026`）"，复核后**撤除**——回收率需求层 `[已定]` 有值（↑ `需/21-building 第 5.1 节 链 E`「战斗后现场回收 40% 未损箭矢」），`OPEN-0026` 现状态只余**叠加上限数值仍留实装期**且卡在 `MOD-ITEM` 的 `PROJ-CAP-*` 侧、**不在本模块**；`API-BLD-017` 与 `API-BLD-011`~`013` 同型（只等内容批次落 `RECOVERY-*` 行值 ⛔`OPEN-0008`）。结论与 `97-OPEN-S` 第二十二批"不登记"四项之② 一致，原文留痕不删（需求层 R10 同规）。
> 契约正文一律在 `30-CONTRACT/36`（**BLD 半边**；同文件的 MGC 半边归 B11，本批零改动），本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0014`（D-1 时间单位读法／D-2 腐坏与进度全派生／D-3 零新 `JOB-*` 与停产是派生态／D-4 设施身份与生成权／D-5 存档面收窄），字段名在 `67-structs-facility`，枚举成员在 `61-enums` 第 2.8 节。
> ⚠ **记号纪律**（↑ `需/21-building 第 4.0.5 节` 命名冲突警示）：本卡一律写"**损耗层 L2／L3**"与"**火源线（L1 线）**"，**禁止**裸写 `L1`／`L2`／`L3`——升级线 `L1~L23` 与损耗层 `L1/L2/L3` 是两套完全不同的记号。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **设施身份与占地的唯一权威**：`int64` 实例号（World 级单调发号、发号器落盘）+ `OccupiedCells` 落成定格 + `CanPlaceAt` 的逐格冲突判定（含"残骸仍占格"与多格占地）—— ↑ `INT-FOOTPRINT`、`ADR-S-0014` D-4。格键**形状**来自 `API-WRL-011`，**判定不在 `MOD-WRL`**（`ARC-OWNERSHIP` D-4）。
2. **「设施与生产链 Actor」的唯一 `SpawnActor`／`DestroyActor` 调用方**，且只落在表现层模块；`AnjiaoSim` 内命中 = 0 —— ↑ `ADR-S-0014` D-4（判据 `GWT-BLD-02`）。⚠ **范围由 B10 收窄**（原写"全工程唯一"）：角色 Pawn 归 **B15**、怪物与地牢物件归 **B13**，各自 spawn、不经本模块。
3. **升级线档位事实的持有**（`Tier` 落盘）与**同类递增项 `N` 的现算**（升级不吃递增项，↑ `需/21-building 第 3.3 节`）—— ↑ `INT-TIER`。**无损耗层 L1**（↑ `ADR-0006`、`OPEN-0096` ✅）。
4. **驱动五类的相容校验与损耗层 L2 的唯一入口**（`FeedFuel`）：槽内容 = 一个物品实例号，**余量 = 该实例的 `Quantity`（派生）**，每日税在 S3 扣一次；"火熄即停产"是 `SM-FACILITY-STATE` 的**派生态、不是状态位** —— ↑ `INT-DRIVE`、D-3。
5. **损耗层 L3 的唯一 writer**（`SettleWear`）+ 四类触发标签的分派：`PER_PERIOD_DAY` → S3、`PER_SEASON` → 订阅 `EVT-WRL-004`、`PER_OUTPUT`／`PER_USE` → 对应入口。**没有"每日一次"的统一节拍** —— ↑ `INT-DURA-MODEL`(设施层)、D-3。
6. **非料理生产链的调度与仓储宿主面**：三槽入口（`CommitProduction`／`CancelProduction`／`CollectProduction`）+ 扣料族序计划（`GetDeductionOrder`，**不扣料**）+ `RUN-FACILITY-STORAGE` **只存宿主与减缓来源、不存内容**（内容在 `MOD-ITEM` 的 `RUN-INVENTORY`）—— ↑ `INT-CRAFT-MULT`、↑ `INT-SPOILAGE-MODEL` ③、D-5。
7. **B5 交下三件的执行侧**：① 维修／保养的**执行**（成本一律取自 `API-ITEM-014`／`API-ITEM-015` 的报价，本模块**不得自建第二份公式**；唯一被允许改的装备侧字段 = `RepairCount` 且只能加一）② 仓储腐坏**减缓倍率的来源行 ID 读写**（值 ✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232` 留空）③ 装备**逐件抗性档位值**的渠道对账（`MITIG-*` 值 ✅已解除〔`ADR-0028`〕`OPEN-0226` 归内容批次）。
8. **`SEQ-DAILY-TICK` 的 S3 与 S6 入口**：S3 只做三件可断言的事（到期对账补算走同一入口／损耗层 L2 每日税扣一次／`PER_PERIOD_DAY` 维度推进）；S6 出 F 档双因子与住所品质的**输入面读数**，**结论与关系写入归 `MOD-ECON`（B12）** —— ↑ `INV-04`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 装备耐久当前值的任何写入 | `MOD-ITEM`（B5，`API-ITEM-011` 是全工程唯一 writer） | 本模块出现对 `CurrentDura` 的赋值，或引用 `TYP-DURA-BAND`／`SM-EQUIP-DURA`（`GWT-BLD-06`） |
| 维修与保养的**报价公式**（材料、工时、体力三成向上取整） | `MOD-ITEM`（B5，`API-ITEM-014`／`015`） | 本模块出现第二份维修成本求值式 |
| 料理的制作、出锅槽、单调计数与进食 | `MOD-FOOD`（B8，`30-CONTRACT/39`） | 本模块写 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY` 任一字段，或走 `API-BLD-011`~`013` 做料理 |
| `RUN-SPOILAGE` 的任何字段（腐坏绑定明细） | `MOD-ITEM`（B5，`API-ITEM-018` 唯一 writer） | 本模块直接写截止时刻、减缓来源或结算方标签（`ARC-OWNERSHIP` D-5） |
| 腐坏三层与剧毒的**结算后果** | `MOD-FOOD`（B8，②层）／`MOD-ECO`（B9，①尸体层） | 本模块在到期回调里自己改可食性或层 |
| 库存的增删与堆叠合并 | `MOD-ITEM`（B5，`API-ITEM-001`／`002`／`004`） | 本模块自己改 `RUN-INVENTORY` 或自实现堆叠规则（补料换件即换指向，**旧件余量不并入**） |
| 三大压力的数值与闸门 | `MOD-CHR`（B3，`API-CHR-007`／`008`／`009`） | 本模块写任何压力值，或比阈值自建第二套档（只准报 `CauseId`） |
| 骰子、伤害、叠加合算 | `MOD-CHT`（B4，`INV-01`／`INV-02`／`API-CHT-003`） | 本模块出现随机调用点或 HP 加减点（设施**没有 HP 条**） |
| 聚落袭击的判定、选中权重、F 档结论、`SM-SETTLEMENT-RELATION`、定价 | B12 `MOD-ECON` | 本模块做袭击判定、写关系态、给 S6 的读数配结论 |
| 尸体四阶段与基地卫生（"腐坏尸体 > N 日每晚扣理智"） | B9 `MOD-ECO` | 本模块在 S3 里做每游戏夜的相位档结算 |
| 料理增益位面与法术位驱动（`SPELL_SLOT` 档的消耗） | B11 `MOD-MGC`（`OPEN-0075` ✅ 建造侧不占法术位） | 本模块持 `RUN-BUFF-SLOTS`／`RUN-SPELL-SLOTS`，或写 `36` 的 MGC 半边 |
| 动作锁定、输入门控、"工时锁定期间能否移动" | **B10 已交**：`MOD-INP` 门控侧（`API-INP-001`／`003`，`SM-ACTION-LOCK`）；**"能否移动"的执行归 B14 移动组件**（`20-MODULE/33` 第 8.1 节第 9 行） | 本模块自己锁输入或为动作时长起节拍 |
| 一切**行值与档位值**（工时、回收率、倍率、系数、档边界、F 档双因子） | 内容导入批次（`ADR-S-0012` D-2；⛔`OPEN-0008` 已决未开工） | 本模块正文或实现里出现裸数值（`GWT-BLD-05`） |
| 存档落盘与迁移、UI 呈现 | `MOD-SAV`（B7）／`MOD-UI`（B14） | 本模块写盘、递增 `schema_version` 或直接操作控件 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-BLD-001` | `CanPlaceAt`：**占地判定唯一入口**（纯查询，含残骸占格与多格） | ↑ `INT-FOOTPRINT` | `30-CONTRACT/36` 第 2.1 节 |
| `API-BLD-002` | `QuoteBuild`：新建与升级**同一报价口**（递增项 `N` 现算） | ↑ `INT-TIER` | 同上 |
| `API-BLD-003` | `BeginBuild`：原子扣料 + 发号 + 占格 + 写截止 + 投 `EXP-BUILD` | ↑ `需/21-building 第 3.4 节` | 同上 |
| `API-BLD-004` | `InterruptBuild`：按原因行退料，**重写截止时刻**或整条移除 | ↑ `需/21-building 第 3.1 节` | 同上 |
| `API-BLD-005` | `FinishBuild`：落成清哨兵 + **此时才扣一次饥饿** + 发 `EVT-BLD-002` | ↑ `需/21-building 第 3.4 节` | 同上 |
| `API-BLD-006` | `QuoteTeardown`：拆除／清理残骸／降级三模式报价 | ↑ `需/21-building 第 3.5 节` | 同上 |
| `API-BLD-007` | `ExecuteTeardown`：三模式执行（**清理残骸后整条实例移除**，发号器不回退） | ↑ `需/21-building 第 3.5 节` | 同上 |
| `API-BLD-008` | `GetFacilityReadout`：状态档 + `Tier` + L3 逐维度 + L2 余量（**全派生只读**） | ↑ `ADR-S-0014` D-2/D-3 | 同上（第 2.2 节） |
| `API-BLD-009` | `GetProductionReadout`：逐槽读数与并行槽数上限 | ↑ `需/21-building 第 5 节` | 同上 |
| `API-BLD-010` | `FeedFuel`：**损耗层 L2 的唯一入口**（驱动相容校验在此） | ↑ `INT-DRIVE` | 同上 |
| `API-BLD-011` | `CommitProduction`：原子扣料 + 写 `InputPlan` + 投 `EXP-PRODUCTION` | ↑ `INT-CRAFT-MULT` | 同上 |
| `API-BLD-012` | `CancelProduction`：按 `InputPlan` 原额退还 + 释放槽 + 撤到期项 | ↑ `需/21-building 第 4.2.1 节` | 同上 |
| `API-BLD-013` | `CollectProduction`：到期回调产出入库 + 推进 `PER_OUTPUT` 维度 | ↑ `INV-04` | 同上 |
| `API-BLD-014` | `SettleWear`：**损耗层 L3 唯一 writer**（调用方只报维度与触发标签） | ↑ `INT-DURA-MODEL` | 同上 |
| `API-BLD-015` | `GetStorageSlowdown`：只出**来源行 ID 与宿主容器行**（倍率值零字段） | ✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232` | 同上（第 2.3 节） |
| `API-BLD-016` | `GetDeductionOrder`：扣料族序计划（**不扣料**，执行侧只执行不重排） | ↑ `需/21-building 第 4.2.1 节` | 同上 |
| `API-BLD-017` | `SettleProjectileRecovery`：弹药回收产出结算 | ↑ `INT-PROJECTILE` · ↑ `需/21-building 第 5.1 节 链 E`（回收率 `[已定]`；`RECOVERY-*` 行值 ⛔`OPEN-0008`） | 同上 |
| `API-BLD-018` | `ExecuteRepair`：维修**执行**（成本取自 `API-ITEM-014`，回写 `RepairCount`） | ↑ `需/24-equip-item 第 3.4.1 节` | 同上 |
| `API-BLD-019` | `ExecuteMaintenance`：保养四动作**执行**（成本取自 `API-ITEM-015`） | ↑ `需/24-equip-item 第 3.4.2 节` | 同上 |
| `API-BLD-020` | `GetMedicalReadout`：医疗防疫四件的**只读产能**（效果侧零字段） | ✅已解除〔`ADR-0028`〕`OPEN-0233` | 同上 |
| `API-BLD-DAILY` | **S3**：到期对账补算 + L2 每日税 + `PER_PERIOD_DAY` 维度推进 | ↑ `INV-04` | `36` 第 2.4 节 |
| `API-BLD-DAILY-ASSESS` | **S6**：F 档双因子与住所品质的**输入面读数**（结论归 B12） | ↑ `需/21-building 第 3.6.2 节`/`第 6.3 节` | 同上 |
| `EVT-BLD-001` | 设施状态档跨档沿（**`SM-FACILITY-STATE` 的唯一发布点**） | ↑ `ADR-S-0014` D-3 | `36` 第 3 节 |
| `EVT-BLD-002` | 落成事实 | ↑ `需/21-building 第 3.4 节` | 同上 |
| `EVT-BLD-003` | 产出事实（**逐项各发一条**，快进不合并） | ↑ `INV-04` | 同上 |
| `EVT-BLD-004` | 损耗层 L3 跨档沿（**只发沿**，不发每次推进） | ↑ `INT-DURA-MODEL` | 同上 |

## 3. 消费的 `EVT-*` / 上游依赖

- **`API-ITEM-002`（B5）**：一切扣料的唯一出口（建造开工、拆除退料的反向、补料、S3 的 L2 每日税、维修耗材）。**要求原子**：任一料扣除失败即整单回滚（`GWT-BLD-09`）。
- **`API-ITEM-001`（B5）**：一切产出入库的唯一出口（生产成品、拆除退料、维修产物）。**禁止**在 `API-BLD-013` 之外产出入库。
- **`API-ITEM-014`／`015`（B5）**：维修与保养的**报价来源**。本模块只执行、只回写 `RepairCount`（且只能加一），**不直接写 `CurrentDura`**。✅已解除〔`ADR-0028`〕`OPEN-0230`（`TOOL_USE` 次数轴）⇒ 本模块**不重置 `ToolUseCount`**（不猜）。
- **`API-ITEM-018`（B5）**：腐坏绑定的投递口。仓储建成后由本模块提供 `SlowdownSourceRowId`，**绑定明细的 writer 仍是 `MOD-ITEM`**。
- **`API-CHR-006`（B3）**：开工前置（体力为零或饥饿不足即无法开工）。
- **`API-CHR-008`／`009`（B3）**：饥饿与体力的唯一注入口。**体力按实际工时结算、不预扣**；**饥饿仅在落成时扣一次**（↑ `需/21-building 第 3.4 节`）。本模块只报 `CauseId`，**不写任何压力值**。
- **`API-WRL-001`（`SimSeconds`）**：一切时刻的唯一来源。**禁止**读实时秒或帧计数（`ADR-S-0008` D-5）。
- **`API-WRL-007`（`DeadlineOf`）**：把工时／周期／L3 周期长度换算成**绝对截止模拟秒**，供 `EXP-BUILD`／`EXP-PRODUCTION` 投递与 `NextDueSimSeconds` 写入。单位读法见 `ADR-S-0014` D-1（需求层的"小时／游戏时／min"一律读作游戏内刻度）。
- **`API-WRL-011`（B2）**：格键**形状**（`FAnjiaoCellKey`）。**判定不在 `MOD-WRL`**（`ARC-OWNERSHIP` D-4）；✅已解除〔`ADR-0028`〕`OPEN-0221`（区块边长）**不影响本模块**——占地只用格键，不用区块键。
- **消费的 `EVT-*`（只一条）**：`EVT-WRL-004`（季沿）——用于 `PER_SEASON` 一类 L3 维度的推进。**除此之外本模块不订阅任何事件**：腐坏到期归 `MOD-FOOD`，袭击后果由 B12 **调用** `API-BLD-004`／写 `IsRubble`（不是本模块订阅袭击事件）。
- **只读内容表**：`DT_FacilityCfg`（八组行：`SCAN-*`／`BUILD-*`·`UPGRADE-*`·`DEMOLISH-*`／`PRODUCTION-*`／`WEAR-L3-*`／`STORAGE-ORDER-*`／`ASSESS-*` + **三组 ⛔ 空列** `SLOWDOWN-*`／`MEDICAL-*`／`RECOVERY-*`；形状见 `67-structs-facility` 第 3 节）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoFacilitySubsystem : UWorldSubsystem` | **World 级**（单实例，随 World 生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 四个 `RUN-FACILITY-*` + **设施发号器** `NextFacilityInstanceId` | 003、004、005、007、010、011、012、013、014、017、018、019、020 + `DAILY`／`DAILY-ASSESS` + 四条 `EVT-BLD-*` 的唯一发布点 |
| `UAnjiaoFacilityRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 001、002、006、008、009、015、016 + **`SM-FACILITY-STATE` 的守卫求值**（四条皆可静态单测） |
| `AAnjiaoFacilityActor` + `UAnjiaoFacilityVisualComponent` | **Actor 级**（表现物，非模拟事实） | **`AnjiaoPresentation`**（**不是 `AnjiaoSim`**） | 一张**非持久化**的"实例号 ↔ Actor"映射表 | 无 `API-*`；**设施 Actor** 的 `SpawnActor`／`DestroyActor` 唯一落点（B10 收窄，非全工程） |
| 装配根 | — | `AnjiaoGame`（只做装配，不写业务规则） | 注入点唯一 | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。
- **为什么设施是 World 级而不是 Actor 级**：设施的**身份**是实例号 + 行 ID，**不是** Actor。把 `RUN-FACILITY-*` 挂到 Actor 上会让"残骸"（已砸但仍占格、仍要能报价与清理）无处安放，也会让发号器随 Actor 生死 ⇒ 读档后撞号。Actor 只是**表现物**：`ADR-S-0014` D-4 明写映射表不落盘、读档后由表现层按实例表重建。
- **为什么"求值"与"写入"分两个对象**：占地判定、报价、状态档守卫、L3 档查表、扣料族序全是"表值 + 现算"的纯函数，分开才能不构造 World 就单测（同 B4 的 `UAnjiaoStackRules`、B5 的 `UAnjiaoItemRules`）；写入侧集中在 Subsystem 才能守住"L3 唯一 writer"与"生成权唯一"。
- **判定（可 grep）**：① `AnjiaoSim` 模块内 `SpawnActor|DestroyActor` 命中 = 0；② 任一 `RUN-*` 字段里 `TObjectPtr|AActor\*` 命中 = 0（`ARC-OWNERSHIP` D-3）；③ 本模块随机函数调用点 = 0（袭击选中权重归 B12，经 `API-CHT-DIE`，↑ `INV-01`）；④ HP 加减点 = 0（**设施没有 HP 条**，↑ `ADR-0006`）；⑤ 对 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY`／`RUN-SPOILAGE` 的赋值点 = 0（writer 唯一）。
- **判定**：本模块**不实现**任何环境判定（失温档归 B9）、不实现动作时长与输入门控（**B10 已交**，`MOD-INP` 门控侧）、不实现定价与关系（归 B12）；它只接受调用方报的**原因行 ID**、**维度行 ID** 与**触发标签**。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-FACILITY-INSTANCE`（逐件：行 ID、占格、`Tier`、在建截止、`IsRubble`、燃料槽指向 + **发号器**） | `MOD-BLD`（唯一：003／004／005／007／010／B12 的袭击后果入口） | 008／009、`MOD-FOOD`、`SM-FACILITY-STATE`、`MOD-SAV`、`MOD-UI` | **Y**（发号器不落则读档撞号） | `[契约已定]` |
| `RUN-FACILITY-SLOTS`（**非料理生产链**周期槽：配方行、完成绝对秒、`InputPlan`） | `MOD-BLD`（唯一：011／012／013） | 009、`JOB-EXPIRY-TICK` 回调、`MOD-UI`、S3 对账 | **Y** | `[契约已定]` |
| `RUN-FACILITY-WEAR`（**损耗层 L3** 逐维度：当前值、`CycleCount`、`NextDueSimSeconds`） | `MOD-BLD`（**唯一：014**） | 008、`SM-FACILITY-STATE` 守卫、`MOD-UI`、S3 | **Y** | `[契约已定]`（逐维度的量与档边界 ⛔`OPEN-0008`） |
| `RUN-FACILITY-STORAGE`（仓储宿主：容器行清单 + `SlowdownSourceRowId`） | `MOD-BLD`（唯一：005／007 落成与拆除时同步） | `API-ITEM-018`（投绑定）、`API-FOOD-013`（合成 span）、`API-FOOD-002`（扣料序） | **Y** | `[契约已定]`（倍率值与作用轴 ✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232` **零字段**） |
| 状态档、进度百分比、剩余工时、L2 槽余量、L3 上限与档、同类实例数 `N`、F 档判定结果、驱动类、槽容量上限 | **无人写**（每次现算：内容表 + `now` + `API-WRL-*`） | 经 `API-BLD-*` 查询 | **N**（`ADR-S-0014` D-2；`GWT-BLD-03` 的 grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：上表前四行的"谁写"各只有一个模块，第五行无 writer（派生量）。**损耗层 L3 三字段的写入口全工程只有 `API-BLD-014` 一个**（与 `INV-02` 的伤害管线、B5 的 `API-ITEM-011` 同型手法，判据 `GWT-BLD-04`）；**损耗层 L2 在本模块零字段**——余量就是燃料物品实例的 `Quantity`（在 `66` 的 `RUN-ITEM-INSTANCE` 里），给它建 next-due 或余量字段 = 与日锚点各算一遍（违 I-9）。
**存档面**：`SEC-FACILITY`（`10-ARCH/15` 第 2 节清单第 13 面，四个节点，B7 预登记的三处范围已收窄：仓储**内容**／欠费期数／L2 **燃料本体**均不入本面）；`schema_version` 自 **2** 起，v1 槽经 `Migrate_v1_to_v2` 补空集读回**无设施的基地**（**不得**从 `DT_*` 反推）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`，`ADR-S-0014` D-3） | — | — | — |

- **建造落成**走 `EXP-BUILD`、**生产链周期完成**走 `EXP-PRODUCTION`——两类别本批新增于 `10-ARCH/13` 第 3.1 节，由 `JOB-EXPIRY-TICK`（T2 1Hz）回调 `API-BLD-005`／`API-BLD-013`（这两条的**唯一合法驱动方**）。
- **B2 在 `10-ARCH/13` 第 3.2 节预登记的「生产链进度推进 T2」由 `EXP-PRODUCTION` 兑现，不发新 `JOB-*` 号**（留痕手法同 `JOB-SPOILAGE-TICK` 被 `ADR-S-0008` 吸收）。
- **损耗层 L3 按维度分行、不是每日一次**：`PER_PERIOD_DAY` → S3（`API-BLD-DAILY`）；`PER_SEASON` → 订阅 `EVT-WRL-004`；`PER_OUTPUT` → `API-BLD-013`／`017`／`018`；`PER_USE` → `API-BLD-010`。**S3 只推进第一类，其余三类各挂自己的入口，S3 不得代劳。**
- S3 与 S6 由 `JOB-DAILY-TICK`（B2）调用，**本模块不为其新开节拍**；链内**禁止**调任何存档写入口（I-7）。
- 动作时长（补料／取菜／维修的一次工具动作）归 **B10 已交**的 `SM-ACTION-LOCK`（`40-STATE/43`；发起经 `API-INP-001`，本模块是四家发起方之一），本模块只回报"这是一次工具动作"，**不得**为此起 `JOB-*`；**体力扣减由本模块经 `API-CHR-009` 结算**，门控只读不扣（`ADR-S-0003` D-3）。

## 7. 接缝与状态机 / 时序落点

- **状态机**：`SM-FACILITY-STATE`（`40-STATE/44`，本批转 `[契约已定]`）——四态 `UNDER_CONSTRUCTION`／`OPERATIONAL`／`HALTED`／`RUBBLE`，**本机是派生态机**：只有 `RUBBLE` 由落盘事实 `IsRubble` 直接给，其余三态由 `(BuildDeadlineSimSeconds, FuelSlotItemInstanceId → 该实例的 Quantity, WEAR-L3-* 档)` 现算；**判定优先级 `RUBBLE` ＞ `UNDER_CONSTRUCTION` ＞ `HALTED` ＞ `OPERATIONAL` 写死在本机、不落盘不入表**。与装备侧 `SM-EQUIP-DURA`（`40-STATE/47`）**彻底解耦**：两套不共用 HP／公式／档位枚举／状态机（↑ `ADR-0006`、`ADR-S-0011` D-3）；**唯一交叉点** = `API-BLD-018` 回写 `RepairCount`。
- **时序**：`SEQ-CRAFT`（`50-SEQ/55`，本批转 `[契约已定]`）——三条尾链（建造 A／料理 F／非料理生产 P）共用前置 C1~C6；本模块在 C1（`API-BLD-008`）、C2（`API-BLD-010`，**驱动相容校验在此**）、C3（`API-BLD-001`，**仅建造段**）、C4（`API-BLD-002`／`006` 报价）四步上是权威，P1~P5 段全部由本模块写。`SEQ-DAILY-TICK`（`50-SEQ/53`）的 **S3 = `API-BLD-DAILY`、S6 = `API-BLD-DAILY-ASSESS`**（本批写实）。`SEQ-BOOT`（`50-SEQ/51`）是本批三组空列的断言落点。`SEQ-EXTRACT`（B13）消费 007 的拆除清理。
- **架构**：`ARC-OWNERSHIP` D-1（宿主级别）／D-3（禁 Actor 引用 ⇒ 实例号寻址）／**D-4（占地判定归 `API-BLD-*`，不在 `MOD-WRL`）**／D-5（唯一写入方）／D-7（持久化归属）；`ARC-TOPOLOGY` D-2／D-7；`ARC-TICK` D-4／D-5（到期队列）；`ARC-SAVEPIPELINE`（B7 汇总 + B8 的 `SEC-FACILITY` 面）。
- **口径决策**：`ADR-S-0014`（D-1~D-5，本批新建）；与 `ADR-S-0008`／`0009`／`0011`／`0012`／`0013` 同构（真源最少、派生全算、到期项复用、缺行即断言）。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7；本模块的 `SEC-FACILITY` 于 B8 落在 `schema_version = 2`，**当前构建版本以 `10-ARCH/15` 第 2.4 节为准，本卡不维护该计数**）；`DT_FacilityCfg` 八组行落地与三组 ⛔ 空列填值 → 内容导入批次（⛔`OPEN-0008`）；设施面板／进度条／荒凉感提示／F 档显示 → `MOD-UI`（B14）；袭击判定与选中权重、F 档结论与 `SM-SETTLEMENT-RELATION`、欠费期数 → B12；医疗防疫四件的**效果侧** → B11 与 `39` 各接一条后果路径（✅已解除〔`ADR-0028`〕`OPEN-0233`）；弹药回收率的**行值** → 内容导入批次（⛔`OPEN-0008`；叠加上限侧 ⛔`OPEN-0026` 归 `MOD-ITEM`）；补料／取菜／维修的动作锁定与输入门控 → **B10 已交**（`30-CONTRACT/40`；本模块只发起、不持锁）。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B8 |
|---|---|---|---|
| 弹药回收率与叠加上限 `[初值]` | **`OPEN-0008`**（回收率的行值）；~~`OPEN-0026`~~ **本批复核后不再挂本模块**（该号现状态只余叠加上限、卡在 `MOD-ITEM` 的 `PROJ-CAP-*`；回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`） | `RECOVERY-*` 组**空列**，`API-BLD-017` 按 `[契约已定]` 交付、缺行即 `SEQ-BOOT` 断言报号（与 `API-BLD-011`~`013` 同型）；`SEQ-CRAFT` 仍**不为它留独立步骤**（它是 `API-BLD-013` 的一条产业配方） | 不阻塞：20 条 `API-BLD-*` 与生产链闭环全部可交实装 |
| 仓储减缓的**作用轴**（乘在保质期上还是乘在剩余比例上）两稿各给一轴 | **`OPEN-0231`**（本批 L4 新立） | `API-BLD-015` 只出**来源行 ID**、`SLOWDOWN-*` 组**空列**；`SlowdownSourceRowId` **非空而倍率缺行 → 断言报号**，**禁止**按"倍率 = 1"续跑；**为空即无减缓** ⇒ 无仓储路径照常可跑 | 只卡**有仓储减缓**那一条路径 |
| 烘干架同轴两值（两稿相差 2 倍且已被 `[已定]` 食谱表消费） | **`OPEN-0232`**（本批 L4 新立） | 同上（`SLOWDOWN-*` 的烘干一行留空）；本层**不择值**（R12） | 同上 |
| 「疾病」全库零定义体（给了概率、没给后果本体），且 ↑ `需/21-building 第 4.10 节`「疾病系统唯一的落点」与 ↑ `需/22-food 第 2.4 节`、↑ `需/24-equip-item` 的中毒条款并存 | **`OPEN-0233`**（本批 L4 新立） | `API-BLD-020` 只出**只读产能**，`MEDICAL-*` 组**空列**；三类防疫效果**一律不实现**；请求效果读数即断言报号。**本层不裁决"唯一落点"这句**（已报用户，R12） | 卡效果侧；**不卡产能读数**，也不卡剥皮架／焚化炉的产物去向（走通用生产链） |
| 「工具兼武器」次数轴两稿互指、N 无值 | **`OPEN-0230`**（B5 立） | `API-BLD-018`/`019` **不重置 `ToolUseCount`**（不猜）；`TOOL-WEAR-*` 组空列 | 不阻塞：执行侧只回报成功 |
| 装备逐件抗性档位值无 owner 值 | **`OPEN-0226`**（B4 立） | `MITIG-*` 组空列；**与本模块的维修执行无关**（那是装备抗性，不经维修） | 不阻塞 |
| 一切行值与档位值（工时／回收率／倍率／系数／档边界／F 档双因子） | **`OPEN-0008`**（需求层 ✅已决·**执行已完成**〔需求库第二十八批 `ADR-0029`〕；设施**业务表** `TAB-FACILITIES` 126 行已建成可导入，但本表是**本层技术配置表**，其行值仍留空待内容导入批次） | `DT_FacilityCfg` 八组行**只定列与行 ID 形状**；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1） | 不阻塞契约，阻塞**可玩**；按 D-2 归内容导入批次 |
| 制作域账目未收敛（171 vs 213） | **`OPEN-0179`** ★需用户拍板（已约定延后） | 本模块不建账目；`PRODUCTION-*` 行以内容表为准（`ADR-S-0012` D-2） | 不阻塞 |
| 袭击判定与选中权重、欠费期数 | 无号（归 B12，需求层 `第 3.6 节` 已定后果形状） | `IsRubble` 字段照落盘、`API-BLD-004` 的**被砸路径**照写；**判定与权重零字段** | 不阻塞：后果入口已通 |
| `需/21-building 第 11.4 节` 整节作废而标签未同步 | `OPEN-0198`（需求层既有） | 本层**不引用该节任何一行**；`63-table-mapping` 已跳过作废留痕列 | 不阻塞（报告项，需求库不动手） |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0231`／`OPEN-0232`／`OPEN-0233` 三号的镜像登记在 `95-DECISION/97-OPEN-S.md`，需求层侧已由本批 L4 回流立号（`52-OPEN.md`）。
>
> **B8 复核后"不登记"的四项**（原列观察项，取证发现需求层**已定**或属**本层工程自决**，登记即造假缺口）：
> ① **两层损耗的模型本身** —— ↑ `需/21-building 第 1.3 节` `[已定]`（v1.5）已明写"损耗层 L2 不需要计时器、不需要 HP 条，只需要'槽空了就不出活'"、"损耗层 L3 每个衰减维度独立数值"；损耗层 L1 已随 `ADR-0006`／`OPEN-0096` ✅ **取消** ⇒ 本层 `TYP-DURA-LAYER` **不建 `L1` 成员**（建了就是给一个永不填的值留路径）。
> ② **设施身份用什么形状** —— ↑ `需/11-world 第 6.2.1 节` 已定"存档须能还原设施位置／占地／等级／在建进度"这一事实；"运行时身份是实例号还是格键"是本层工程问题 → `ADR-S-0014` D-4 自决（`int64` 单调、World 级发号、发号器落盘），**备选 E（用格键当身份）已否决**：格键无法表达"同一件的两个生命周期阶段"。
> ③ **停产是不是一个状态位** —— 需求层无条文，但 `ADR-S-0014` D-3 已在本层裁定为**派生态**（守卫 = 损耗层 L2 槽空 ∨ L3 衰减到停），不落盘 ⇒ 属本层工程自决，不是需求层缺口。
> ④ **时间单位词的三种写法**（小时／游戏时／min） —— `ADR-S-0014` D-1 裁定一律读作**游戏内刻度**并经 `API-WRL-007` 换算，登记进 `91-GLOSSARY` 的等价词表；**不因此立号**（三词同指一个已定刻度，立号即造假缺口）。

## 9. 可运行验收

**本卡不重抄 `GWT-BLD-01`~`10`**（唯一落点在 `30-CONTRACT/36` 第 8 节，两处并存即第二事实源，L1 层内版）。本卡只补**模块卡层**的四条装配与归属判据：

- **GWT-BLD-M1**（装配边界）：Given 全工程，When grep ① `AnjiaoSim` 的 `.Build.cs` 依赖列表 ② **设施放置／拆除链上的** `SpawnActor|DestroyActor` ③ `UAnjiaoFacilitySubsystem` 的注入点，Then ① 不含 UMG／Slate ②全部命中 `AnjiaoPresentation` 的设施表现物、`AnjiaoSim` 内 = 0（**全工程口径只对 `AnjiaoSim` 这一项成立**；角色 Pawn／怪物／地牢物件的 spawn 分别归 B15／B13，B10 收窄）③ 唯一命中装配根 `AnjiaoGame`。
- **GWT-BLD-M2**（World 级理由可测）：Given 一件设施被砸为残骸后清理、并在同一格重建，When 查实例表，Then 旧实例号**已整条移除**、新件拿到**更大的新号**（发号器不回退），且 `OccupiedCells` 在重建前一直被旧残骸占用（`API-BLD-001` 报冲突）。
- **GWT-BLD-M3**（两套耐久零共用）：Given 全工程，When grep `MOD-BLD` 内的 `TYP-DURA-BAND`／`CurrentDura`／`API-ITEM-011`／`SM-EQUIP-DURA`／损耗层 L1 相关符号，Then 命中 = 0；唯一例外 = `API-BLD-018` 回写 `RepairCount` 一处且只能加一（`GWT-BLD-06` 的模块卡侧镜像）。
- **GWT-BLD-M4**（writer 唯一与零落盘派生量）：Given 全工程，When grep ① 对 L3 三字段（`CurrentValue`／`CycleCount`／`NextDueSimSeconds`）的赋值点 ② `RUN-FACILITY-*` 里的 `StateBand|IsHalted|Progress|RemainingSeconds|FuelRemaining|FacilityCount|AssessResult` ③ 对 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY`／`RUN-SPOILAGE` 的赋值点，Then ① 全部命中 `API-BLD-014` ② 命中 = 0 ③ 命中 = 0。
