# 数据模型：结构体与运行时状态：设施实例 / 生产与出锅槽 / 损耗层 L3 / 仓储宿主 / 单调计数 / 设施与食物配置表

<!--HEAD id="RUN-FACILITY-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-DRIVE INT-TIER INT-DURA-MODEL INT-SPOILAGE-MODEL INT-CRAFT-MULT INT-HUNGER-RATE INT-FOOTPRINT INT-GAME-DAY INT-SAVE INV-04 INV-07 ADR-S-0014 可运行必需"
  req_src="需/20-SYSTEM/21-building.md 第 1.3 节 第 3 节 第 4.0.5 节 第 4.2.1 节 需/20-SYSTEM/22-food.md 第 1.4 节 第 2.4 节 第 5 节 需/10-CORE/11-world.md 第 6.2.1 节 需/30-DATA/30-SCHEMA.md"
  provides="TYP-* RUN-*" consumes="MOD-BLD MOD-FOOD MOD-ITEM MOD-WRL MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 30-CONTRACT/39-food-craft.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/66-structs-container.md 40-STATE/44-facility-equip-dura.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md"
  blocks="OPEN-0008"
-->

> 状态：`[设计中]`（2026-11-11 · B8）。本文件是 `62`／`65`／`66` 的**同族第四分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物；`68` = 生态（B9）、`69` 经济势力起逐批立）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与 `62`／`65`／`66` 同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**（`ADR-S-0014` D-2/D-5）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。
> ⚠ **记号冲突（↑ `需/21-building 第 4.0.5 节` 命名冲突警示）**：本文件与 `36`／`39` 里的 **损耗层 L2／L3** 与需求层的 **升级线 L1~L23** 是两套完全不同的记号。一律写"损耗层 L2"／"火源线（L1 线）"，**禁止**裸写 `L2`／`L3`。

