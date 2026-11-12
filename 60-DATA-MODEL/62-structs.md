# 数据模型：结构体与运行时状态：游戏时钟 / 事件载荷 / 到期队列 / 日历与空间参数 / 属性与三大压力

<!--HEAD id="RUN-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INV-07 可运行必需 INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-HUNGER-RATE INT-SANITY-POOL INT-RING-TIER INT-AC INV-05 FORM-STACK-01"
  req_src="需/40-INTERFACE.md 需/10-CORE/11-world.md 第 6.2 节 需/10-CORE/12-character.md 第 3.1 节 第 3.5 节"
  provides="TYP-* RUN-*" consumes="MOD-WRL MOD-SAV MOD-CHR"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md 30-CONTRACT/32-attributes.md 10-ARCH/12-runtime-objects.md 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md"
  blocks="-"
-->

> 状态：`[设计中]`（2026-11-10 · B2 填**时间空间子集**＝第 2.1~2.7 节；B3 填**属性与三大压力子集**＝第 2.8~2.11 节；其余 `RUN-*` 待各批补，逐批把该条从 `[未开工]` 抬起）。
> 三条硬纪律（来自 `ARC-OWNERSHIP` D-3/D-7 与 `ADR-S-0006` D-2）：① 一切存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`；② 引用逻辑实体只用 `FName` 行 ID；③ 派生量不落盘。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。

## 1. 清单（B2 时间空间 + B3 属性与三大压力）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-GAME-CLOCK` | `USTRUCT`（存档载荷） | 第 2.1 节 | **Y** | `MOD-WRL` | `[契约已定]` |
| `TYP-GAME-CLOCK` | `USTRUCT`（查询值） | 第 2.2 节 | N | `MOD-WRL`（派生） | `[契约已定]` |
| `TYP-PHASE-WINDOW` | `USTRUCT` | 第 2.2 节 | N | `MOD-WRL`（派生） | `[契约已定]` |
| `TYP-UNIT-SCALE` | `USTRUCT` | 第 2.3 节 | N | `AnjiaoCore` 常量供给 | `[契约已定]` |
| `TYP-CELL-KEY` / `TYP-CHUNK-KEY` | `USTRUCT`（可哈希键） | 第 2.4 节 | **Y**（作主键） | `MOD-WRL` | 格 `[契约已定]` / 区块 ✅已解除〔`ADR-0028`〕`OPEN-0221` |
| `TYP-DAY-ADVANCED` / `TYP-PHASE-CHANGED` / `TYP-SEASON-CHANGED` | `USTRUCT`（事件载荷） | 第 2.5 节 | N | `JOB-*` 发布 | `[契约已定]`（季 ✅已解除〔`ADR-0028`〕`OPEN-0222`） |
| `RUN-EXPIRY-QUEUE` / `RUN-EXPIRY-ENTRY` | `USTRUCT` + 容器 | 第 2.6 节 | **Y** | `MOD-WRL`（队列本身），条目由各权威模块投递 | `[契约已定]` |
| `RUN-WORLD-STATE`（世界探索面） | `USTRUCT`（存档载荷，**B9 已交** → `68` 第 2.1 节） | `68` 第 2.1 节（本文件第 3 节只留时间面对账） | **Y** | `MOD-WRL` | `[契约已定]`（B9；区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`） |
| `DT_GameCalendar` / 空间参数行 | DataTable RowStruct | 第 2.7 节 | N（随包静态） | 内容表管线 B6 | `[契约已定]`（形状） |
| `RUN-CHR-ATTRIBUTES` | `USTRUCT`（存档载荷） | 第 2.8 节 | **Y** | `MOD-CHR` | `[契约已定]` |
| `TYP-ABILITY-MODIFIER` | `USTRUCT`（载荷成员） | 第 2.8 节 | **Y** | 投递方经 `API-CHR-004` | `[契约已定]`（`Delta` 数值 ⛔ 归 B8/B11） |
| `RUN-CHR-PRESSURES` | `USTRUCT`（存档载荷） | 第 2.9 节 | **Y** | `MOD-CHR` | `[契约已定]`（取整 ✅已解除〔`ADR-0028`〕`OPEN-0223`／池值 ⛔`INT-SANITY-POOL`） |
| `TYP-SANITY-CONTRIBUTION` | `USTRUCT`（载荷成员） | 第 2.9 节 | **Y** | 各权威模块经 `API-CHR-010` | `[契约已定]`（形状） |
| 属性/压力查询值与事件载荷（`TYP-PRESSURE-READOUT` 等八条） | `USTRUCT` | 第 2.10 节 | **N**（派生） | `MOD-CHR` / `JOB-*` | `[契约已定]` |
| `DT_PressureCfg` | DataTable RowStruct | 第 2.11 节 | N（随包静态） | 内容表管线 B6 + `MOD-CHR` 读 | `[契约已定]`（形状）；`RATE` 两列 ✅已解除〔`ADR-0028`〕`OPEN-0223` |

## 2. 定义体（六列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 + 上游）

### 2.1 RUN-GAME-CLOCK  `FAnjiaoGameClock`  [契约已定]
> **整个游戏的时间真相只有这一个字段。** 其余日历量全部由它派生（`ADR-S-0008` D-1/D-2）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SimSeconds` | `int64` | 模拟秒（不暂停时 1:1 实时秒，`[技术值]` 口径见 `ADR-S-0008` D-1）；单调不减；从新游戏 0 起 | `MOD-WRL`（唯一，经 `JOB-CLOCK-ADVANCE`） | 全体（经 `API-WRL-001`） | **Y** | ↑ `INT-GAME-DAY` `INT-SAVE` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（不是本结构的独立版本号）：写档时由 `MOD-SAV` 从 `RUN-SAVE-HEADER.schema_version` 盖章 | `MOD-SAV`（写入时盖章） | `MOD-SAV`（读档自检：≠ header 即断言报号，**不参与迁移分派**） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

