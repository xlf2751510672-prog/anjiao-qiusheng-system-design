# 数据模型：结构体与运行时状态：地牢实例 / 远征保险 / 唯一性标记 / 地牢配置表

<!--HEAD id="RUN-DUN-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-ZONE-DIFFICULTY INT-DIE-ROLL INT-RARITY-LADDER INT-GAME-DAY INT-WEIGHT-CAP INT-SANITY INT-SAVE INV-01 INV-07 可运行必需"
  req_src="需/20-SYSTEM/26-dungeon.md 第 2~8 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.3 节 需/20-SYSTEM/24-equip-item.md 第 4.6 节 第 6.4 节 需/40-INTERFACE.md INT-ZONE-DIFFICULTY INT-DIE-ROLL"
  provides="TYP-* RUN-*" consumes="MOD-DUN MOD-ITEM MOD-CHR MOD-CHT MOD-WRL MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/38-progression-dungeon.md 20-MODULE/31-dungeon.md 50-SEQ/56-extract-flow.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/66-structs-item.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0020-dungeon-extract.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0221"
-->

> 状态：`[设计中]`（2026-11-13 · B13）。本文件是 `62`／`65`／`66`／`67`／`68`／`69`／`70`／`71` 的**同族第九分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物，`68` = 生态，`69` = 成长与输入，`70` = 法术与增益，`71` = 经济与聚落关系，`72` = 地牢与唯一性）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与同族各分册同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**（`ADR-S-0020` D-1）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。
> ⚠ **本文件只存地牢进度、保险事实与唯一性标记**（↑ `需/11-world 第 6.2.1 节`「唯一性标记」类 + `26-dungeon` 远征进度）。**金币余额不在本文件**（在 `62` 第 2.8 节 `RUN-CHR-ATTRIBUTES.GoldBalance`，writer `MOD-CHR`，经 `API-CHR-015`，`ADR-S-0020` D-4）；**战利品本体不在本文件**（在 `66` `RUN-ITEM-INSTANCE`/`RUN-INVENTORY`，writer `MOD-ITEM`）；**HP/理智/饥饿当前值不在本文件**（在 `65`/`62`，writer `MOD-CHT`/`MOD-CHR`）；**四路压力数值不在本文件**（各单路权威 `INT-GAME-DAY`/`INT-SANITY`/`INT-WEIGHT-CAP`/`22-food`，本文件只存撤离逼迫的组合事实）。

