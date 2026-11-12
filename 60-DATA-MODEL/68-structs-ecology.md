# 数据模型：结构体与运行时状态：世界探索 / 区块种群与补刷 / 采集节点再生 / 尸体阶段读数 / 生态配置表

<!--HEAD id="RUN-ECO-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-BODY-SIZE INT-SC-TRAILEFFECT INT-ZONE-DIFFICULTY INT-SPOILAGE-MODEL INT-HOSTILITY INT-GATHER-METHOD INT-CARCASS-SPOIL INT-GAME-DAY INT-SAVE INV-07 ADR-S-0015 可运行必需"
  req_src="需/20-SYSTEM/23-ecology.md 第 1.3 节 第 1.4 节 第 1.5 节 第 1.7 节 需/40-INTERFACE.md 待立项清单 需/10-CORE/11-world.md 第 6.2.1 节 需/30-DATA/30-SCHEMA.md"
  provides="TYP-* RUN-*" consumes="MOD-ECO MOD-WRL MOD-ITEM MOD-CHR MOD-CHT MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/37-ecology-gathering.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/66-structs-container.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0015-ecology-settlement.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0234"
-->

> 状态：`[设计中]`（2026-11-11 · B9）。本文件是 `62`／`65`／`66`／`67` 的**同族第五分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物，`68` = 生态；**B10 已立 `69` = 成长与输入**，`70` 经济势力起逐批立）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与 `62`／`65`／`66`／`67` 同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**（`ADR-S-0015` D-2/D-5）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。
> ⚠ **尸体本体不在本文件**：尸体 = `66` 的 `RUN-ITEM-INSTANCE`（`RowId` = 尸体内容行）＋ `RUN-SPOILAGE` 绑定（`Settler = MOD-ECO`），writer 唯一 = `MOD-ITEM`（`ARC-OWNERSHIP` D-5）。本文件只定尸体的**派生读数**（`TYP-CARCASS-READOUT`）与阶段枚举（`TYP-CARCASS-STAGE` 在 `61` 第 2.9 节），**不重定义 `RUN-SPOILAGE`、不持尸体进度或死亡时刻字段**（`ADR-S-0015` D-2）。

## 1. 清单（B9）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-WORLD-STATE` | `USTRUCT` + 容器（World 级） | 第 2.1 节 | **Y** | `MOD-WRL`（**只存已探索区块集**） | `[契约已定]`（区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`） |
| `RUN-ECO-POPULATION` / `TYP-CHUNK-POPULATION` / `TYP-SPECIES-POPULATION` / `TYP-GATHER-NODE` | `USTRUCT` + 容器 | 第 2.2 节 | **Y** | `MOD-ECO`（种群／补刷／枯竭／采集节点；与 2.1 按 writer 分家，`ADR-S-0015` D-5） | `[契约已定]`（分母 ✅已解除〔`ADR-0028`〕`OPEN-0221`、值 ⛔`OPEN-0008`） |
| 查询值与事件载荷（读数列于第 2.3 节，**两条事件载荷**） | `USTRUCT`（临时） | 第 2.3 节 | **N** | `MOD-ECO` 派生 | `[契约已定]`（失温四档后果 ✅已解除〔`ADR-0028`〕`OPEN-0229`、基地卫生已取消 ⛔`OPEN-0234`） |
| `DT_EcoCfg` | DataTable RowStruct | 第 3 节 | N（随包静态） | 内容表管线 B6 + `MOD-ECO` 读 | `[契约已定]`（形状）；`THERMAL-*`／`SEASON-YIELD-*` 两组 ⛔ 不准填值 |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-WORLD-STATE  `FAnjiaoWorldState`  [契约已定]
> **世界探索面的唯一事实源。** 需求层已定"存档须能还原已探索区块"（↑ `需/11-world 第 6.2.1 节`）；种群／补刷／已采集按 writer 分家到 `RUN-ECO-POPULATION`（`ADR-S-0015` D-5，同 `67` 的 `SEC-FACILITY` 一面多节点手法）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ExploredChunks` | `TSet<TYP-CHUNK-KEY>` | 已探索区块集（键**形状**来自 `62` 第 2.4 节 `TYP-CHUNK-KEY`；边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`，唯一来源 `CAL-SPACE-CHUNK.CellsPerEdge`） | `MOD-WRL`（探索入口） | `MOD-ECO`（种群按区块管理）、`MOD-UI`（地图）、`MOD-DUN`（B13） | **Y** | ↑ `INT-ZONE-DIFFICULTY` · ✅已解除〔`ADR-0028`〕`OPEN-0221` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