## 1. 清单（B8）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-FACILITY-INSTANCE` / `TYP-FACILITY-ENTRY` | `USTRUCT` + 容器（World 级） | 第 2.1 节 | **Y** | `MOD-BLD`（增删经 `API-BLD-*`） | `[契约已定]` |
| `RUN-FACILITY-SLOTS` / `TYP-PRODUCTION-SLOT` | `USTRUCT` + 容器 | 第 2.2 节 | **Y** | `MOD-BLD`（**非料理生产链**的周期槽） | `[契约已定]` |
| `RUN-CRAFT-SLOTS` / `TYP-CRAFT-SLOT` | `USTRUCT` + 容器 | 第 2.3 节 | **Y** | `MOD-FOOD`（**料理出锅槽**；与 2.2 按 writer 分家，`ADR-S-0014` D-5） | `[契约已定]` |
| `RUN-FACILITY-WEAR` / `TYP-FACILITY-DECAY` | `USTRUCT` + 容器 | 第 2.4 节 | **Y** | `MOD-BLD`（**损耗层 L3**；损耗层 L2 **零字段**，见 2.4 末） | `[契约已定]`（逐维度的量与档边界 ⛔`OPEN-0008`） |
| `RUN-FACILITY-STORAGE` / `TYP-STORAGE-HOST` | `USTRUCT` + 容器 | 第 2.5 节 | **Y** | `MOD-BLD`（**只存宿主与减缓来源，不存内容**） | `[契约已定]`（减缓倍率值 ✅已解除〔`ADR-0028`〕`OPEN-0231`/`OPEN-0232`） |
| `RUN-FOOD-MONOTONY` / `TYP-MONOTONY-ENTRY` | `USTRUCT` + 容器 | 第 2.6 节 | **Y** | `MOD-FOOD`（`API-FOOD-010`） | `[契约已定]` |
| 查询值与事件载荷（读数列于第 2.7 节，**八条事件载荷**） | `USTRUCT`（临时） | 第 2.7 节 | **N** | `MOD-BLD`／`MOD-FOOD` 派生 | `[契约已定]`（防疫效果读数的消费侧 ✅已解除〔`ADR-0028`〕`OPEN-0233`） |
| `DT_FacilityCfg` / `DT_FoodCfg` | DataTable RowStruct | 第 3 节 | N（随包静态） | 内容表管线 B6 + `MOD-BLD`／`MOD-FOOD` 读 | `[契约已定]`（形状）；`SLOWDOWN-*`／`MEDICAL-*`／`RECOVERY-*` 三组 ⛔ 不准填值 |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-FACILITY-INSTANCE  `FAnjiaoFacilityInstances`  [契约已定]
> **设施身份的唯一事实源。** 需求层已定"存档须能还原设施位置／占地／等级／在建进度"（↑ `需/11-world 第 6.2.1 节`），本节定的只是工程形状（`ADR-S-0014` D-4/D-5）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Instances` | `TArray<TYP-FACILITY-ENTRY>` | 逐件一条；**残骸不删**（清理后才移除整条） | `MOD-BLD`（增删只经 `API-BLD-*`） | 全体经 `API-BLD-*`／`API-FOOD-*` 读数 | **Y** | ↑ `INT-TIER` `INT-FOOTPRINT` |
| `NextFacilityInstanceId` | `int64` | World 级单调发号器；**必须落盘**，读档时**逐字恢复**，`MOD-SAV` **禁止**用"当前实例数 + 1"重算。与 `SEC-ITEM.NextInstanceId` **两台互不共用**（`ADR-S-0014` D-4） | `MOD-BLD`（发号时进位）／`MOD-SAV`（读档回填） | 同上 | **Y** | `ADR-S-0014` D-4 · `10-ARCH/15` D-10 |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-FACILITY-ENTRY  `FAnjiaoFacilityEntry`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `FacilityInstanceId` | `int64` | 唯一身份。**不是数组下标**、**不是格键**——格键无法表达"同一件的两个生命周期阶段"（在建 → 落成 → 残骸），`ADR-S-0014` 备选 E 已否决 | `MOD-BLD` | 槽／损耗／仓储三面按它寻址；表现层按它挂 Actor | **Y** | `ADR-S-0014` D-4 |
| `RowId` | `FName` | 设施内容行 ID（`TYP-FACILITY-ROW`，列名 ↑ `需/30-DATA/30-SCHEMA.md`，本层不改名） | 同上 | 全体 | **Y** | ↑ `ARC-OWNERSHIP` D-3 |
| `OccupiedCells` | `TArray<FAnjiaoCellKey>` | 占地格键（键**形状**来自 `API-WRL-011`）。**判定不在 `MOD-WRL`**（`ARC-OWNERSHIP` D-4），唯一入口 = `API-BLD-*` 的 `CanPlaceAt` | `MOD-BLD`（落成时定格） | 占地冲突校验、`MOD-UI` 预览 | **Y** | ↑ `INT-FOOTPRINT` |
| `Tier` | `TYP-FACILITY-TIER` | 升级线内的档位（成员见 `61-enums`）。**升级是事实、落盘**；"同类递增项"的 `N` 由同 `RowId` 的现存实例数**现算**（↑ `需/21-building 第 3.3 节`，且升级不吃递增项） | `MOD-BLD`（升级入口） | 产能、`API-BLD-DAILY-ASSESS` 的 F 档判定 | **Y** | ↑ `INT-TIER` |
| `BuildDeadlineSimSeconds` | `int64` | 在建截止的**绝对模拟秒**；哨兵值 = 不在建（已落成）。**不存累计工时、不存剩余量**——被打断时**重写本字段**（新截止 = `now + 剩余 × 降速系数`），`ADR-S-0014` D-2 推论三 | `MOD-BLD`（开工／打断／落成） | `SM-FACILITY-STATE` 守卫、`MOD-UI` 进度条 | **Y** | ↑ `ADR-S-0008` D-3/D-5 |
| `IsRubble` | `bool` | 是否已被砸为残骸（↑ `需/21-building 第 3.6 节` 聚落袭击的离散后果）。**它是事实不是派生**：落成且非残骸 = 运行态的守卫前提 | `MOD-BLD`（袭击后果入口，B12 调用） | `SM-FACILITY-STATE`、清理入口、F 档判定 | **Y** | ↑ `需/21-building 第 3.5 节` |
| `FuelSlotItemInstanceId` | `int64` | **损耗层 L2** 的燃料／耗材槽所指向的**物品实例号**；哨兵值 = 空槽 ⇒ 停产派生态。**槽内余量 = 该实例的 `Quantity`（派生），本层不另存**（`ADR-S-0014` D-3） | `MOD-BLD`（补料／每日税） | `SM-FACILITY-STATE`、`MOD-UI`、`INV-04` 对账 | **Y** | ↑ `INT-DRIVE` · ↑ `需/21-building 第 1.3 节` |

> **不落盘的设施侧派生量**：驱动类（`TYP-DRIVE`，由 `RowId` 查行）、槽容量上限、状态档（在建／运行／停产／残骸）、进度百分比、剩余工时、F 档规模判定结果、同类实例数 `N`。**Actor 指针一律不在本表**（`ARC-OWNERSHIP` D-3）；实例号 ↔ Actor 的映射是表现层的一张非持久化表（`ADR-S-0014` D-4）。

### 2.2 RUN-FACILITY-SLOTS  `FAnjiaoFacilitySlots`  [契约已定]（**非料理生产链**）

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SlotSets` | `TMap<int64, TArray<TYP-PRODUCTION-SLOT>>` | 键 = `FacilityInstanceId`；**空槽 = 键缺席或条目缺席**，不存"槽 0 为空"的占位 | `MOD-BLD` | `API-BLD-*`、`MOD-UI`、`INV-04` 对账 | **Y** | ↑ `需/21-building 第 5 节` |