- **不存**：日序、当日秒、相位、季、任何倒计时（`ARC-TICK` D-5、`ADR-S-0008` D-7）。
- **迁移面**：将来若 `OPEN-0220` 裁 B 或改日长，`SimSeconds` 的含义不变（它只是"游戏内经过了多少秒"），**无需迁移**；只有 `DT_GameCalendar` 换行即可。这正是本设计的收益。
- 判定：`SimSeconds` 的赋值点 grep 命中 = 1（`MOD-WRL`）→ `ARC-TICK` GWT-TICK-05。

### 2.2 查询值结构（派生，不落盘）

#### TYP-GAME-CLOCK  `FAnjiaoGameClockReadout`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Hour` | `int32` | 0–23（日内时，口径 `ADR-S-0008` D-4） | `MOD-WRL` 派生 | `MOD-UI`、`MOD-CHR` | N | ↑ `INT-GAME-DAY` |
| `Minute` | `int32` | 0–59 | 同上 | 同上 | N | ↑ `INT-GAME-DAY` |
| `Phase` | `TYP-DAY-PHASE` | 见 `61-enums` | 同上 | 全体 | N | ↑ `INT-GAME-DAY` |
| `DayIndex` | `int32` | 1 起 | 同上 | `MOD-UI`、`MOD-SAV` 概要 | N | ↑ `INT-GAME-DAY` |

> 名字与字段是**呈现与调试用的读数**；任何判定逻辑不得从这里取时间（必须取 `API-WRL-001`/`006`/`007` 的绝对时刻）——否则"分钟取整"会成为隐形误差源。

#### TYP-PHASE-WINDOW  `FAnjiaoPhaseWindow`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Phase` | `TYP-DAY-PHASE` | `DAY`/`NIGHT` | `MOD-WRL` 派生 | `MOD-ECO`、`MOD-SAV` | N | ↑ `INT-GAME-DAY` |
| `StartSimSeconds` | `int64` | 绝对模拟秒 | 同上 | 同上 | N | ↑ `INT-GAME-DAY` |
| `EndSimSeconds` | `int64` | 绝对模拟秒（不含端点） | 同上 | 同上 | N | ↑ `INT-GAME-DAY` |

### 2.3 TYP-UNIT-SCALE  `FAnjiaoUnitScale`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `UnitsPerMeter` | `double` | UE 单位/米（引擎 1 单位 = 1 cm 的换算） | `AnjiaoCore` 启动期供给一次 | `API-WRL-011`/`012` 内部 | N | ↑ `INT-UNIT-SCALE` |
| `MetersPerChi` | `double` | 尺 ↔ 米 | 同上 | `MOD-CHT`、`MOD-UI` | N | ↑ `INT-UNIT-SCALE` |
| `MetersPerCell` | `double` | 占地格边长 ↔ 米 | 同上 | `API-WRL-011`、`MOD-BLD` | N | ↑ `INT-FOOTPRINT` |

- **本结构是全工程唯一的尺度系数宿主**（`ADR-S-0008` D-6）。判定 = `CG-TIME` GWT-TS-06：其余文件出现换算字面量即违规。
- 值不写在本层（L1）；实装时由 `AnjiaoCore` 的常量供给点从 `↑` 口径一次性写入，运行期只读。

### 2.4 空间键（可哈希，作持久化主键）

#### TYP-CELL-KEY  `FAnjiaoCellKey`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `X` | `int32` | 格坐标（`floor(世界坐标 / MetersPerCell)`，负向 −∞ 取整） | `MOD-WRL`（`API-WRL-011`） | `MOD-BLD`、`MOD-ECO`、`MOD-ITEM` | **Y**（作键） | ↑ `INT-FOOTPRINT` |
| `Y` | `int32` | 同上 | 同上 | 同上 | **Y**（作键） | ↑ `INT-FOOTPRINT` |