> **不落盘**：区块难度档（`TYP-REGION-DIFFICULTY` 由位置查得，`61` 第 2.1 节）、当前区块坐标（由角色格键经 `API-WRL-010` 现算）。**无发号器**——区块键是坐标派生，不是实例身份。

### 2.2 RUN-ECO-POPULATION  `FAnjiaoEcoPopulation`  [契约已定]（writer = `MOD-ECO`）

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ChunkPopulations` | `TMap<TYP-CHUNK-KEY, TYP-CHUNK-POPULATION>` | 键 = 区块键；**只有有野生种群的区块才有条目**（达上限／枯竭都是条目内事实，不另占位） | `MOD-ECO`（`API-ECO-003`/`008`/`DAILY`） | `API-ECO-*`、`MOD-UI`、`MOD-ECON`（B12 枯竭 → 收购价接缝 `INT-DEMAND-DRIFT` `[待立项]`） | **Y** | ↑ `需/23-ecology 第 1.7 节` · ✅已解除〔`ADR-0028`〕`OPEN-0221` |
| `GatherNodes` | `TMap<TYP-CELL-KEY, TYP-GATHER-NODE>` | 键 = 格键（`API-WRL-011`）；**只存被采摘过的植物节点**（连根 → 移除整条，资源消失不再生）；可采／再生中是派生（`now` vs `RegenDeadlineSimSeconds`） | `MOD-ECO`（`API-ECO-GATHER`） | `API-ECO-GATHER`/`009`、`MOD-UI` | **Y** | ↑ `需/23-ecology 第 1.4 节`/`第 1.7 节` |
| `SchemaVersion` | `int32` | 同 2.1 | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-CHUNK-POPULATION  `FAnjiaoChunkPopulation`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ChunkKey` | `TYP-CHUNK-KEY` | 与键同值，**冗余存一份**：`TMap` 序列化后遍历顺序不保证，载荷与事件需自带身份（同 `67` 的 `TYP-MONOTONY-ENTRY.RecipeRowId` 手法） | `MOD-ECO` | `EVT-ECO-002` 载荷 | **Y** | ↑ `需/23-ecology 第 1.7 节` |
| `Species` | `TMap<FName, TYP-SPECIES-POPULATION>` | 键 = 生物内容行 ID（`TYP-CREATURE-ROW`，`63`）；逐物种一条 | `MOD-ECO` | 同上 | **Y** | ↑ `INT-BODY-SIZE` |