#### TYP-PRODUCTION-SLOT  `FAnjiaoProductionSlot`
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SlotIndex` | `int32` | 槽序；上限由 `PRODUCTION-*` 行的并行槽数列给出（**锅与灶眼不同**，↑ `需/21-building 第 4.2.1 节`） | `MOD-BLD` | 同上 | **Y** | ↑ `需/21-building 第 4.2.1 节` |
| `RecipeRowId` | `FName` | 在做的配方／产业行 ID；哨兵值 = 空槽 | `MOD-BLD` | 产出结算、`MOD-UI` | **Y** | ↑ `INT-CRAFT-MULT` |
| `CompleteSimSeconds` | `int64` | 周期完成的**绝对模拟秒**（经 `API-WRL-007` 换算）；**同刻向 `RUN-EXPIRY-QUEUE` 投一项 `EXP-PRODUCTION`**（`ADR-S-0014` D-3）。进度与剩余 = `CompleteSimSeconds − now`，派生 | `MOD-BLD` | `JOB-EXPIRY-TICK` 回调、`MOD-UI` | **Y** | ↑ `ADR-S-0008` D-5 |
| `InputPlan` | `TArray<TYP-ITEM-AMOUNT>` | 已扣的投入清单（行 ID + 数量；`TYP-ITEM-AMOUNT` 定义在 `63-table-mapping`，**本文件不重定义**）。用途：取消退还 + `INV-04` 净产出等式的左端 | `MOD-BLD` | 取消入口、S3 对账 | **Y** | ↑ `INV-04` |

### 2.3 RUN-CRAFT-SLOTS  `FAnjiaoCraftSlots`  [契约已定]（**料理出锅槽**，writer = `MOD-FOOD`）

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SlotSets` | `TMap<int64, TArray<TYP-CRAFT-SLOT>>` | 键 = `FacilityInstanceId`。与 2.2 **形状同族但互不共用**：同一张槽表被两个模块写会让 writer 唯一判据失效（`ARC-OWNERSHIP` D-5，`ADR-S-0014` D-5） | `MOD-FOOD`（`API-FOOD-003`/`004`/`005`） | `MOD-BLD` **只读**（并行槽数与耗材税对账） | **Y** | ↑ `需/21-building 第 4.2.1 节` |