- 只有 `X`/`Y`：占地是平面语义（↑ `INT-FOOTPRINT`）；竖直分层由 World/分区身份承担，不进键（避免"同一格多份状态"的歧义）。
- 必须提供 `GetTypeHash`；禁止用字符串拼键（存档体积与比较成本）。

#### TYP-CHUNK-KEY  `FAnjiaoChunkKey`  [接缝：形状已定，边长 ⛔]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `X` | `int32` | 区块坐标 = `格坐标 / 每边格数` | `MOD-WRL`（`API-WRL-010`） | `MOD-ECO`、`MOD-WRL`（已探索/已采集主键面） | **Y**（作键） | ⛔ 需求层未立项（`OPEN-0221`） |
| `Y` | `int32` | 同上 | 同上 | 同上 | **Y**（作键） | ✅已解除〔`ADR-0028`〕`OPEN-0221` |

- ⛔ **每边格数不落本文件、不落代码**：唯一来源是第 2.7 节的空间参数行；启动期缺行 → 断言失败（`CG-TIME` GWT-TS-07）。
- 与 UE 的 World Partition cell **无关**（`ADR-S-0002` 已决定不启用 World Partition）。命名上禁止把本键叫"cell"，`91-GLOSSARY` 已登记三义区分。

### 2.5 事件载荷（只带身份与绝对时刻，不带"该怎么反应"）

#### TYP-DAY-ADVANCED  `FAnjiaoDayAdvancedEvent`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `NewDayIndex` | `int32` | 1 起 | `JOB-DAILY-TICK` | `MOD-BLD`、`MOD-ECON`、`MOD-ECO`、`MOD-CHR` | N | ↑ `INT-GAME-DAY` |
| `AnchorSimSeconds` | `int64` | 本次日结算的锚点绝对时刻 | 同上 | 同上（幂等键） | N | ↑ `INT-GAME-DAY` |

#### TYP-PHASE-CHANGED  `FAnjiaoPhaseChangedEvent`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Phase` | `TYP-DAY-PHASE` | 切换**后**的相位 | `JOB-CLOCK-ADVANCE` | `MOD-SAV`（存档时机）、`MOD-ECO`、`MOD-UI` | N | ↑ `INT-GAME-DAY` |
| `BoundarySimSeconds` | `int64` | 边界绝对时刻 | 同上 | 同上 | N | ↑ `INT-GAME-DAY` |
| `Window` | `TYP-PHASE-WINDOW` | 新相位的起止 | 同上 | `MOD-ECO`（窗口分母） | N | ↑ `INT-GAME-DAY` |

#### TYP-SEASON-CHANGED  `FAnjiaoSeasonChangedEvent`  [接缝 ✅已解除〔`ADR-0028`〕`OPEN-0222`]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Season` | `TYP-SEASON` | `GROWING`/`BARREN` | `JOB-DAILY-TICK`（仅当跨过季界） | `MOD-ECO`、`MOD-FOOD`、`MOD-BLD` | N | ⛔ 季长未定义 |
| `FromDayIndex` / `ToDayIndex` | `int32` | 1 起 | 同上 | 同上 | N | ↑ `INT-GAME-DAY` |

### 2.6 统一到期队列（`JOB-EXPIRY-TICK` 的实现载体）

#### RUN-EXPIRY-ENTRY  `FAnjiaoExpiryEntry`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Category` | `TYP-EXPIRY-CATEGORY` | 见 `61-enums` 第 2.1 节**七成员**（B8 增 `BUILD`／`PRODUCTION`，B9 校正本行） | 投递方（权威模块） | `JOB-EXPIRY-TICK` | **Y** | ↑ `可运行必需` |
| `DeadlineSimSeconds` | `int64` | 绝对时刻（**不是**剩余量） | 投递方（经 `API-WRL-007` 换算） | 同上 | **Y** | ↑ `INT-GAME-DAY` `INV-07` |
| `OwnerKind` | `FName` | 内容表名（如设施/物品行所属表） | 投递方 | 回调分派 | **Y** | ↑ `INT-SAVE` |
| `OwnerId` | `FName` | **行 ID**（禁止 Actor 引用） | 投递方 | 回调分派 | **Y** | ↑ `可运行必需`（`ARC-OWNERSHIP` D-3） |
| `SeqId` | `int64` | 队列内单调序号，用于同刻稳定排序 | `MOD-WRL` | `JOB-EXPIRY-TICK` | **Y** | ↑ `可运行必需`（`ARC-TICK` D-4 确定性） |

