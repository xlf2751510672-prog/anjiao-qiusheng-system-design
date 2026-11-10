# 数据模型：结构体与运行时状态：游戏时钟 / 事件载荷 / 到期队列 / 日历与空间参数

<!--HEAD id="RUN-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INV-07 可运行必需"
  req_src="需/40-INTERFACE.md 需/10-CORE/11-world.md 第 6.2 节"
  provides="TYP-* RUN-*" consumes="MOD-WRL MOD-SAV"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md 10-ARCH/12-runtime-objects.md"
  blocks="OPEN-0221 OPEN-0222"
-->

> 状态：`[设计中]`（2026-11-10 · B2 只填**时间空间子集**，第 2 节；其余 `RUN-*` 待各批补，逐批把该条从 `[未开工]` 抬起）。
> 三条硬纪律（来自 `ARC-OWNERSHIP` D-3/D-7 与 `ADR-S-0006` D-2）：① 一切存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`；② 引用逻辑实体只用 `FName` 行 ID；③ 派生量不落盘。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。

## 1. 清单（本批）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-GAME-CLOCK` | `USTRUCT`（存档载荷） | 第 2.1 节 | **Y** | `MOD-WRL` | `[契约已定]` |
| `TYP-GAME-CLOCK` | `USTRUCT`（查询值） | 第 2.2 节 | N | `MOD-WRL`（派生） | `[契约已定]` |
| `TYP-PHASE-WINDOW` | `USTRUCT` | 第 2.2 节 | N | `MOD-WRL`（派生） | `[契约已定]` |
| `TYP-UNIT-SCALE` | `USTRUCT` | 第 2.3 节 | N | `AnjiaoCore` 常量供给 | `[契约已定]` |
| `TYP-CELL-KEY` / `TYP-CHUNK-KEY` | `USTRUCT`（可哈希键） | 第 2.4 节 | **Y**（作主键） | `MOD-WRL` | 格 `[契约已定]` / 区块 ⛔`OPEN-0221` |
| `TYP-DAY-ADVANCED` / `TYP-PHASE-CHANGED` / `TYP-SEASON-CHANGED` | `USTRUCT`（事件载荷） | 第 2.5 节 | N | `JOB-*` 发布 | `[契约已定]`（季 ⛔`OPEN-0222`） |
| `RUN-EXPIRY-QUEUE` / `RUN-EXPIRY-ENTRY` | `USTRUCT` + 容器 | 第 2.6 节 | **Y** | `MOD-WRL`（队列本身），条目由各权威模块投递 | `[契约已定]` |
| `RUN-WORLD-STATE`（时间面） | 见 B7/B16 | 第 3 节 | Y | `MOD-WRL` | `[未开工]` |
| `DT_GameCalendar` / 空间参数行 | DataTable RowStruct | 第 2.7 节 | N（随包静态） | 内容表管线 B6 | `[契约已定]`（形状） |

## 2. 定义体（六列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 + 上游）

### 2.1 RUN-GAME-CLOCK  `FAnjiaoGameClock`  [契约已定]
> **整个游戏的时间真相只有这一个字段。** 其余日历量全部由它派生（`ADR-S-0008` D-1/D-2）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SimSeconds` | `int64` | 模拟秒（不暂停时 1:1 实时秒，`[技术值]` 口径见 `ADR-S-0008` D-1）；单调不减；从新游戏 0 起 | `MOD-WRL`（唯一，经 `JOB-CLOCK-ADVANCE`） | 全体（经 `API-WRL-001`） | **Y** | ↑ `INT-GAME-DAY` `INT-SAVE` |
| `SchemaVersion` | `int32` | 本结构的字段版本号 | `MOD-SAV`（写入时盖章） | `MOD-SAV`（读档迁移判定） | **Y** | ↑ `INV-07` |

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
| `Y` | `int32` | 同上 | 同上 | 同上 | **Y**（作键） | ⛔ `OPEN-0221` |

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

#### TYP-SEASON-CHANGED  `FAnjiaoSeasonChangedEvent`  [接缝 ⛔`OPEN-0222`]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Season` | `TYP-SEASON` | `GROWING`/`BARREN` | `JOB-DAILY-TICK`（仅当跨过季界） | `MOD-ECO`、`MOD-FOOD`、`MOD-BLD` | N | ⛔ 季长未定义 |
| `FromDayIndex` / `ToDayIndex` | `int32` | 1 起 | 同上 | 同上 | N | ↑ `INT-GAME-DAY` |

### 2.6 统一到期队列（`JOB-EXPIRY-TICK` 的实现载体）