#### TYP-SPECIES-POPULATION  `FAnjiaoSpeciesPopulation`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `CreatureRowId` | `FName` | 与键同值，冗余存身份 | `MOD-ECO` | `EVT-ECO-002` 载荷 | **Y** | ↑ `需/23-ecology 第 1.7 节` |
| `CurrentCount` | `int32` | 当前野生种群数（**事实**）；上限派生（查 `SPAWN-*` 行，⛔`OPEN-0008`/`OPEN-0221`），**不落盘** | `MOD-ECO`（击杀 −−／补刷 ++） | `API-ECO-001`/`008`、枯竭判定 | **Y** | ↑ `需/23-ecology 第 1.7 节` |
| `RespawnDeadlineSimSeconds` | `int64` | 下次补刷的**绝对模拟秒**（经 `API-WRL-007`）；哨兵值 = 无待补刷（已达上限或无击杀）；**同刻向 `RUN-EXPIRY-QUEUE` 投一项 `EXP-RESPAWN`**（`ADR-S-0015` D-3）；枯竭时按补刷倍率 **重写本字段**（倍率走 `SPAWN-*` 行） | `MOD-ECO` | `JOB-EXPIRY-TICK` 回调、`API-ECO-DAILY` 对账 | **Y** | ↑ `ADR-S-0008` D-5 · ✅已解除〔`ADR-0028`〕`OPEN-0221` |
| `WindowKillCount` | `int32` | 枯竭窗口内击杀累计（**事实**）；窗口长度走 `SPAWN-*` 行；`now − WindowAnchorSimSeconds >` 窗口即归零重锚 | `MOD-ECO`（`API-ECO-003`） | 枯竭判定（`>` 上限 × 阈值系数，派生；阈值走 `SPAWN-*` 行） | **Y** | ↑ `需/23-ecology 第 1.7 节` |
| `WindowAnchorSimSeconds` | `int64` | 枯竭窗口起点**绝对秒**（事实） | `MOD-ECO` | 同上 | **Y** | ↑ `ADR-S-0008` D-3 |
| `DepletionEndSimSeconds` | `int64` | 枯竭到期**绝对秒**（事实）；哨兵值 = 未枯竭；**是否枯竭 = `now < 本字段`（派生）**；枯竭期补刷周期按倍率延长（倍率走 `SPAWN-*` 行） | `MOD-ECO`（进入枯竭时写） | `API-ECO-008`/`DAILY`、`EVT-ECO-002` | **Y** | ↑ `需/23-ecology 第 1.7 节` |

> **不落盘的种群侧派生量**：种群上限、是否枯竭、是否达上限、补刷剩余时长、枯竭窗口剩余。**养殖个体不在此**（↑ `需/23-ecology 第 1.7 节` 枯竭不影响养殖；养殖归 `第 12 节` 后续批次）。**无发号器**——种群是计数、采集节点以格键为身份，均不需要实例号。

#### TYP-GATHER-NODE  `FAnjiaoGatherNode`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `CellKey` | `TYP-CELL-KEY` | 与键同值，冗余存身份 | `MOD-ECO` | `API-ECO-009` | **Y** | ↑ `需/23-ecology 第 1.4 节` |
| `NodeRowId` | `FName` | 采集点内容行 ID；**产出数量／概率／单件重／鲜度／标签／品质一律查 `TYP-CREATURE-ROW`（`63`，本文件不重定义）** | `MOD-ECO` | `API-ECO-GATHER` | **Y** | ↑ `需/23-ecology 第 1.6 节` |
| `RegenDeadlineSimSeconds` | `int64` | 再生**绝对秒**（采摘后写，再生周期走 `REGEN-*` 行经 `API-WRL-007`）；**可采 = `now ≥ 本字段`（派生）**；连根 → 移除整条、不写本字段 | `MOD-ECO`（`API-ECO-GATHER`） | `API-ECO-009`、`MOD-UI` | **Y** | ↑ `ADR-S-0008` D-5 |