#### RUN-EXPIRY-QUEUE  `TArray<FAnjiaoExpiryEntry>` + 最小堆索引  [契约已定]
- 宿主：`UGameInstanceSubsystem`（进程级——跨 World 的腐坏/冷却不能随远征销毁）；唯一 writer `MOD-WRL`。
- 顺序保证：同一 `DeadlineSimSeconds` 的多项按 `SeqId` 升序处理（`ARC-TICK` D-4 的确定性要求）。
- 分摊规则：单帧处理项数超预算时按 `ADR-S-0004` D-1 的 T2 行分摊，但**同一项每帧至多处理一次**，且不得跨过一次日结算边界（否则 `GWT-TICK-04` 等价性破）。
- 持久化：**Y**（整队随存档；读档后按绝对时刻自然到期，无需"重算剩余"）。

### 2.7 `DT_GameCalendar` / 空间参数 RowStruct（形状本批定；行值由内容批次落表，B6 不填 —— `ARC-DATAPIPELINE` D-2）

| 行 ID | 字段 | UE 类型 | 语义来源 | 状态 |
|---|---|---|---|---|
| `CAL-PHASE-*` | `Phase` | `TYP-DAY-PHASE` | ↑ `INT-GAME-DAY` | `[契约已定]` |
| `CAL-PHASE-*` | `StartHour` / `EndHour` | `int32`（0–23） | 本层表示选择 `[技术值]`（`ADR-S-0008` D-4） | `[契约已定]` |
| `CAL-ANCHOR-DAILY` | `Hour` / `Minute` | `int32` | 需求层的日结算锚点（↑ `需/21-building 第 3.6.2 节`） | `[契约已定]` |
| `CAL-SEASON-*` | `Season` / `LengthDays` | `TYP-SEASON` / `int32` | ⛔ 季长需求层未定义（`OPEN-0222`） | `[接缝]` |
| `CAL-SPACE-CHUNK` | `CellsPerEdge` | `int32` | ⛔ 区块尺寸需求层未立项（`OPEN-0221`） | `[接缝]` |

- 为什么把这些放一张表而不是代码常量：`OPEN-0220`/`0221`/`0222` 三条裁决无论怎么落，**改动面应当只是表里的数**（`ADR-S-0008` 的设计目标）。
- 与需求层 `TAB-ASSETS` 的关系：无。本表是本层自有的技术配置载体，不是内容业务表，不参与 `30-SCHEMA` 的八类表口径。

### 2.8 属性面（B3 已定）

#### RUN-CHR-ATTRIBUTES  `FAnjiaoCharacterAttributes`  [契约已定]
> **只存"基础值 + 修改器"，不存调整值、不存实时值**（`ADR-S-0009` D-4/D-7：能重算的不落盘）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `BaseScores` | `TMap<TYP-ABILITY, int32>` | 六项**必须恰满**，缺项即数据错误 | `MOD-CHR`（唯一 writer，经 `API-CHR-003`） | 实时值合成、`MOD-UI` 面板 | **Y** | ↑ `INT-ATTR-MOD` `需/12-character 第 3.1.2d 节` |
| `DistributablePoints` | `int32` | 成长节点给的**可分配余额**（未落到某项前的存量） | `MOD-CHR`（**唯一 writer**；`MOD-CLS` 升级时经 `API-CHR-014` **请求**加点、玩家分配时经 `API-CHR-003` 消费。原双 writer 表述由 `ADR-S-0016` D-4 收窄，B10） | `MOD-UI`（升级界面） | **Y** | ↑ `需/12-character 第 3.1.2b 节`（"+2 点自由分配、不自动成长"） |
| `Modifiers` | `TArray<TYP-ABILITY-MODIFIER>` | 注入式修改器集合，**本结构不含叠加规则** | `MOD-CHR`（经 `API-CHR-004`，实际调用方是装备/法术/料理） | `MOD-CHT` 的叠加求值服务（↑ `FORM-STACK-01`，定义在 `30-CONTRACT/33`，B4） | **Y** | ↑ `FORM-STACK-01` |
| `GoldBalance` | `double` | 金币余额（≥0，只进求和；**B12 补**，`ADR-S-0018` D-6）；金币是角色资源（↑ `需/12-character 第 3.1.2d 节` 初始 20 金、`需/11-world 第 6.2.3 节` 死亡扣 20%）⇒ 归角色账本，**不在 `MOD-ECON`**；迁移补 **0**（初始 20 金由创建链 B15 注入） | `MOD-CHR`（**唯一 writer**，经 `API-CHR-015 ApplyGoldDelta`；`MOD-ECON` 交易/缴费、B13 死亡惩罚都经它请求） | `MOD-ECON`（交易/缴费读余额）、`MOD-UI`（金币显示） | **Y** | ↑ `INT-PRICE` · `需/12-character 第 3.1.2d 节` · `ADR-S-0018` D-6 |