#### TYP-CRAFT-SLOT  `FAnjiaoCraftSlot`
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SlotIndex` | `int32` | 同上 | `MOD-FOOD` | 同上 | **Y** | ↑ `需/22-food 第 5.4 节` |
| `RecipeRowId` | `FName` | 在做的食谱行 ID（`TYP-RECIPE-ROW`）；哨兵值 = 空槽 | `MOD-FOOD` | `API-FOOD-005`/`006`、`MOD-UI` | **Y** | ↑ `INT-CRAFT-MULT` |
| `ReadySimSeconds` | `int64` | 出菜的**绝对模拟秒**。**"可取"与"焦糊"都是派生读数**（`now` vs 本字段与 `BURNT-*` 宽限行）⇒ 本节点**不投到期项、不发沿事件**（`ADR-S-0014` D-3） | `MOD-FOOD` | `API-FOOD-005`、`MOD-UI` 进度条 | **Y** | ↑ `ADR-S-0008` D-5 |
| `RefundPlan` | `TArray<TYP-ITEM-AMOUNT>` | 取消时**原额退还**的依据（↑ `需/21-building 第 4.2.1 节`：取消退还全部）。扣料来源的**容器序**不在此存——那是 `002` 一次算出的计划，执行完即失效 | `MOD-FOOD`（`003` 写入） | `API-FOOD-004` | **Y** | ↑ `需/21-building 第 4.2.1 节` |

### 2.4 RUN-FACILITY-WEAR  `FAnjiaoFacilityWear`  [契约已定]（**损耗层 L3**）

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Entries` | `TMap<int64, TArray<TYP-FACILITY-DECAY>>` | 键 = `FacilityInstanceId`；**每件设施有哪些维度由行决定**（↑ `需/21-building 第 1.3 节`「每个衰减维度独立数值，见各设施条目」），本层不硬编码维度清单 | `MOD-BLD` | `SM-FACILITY-STATE`、`MOD-UI`、S3 | **Y** | ↑ `INT-DURA-MODEL`（设施层） |

#### TYP-FACILITY-DECAY  `FAnjiaoFacilityDecay`
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `DimensionRowId` | `FName` | `WEAR-L3-*` 行 ID（窑壁／炉衬／滤芯／菌种／地力／弦／舒适度…）。**成员名不是枚举**——维度集合随设施条目增删，做成枚举就等于每加一件设施改一次代码 | `MOD-BLD` | 同上 | **Y** | ↑ `需/21-building 第 1.3 节` |
| `CurrentValue` | `int32` | 该维度当前值；**上限与档位边界一律派生**（查 `WEAR-L3-*` 行），不落盘 | `MOD-BLD`（唯一 writer，同 `INV-02` 的"耐久唯一 writer"手法） | `SM-FACILITY-STATE` 守卫、`MOD-UI` | **Y** | `ADR-S-0009` D-2 |
| `CycleCount` | `int32` | 已推进次数。**按次失效／按批重养的维度靠它判**（↑ `需/21-building 第 4.6 节` 滤芯按次、`第 4.5 节` 菌种按批）；它是事实不是派生 | `MOD-BLD` | 同上 | **Y** | ↑ `需/21-building 第 1.3 节` |
| `NextDueSimSeconds` | `int64` | **仅** `TYP-WEAR-TRIGGER.PER_PERIOD_DAY` 一类维度使用（周期长度由 `WEAR-L3-*` 行给，经 `API-WRL-007` 换算）；哨兵值 = 其余三类（`PER_OUTPUT`／`PER_USE` 按事件推进、`PER_SEASON` 挂 `EVT-WRL-004`），**一律不投到期项**（`ADR-S-0014` D-3） | `MOD-BLD` | S3（`API-BLD-DAILY`）、`EVT-WRL-004` 订阅 | **Y** | ↑ `ADR-S-0009` D-1 |

> **损耗层 L2 在本文件零字段**（`ADR-S-0014` D-3）：↑ `需/21-building 第 1.3 节` 明写 L2"不需要计时器、不需要 HP 条，只需要'槽空了就不出活'"。槽内容 = `TYP-FACILITY-ENTRY.FuelSlotItemInstanceId` 指的物品实例，余量 = 该实例的 `Quantity`（在 `66` 的 `RUN-ITEM-INSTANCE` 里），每日税在 S3 扣一次。**给 L2 建 next-due 字段 = 与日锚点各算一遍（违 I-9）。**
> **与装备耐久彻底解耦**（↑ `ADR-0006`、`ADR-S-0011` D-3）：本节点**不含** `TYP-DURA-BAND`、不引用 `RUN-ITEM-INSTANCE.CurrentDura`、不经 `API-ITEM-011`。两套不共用 HP／公式／状态机。