## 1. 清单（B13）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-DUN-INSTANCE` | `USTRUCT`（World 级一份，当前实例；无远征时 `bActive=false`） | 第 2.1 节 | **Y** | `MOD-DUN` | `[契约已定]`（规模值 `[初值]` ⛔`OPEN-0008`；生成算法 `[待实装期]`） |
| `RUN-DUN-INSURANCE` | `USTRUCT`（World 级一份，逐角色保险事实） | 第 2.2 节 | **Y** | `MOD-DUN` | `[契约已定]`（定价已决 `OPEN-0203` ✅） |
| `RUN-UNIQUE-MARKS` | `USTRUCT`（World 级一份，全存档唯一性事实） | 第 2.3 节 | **Y** | `MOD-DUN`（首通/鲸尸）／`MOD-ITEM`（唯一清单） | `[契约已定]`（形状） |
| 查询值与事件载荷（读数列于第 2.4 节） | `USTRUCT`（临时） | 第 2.4 节 | **N** | `MOD-DUN` 派生 | `[契约已定]` |
| `DT_DunCfg` | DataTable RowStruct | 第 3 节 | N（随包静态） | 内容表管线 B6 + `MOD-DUN` 读 | `[契约已定]`（形状）；保险定价行写实、生成规模行 ⛔`OPEN-0008` |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-DUN-INSTANCE  `FAnjiaoDunInstance`  [契约已定]
> **地牢实例进度的唯一事实源。** 需求层「远征中的层序与房间装配状态」待存（↑ `需/26-dungeon 第 3 节`、`10-ARCH/15` 第 2.2 节 `SEC-DUN` 行）。**层序/房间装配/耗尽集是事实、落盘**；稀有度梯度、压力阈值、撤离窗口宽度**全派生**（D-1）。单次实例不补刷（↑ `需/23-ecology 第 10.1 节` `OPEN-0129` ✅）⇒ 耗尽集只增不减、重进新实例才清空。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `bActive` | `bool` | 是否处于远征中（事实）；入场置真、撤离/死亡结算后置假；迁移补 **false** | `MOD-DUN`（`API-DUN-001`/`003`/`004`） | `API-DUN-002`、`SEQ-EXTRACT`、`MOD-SAV` | **Y** | ↑ `需/26-dungeon 第 2/5 节` |
| `InstanceSeed` | `int64` | 本实例程序生成种子（事实，入场经 `API-CHT-DIE` `GENERATION` 域掷定）；**生成算法 `[待实装期]`**，本字段只存种子不存房间图 | `MOD-DUN`（`API-DUN-001`） | 表现层房间拼装（实装期）、`API-DUN-002` | **Y** | ↑ `需/26-dungeon 第 3 节` · `INV-01` |
| `CurrentLayer` | `int32` | 当前层序（1=浅层／2=中层／3=深层，↑ `需/23-ecology 第 10.2/10.3/10.4 节` 三层）；**层数对齐生态、不建枚举**（D-7）；迁移补 **0**（无远征） | `MOD-DUN`（`API-DUN-001`/`003`） | `API-DUN-002`、`MOD-UI` | **Y** | ↑ `INT-ZONE-DIFFICULTY` · `需/26-dungeon 第 3/8 节` |
| `RoomAssembly` | `TArray<TYP-DUN-ROOM>` | 房间装配状态（逐房间一条：房间行 ID + 类型 + 是否已清理）；**结构 `[初值]`、拼装算法 `[待实装期]`**；迁移补**空集** | `MOD-DUN`（`API-DUN-001` 生成、`API-DUN-006` 清理推进） | `API-DUN-002`、`API-DUN-007`（首通判定） | **Y** | ↑ `需/26-dungeon 第 3 节` |
| `ExhaustedNodes` | `TArray<FName>` | 已耗尽资源点/敌人点键集（**不补刷事实**，只增不减）；迁移补**空集** | `MOD-DUN`（`API-DUN-006`） | `API-DUN-006`（掉落守卫）、`API-DUN-002` | **Y** | ↑ `需/23-ecology 第 10.1 节` `OPEN-0129` ✅ |
| `ExitPoints` | `TArray<TYP-DUN-EXIT>` | 撤离点集（入口原路 + 深层单向各一处，结构 `[初值]`）；迁移补**空集** | `MOD-DUN`（`API-DUN-001`） | `API-DUN-003`（撤离判定）、`MOD-UI` | **Y** | ↑ `需/26-dungeon 第 5 节` |
| `ExpeditionStartSimSeconds` | `int64` | 本次远征入场**绝对模拟秒**（经 `API-WRL-001` 取现在）；时间压力预算的锚点；**−1 = 无远征**（哨兵）；迁移补 **−1** | `MOD-DUN`（`API-DUN-001`） | `API-DUN-002`（时间压力派生）、`SEQ-EXTRACT` | **Y** | ↑ `INT-GAME-DAY` · `ARC-TICK` D-5 |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-DUN-ROOM  `FAnjiaoDunRoom`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `RoomRowId` | `FName` | 房间行 ID（`DT_DunCfg.ROOM-*` 行，形状 `[初值]`）；**不建枚举**（D-7） | `MOD-DUN` | `API-DUN-002`/`006`/`007` | **Y**（随 `RoomAssembly`） | ↑ `需/26-dungeon 第 3 节` |
| `RoomKind` | `TYP-DUN-ROOM-KIND` | 房间类型（`ROOM`/`CORRIDOR`/`CHEST`/`ENEMY`/`GATEKEEPER`，↑ `需/26-dungeon 第 3 节` 房间构成） | `MOD-DUN` | 同上 | **Y** | 同上 |
| `bCleared` | `bool` | 是否已清理（事实）；首通判定输入；迁移补 **false** | `MOD-DUN`（`API-DUN-006`） | `API-DUN-007` | **Y** | ↑ `需/15-class 第 5.3 节`（层首通一次性 XP） |