| `HitDiceSpent` | `int32` | **生命骰已用颗数**（≥0，**B15 补**，`ADR-S-0022` D-5）；↑ `需/13-combat 第 2.3.8 节`「HD 数量 = 等级、短休消耗、长休全部回满」`[已定]` ⇒ **已用数是事实、落盘**；**HD 总数与剩余全派生**（总数 = `API-CLS-001` 的 `Level`、剩余 = 总数 − 已用）；迁移补 **0**（声明零值 = 一颗没用过，**不得**按等级反推） | `MOD-CHR`（**唯一 writer**，经 `API-CHR-016 SpendHitDie`/`ResetHitDice`；唯一调用方 `SEQ-REST`） | `API-CHR-016`（剩余判定）、`MOD-UI`（HD 显示） | **Y** | ↑ `需/13-combat 第 2.3.8 节` · `需/15-class:42`（不掷骰取固定值）· `ADR-S-0022` D-5 |

- 判定：`BaseScores` 之外不得出现"某属性当前值"的字段；调整值只有 `API-CHR-002` 一个出口（↑ 需求层"公式一律读实时值"）。**金币唯一写入口 = `API-CHR-015`**（全工程 grep `GoldBalance` 赋值点 = 1 处，`GWT-ECON-08`）；**生命骰唯一写入口 = `API-CHR-016`**（grep `HitDiceSpent` 赋值点 = 1 处）。
- **不存**：调整值、实时值、负重上限、AC 合计、**HD 总数/剩余**——全派生（`GWT-ATTR-09`）。
- **存档面**：`HitDiceSpent` 随 #3 `SEC-CHR-ATTR`（同 B12 `GoldBalance` 手法，**不另立一面**）；`schema_version` **8→9** + `Migrate_v8_to_v9` 补 0（`10-ARCH/15` 第 2.4 节，`ADR-S-0022` D-5）。

#### TYP-ABILITY-MODIFIER  `FAnjiaoAbilityModifier`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Attr` | `TYP-ABILITY` | 六项之一 | 投递方（`MOD-ITEM`/`MOD-MGC`/`MOD-FOOD`） | `MOD-CHT` 求值 | **Y** | ↑ `INT-ATTR-MOD` |
| `Delta` | `int32` | 有符号加值；**数值 owner 在投递方批次**（B8 装备 / B11 法术） | 同上 | 同上 | **Y** | ⛔ 逐条数值未在本层填 |
| `SourceKind` | `FName` | 内容表名（设施/物品/法术行所属表） | 同上 | 撤销与审计 | **Y** | ↑ `INT-SAVE` |
| `SourceId` | `FName` | **行 ID**（禁止 Actor 引用）；同 `SourceId` 不产生第二条 | 同上 | `API-CHR-004` 的 `bRemove` | **Y** | ↑ `可运行必需`（`ARC-OWNERSHIP` D-3） |

- 禁止：在本结构加 `Order`/`StackRule` 之类字段——"多条怎么合算"是 `FORM-STACK-01` 的口径，落 `MOD-CHT`，写在这里即造第二事实源。

### 2.9 三大压力面（B3 已定）

#### RUN-CHR-PRESSURES  `FAnjiaoPressures`  [契约已定]
> 唯一 writer = `MOD-CHR`（`API-CHR-008`/`009`/`010`/`011`、`API-CHR-DAILY`、`JOB-PRESSURE-TICK` 五条路径全落在该模块内）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `CurrentValues` | `TMap<TYP-PRESSURE-ID, int32>` | 恰三项；域 `[0, 上限]`，上限派生不落盘 | 五条写入口 | `API-CHR-006`/`007`、`MOD-UI`、`MOD-SAV` | **Y** | ↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY` |
| `RegenAccumulators` | `TMap<TYP-PRESSURE-ID, int32>` | **定点分子累加**（`ADR-S-0009` D-5）；进位阈值 = `PRS-RATE-*` 行 | `JOB-PRESSURE-TICK` | 同 API | **Y** | ↑ `INT-VIGOR`；⛔ 取整口径 `OPEN-0223` |
| `SanityContributions` | `TArray<TYP-SANITY-CONTRIBUTION>` | 理智**事实源 = 这个列表**（D-3），"每池最优"只是可重算缓存 | `API-CHR-010`/`011` 的调用方经本模块写入 | 净值重算、`MOD-UI` 解释面板 | **Y** | ⛔ `INT-SANITY-POOL` `[待立项]`（形状可定） |
| `PeriodNextDueSimSeconds` | `TMap<FName, int64>` | 键 = `DT_PressureCfg` 的 `PRS-PERIOD-*` / `PRS-FLAG-*` **行 ID**；值 = **绝对模拟秒** | `JOB-PRESSURE-TICK` | 同 JOB | **Y** | ↑ `INT-GAME-DAY` `INV-07` |
| `RegainUsedThisDay` | `int32` | 当期理智**净恢复已用量**（↑ `INV-05` 的封顶计数） | `API-CHR-010` · `API-CHR-DAILY` 清零 | 封顶判定（唯一一处） | **Y** | ↑ `INV-05` |
| `RegainCountedDayIndex` | `int32` | 上述用量属于哪一游戏日（防读档后串日） | `API-CHR-DAILY` | 同上 | **Y** | ↑ `INT-GAME-DAY` |

- **不存**：档位（`TYP-PRESSURE-BAND`）、效果位、上限、调整值、理智净值（`ADR-S-0009` D-2/D-7；`40-STATE/41` 第 3 节禁区①）。
- **无倒计时字段**：周期用 `PeriodNextDueSimSeconds` 的绝对时刻表达，读档后 n 自然变大（`API-CHR-DAILY` 与 `API-WRL-008` 快进同链）。
- `RegenAccumulators` 的**分母**不在载荷里——它是表值，改了不该迁存档（同 `ADR-S-0008` "改日历表不迁时钟"的手法）。

#### TYP-SANITY-CONTRIBUTION  `FAnjiaoSanityContribution`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Pool` | `TYP-SANITY-POOL` | 四池之一 | 投递方 | 重算（池内取最高） | **Y** | ⛔ `INT-SANITY-POOL`（成员名 ↑ 已定四池） |
| `Value` | `int32` | 有符号：正 = 恢复、负 = 扣除 | 投递方 | 重算 | **Y** | ⛔ 各池数值需求层未定，本层不填 |
| `Mode` | `TYP-CONTRIBUTION-MODE` | `INSTANT` / `SUSTAINED`（`[技术值]`，D-3） | 投递方 | 应用与撤销 | **Y** | ↑ `需/12-character 第 3.5.3 节`（"独立计算"两句的落地） |
| `SourceId` | `FName` | 全局唯一身份；`API-CHR-011` 按它撤销 | 投递方 | 幂等与审计 | **Y** | ↑ `可运行必需` |
| `ExpireSimSeconds` | `int64` | 绝对到期时刻；`-1` = 无到期（直到显式撤销）。**用 −1 不用 0**：`SimSeconds` 从 0 起，0 是合法时刻 | 投递方（经 `API-CHR-010`） | `JOB-PRESSURE-TICK`（到期清除） | **Y** | ↑ `INT-GAME-DAY` |