### 2.3 查询值与事件载荷（**一律不落盘**）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-CARCASS-READOUT` | 尸体阶段读数 | `TYP-CARCASS-STAGE` 阶段、千分比剩余比例、`int64` 截止绝对秒、`bool` 是否取空、`bool` 肉类标签是否已转污物（派生） | `API-ECO-005` | `MOD-UI`、`API-ECO-GATHER` |
| `TYP-CARCASS-SETTLE` | 尸体到期结算回报 | `int64` 实例号、`FName` 行 ID、结算前阶段、`int64` 绝对时刻 | `API-ECO-CARCASS` | `JOB-EXPIRY-TICK`、`API-ECO-DAILY` |
| `TYP-TRAIL-EFFECT` | SC 索敌结算读数 | `double` 追踪距离（米）、千分比夜间遭遇修正、`bool` 是否掠食者（派生，**仅主动／夜行敌对掠食者受 SC 调制**） | `API-ECO-TRAIL` | `MOD-ECO` 索敌、`MOD-UI` |
| `TYP-THERMAL-DEMAND` | CW/WP 环境需求档读数（**只交一半**） | `int32` `CwTotal`/`WpTotal`（消费 `API-ITEM-010` 合计）、`int32` 环境 `CwDemand`/`WpDemand`（⛔ 值 `OPEN-0229`）；**四档后果 ⛔ 不建枚举** | `API-ECO-THERMAL` | `MOD-UI`（⛔ 后果 `OPEN-0229`） |
| `TYP-GATHER-RESULT` | 采集回报 | 产出清单 `TArray<TYP-ITEM-AMOUNT>`（`63`）、`TYP-QUALITY` 品质档、`int32` 体力消耗、`bool` 是否连根 | `API-ECO-GATHER` | `MOD-UI`、`SEQ-*` |
| `TYP-GATHER-NODE-READOUT` | 采集节点读数 | `FName` 节点行 ID、`bool` 可采（派生 `now ≥ RegenDeadline`）、`int64` 再生绝对秒、产出预览 `TArray<TYP-ITEM-AMOUNT>`（查 `TYP-CREATURE-ROW`，不定义值） | `API-ECO-009` | `MOD-UI`、`API-ECO-GATHER` |
| `TYP-POPULATION-READOUT` | 区块种群读数 | 逐物种 `(int32 当前数, int32 上限派生, bool 枯竭派生, int64 补刷绝对秒)` | `API-ECO-001` | `MOD-UI`、`MOD-ECON`（B12） |
| `TYP-ECO-DAILY-OUTCOME` | S5 回报 | 补算项数、再生节点数、枯竭恢复数、未完成项数 | `API-ECO-DAILY` | `SEQ-DAILY-TICK` S8 |
| `TYP-CARCASS-SETTLED` / `TYP-POPULATION-DEPLETED` | 两条生态侧事件载荷 | 见 `37` 第 3 节（**只带身份 + 数值 + 绝对时刻，不带结算结果**） | `MOD-ECO` | 订阅方见 `37` 第 3 节 |

### 2.4 尸体阶段枚举（定义在 `61` 第 2.9 节，本文件只引用）

- `TYP-CARCASS-STAGE` 四成员（`FRESH`/`PENDING_ROT`/`ROTTEN`/`BONES` = 新鲜／待腐／腐坏／白骨）在 `61-enums` 第 2.9 节切符号；阶段 day-thresholds 走 `DT_EcoCfg` 的 `CORPSE-STAGE-*` 行（值 ⛔`OPEN-0008`）。
- **阶段 = `f(now, Deadline, span)` 纯派生**（`ADR-S-0015` D-2）：span = 尸体存在时长（by 体型，`CORPSE-SPAN-*` 行经 `API-WRL-007`）× `SlowdownSourceRowId` 指的减缓倍率（**野外为空即无减缓**；就地分解 `[待定]` 留接缝）；剩余比例 = `(Deadline − now) ÷ span`；阶段查 `CORPSE-STAGE-*` 行。
- **不与 `TYP-FOOD-LAYER` 共用枚举**（`61` 第 2.8 节已声明后者归 B9）；**腐坏惩罚**（肉类标签食材 → 污物）是 `API-ECO-GATHER` 处理时的读判定，**不是阶段字段**；尸体到白骨**仍持久**（同 `66` 装备"损毁不删实例"、`39` 的 `014`"它没被删"），不跨模块删实例。

## 3. `DT_EcoCfg`（RowStruct 形状本批定，**值一律留空**）