#### TYP-DUN-EXIT  `FAnjiaoDunExit`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ExitRowId` | `FName` | 撤离点行 ID（`DT_DunCfg.EXIT-*`） | `MOD-DUN` | `API-DUN-003` | **Y**（随 `ExitPoints`） | ↑ `需/26-dungeon 第 5 节` |
| `ExitKind` | `TYP-DUN-EXIT-KIND` | 撤离点类型（`ENTRY_RETURN` 入口原路／`DEEP_ONEWAY` 深层单向） | `MOD-DUN` | 同上 | **Y** | 同上 |
| `bOpen` | `bool` | 是否开放（事实，开闭规则 `[初值]` 玩测调）；迁移补 **true** | `MOD-DUN` | 同上 | **Y** | 同上 |

> **不落盘的地牢侧派生量**：稀有度梯度（查 `INT-RARITY-LADDER` + 层序）、四路压力当前值与撤离窗口宽度（各单路现算）、"是否可撤离"（撤离点开放 ∧ 负重档合成）、逐层掉落档位（查 `24-equip-item 第 4.6 节` 唯一数值源）。**无发号器**——实例以种子为身份、房间/撤离点以行 ID 寻址、战利品复用 `SEC-ITEM.NextInstanceId`（`ADR-S-0020` D-1）。

### 2.2 RUN-DUN-INSURANCE  `FAnjiaoDunInsurance`  [契约已定]
> **远征保险事实的唯一源。** 需求层「生命险涨价窗口／装备险登记件」待存（↑ `需/26-dungeon 第 6 节` `OPEN-0203` ✅）。**涨价窗口截止与登记件是事实、落盘**；保费金额、收益基数、比例部分**全派生**（D-4，出场按实际带出基准价值现算）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `DeathSurchargeDeadlineSimSeconds` | `int64` | 生命险涨价窗口截止**绝对模拟秒**（地牢死亡后 2 游戏日，经 `API-WRL-007` 换算）；窗口内再死刷新重置；**−1 = 无涨价**（常态 200，哨兵）；迁移补 **−1** | `MOD-DUN`（`API-DUN-004` 死亡时写/刷新） | `API-DUN-008`（报价：窗口内 300 否则 200）、`API-DUN-005` | **Y** | ↑ `需/26-dungeon 第 6.2 节` · `INT-GAME-DAY` |
| `InsuredEquipment` | `TArray<int64>` | 装备险登记件实例号（**最多 2 件**，↑ `需/26-dungeon 第 6.3 节`）；入场选定、出场结算后清空；迁移补**空集** | `MOD-DUN`（`API-DUN-001` 入场登记） | `API-DUN-004`（死亡保留判定）、`API-DUN-005`/`008` | **Y** | ↑ `需/26-dungeon 第 6.3 节` |
| `InsuredCount` | `int32` | 参保件数（0/1/2，事实；= `InsuredEquipment` 长度的冗余校验，≠ 即断言）；迁移补 **0** | `MOD-DUN`（`API-DUN-001`） | `API-DUN-008`（8%/15% 档选择，↑ `需/26-dungeon 第 6.3 节`） | **Y** | ↑ `需/26-dungeon 第 6.3 节` |
| `SimpleDeathCount` | `int32` | 简单模式原地继续的死亡递增计数（事实，只增不减）；惩罚千分比 = 基础 20% + 步长 10% × 本计数（`API-DUN-004` CONTINUE_IN_PLACE，派生不落盘）；迁移补 **0**。**C11 补字段**（`ADR-S-0020` D-3 已决「递增计数事实落 RUN-DUN-INSURANCE 侧」，原漏列；`schema_version` 9→10 + `Migrate_v9_to_v10`） | `MOD-DUN`（`API-DUN-004`） | `API-DUN-004`（递增惩罚现算） | **Y** | ↑ `需/11-world 第 6.2.3 节` · `ADR-S-0020` D-3 |
| `SchemaVersion` | `int32` | 全局版本冗余校验副本 | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