### 2.10 属性与压力的查询值 / 事件载荷（派生，不落盘）

| 节点 | UE 名 | 字段（全部只读） | 出口 |
|---|---|---|---|
| `TYP-PRESSURE-READOUT` | `FAnjiaoPressureReadout` | `Pressure`、`CurrentValue`、`Cap`（派生上限）、`Band`（`TYP-PRESSURE-BAND`） | `API-CHR-006` |
| `TYP-PRESSURE-EFFECTS` | `FAnjiaoPressureEffects` | `RingRecoveryBlock`（`TYP-RING-BLOCK-TIER`）、`VigorRegenRate`（`TYP-REGEN-RATE-TIER`）、`bSanityDecayFromHunger`、`bHpDrainAtZero`、`bCastingAllowed`、`bBuildAllowed`、`bActionsAtDisadvantage`、`bMoveSpeedUnaffected` | `API-CHR-007`（**全工程唯一压力闸门出口**） |
| `TYP-AC-INPUTS` | `FAnjiaoArmorClassInputs` | `ArmorValue` + `bArmorRegistered`、`ShieldValue` + `bShieldRegistered`、`bApplyDexModifier`、`DexModifier`、`OtherBonuses`（`TArray<TYP-BONUS-ENTRY>`） | `API-CHR-013`（**只出来源，不求和**；合计归 `MOD-CHT`） |
| `TYP-BONUS-ENTRY` | `FAnjiaoBonusEntry` | `SourceId`（`FName` 行 ID）、`Value`（`int32`）、`bRegistered` | 上面与后续批次的同类明细 |
| `TYP-CARRY-CAPACITY` | `FAnjiaoCarryCapacity` | `WeightLimitKg`（`double`）、`AbsoluteStopKg`（`double`）、`VolumeTrack`（`TYP-VOLUME-TRACK`） | `API-CHR-005` |
| `TYP-RING-TIER-SPLIT` | `FAnjiaoRingTierSplit` | `MaxSlotLevel`、`HighFrom`/`HighTo`、`LowFrom`/`LowTo`（`int32`，由 ↑ `INT-RING-TIER` 的式子算出） | `API-CHR-012` |
| `TYP-PRESSURE-BAND-CHANGED` | `FAnjiaoPressureBandChangedEvent` | `Pressure`、`PrevBand`、`NewBand`、`AtSimSeconds`（绝对时刻） | `EVT-CHR-001` |
| `TYP-REST-SETTLED` | `FAnjiaoRestSettledEvent` | `RestKind`（`TYP-REST-KIND`）、`ArrivedSimSeconds`（= `API-WRL-008` 的返回值） | `EVT-CHR-002` |
| `TYP-HIT-DIE-OUTCOME` | `FAnjiaoHitDieOutcome` | `bSpent`（是否成功消耗）、`HitDiceRemaining`（派生 = 等级 − 已用）、`HpRestored`（本次恢复量 = 固定值 + 体质调整值，**不掷骰**）（**B15 补**） | `API-CHR-016`（`ADR-S-0022` D-5） |