### 2.5 RUN-FACILITY-STORAGE  `FAnjiaoFacilityStorage`  [契约已定]

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Hosts` | `TArray<TYP-STORAGE-HOST>` | 逐仓储设施一条。**内容不在此**——容器里装了哪些实例号在 `66` 的 `RUN-INVENTORY`（writer `MOD-ITEM`）；本节点只答"哪件设施是哪几个容器的宿主"（`ADR-S-0014` D-5 收窄第①条） | `MOD-BLD` | `API-FOOD-002` 的扣料顺序计划、`API-ITEM-018` 的重绑 | **Y** | ↑ `INT-SPOILAGE-MODEL` ③ |

#### TYP-STORAGE-HOST  `FAnjiaoStorageHost`
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `FacilityInstanceId` | `int64` | 宿主设施实例号 | `MOD-BLD` | 同上 | **Y** | `ADR-S-0014` D-4 |
| `ContainerRowIds` | `TArray<FName>` | 该设施提供的容器行 ID（一件地窖可给多个容器行）。**扣料族序**（背包 → 最近密封仓 → 分类柜 → 木箱 → 地窖）由 `STORAGE-ORDER-*` 行给族序、"最近"由 `OccupiedCells` 与角色格键**现算**，**不落盘位次** | `MOD-BLD` | `API-FOOD-002`、`MOD-UI` | **Y** | ↑ `需/21-building 第 4.2.1 节` |
| `SlowdownSourceRowId` | `FName` | 腐坏减缓的**来源行 ID**（`SLOWDOWN-*` 行）。**空 = 无减缓** ⇒ 无仓储路径照常可跑；**非空而倍率缺行 → `SEQ-BOOT` 断言并报 ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232`**，禁止按"倍率 = 1"续跑。**本层不存倍率值** | `MOD-BLD`（落成／升级／拆除时同步） | `API-ITEM-018`（投绑定）、`API-FOOD-013`（合成 span） | **Y** | ↑ `INT-SPOILAGE-MODEL` ③ · ✅已解除〔`ADR-0028`〕`OPEN-0231` `OPEN-0232` |