#### RUN-EXPIRY-ENTRY  `FAnjiaoExpiryEntry`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Category` | `TYP-EXPIRY-CATEGORY` | 见 `61-enums` 第 2.1 节五成员 | 投递方（权威模块） | `JOB-EXPIRY-TICK` | **Y** | ↑ `可运行必需` |
| `DeadlineSimSeconds` | `int64` | 绝对时刻（**不是**剩余量） | 投递方（经 `API-WRL-007` 换算） | 同上 | **Y** | ↑ `INT-GAME-DAY` `INV-07` |
| `OwnerKind` | `FName` | 内容表名（如设施/物品行所属表） | 投递方 | 回调分派 | **Y** | ↑ `INT-SAVE` |
| `OwnerId` | `FName` | **行 ID**（禁止 Actor 引用） | 投递方 | 回调分派 | **Y** | ↑ `可运行必需`（`ARC-OWNERSHIP` D-3） |
| `SeqId` | `int64` | 队列内单调序号，用于同刻稳定排序 | `MOD-WRL` | `JOB-EXPIRY-TICK` | **Y** | ↑ `可运行必需`（`ARC-TICK` D-4 确定性） |

#### RUN-EXPIRY-QUEUE  `TArray<FAnjiaoExpiryEntry>` + 最小堆索引  [契约已定]
- 宿主：`UGameInstanceSubsystem`（进程级——跨 World 的腐坏/冷却不能随远征销毁）；唯一 writer `MOD-WRL`。
- 顺序保证：同一 `DeadlineSimSeconds` 的多项按 `SeqId` 升序处理（`ARC-TICK` D-4 的确定性要求）。
- 分摊规则：单帧处理项数超预算时按 `ADR-S-0004` D-1 的 T2 行分摊，但**同一项每帧至多处理一次**，且不得跨过一次日结算边界（否则 `GWT-TICK-04` 等价性破）。
- 持久化：**Y**（整队随存档；读档后按绝对时刻自然到期，无需"重算剩余"）。

### 2.7 `DT_GameCalendar` / 空间参数 RowStruct（形状本批定，数据由 B6 落地）

| 行 ID | 字段 | UE 类型 | 语义来源 | 状态 |
|---|---|---|---|---|
| `CAL-PHASE-*` | `Phase` | `TYP-DAY-PHASE` | ↑ `INT-GAME-DAY` | `[契约已定]` |
| `CAL-PHASE-*` | `StartHour` / `EndHour` | `int32`（0–23） | 本层表示选择 `[技术值]`（`ADR-S-0008` D-4） | `[契约已定]` |
| `CAL-ANCHOR-DAILY` | `Hour` / `Minute` | `int32` | 需求层的日结算锚点（↑ `需/21-building 第 3.6.2 节`） | `[契约已定]` |
| `CAL-SEASON-*` | `Season` / `LengthDays` | `TYP-SEASON` / `int32` | ⛔ 季长需求层未定义（`OPEN-0222`） | `[接缝]` |
| `CAL-SPACE-CHUNK` | `CellsPerEdge` | `int32` | ⛔ 区块尺寸需求层未立项（`OPEN-0221`） | `[接缝]` |

- 为什么把这些放一张表而不是代码常量：`OPEN-0220`/`0221`/`0222` 三条裁决无论怎么落，**改动面应当只是表里的数**（`ADR-S-0008` 的设计目标）。
- 与需求层 `TAB-ASSETS` 的关系：无。本表是本层自有的技术配置载体，不是内容业务表，不参与 `30-SCHEMA` 的八类表口径。

## 3. 与需求层 `INT-SAVE` 的时间面对账
| 需求层存档字段（↑ `需/11-world 第 6.2.1 节`） | 本层如何满足 | 是否落盘 |
|---|---|---|
| 游戏日数 | `SimSeconds` 派生（`API-WRL-002`） | N（派生） |
| 当日时刻（昼/夜） | `SimSeconds` 派生（`API-WRL-003`/`004`） | N（派生） |
| 两季相位 | `SimSeconds` + `CAL-SEASON-*` 派生 | N；⛔ 待 `OPEN-0222` |
- **对账结论**：需求层要存的三项，本层用**一个 `int64`** 全部满足，且不产生第二事实源（`INV-07` 的迁移面因此最小）。
- `RUN-WORLD-STATE` 的其余字段（已探索区块、各区块已采集、种群与补刷计时）**以 `TYP-CHUNK-KEY` 为主键** → 其形状本批已定，正文归 B7/B16。

## 4. 持久化标记（第四层输入）
- 本批持久化字段共三处：`RUN-GAME-CLOCK`（两项）、`RUN-EXPIRY-QUEUE`（每条目五项）、两个空间键作为**其他表的键**。
- 版本号与迁移规则：`SchemaVersion` 已进 `RUN-GAME-CLOCK`；全局迁移脚本口径待 B7（`10-ARCH/15`）与 B16（第四层派生）。
- 禁止：任何 `float` 时刻、任何倒计时字段、任何 `TObjectPtr` 进载荷（`ADR-S-0006` D-2、`ARC-OWNERSHIP` D-3/D-7）。