- 纪律：查询值结构**一律不落盘**（含 `Band`/效果的载荷一旦被塞进 `RUN-*` 即 `GWT-ATTR-09` 违例）；事件载荷只带**身份 + 绝对时刻**，不带"该怎么反应"。
- `TYP-VOLUME-TRACK` 首版唯一取值 `NOT_IMPLEMENTED`（**不是 0 也不是 false**——那会被读成"体积轨已实现且容量为零"）；加第二个取值须等 `OPEN-0133` 关闭。

### 2.11 `DT_PressureCfg` RowStruct（形状本批定；数值由内容批次落表，`RATE` 两列 ✅已解除〔`ADR-0028`〕`OPEN-0223` 零值 —— `ARC-DATAPIPELINE` D-2）

| 字段 | UE 类型 | 语义 | 状态 |
|---|---|---|---|
| `Id` | `FName` | 行 ID，命名规则 `PRS-<Kind 简名>-<域>-<档>`（`BAND_EDGE` 在 ID 里简写为 `BAND`，其余五种取同名段；例：`PRS-BAND-HUNGER-LOW`、`PRS-PERIOD-VIGOR-REGEN`、`PRS-CAP-SANITY-DAILY`、`PRS-FLAG-OVERLOAD-DRAIN`）——`40-STATE/41` 的守卫与 `RUN-CHR-PRESSURES.PeriodNextDueSimSeconds` 的键都用它，**改名即断链** | `[契约已定]` |
| `Pressure` | `TYP-PRESSURE-ID` | 归属哪条压力（`Kind = SPACE` 之类的非压力行不属于本表） | `[契约已定]` |
| `Kind` | `TYP-CFG-KIND` | `BAND_EDGE`（档边界）/ `PERIOD`（周期）/ `RATE`（非整除速率的分子与分母）/ `MULT`（倍率）/ `FLAG`（开关）/ `CAP`（封顶） | `[契约已定]` |
| `Lower` / `Upper` | `int32` | 仅 `BAND_EDGE` 用：区间开闭写在列名旁注，**语义 ↑ 需求层阈值表** | `[契约已定]`（形状） |
| `Numer` / `Denum` | `int32` | 仅 `RATE` 用：定点分子/分母（`RegenAccumulators` 的进位阈值） | ✅已解除〔`ADR-0028`〕`OPEN-0223` |
| `RoundingMode` | `TYP-ROUNDING-MODE` | 仅 `RATE` 用：取整口径（`OPEN-0223` 裁决后**只填本列**，签名与调用方不动） | ✅已解除〔`ADR-0028`〕`OPEN-0223` |
| `Band` | `TYP-PRESSURE-BAND` | `BAND_EDGE` 行对应的档成员（`40-STATE/41` 的守卫就是读这一列） | `[契约已定]` |
| `SourceRef` | `FString` | 逐行写需求层出处（`需/12-character 第 3.5.x 节` / `INT-*` / `INV-05`），使"表里为什么是这个数"可机械审计 | `[契约已定]` |

- 为什么集中一张表：`40-STATE/41` 的守卫、`API-CHR-007` 的效果位、`JOB-PRESSURE-TICK` 的周期**必须读同一批行**，否则阈值三地各写一遍（L1）。
- 启动期纪律：任一被引用行缺失或 `RATE` 行的 `RoundingMode` 为空 → `SEQ-BOOT` 断言失败并报出 `OPEN-0223` / 行 ID（`GWT-ATTR-08`），**禁止**回退默认值。
- 与 `DT_GameCalendar` 同理：本表是**本层自有技术配置**，不是需求层 `30-SCHEMA` 的业务表，不参与 `TAB-ASSETS` 绑定口径。

## 3. 与需求层 `INT-SAVE` 的时间面对账
| 需求层存档字段（↑ `需/11-world 第 6.2.1 节`） | 本层如何满足 | 是否落盘 |
|---|---|---|
| 游戏日数 | `SimSeconds` 派生（`API-WRL-002`） | N（派生） |
| 当日时刻（昼/夜） | `SimSeconds` 派生（`API-WRL-003`/`004`） | N（派生） |
| 两季相位 | `SimSeconds` + `CAL-SEASON-*` 派生 | N；⛔ 待 `OPEN-0222` |
- **对账结论**：需求层要存的三项，本层用**一个 `int64`** 全部满足，且不产生第二事实源（`INV-07` 的迁移面因此最小）。
- `RUN-WORLD-STATE`（已探索区块）与 `RUN-ECO-POPULATION`（种群／补刷／枯竭／采集节点）**以 `TYP-CHUNK-KEY`／`TYP-CELL-KEY` 为主键** → **B9 已交**，定义体在 `68-structs-ecology` 第 2.1/2.2 节（存档面 `SEC-WORLD`，`10-ARCH/15` 第 2.1 节 #15，`schema_version` 2→3、`Migrate_v2_to_v3` 补空集）；**尸体腐化进度不在世界面**，在 `SEC-SPOILAGE`（#11，`RUN-SPOILAGE` writer `MOD-ITEM`，阶段全派生）。第四层落盘派生归 B16。