### 2.6 RUN-FOOD-MONOTONY  `FAnjiaoFoodMonotony`  [契约已定]

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Entries` | `TMap<FName, TYP-MONOTONY-ENTRY>` | 键 = 食谱行 ID。**只有吃过的料理才有条目**（没吃过 = 计数为零，不需要占位）；条目**永不因归零而删除**——归零只是 `ConsecutiveCount` 写回初值，删条目会让"是否吃过"与"计数"混成一件事 | `MOD-FOOD`（`API-FOOD-010`） | `API-FOOD-007`（纯函数）、`MOD-UI` | **Y** | ↑ `需/22-food 第 1.4 节` |

#### TYP-MONOTONY-ENTRY  `FAnjiaoMonotonyEntry`
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `RecipeRowId` | `FName` | 与键同值，**冗余存一份**：`TMap` 序列化后遍历顺序不保证，载荷与事件需要自带身份（同 `66` 的 `TYP-ITEM-ENTRY.RowId` 手法） | `MOD-FOOD` | `EVT-FOOD-004` 载荷 | **Y** | ↑ `需/22-food 第 1.4 节` |
| `LastIngestSimSeconds` | `int64` | 上次食用的**绝对模拟秒**。窗口判定 = `now − 本字段` 与 `MONOTONY-*` 行的窗口值比较（**窗口值经 `API-WRL-007` 换算，单位读法见 `ADR-S-0014` D-1**） | `MOD-FOOD` | `API-FOOD-007` | **Y** | ↑ `ADR-S-0008` D-3 |
| `ConsecutiveCount` | `int32` | 连续食用次数。**系数与档一律派生**（查 `MONOTONY-*` 行），不落盘；**不计入项**（纯调味料／饮用水／生食浆果野果）由 `MONOTONY-*` 的 FLAG 行表达，**不是代码分支** | `MOD-FOOD` | `API-FOOD-007`、`MOD-UI` | **Y** | ↑ `需/22-food 第 1.4 节` |

### 2.7 查询值与事件载荷（**一律不落盘**）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-CRAFT-SCAN` | 扫描结果 | 逐食谱 `(FName 行 ID, TYP-CRAFT-HIGHLIGHT 档, TArray<FName> 缺项)` | `API-FOOD-001` | `MOD-UI`（B14） |
| `TYP-CRAFT-QUOTE` | 制作报价 | `TArray<TYP-ITEM-AMOUNT> 逐料`、`TArray<TYP-INGREDIENT-USED> 扣料来源计划`、`int64 节拍时长`、`TYP-MEAL-VALUE 预计读数` | `API-FOOD-002` | `MOD-UI`、`API-FOOD-003` |
| `TYP-INGREDIENT-USED` | 扣料计划的一项 | `FName 容器行 ID`、`int64 物品实例号`、`int32 数量` | `API-FOOD-002` | `API-FOOD-003`（只执行不重排） |
| `TYP-CRAFT-COMMIT-REPORT` / `TYP-CRAFT-CANCEL-REPORT` / `TYP-CRAFT-COLLECT-REPORT` | 三条写入口的回报（**与事件载荷 `TYP-CRAFT-COLLECTED` 刻意不同名**，避免 grep 与 C++ 类型名互相误命中） | 设施实例号、槽序、实际扣除／退还清单、成品实例号清单、`bool 是否焦糊` | `API-FOOD-003`/`004`/`005` | `MOD-UI`、`SEQ-CRAFT` |
| `TYP-MEAL-VALUE` | 一餐的求值结果 | `int32 饥饿恢复`、`int32 理智修正`、`TYP-MONOTONY 单调读数`、`TArray<FName> 增益请求行 ID 清单`（**空集合法**；增益位面的载荷形状归 B11，本批只出行 ID） | `API-FOOD-006`（纯函数） | `API-FOOD-010`、`MOD-UI` |
| `TYP-MONOTONY` | 单调读数 | `int32 连续次数`、千分比系数、`TYP-MONOTONY-TIER` 档 | `API-FOOD-007`（纯函数） | `TYP-MEAL-VALUE`、`MOD-UI` |
| `TYP-PREPROCESS-READINESS` | 预处理就绪度 | 逐对象 `(int64 实例号, TYP-PREPROCESS-KIND, bool 已做, int64 到期绝对秒)` | `API-FOOD-008` | `API-FOOD-002`、`MOD-UI` |
| `TYP-INGEST-QUOTE` / `TYP-INGEST-OUTCOME` / `TYP-INGEST-INTERRUPT` | 进食三口 | `TYP-INGEST-SIZE`、动作时长、六件事的逐项回报（消耗／饥饿／理智／风险骰 `TYP-DICE-RESULT`／毒素伤害／撑胀贡献项）、打断的损失与理智修正 | `API-FOOD-009`/`010`/`011` | `MOD-UI`、B10 动作锁定 |
| `TYP-SATIETY-READOUT` | 饱腹读数 | 当前饥饿值（转交 `MOD-CHR` 的读数）、`TYP-INGEST-SIZE` 建议档、`bool 是否撑胀`（派生） | `API-FOOD-012` | `MOD-UI` |
| `TYP-SPOILAGE-SETTLE` / `TYP-FRESHNESS-READOUT` | 腐坏结算与鲜度 | `TYP-FOOD-LAYER` 层、千分比剩余比例、`int64 截止绝对秒`、`bool 是否剧毒`（派生） | `API-FOOD-013`/`014` | `JOB-EXPIRY-TICK`、`API-FOOD-DAILY`、`MOD-UI` |
| `TYP-DAILY-OUTCOME` | S2 回报 | 补算项数、未完成项数、`bool 库存只减不增` 断言结果 | `API-FOOD-DAILY` | `SEQ-DAILY-TICK` S8 |
| `TYP-HUNGER-BAND-EFFECTS` / `TYP-METABOLISM-PARAMS` | 档效果与日代谢参数 | 三类贡献项（体力恢复千分比 / `TYP-SANITY-CONTRIBUTION` / 环位闸门位）；四参数（基础量 / 昼夜分账比 / 长休倍率 / 单日封顶） | `API-FOOD-015`/`016` | `API-CHR-009`/`010`、`API-CHR-DAILY`、`MOD-MGC`（B11） |
| `TYP-PLACE-CHECK` / `TYP-BUILD-QUOTE` | 占地与建造报价 | 冲突格键清单、`bool 可放`；材料清单、工时、体力与饥饿消耗、`bool 可分段` | `API-BLD-*`（`36`） | `MOD-UI`、`SEQ-*` |
| `TYP-FACILITY-READOUT` / `TYP-PRODUCTION-READOUT` | 设施与产能读数 | 状态档（派生）、`Tier`、损耗层 L3 逐维度读数、槽占用、L2 槽余量（派生） | `API-BLD-*` | `MOD-UI`、S3、S6 |
| `TYP-SLOWDOWN-READOUT` / `TYP-STORAGE-READOUT` | 仓储读数 | 减缓来源行 ID、宿主容器行清单、扣料族序（**倍率值 ⛔ 不落本载荷**） | `API-BLD-*` | `API-ITEM-018`、`API-FOOD-013` |
| `TYP-RECOVERY-OUTCOME` / `TYP-MEDICAL-READOUT` | 弹药回收与医疗防疫产能 | 回收产出清单（行值 ⛔`OPEN-0008`）；逐件设施的**只读产能读数**（✅已解除〔`ADR-0028`〕`OPEN-0233`：效果侧零字段） | `API-BLD-*` | `MOD-ITEM`、`MOD-UI` |
| `TYP-BLD-DAILY-OUTCOME` / `TYP-ASSESS-OUTCOME` | S3 与 S6 回报 | 补算项数、L3 推进维度数、未完成项数；F 档判定输入面（**结论归 `MOD-ECON`，B12**） | `API-BLD-DAILY`/`API-BLD-DAILY-ASSESS` | `SEQ-DAILY-TICK` S8 |
| `TYP-CRAFT-COLLECTED` / `TYP-FOOD-SPOILED` / `TYP-MEAL-INGESTED` / `TYP-MONOTONY-CHANGED` | 四条食物侧事件载荷 | 见 `39` 第 3 节（**只带身份 + 数值 + 绝对时刻，不带结算结果**） | `MOD-FOOD` | 订阅方见 `39` 第 3 节 |
| `TYP-FACILITY-STATE-CHANGED` / `TYP-BUILD-FINISHED` / `TYP-PRODUCTION-COMPLETED` / `TYP-FACILITY-WEAR-CHANGED` | 四条设施侧事件载荷 | 见 `36` 第 3 节（**只发跨档沿与落成／产出事实**，不带"该怎么反应"） | `MOD-BLD` | 订阅方见 `36` 第 3 节 |