- RowStruct：`FAnjiaoEcoCfgRow`；行 ID 命名 `ECO-<Kind>-<域>-<档>`（同 `DT_ItemCfg`／`DT_FacilityCfg` 手法）；审计列 `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）。
- **全部行组只定"列与行 ID 形状"**，值由内容批次落表（⛔`OPEN-0008`）；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1）。
- **产出物七字段（数量／概率／单件重／鲜度／标签／品质）不在本表**——它们是 `TYP-CREATURE-ROW` 的列（`63`，B6 已定），本表只放**生态结算参数**。

| 表 | 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|---|
| `DT_EcoCfg` | `CORPSE-SPAN-*` / `CORPSE-STAGE-*` | `API-ECO-CARCASS`/`005` | 尸体存在时长 by 体型、生皮例外时长、四阶段 day-thresholds（新鲜／待腐／腐坏／白骨，↑ `需/23-ecology 第 1.5 节`） | `[契约已定]` 形状（值 ⛔`OPEN-0008`） |
| | `SPAWN-*` | `API-ECO-001`/`003`/`008`/`DAILY` | 种群上限 by 区块/物种、补刷周期、枯竭窗口长度/触发阈值/持续时长/补刷倍率（↑ `需/23-ecology 第 1.7 节`） | `[契约已定]` 形状（值 ⛔`OPEN-0008`、区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`） |
| | `GATHER-*` / `REGEN-*` | `API-ECO-GATHER`/`009` | 六路径耗时/体力、刀具品质档映射（复用 `TYP-QUALITY` + `TAB-WEAPONS` 的 `DT1~DT3` 列，↑ `INT-QUALITY-TIER`）、植物再生周期 | `[契约已定]` 形状（值 ⛔`OPEN-0008`） |
| | `TRAIL-*` | `API-ECO-TRAIL` | SC 调制系数（追踪距离系数／夜间遭遇相对修正）、基准索敌距离（↑ `INT-SC-TRAILEFFECT`） | `[契约已定]` 形状（数值口径 ⛔`INT-SC-TRAILEFFECT` 待定、值 ⛔`OPEN-0008`） |
| | ⛔ `SEASON-YIELD-*` | `API-ECO-GATHER`/`DAILY` | 两季产量倍率（生长季／枯季） | ✅已解除〔`ADR-0028`〕`OPEN-0222`（季长未定 ⇒ 季节推进不可算）/`OPEN-0008`，**空列** |
| | ⛔ `THERMAL-*` | `API-ECO-THERMAL` | CW/WP 环境需求档、失温四档后果 | ✅已解除〔`ADR-0028`〕`OPEN-0229`，**空列** |

## 4. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线：**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0229` 填 CW/WP 环境需求档或失温四档后果**、**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0221` 定区块边长**、**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0222` 定季长**、**不得给 ⛔`OPEN-0008` 提前落任何行值**、**不得实装 ⛔`OPEN-0234` 已取消的基地卫生（腐坏尸体每晚扣理智）**。
- 把派生量塞进任一 `RUN-*`：`CarcassStage`／`RemainingRatio`／`IsDepleted`／`IsAtCap`／`PopulationCap`／`RespawnRemaining`／`IsGatherable`／`ThermalBand`（grep 到即违例）。
- 重定义 `RUN-SPOILAGE` 或 `RUN-ITEM-INSTANCE`（在 `66`，writer `MOD-ITEM`）；持尸体进度／死亡时刻字段（阶段全派生，`ADR-S-0015` D-2）；给尸体或种群另立发号器（尸体复用 `MOD-ITEM.NextInstanceId`，种群是计数）。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标当身份；用 `FString` 传阶段／路径／品质档／生物行 ID。
- 让 `MOD-ECO` 写 `RUN-WORLD-STATE`（writer `MOD-WRL`），或让 `MOD-WRL` 写 `RUN-ECO-POPULATION`（writer 唯一，`ARC-OWNERSHIP` D-5）。
- 在本文件写规则与数值（归 `37`）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/28` 第 4 节）、写状态迁移守卫（归 `40-STATE`）、写步序（归 `50-SEQ/53`）。
- 实装基地卫生相位档（⛔`OPEN-0234` 用户裁定取消）；给 `TYP-HOSTILITY` 补成员（`INT-HOSTILITY` `[待立项]`，零成员接缝）；冻结采集六路径枚举（`INT-GATHER-METHOD` `[待立项]`，`FName` 占位）。