> **不落盘的保险侧派生量**（定价 ↑ `需/26-dungeon 第 6 节`，`OPEN-0203` ✅）：固定部分（200/300 查 `DT_DunCfg.INS-*` 行 + 窗口判定）、收益基数（= 实际带出战利品基准价值之和，出场现算）、比例部分（round(基数 × 13%/8%/15%)）、总保费。**金币变动一律经 `API-CHR-015`**（D-4），本面零金币字段。

### 2.3 RUN-UNIQUE-MARKS  `FAnjiaoUniqueMarks`  [契约已定]
> **全存档唯一性事实的唯一源。** 需求层「`唯一` 稀有度已获取清单／鲸尸事件已触发次数／地牢层首通标记」三项待存（↑ `需/11-world 第 6.2.1 节`「唯一性标记」类，`10-ARCH/15` 第 2.2 节 `SEC-UNIQUE` 行）。**一面两 writer**（同 #15 `SEC-WORLD` 手法，`ADR-S-0020` D-6）：唯一清单 writer `MOD-ITEM`、首通与鲸尸 writer `MOD-DUN`。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `AcquiredUniqueRowIds` | `TArray<FName>` | `唯一` 稀有度装备已获取行 ID 集（**只增不减**，支撑"全存档限 1 件"）；迁移补**空集** | `MOD-ITEM`（唯一装备入包时登记，经 `API-ITEM-001` 路径） | `API-ITEM-001`（唯一性守卫）、`MOD-DUN`（掉落去重）、`MOD-UI` | **Y** | ↑ `需/11-world 第 6.2.1 节` · `INT-RARITY-LADDER` |
| `WhaleEventCount` | `int32` | 鲸尸事件已触发次数（事实，支撑"单存档 2–3 次"）；上限派生不落盘；迁移补 **0** | `MOD-DUN`（鲸尸事件触发时 ++） | `MOD-ECO`（鲸尸刷新守卫）、`MOD-UI` | **Y** | ↑ `需/11-world 第 6.2.1 节` · `需/23-ecology` |
| `DungeonFirstClearKeys` | `TArray<FName>` | 地牢层首通已授予键集（键 = 层首通一次性 XP 的 `OnceKey`，**只增不减**）；与 `RUN-CLS-PROGRESSION.OnceXpKeys` 同源对账；迁移补**空集** | `MOD-DUN`（`API-DUN-007`） | `API-CLS-002 GrantXpOnce`（幂等）、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.3 节`（层首通一次性 XP）· `ADR-S-0016` D-8 |
| `SchemaVersion` | `int32` | 全局版本冗余校验副本 | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

> **唯一清单 writer 分家**：`AcquiredUniqueRowIds` 由 `MOD-ITEM` 写（唯一装备入包是物品事件），`MOD-DUN` 只读它做掉落去重；首通/鲸尸由 `MOD-DUN` 写。**无发号器**（行 ID/键寻址）。

### 2.4 查询值与事件载荷（**一律不落盘**）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-DUN-READOUT` | 实例读数 | `bool bActive`、`int32 CurrentLayer`、`int64 ExpeditionStartSimSeconds`、四路压力当前值（派生）、`bool bCanExtract`（派生）、撤离点开放集 | `API-DUN-002` | `MOD-UI`、`SEQ-EXTRACT` |
| `TYP-INSURANCE-QUOTE` | 保险报价 | `double FixedPart`（200/300 派生）、`double RatioPart`（按基数派生）、`double TotalPremium`、`int32 InsuredCount`、`bool bSurchargeActive` | `API-DUN-008` | `MOD-UI`、`API-DUN-001`/`005` |
| `TYP-INSURANCE-SETTLE-OUTCOME` | 保险结算回报 | `double CarriedBaseValue`（实际带出基准价值）、`double LifePremium`、`double EquipPremium`、`double GoldDelta`、`TArray<int64> KeptEquipment`（参保保留件） | `API-DUN-005` | `MOD-UI`、`SEQ-EXTRACT` |
| `TYP-DEATH-OUTCOME` | 死亡结算回报 | `TYP-DEATH-CHOICE Choice`、`bool bRevived`（魔法矩阵复活）、`bool bTerminated`（硬核终结）、`double GoldPenalty`、`TArray<int64> LostItems`（未带出/未参保丢失件） | `API-DUN-004` | `MOD-UI`、`MOD-SAV` |
| `TYP-LOOT-OUTCOME` | 掉落消费回报 | `TArray<TYP-ITEM-AMOUNT> Granted`（经 `API-ITEM-001` 入包件）、`TArray<FName> ExhaustedNodes`（本次耗尽点） | `API-DUN-006` | `SEQ-EXTRACT`、`MOD-UI` |
| `TYP-DUN-ENTERED` / `TYP-DUN-EXTRACTED` / `TYP-DUN-DEATH` | 三条地牢侧事件载荷 | 见 `30-CONTRACT/38` 第 5 节（**只带身份 + 绝对时刻 + 事实，不带派生保费/压力阈值**） | `MOD-DUN` | 订阅方见 `38` 第 5 节 |