### 3b. 与需求层角色存档面的对账（B3）

> 逐行对照 `需/11-world 第 6.2.1 节` 的"**角色**"那一行（八个待存项）；本批只负责其中属性与三压力四项，其余四项**点名归属**，不在本层造字段。

| 需求层"角色"存档项（↑ 原文） | 本层如何满足 | 是否落盘 |
|---|---|---|
| 六属性与当前属性点 | `RUN-CHR-ATTRIBUTES.BaseScores` + `DistributablePoints`（+ `Modifiers` 承载临时加值） | **Y**（存两半，不存合成结果） |
| 饥饿／体力／理智当前值 | `RUN-CHR-PRESSURES.CurrentValues` | **Y** |
| 恢复与周期"攒到哪儿了" | `RegenAccumulators`（定点分子）+ `PeriodNextDueSimSeconds`（绝对时刻） | **Y**（**无倒计时字段**） |
| 理智的来源与恢复进度 | `SanityContributions`（列表本身）+ `RegainUsedThisDay` / `RegainCountedDayIndex` | **Y** |
| 等级与经验 | **归 `MOD-CLS`（B10 已交）**，本层零字段 | `69-structs-progression-input` 第 2.1 节 `RUN-CLS-PROGRESSION.Level`/`XpTotal` |
| HP 当前值 | **归 `MOD-CHT`（B4）**；本层只提供 `API-CHR-007` 的"归零扣血"位与 `API-CHT-DAMAGE` 调用点（↑ `INV-02`） | 由 B4 出 |
| 技能熟练、职业与子职、战斗风格、已用能力次数 | **归 `MOD-CLS`（B10 已交）**；本层不预测形状 | `69` 第 2.1 节 `ProficiencyRowIds`/`ClassRowId`/`SubclassRowId`/`FightingStyleRowId`/`FeatureUses`（**只存选择与已用次数，加值与剩余一律派生**） |
| —— 以下**不在**需求层该行内，故本层也**不存** —— | | |
| 调整值、三压力档位与效果位、上限、AC、负重上限、理智净变化 | 全部由 `API-CHR-002`/`005`/`006`/`007`/`013` 重算（`ADR-S-0009` D-2/D-7） | **N** |
- **对账结论**：需求层角色行八项待存，本批承接其中 **3 项**（属性点、三压力、理智来源），且全部落在 **两个 `RUN-*`** 里；派生量零落盘 ⇒ 改阈值档位或调整值表**不产生存档迁移**（`INV-07` 的迁移面只剩"字段增删"）。

## 4. 持久化标记（第四层输入）
- 本批持久化字段共三处：`RUN-GAME-CLOCK`（两项）、`RUN-EXPIRY-QUEUE`（每条目五项）、两个空间键作为**其他表的键**。
- 版本号与迁移规则（**B7 已收口**）：全局唯一版本键 = `RUN-SAVE-HEADER.schema_version`（`ADR-S-0013` D-1），`RUN-GAME-CLOCK.SchemaVersion` 只是它的冗余校验副本；迁移口径（只进不退、逐级纯函数、四类变更是否递增、失败语义三档）在 `ADR-S-0013`，落盘步序在 `10-ARCH/15` D-2/D-9 与 `50-SEQ/51` 的 `SEQ-LOAD` L2~L5；存档面清单（哪些 `RUN-*` 进哪个槽面）在 `10-ARCH/15` 第 2 节，**本文件不再另列**。第四层（B16）的唯一输入面 = 那张清单 + 各 `RUN-*` 的持久化列。
- 禁止：任何 `float` 时刻、任何倒计时字段、任何 `TObjectPtr` 进载荷（`ADR-S-0006` D-2、`ARC-OWNERSHIP` D-3/D-7）。
- **B3 补记**：属性与压力面的持久化字段全部集中在 `RUN-CHR-ATTRIBUTES`（三项）与 `RUN-CHR-PRESSURES`（六项）；`TYP-SANITY-CONTRIBUTION` 的五个字段与 `TYP-ABILITY-MODIFIER` 的四个字段**只作为子结构**随两者落盘。第 2.10 节的八条查询值/事件载荷**一律不进存档**。
- **B3 的迁移面**：将来 `OPEN-0223` 裁"保留小数累积"时，`RegenAccumulators` 的值域含义不变（仍是分子），**不需迁移**；裁"改速率公式形态"才需要（届时 `PRS-RATE-*` 行的 `Numer`/`Denum` 两列宽度须先定，见 `ADR-S-0009` 复判触发 1）。