## 3. `DT_FacilityCfg` / `DT_FoodCfg`（RowStruct 形状本批定，**值一律留空**）

- RowStruct：`FAnjiaoFacilityCfgRow`／`FAnjiaoFoodCfgRow`；行 ID 命名 `FAC-<Kind>-<域>-<档>`／`FOOD-<Kind>-<域>-<档>`（同 `DT_ItemCfg`／`DT_CombatCfg` 手法）；审计列 `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）。
- **全部行组只定"列与行 ID 形状"**，值由内容批次落表（⛔`OPEN-0008`）；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1）。

| 表 | 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|---|
| `DT_FacilityCfg` | `SCAN-*` | `API-FOOD-001` | 扫描半径、三档高亮的缺项数边界、逐设施菜系过滤 | `[契约已定]` 形状 |
| | `BUILD-*` / `UPGRADE-*` / `DEMOLISH-*` | `API-BLD-*` | 工时四档、材料与体力／饥饿消耗、分段阈值、拆除／清理／降级三组回收率、"升级不吃递增项"的 FLAG | `[契约已定]` 形状 |
| | `PRODUCTION-*` | `API-BLD-*` | 周期时长（游戏内刻度）、投入产出清单、并行槽数 | `[契约已定]` 形状 |
| | `WEAR-L3-*` | `MOD-BLD` / S3 | **触发标签列**（取值域 = `TYP-WEAR-TRIGGER` 四成员，`61-enums` 第 2.8 节）、每步量、档边界、周期长度（仅 `PER_PERIOD_DAY` 用）（`ADR-S-0014` D-3） | `[契约已定]` 形状 |
| | `STORAGE-ORDER-*` | `API-FOOD-002` | 扣料的容器族序（"最近"由格键现算，不入表） | `[契约已定]` 形状 |
| | `ASSESS-*` | `API-BLD-DAILY-ASSESS` | F 档双因子边界、住所品质输入 | `[契约已定]` 形状 |
| | ⛔ `SLOWDOWN-*` | `API-BLD-*` → `API-FOOD-013` | 减缓倍率与**作用轴** | ✅已解除〔`ADR-0028`〕`OPEN-0231`/`OPEN-0232`，**空列** |
| | ⛔ `MEDICAL-*` | `API-BLD-*`（只读产能） | 蒸汽房／隔离棚／焚化炉／剥皮架的**防疫效果** | ✅已解除〔`ADR-0028`〕`OPEN-0233`，**空列** |
| | ⛔ `RECOVERY-*` | `API-BLD-017` | 弹药回收率（**叠加上限不在此表**，归 `DT_ItemCfg` 的 `PROJ-CAP-*`，⛔`OPEN-0026`） | ⛔`OPEN-0008`，**空列**（↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，只等行值） |
| `DT_FoodCfg` | `SPOIL-BAND-*` / `SPOIL-EXCEPT-*` | `API-FOOD-013`/`014` | 三层档边界；冷冻例外 FLAG、罐装例外的保质期倍率与额外倍率、不可腐坏清单 FLAG | `[契约已定]` 形状 |
| | `MONOTONY-*` | `API-FOOD-007` | 窗口值（游戏内刻度）、五档系数、下限、**不计入项 FLAG** | `[契约已定]` 形状 |
| | `BURNT-*` / `MEAL-CAP-*` / `SATIETY-*` | `API-FOOD-005`/`006`/`012` | 焦糊宽限与修正、单道封顶、三档进食阈值 | `[契约已定]` 形状 |
| | `PREPROC-*` / `FLAVOR-*` | `API-FOOD-008`/`006` | 七项预处理的设施／时长／对象／未做后果；六风味标签 | `[契约已定]` 形状 |
| | `RISK-*` / `INGEST-*` / `INGEST-INTERRUPT-*` | `API-FOOD-009`/`010`/`011` | 六档生食风险概率、饮水风险、净水产物 FLAG；三档动作时长；打断的损失与理智修正 | `[契约已定]` 形状（✅已解除〔`ADR-0028`〕`OPEN-0233` 只卡**患病后果**，掷骰与毒素分支不受影响） |
| | `HUNGER-EFFECT-*` / `METAB-*` | `API-FOOD-015`/`016` | 饥饿档的三类效果；日代谢四参数（基础量／昼夜分账比／长休倍率／单日封顶） | `[契约已定]` 形状（取整口径 ✅已解除〔`ADR-0028`〕`OPEN-0223`，只在 `MOD-CHR` 一处落） |

## 4. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线三条：**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232` 填减缓倍率或择作用轴**、**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0233` 加任何疾病／防疫效果字段**、**不得给 ⛔`OPEN-0008` 提前落任何行值（含 `RECOVERY-*` 的回收率）**。
- 把派生量塞进任一 `RUN-*`：`StateBand`／`Progress`／`RemainingSeconds`／`FreshnessBand`／`RemainingRatio`／`MonotonyFactor`／`MonotonyTier`／`MealValue`／`SatietyBand`／`IsBurnt`／`IsToxic`／`FuelRemaining`／`FacilityCount`／`AssessResult`（grep 到即违例）。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标／格键当设施身份；用 `FString` 传档位、维度、驱动类或原因。
- 给**损耗层 L2** 建任何 next-due 或余量字段（`ADR-S-0014` D-3）；把**损耗层 L3** 与装备耐久共用 HP、公式、档位枚举或状态机（↑ `ADR-0006`、`ADR-S-0011` D-3）。
- 裸写 `L1`／`L2`／`L3`（记号冲突，见文首 ⚠）；把**升级线号**当损耗层号引用。
- 在本文件写规则与数值（归 `36`／`39`）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/26`、`20-MODULE/27` 第 4 节）、写状态迁移守卫（归 `40-STATE/44`）、写步序（归 `50-SEQ/53`、`50-SEQ/55`）。
- 让 `MOD-FOOD` 写 `RUN-FACILITY-*` 任一字段，或让 `MOD-BLD` 写 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY`（writer 唯一，`ARC-OWNERSHIP` D-5）。