> **不改 `65` 的战斗载荷**：掉落掷骰经 `API-CHT-DIE`（`LOOT` 域，`TYP-DICE-EXPR` 从 `TYP-CREATURE-ROW.Drops` 读出）；死亡 HP 回满经 `API-CHT-005`（治疗侧，`ADR-S-0020` D-3）；本组零自掷、零自算伤害。

### 2.5 枚举（定义在 `61` 第 2.13 节，本文件只引用）

- 本批切**三条**：`TYP-DUN-ROOM-KIND`（五成员 `ROOM`/`CORRIDOR`/`CHEST`/`ENEMY`/`GATEKEEPER`，↑ `需/26-dungeon 第 3 节` 房间构成）· `TYP-DUN-EXIT-KIND`（两成员 `ENTRY_RETURN`/`DEEP_ONEWAY`，↑ `需/26-dungeon 第 5 节`）· `TYP-DEATH-CHOICE`（三成员 `LOAD_RECENT`/`CONTINUE_IN_PLACE`/`RETURN_MENU`，↑ `需/11-world 第 6.2.3 节` 简单模式三选一）。
- **不建** `TYP-DUN-LAYER`（层序 = `int32` 1–3，值域包装零信息量，D-7）／`TYP-INSURANCE-KIND`（生命险强制/装备险可选是规则不是枚举轴）／`TYP-UNIQUE-ID`（唯一装备 = `FName` 行 ID）。**先攻零枚举**（⛔`OPEN-0235` ✅已决）。

## 3. `DT_DunCfg`（RowStruct 形状本批定，**保险定价行写实、生成规模行留空**）

- 本表是**本层技术配置表**（第十二张，`63:30` 十一→十二），不是需求层八类表 ⇒ 不参与 `30-SCHEMA` 列名口径、不参与 `TAB-ASSETS` 绑定口径（同 `DT_EconCfg` 手法）。**七类业务表无地牢表** ⇒ 本表只承载"保险定价/生成规模/撤离点/房间"等**规则参数**；战利品件数/档位/逐层概率的**唯一数值源在 `24-equip-item 第 4.6 节`**（经 `TYP-CREATURE-ROW.Drops` 消费），本表**不建第二份掉落数值**（R1，`ADR-S-0020` D-5）。
- 审计列 `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）；比率类一律 `int32` **千分比定点**（`ADR-S-0012` D-3）；金额类 `double` 只进求和（同 `BaseValueGold`）。
- **保险定价行已决写实**（`OPEN-0203` ✅，用户拍板 2026-11-12）；生成规模/房间/撤离点行 `[初值]` 留空（⛔`OPEN-0008`），缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1）。

### 3.1 `DT_DunCfg`（RowStruct `FAnjiaoDunCfgRow`；行 ID `DUN-<Kind>-<域>-<档>`）

| 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|
| `INS-LIFE-*` | `API-DUN-008`/`005` | 生命险固定部分（常态 **200**／死亡涨价 **300** 金币）+ 比例 **13%**（千分比 130）+ 涨价窗口 **2 游戏日**（↑ `需/26-dungeon 第 6.2 节`） | `[契约已定]`（**值已决写实**，`OPEN-0203` ✅ 用户拍板；改固定部分须用户同意） |
| `INS-EQUIP-*` | `API-DUN-008`/`005` | 装备险比例（1 件 **8%**=80／2 件 **15%**=150，千分比）+ 件数上限 **2**（↑ `需/26-dungeon 第 6.3 节`） | `[契约已定]`（**值已决写实**，`OPEN-0203` ✅） |
| `GEN-*` | `API-DUN-001` | 每层房间数区间、三层结构参数（↑ `需/26-dungeon 第 3 节`）；**生成算法 `[待实装期]`** | `[契约已定]` 形状（值 `[初值]` ⛔`OPEN-0008`） |
| `ROOM-*` | `API-DUN-001`/`002` | 房间模板池（行 ID + 类型 + 连通位）；拼装细则 `[待实装期]` | `[契约已定]` 形状（值 `[初值]` ⛔`OPEN-0008`） |
| `EXIT-*` | `API-DUN-001`/`003` | 撤离点（入口原路 + 深层单向，数量与开闭规则 `[初值]`） | `[契约已定]` 形状（值 `[初值]` ⛔`OPEN-0008`） |
| `PRESS-*` | `API-DUN-002` | 一次远征游戏日预算、理智下降速率组合阈值（各单路数值 ↑ `INT-GAME-DAY`/`INT-SANITY` 已定，组合阈值玩测） | `[契约已定]` 形状（值 `[初值]` ⛔`OPEN-0008`；**不重列单路数值**） |

> **掉落数值不在本表**：逐层掉落概率/件数/档位的唯一权威在 `24-equip-item 第 4.6 节`（`OPEN-0176` ✅），经 `TYP-CREATURE-ROW.Drops`（`63` 第 2.4 节，已转骰式 `OPEN-0139` ✅）消费；8 件饰品分层落点 ↑ `24-equip-item 第 6.4 节`。本表只定义"掉落位落在哪层哪类房间"的结构映射（`ROOM-*` 行），**不建第二处概率/件数**（R1）。

## 4. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线：**不得给 ⛔`OPEN-0008` 提前落生成规模/房间/撤离点行值**、**不得自造逐层掉落概率/件数（唯一源 `24-equip-item 第 4.6 节`）**、**不得给保险比例改值（13%/8%/15% 与 200/300 用户拍板，改须用户同意）**。
- 把派生量塞进任一 `RUN-*`：稀有度梯度／四路压力当前值／撤离窗口宽度／保费金额／收益基数／比例部分／"是否可撤离"（grep 到即违例）。
- 在本文件存金币余额（在 `62` `RUN-CHR-ATTRIBUTES.GoldBalance`）；存战利品本体（在 `66`）；存 HP/理智/饥饿当前值（在 `65`/`62`）；把涨价窗口存成倒计时（绝对模拟秒）；给实例/保险/唯一性面另立发号器（战利品复用 `SEC-ITEM.NextInstanceId`）。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标当身份；用 `FString` 传层序/房间/撤离点/唯一装备；建 `TYP-DUN-LAYER`／`TYP-INSURANCE-KIND`／`TYP-UNIQUE-ID` 枚举；建任何**先攻**节点（⛔`OPEN-0235` ✅已决）。
- 让 `MOD-ITEM` 写首通/鲸尸，或让 `MOD-DUN` 写 `AcquiredUniqueRowIds`（writer 分家，D-6）；让 `MOD-DUN` 自掷骰（唯一 `API-CHT-DIE`）／自算伤害或扣 HP（扣减唯一 `API-CHT-DAMAGE`，治疗经 `API-CHT-005`）／自持战斗态（只读 `API-INP-005`）／自持金币（经 `API-CHR-015`）／`SpawnActor`（袭击队已冻结移除，`ADR-S-0019` D-4）。
- 在本文件写规则与数值（归 `30-CONTRACT/38`）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/31` 第 4 节）、写状态迁移守卫（归 `40-STATE`）、写步序（归 `50-SEQ/56`）。