# 数据模型：结构体与运行时状态：物品实例 / 容器与穿戴面 / 到期绑定 / 装束预设 / 物品配置表

<!--HEAD id="RUN-ITEM-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-WEIGHT-CAP INT-STACK INT-SLOT INT-INVENTORY INT-DURA-MODEL INT-QUALITY-TIER INT-RARITY-LADDER INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT INT-PROJECTILE INT-SAVE INT-GAME-DAY INT-DAMAGE-TYPE FORM-STACK-01 INV-02 INV-07 可运行必需"
  req_src="需/40-INTERFACE.md 第四节 需/20-SYSTEM/24-equip-item.md 第 1 节 第 3 节 第 5 节 第 7 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="TYP-* RUN-*" consumes="MOD-ITEM MOD-CHR MOD-CHT MOD-FOOD MOD-SAV MOD-BLD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/34-container-item.md 20-MODULE/29-equip-item.md 40-STATE/42-encumbrance.md 40-STATE/47-equip-dura.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/67-structs-facility.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md"
  blocks="OPEN-0010 OPEN-0026 OPEN-0066 OPEN-0133"
-->

> 状态：`[设计中]`（2026-11-10 · B5）。本文件是 `62-structs.md`／`65-structs-combat.md` 的**同族第三分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物；`68` = 生态（B9）、`69` 经济势力起逐批立）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与 `62`／`65` 同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`；② 引用逻辑实体与内容行只用 `FName` 行 ID（`ARC-OWNERSHIP` D-3）；③ **派生量不落盘**（`ADR-S-0011` D-7）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。

## 1. 清单（B5）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-ITEM-INSTANCE` / `TYP-ITEM-ENTRY` | `USTRUCT` + 容器（World 级） | 第 2.1 节 | **Y** | `MOD-ITEM`（耐久侧唯一 `API-ITEM-011`） | `[契约已定]`（`ToolUseCount` 的值 ✅已解除〔`ADR-0028`〕`OPEN-0230`） |
| `RUN-INVENTORY` / `TYP-INVENTORY-SLOT` | `USTRUCT` + 容器 | 第 2.2 节 | **Y** | `MOD-ITEM`（`API-ITEM-001`~`003`） | `[契约已定]`（容积字段**零个**，⛔`OPEN-0133`） |
| `RUN-EQUIPPED` | `USTRUCT`（十三槽映射） | 第 2.3 节 | **Y** | `MOD-ITEM`（`API-ITEM-007`/`008`） | `[契约已定]` |
| `RUN-SPOILAGE` / `TYP-SPOILAGE-BINDING` | `USTRUCT` + 容器 | 第 2.4 节 | **Y** | `MOD-ITEM`（`API-ITEM-018`） | `[契约已定]`（**减缓倍率值 ✅已解除〔`ADR-0028`〕`OPEN-0232`、作用轴 ✅已解除〔`ADR-0028`〕`OPEN-0231`** ⇒ 本节点只存来源行 ID；设施侧来源行由 B8 的 `API-BLD-015` 给，环境判定 ✅已解除〔`ADR-0028`〕`OPEN-0229` 归 B9） |
| `RUN-ITEM-PRESET` / `TYP-PRESET-ENTRY` | `USTRUCT` + 容器 | 第 2.5 节 | **Y**（玩家输入，非派生） | `MOD-ITEM`（`API-ITEM-019`） | `[契约已定]` |
| 查询值与事件载荷（十条读数 + 五条载荷） | `USTRUCT`（临时） | 第 2.6 节 | **N** | `MOD-ITEM` 派生／管线内部 | `[契约已定]`（CW/WP 读数的消费侧 ✅已解除〔`ADR-0028`〕`OPEN-0229`） |
| `DT_ItemCfg` | DataTable RowStruct | 第 4 节 | N（随包静态） | 内容表管线 B6 + `MOD-ITEM` 读 | `[契约已定]`（形状）；`CW-*`／`WP-*`／`TOOL-WEAR-*`／`MITIG-*` 四组 ⛔ 不准填值 |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-ITEM-INSTANCE  `FAnjiaoItemInstances`  [契约已定]
> **逐件身份的唯一事实源。** 需求层已定"装备按行 ID + 实例属性、品质与耐久逐件存"（↑ `需/11-world 第 6.2.1 节`），本节定的只是工程形状（`ADR-S-0011` D-7）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Instances` | `TArray<TYP-ITEM-ENTRY>` | 逐件一条；**损毁件不删**（↑ `需/24-equip-item 第 3.3 节`「损毁不等于消失」） | `MOD-ITEM`（增删经 `API-ITEM-001`~`003`，耐久经 `011`） | 全体经 `API-ITEM-*` 读数 | **Y** | ↑ `INT-INVENTORY` `INT-DURA-MODEL` |
| `NextInstanceId` | `int64` | World 级单调发号器；**必须落盘**——不落则读档后新件撞号。读档时**逐字恢复**，`MOD-SAV` **禁止**用"当前实例数 + 1"重算（重算会复用旧号 ⇒ 串腐坏、串耐久、串预设，`GWT-OWN-04` 破） | `MOD-ITEM`（发号时进位）／`MOD-SAV`（读档逐字回填，不重算） | 同上 | **Y** | `ADR-S-0011` D-7 · `10-ARCH/15` D-10 |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-ITEM-ENTRY  `FAnjiaoItemEntry`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `InstanceId` | `int64` | 唯一身份。**不是数组下标**——下标读档即变，逐件品质与耐久当场串件 | `MOD-ITEM` | 背包／穿戴／到期三面按它寻址 | **Y** | `ADR-S-0011` D-7（**接管** `65` 第 2.6 节原留给 B10/B13 的指针） |
| `RowId` | `FName` | 内容行 ID（业务表行，列名 ↑ `需/30-DATA/30-SCHEMA.md`，本层不改名） | 同上 | 全体 | **Y** | ↑ `ARC-OWNERSHIP` D-3 |
| `Quantity` | `int32` | 件数（堆叠计数）；**有品质或耐久的类别恒为 1**（逐件不合并） | `MOD-ITEM` | `MOD-UI`、`MOD-FOOD` | **Y** | ↑ `INT-STACK` · ↑ `需/11-world 第 6.2.1 节` |
| `Quality` | `TYP-QUALITY` | 四档（成员见 `61-enums` 第 2.5 节）；无品质类别填该内容行的常量档 | 同上 | 耐久上限式、堆叠键、定价（B12） | **Y** | ↑ `INT-QUALITY-TIER` |
| `CurrentDura` | `int32` | 百分比轴当前值；**上限不落盘**（= 类别基准 × 材质系数 × 品质系数 × 维修衰减，四项全现算） | **唯一** `API-ITEM-011` | `SM-EQUIP-DURA`、`MOD-UI` | **Y** | ↑ `INT-DURA-MODEL` · `INV-02` 同型手法 |
| `RepairCount` | `int32` | 已维修次数；上限衰减档由它查 `REPAIR-*` 行得出（**只落"修过几次"**，`ADR-S-0011` D-4） | `API-ITEM-014` 求值／B8 执行侧回写 | 耐久上限式 | **Y** | ↑ `需/24-equip-item 第 3.4.1 节` |
| `ToolUseCount` | `int32` | 次数轴计数（双轴中的第二条）。⛔**`OPEN-0230`**：规则与"每 N 次"的值无定义体 ⇒ 本批**只留字段**，缺 `TOOL-WEAR-*` 行即 `SEQ-BOOT` 断言报号，**不猜 N** | `API-ITEM-011`（原因 `TOOL_USE`） | `MOD-UI`（双轴分别显示） | **Y**（形状）· 值 ⛔ | ✅已解除〔`ADR-0028`〕`OPEN-0230` |
| `MaintNextDueSimSeconds` | `int64` | 保养到期绝对模拟秒；`-1` = 无绑定（本层表示选择 `[技术值]`，**不用 0**——0 是合法时刻） | `API-ITEM-015` | `JOB-EXPIRY-TICK` 回调 | **Y** | ↑ `需/24-equip-item 第 3.4.2 节` |
| `CoatingNextDueSimSeconds` | `int64` | 涂层／毒／油的生效期到期绝对模拟秒；`-1` = 无绑定（同上 `[技术值]`） | `API-ITEM-016` | 同上 | **Y** | ↑ `需/24-equip-item 第 7.1 节` |

- **不存**（全在现算侧，`ADR-S-0011` D-7）：耐久上限与耐久档、重量合计与负重档、CW／WP／SC 合计、AC 与属性合算、移速比率、维修成本、堆叠键、**稀有度**（表行常量，↑ `需/24-equip-item 第 1.7 节`「固定标签，不随机」）、**材质档**（同上，表行常量）、增益位内容（归 B11 `RUN-BUFF-SLOTS`）、任何体积轨字段（⛔`OPEN-0133`）。
- 收益：改档边界、改损耗量、改维修系数、改叠加上限**全部只改表**，不产生存档迁移（`INV-07`）；迁移面只剩"实例新增字段"。

### 2.2 RUN-INVENTORY  `FAnjiaoInventory`  [契约已定]
> 容器面 = **"哪个容器装着哪些实例号"**，不含任何容积与重量结论。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Slots` | `TArray<TYP-INVENTORY-SLOT>` | 逐容器一条（随身背包、腰带挂载、世界箱柜、仓储） | `MOD-ITEM`（`API-ITEM-001`~`003`） | `MOD-UI`、`MOD-SAV`、`MOD-BLD`（仓储减缓） | **Y** | ↑ `INT-INVENTORY` · ↑ `需/21-building 第 4.4 节` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-INVENTORY-SLOT  `FAnjiaoInventorySlot`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ContainerRowId` | `FName` | 容器内容行 ID（背包／腰带／箱柜／仓储设施行） | `MOD-ITEM` | 同上 | **Y** | ↑ `需/24-equip-item 第 1.5 节`（腰带扩容、背包扩容） |
| `InstanceIds` | `TArray<int64>` | 该容器内的实例号；**判定一律按升序**，列表顺序不参与任何结算 | 同上 | 同上 | **Y** | `ADR-S-0011` 复判触发 8 |
| `CellKey` | `TYP-CELL-KEY` | 世界容器的空间定位（复用 `62` 第 2.4 节）；随身容器 = 两轴均为哨兵值 | `MOD-WRL`（放置）／`MOD-ITEM`（随身） | `MOD-BLD`、`MOD-UI` | **Y** | ↑ `INT-FOOTPRINT` |

- **零容积字段**：⛔`OPEN-0133`（体积轨）未裁 ⇒ "剩余容积""每容器几格"一律**不建字段**，`TYP-VOLUME-TRACK` 恒 `NOT_IMPLEMENTED`（`ADR-S-0011` D-1 明令）。关闭后**只加列**，签名与调用方不动。
- ⛔`OPEN-0010`（"格"字三义）在本层的消歧落点：`StackSlot`（堆叠位，本模块）↔ `TYP-CELL-KEY`（空间格，B2 已定）↔ 容器容积（**首版无字段**）。三个名字**不得互借**；`91-GLOSSARY` 须同批改词条。

### 2.3 RUN-EQUIPPED  `FAnjiaoEquipped`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SlotMap` | `TMap<TYP-SLOT, int64>` | 十三槽 → 实例号。**空槽 = 键缺席**（不填 `0` 或 `-1`，那会被读成"有一件无实例的装备"） | `MOD-ITEM`（`API-ITEM-007`/`008`） | `API-CHR-013`、`API-CHT-004`、`MOD-UI` | **Y** | ↑ `INT-SLOT` · ↑ `需/24-equip-item 第 1.1 节` |
| `ActivePresetIndex` | `int32` | 当前提示用预设序（三套之一）；**只提示不自动换** | `MOD-ITEM`（`API-ITEM-019`） | `MOD-UI` | **Y** | ↑ `需/24-equip-item 第 5.3 节` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

- **结构性校验结果不落盘**（同槽不叠穿、双手武器占两槽、双持需轻量、盾只进副手、远程独立、戒指双槽不可同件两副本）：它是"这张表能不能这么填"的判定，每次由 `API-ITEM-006` 现算（`ADR-S-0011` D-6）。
- 穿戴前置不足的后果**不在本结构表达**：它是一组贡献项 + 标记位（`API-ITEM-013` 产出），数值走 `PREREQ-*` 行，判定与呈现归 B10／B14。

### 2.4 RUN-SPOILAGE  `FAnjiaoSpoilageBindings`  [契约已定]
> 腐坏／锈蚀／冻裂／久置**四类共用一条到期队列**（`ADR-S-0011` D-5，备选 E 已否决"各开 `JOB-*`"）；本结构是队列项的**实例级明细面**。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Bindings` | `TArray<TYP-SPOILAGE-BINDING>` | 逐实例至多一条有效绑定（同实例再投即取代） | `MOD-ITEM`（`API-ITEM-018`） | `JOB-EXPIRY-TICK` 回调分派 | **Y** | ↑ `INT-SPOILAGE-MODEL` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-SPOILAGE-BINDING  `FAnjiaoSpoilageBinding`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `InstanceId` | `int64` | 哪一件 | `MOD-ITEM` | 结算方 | **Y** | ↑ `需/11-world 第 6.2.1 节` |
| `RowId` | `FName` | 内容行。**生皮会坏、鞣革不坏 = 表行差异，不是代码分支** | 同上 | 同上 | **Y** | ↑ `INT-SPOILAGE-MODEL` |
| `DeadlineSimSeconds` | `int64` | 绝对截止时刻（**不是剩余量**）；与队列项同值 | 同上（经 `API-WRL-007` 换算） | `JOB-EXPIRY-TICK` | **Y** | ↑ `INT-GAME-DAY` · `ADR-S-0008` D-5 |
| `SlowdownSourceRowId` | `FName` | 减缓倍率的**来源行 ID**（冰窖／防腐地窖／烘干）。**空 = 无减缓** ⇒ 无仓储路径照常可跑；非空而倍率缺行 → `SEQ-BOOT` 断言并报 ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232`。**倍率值与作用轴在本层零字段**（值归 `DT_FacilityCfg` 的 `SLOWDOWN-*` 行，作用轴待裁） | `MOD-ITEM`（`API-ITEM-018`，**值取自 `API-BLD-015` 的读数**；`MOD-BLD` 不写本节点，writer 唯一） | 到期结算方（`API-FOOD-013` 合成 span） | **Y**（**只存来源行 ID**） | ↑ `需/21-building 第 4.4 节` · `ADR-S-0014` D-2 |
| `CauseOnExpire` | `TYP-WEAR-CAUSE` | 到期后走哪条损耗原因（`WATER_EXPOSURE`／`COLD_EXPOSURE`／`UNMAINTAINED`，腐坏另走 `MOD-FOOD`/`MOD-ECO` 的结算） | 投递方 | `API-ITEM-011` | **Y** | `ADR-S-0011` D-5 |
| `Settler` | `FName` | 结算方模块名（食材 → `MOD-FOOD`、尸体 → `MOD-ECO`、装备时间型 → `MOD-ITEM`）；**分派标签不含规则** | 投递方 | `JOB-EXPIRY-TICK` | **Y** | ↑ `02-CONTRACT-REGISTRY` 第 34 组 |

- 与 `RUN-EXPIRY-QUEUE`（`62` 第 2.6 节）的关系：队列项在 `MOD-WRL` 侧、绑定明细在本模块侧，两侧以 `(OwnerKind, OwnerId, SeqId)` 对齐；队列项的 `OwnerId` 只承载**行 ID**（`ARC-OWNERSHIP` D-3 禁 Actor 引用），故**实例级寻址只能靠本结构**——这正是"ITEM 持数据、FOOD／ECO 结算、BLD 给减缓倍率"分工的数据前提。
- `JOB-SPOILAGE-TICK` 的号**保持改派留痕、不复活**（`ADR-S-0011` 备选 E）；本批**零新 `JOB-*`**。
- 本模块**不判环境**：锈蚀／冻裂的成立判定归 `MOD-ECO`／`MOD-WRL`；✅已解除〔`ADR-0028`〕`OPEN-0229` 的"当前 CW 需求档"合成方 **owner = B9 `MOD-ECO`**（用户 2026-11-11 指派）⇒ 字段与枚举成员保留、本批**判定不实现**，缺 `CW-*` 行即断言报号。

### 2.5 RUN-ITEM-PRESET  `FAnjiaoItemPresets`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Presets` | `TArray<TYP-PRESET-ENTRY>` | 三套（↑ `需/24-equip-item 第 5.3 节`） | `MOD-ITEM`（`API-ITEM-019`） | `MOD-UI` | **Y** | ↑ 同节 |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-PRESET-ENTRY  `FAnjiaoPresetEntry`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Name` | `FName` | 玩家输入的套名 | `MOD-ITEM` | `MOD-UI` | **Y** | ↑ 第 5.3 节 |
| `SlotRows` | `TMap<TYP-SLOT, FName>` | 十三槽 → **内容行 ID**（不是实例号） | 同上 | `MOD-UI`（缺口高亮） | **Y** | 同上 |

- 为什么存**行 ID 而非实例号**：预设表达"我想穿什么型"，不是"我穿的是哪一件"；存实例号则换一件同型武器即整套失效，与 ↑ 第 5.3 节"缺口高亮不阻止"相违。
- **落盘理由**：它是玩家输入、不是派生量 ⇒ 与"派生档不落盘"纪律不冲突（`ADR-S-0011` D-6）。套用只按 `SWAP-*` 行累加耗时，**动作锁定归 B10**。

### 2.6 查询值与事件载荷（全部派生或临时，**一律不落盘**）

| 节点 | UE 名 | 字段 | 出口 |
|---|---|---|---|
| `TYP-STACK-KEY` | `FAnjiaoStackKey` | `RowId`（`FName`）、`Quality`（`TYP-QUALITY`）、`DuraState`（`int32`，耐久档序数）——⛔`OPEN-0066` 关闭只改 `STACK-KEY-*` 的 FLAG 行（三段是否参与），**签名不动** | `API-ITEM-004` |
| `TYP-ENCUMBRANCE-READOUT` | `FAnjiaoEncumbranceReadout` | `CarriedKg`（`double`，背包 + 穿戴 + 腰带挂载逐件重量求和）、`Capacity`（`TYP-CARRY-CAPACITY`，**原样转交 `API-CHR-005` 的返回值，禁止复算**）、`Band`（`TYP-ENCUMBRANCE-BAND`） | `API-ITEM-005` → `SM-ENCUMBRANCE` |
| `TYP-DURA-READOUT` | `FAnjiaoDuraReadout` | `InstanceId`、`CurrentDura`、`MaxDura`（现算）、`Band`（`TYP-DURA-BAND`）、`ToolUseCount`（✅已解除〔`ADR-0028`〕`OPEN-0230` 期间只作显示读数、不参与任何判定） | `API-ITEM-012` → `SM-EQUIP-DURA` |
| `TYP-TRAIL-READOUT` | `FAnjiaoTrailReadout` | `ScTotal`（`int32`，全身气息合计）、`PerSlot`（逐槽明细 `FName` + `int32`）——**只读合计，不求阈值**；结算归 B9 `API-ECO-TRAIL` | `API-ITEM-009` |
| `TYP-THERMAL-READOUT` | `FAnjiaoThermalReadout` | `CwTotal`、`WpTotal`（`int32`）、`WetState`（`FName` 行 ID）、`PerSlot`——✅已解除〔`ADR-0028`〕`OPEN-0229`：失温结算 **owner = B9 `MOD-ECO`**（用户 2026-11-11 指派）⇒ 本读数**首版产出、B9 起才有合法消费方**；失温档判定与后果**一律不实现**。**第二十八批更新（需求库 `ADR-0029`）**：逐件 CW/WP 值已有业务表列（`TAB-EQUIPMENT.cw`/`wp`，`63` 第 2.7 节已派生字段）⇒ 合计自业务表列求和，**不再依赖 `DT_ItemCfg` 的 `CW-*`／`WP-*` 行给逐件值**；该两组行若仍被其他入口请求，缺行断言口径不变 | `API-ITEM-010` |
| `TYP-EQUIP-CONTRIBUTIONS` | `FAnjiaoEquipContributions` | `AcSources`（→ `API-CHR-013`）、`AbilityModifiers`（`TYP-ABILITY-MODIFIER` → `API-CHR-004`）、`Mitigations`（`TYP-MITIGATION-ENTRY`，渠道 `EQUIP` → `API-CHT-004`）、`MoveRatios`（`TYP-STACK-CONTRIBUTION`，比率型 → `API-CHT-003`）——**本模块只产出、不求和、不比阈值** | `API-ITEM-013` |
| `TYP-REPAIR-QUOTE` | `FAnjiaoRepairQuote` | `MaterialRowIds`（`TArray<FName>`）、`MaterialAmounts`（`TArray<int32>`）、`TimeSeconds`（`int32`）、`VigorCost`（`int32`）、`PostRepairMaxDura`（`int32`）——**纯函数求值归本模块，执行（锻打台／缝纫架、工时、驱动、体力节拍）归 B8** | `API-ITEM-014` |
| `TYP-SLOT-CHECK` | `FAnjiaoSlotCheck` | `bAllowed`（`bool`）、`FailReasonRowId`（`FName`，`SWAP-*`／`PREREQ-*` 行）、`OccupiedExtraSlots`（`TArray<TYP-SLOT>`，双手武器占两槽时的第二槽）——**结构性校验结果不落盘**，每次现算 | `API-ITEM-006` |
| `TYP-SWAP-QUOTE` | `FAnjiaoSwapQuote` | `Slot`、`SecondsCost`（`int32`）、`bAllowedInCombat`（`bool`）、`UnmetPrereqIds`（`TArray<FName>`） | `API-ITEM-007`/`008` |
| `TYP-PRESET-GAP` | `FAnjiaoPresetGap` | `MissingSlots`（`TArray<TYP-SLOT>`）、`AvailableInstanceIds`（`TArray<int64>`）、`TotalSwapSeconds`（`int32`）——**只提示不自动换**（↑ `需/24-equip-item 第 5.3 节`） | `API-ITEM-019` |
| `TYP-DURA-BAND-CHANGED` | `FAnjiaoDuraBandChangedEvent` | `InstanceId`、`RowId`、`PrevBand`、`NewBand`、`AtSimSeconds`（**只发跨档沿**，不发每次扣耐久） | `EVT-ITEM-001` |
| `TYP-ENCUMBRANCE-BAND-CHANGED` | `FAnjiaoEncumbranceBandChangedEvent` | `PrevBand`、`NewBand`、`CarriedKg`、`AtSimSeconds` | `EVT-ITEM-002` |
| `TYP-EQUIP-CHANGED` | `FAnjiaoEquipChangedEvent` | `Slot`、`OldInstanceId`、`NewInstanceId`、`RowId`、`AtSimSeconds` | `EVT-ITEM-003` |
| `TYP-ITEM-EXPIRED` | `FAnjiaoItemExpiredEvent` | `InstanceId`、`RowId`、`Cause`（`TYP-WEAR-CAUSE`）、`Settler`、`AtSimSeconds` | `EVT-ITEM-004` |
| `TYP-PROJECTILE-SPENT` | `FAnjiaoProjectileSpentEvent` | `InstanceId`、`RowId`、`Remaining`（`int32`）、`AtSimSeconds`——⛔`OPEN-0026`（**仅叠加上限**）只影响 `PROJ-CAP-*` 行的值；**回收产出结算归 B8 `API-BLD-017`**（回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，行值 ⛔`OPEN-0008`） | `EVT-ITEM-005` |

- 纪律同 `62` 第 2.10 节／`65` 第 2.6 节：查询值与事件载荷一律不落盘；载荷只带**身份 + 数值 + 绝对时刻**，不带"该怎么反应"。任一 `Band`／`Readout` 被塞进 `RUN-*` 即 `GWT-ITEM-03` 违例。
- `TYP-EQUIP-CONTRIBUTIONS` 是本批**唯一**把数值交出去的出口：AC、属性、抗性、移速四条全部以贡献项形态离开本模块，合算点分别是 `API-CHR-013`／`API-CHR-004`／`API-CHT-004`／`API-CHT-003`（`ADR-S-0011` D-6，备选 D 已否决"本模块自建求值"）。逐件抗性档位值仍归 B8（✅已解除〔`ADR-0028`〕`OPEN-0226`）。

### 2.7 writer 唯一性自检（第四层与 `GWT-*` 的输入）

| 字段面 | 唯一 writer | grep 判据 |
|---|---|---|
| `CurrentDura` / `ToolUseCount` | `API-ITEM-011 ApplyWear` | 全工程赋值点命中 = 1（`GWT-ITEM-02`，与 `INV-02` 的"唯一管线"同型） |
| 负重**上限** | `API-CHR-005`（B3 已交） | 本模块出现"力量 × 系数 + 扩容"字样即违例（`GWT-ITEM-01`） |
| 负重**占用与档** | `MOD-ITEM`（本批） | 上限侧与占用侧不得各算一遍（`ADR-S-0011` D-1） |
| `Instances` / `Slots` / `SlotMap` | `MOD-ITEM` | 其他模块只经 `API-ITEM-*` 读写 |
| `NextInstanceId` | `MOD-ITEM` 发号处 | 命中 = 1；**不得**由 `MOD-SAV` 在读档时重算（撞号） |
| 合算值（AC／属性／抗性／移速） | **不在本模块** | 本文件出现"求和后写回"即违例（`FORM-STACK-01` 唯一实现是 `API-CHT-003`） |

## 3. 与需求层 `INT-SAVE` 的物品面对账（↑ `需/11-world 第 6.2.1 节`）

| 需求层存档字段 | 本层如何满足 | 是否落盘 |
|---|---|---|
| "背包物品清单与数量" | `RUN-INVENTORY.Slots` → `InstanceIds` + `RUN-ITEM-INSTANCE.Instances[].Quantity` | Y |
| "装备：按行 ID + 实例属性、**品质与耐久逐件存**" | `TYP-ITEM-ENTRY` 的 `RowId`／`Quality`／`CurrentDura`／`RepairCount`（逐件，不合并） | Y |
| "已穿戴槽位" | `RUN-EQUIPPED.SlotMap`（十三槽 → 实例号） | Y |
| "食物腐坏进度" | `RUN-SPOILAGE.Bindings`（绝对截止模拟秒）+ `62` 第 2.6 节的 `RUN-EXPIRY-QUEUE` | Y（两处＝面 `SEC-SPOILAGE` 与 `SEC-EXPIRY`，**B7 已登记进 `10-ARCH/15` 第 2.1 节面清单**） |
| 装束预设（↑ `需/24-equip-item 第 5.3 节`，需求层存档格未细分） | `RUN-ITEM-PRESET`（玩家输入，非派生） | Y（面 `SEC-PRESET`） |
| 迁移（↑ `INV-07`） | **全局唯一版本键 = `RUN-SAVE-HEADER.schema_version`**；五个 `RUN-*` 各带的 `SchemaVersion` 只是它的**冗余校验副本**（不参与迁移分派，`ADR-S-0013` D-1）。改档边界／系数／上限**不产生迁移**；只有实例字段增删才迁移（`ADR-S-0013` D-3） | Y |

## 4. `DT_ItemCfg` RowStruct（形状本批定；数值由内容批次落表，`CW-*`／`WP-*`／`TOOL-WEAR-*`／`MITIG-*` 四组 ⛔ 零值 —— `ARC-DATAPIPELINE` D-2）

| 字段 | UE 类型 | 语义 | 状态 |
|---|---|---|---|
| `Id` | `FName` | 行 ID，命名规则 `ITM-<Kind 简名>-<域>-<档>`（例：`ITM-BAND-ENCUMBRANCE-OVERLOADED`、`ITM-BAND-DURA-FAILING`、`ITM-WEAR-HIT-DEALT`、`ITM-FLAG-STACK-USE-QUALITY`、`ITM-CAP-PROJ-STACK`）——`40-STATE/42`、`40-STATE/47` 的守卫与 `API-ITEM-*` 的启动断言都用它，**改名即断链** | `[契约已定]` |
| `Kind` | `TYP-CFG-KIND`（复用 `62` 第 2.11 节的枚举） | `BAND_EDGE`／`PERIOD`／`RATE`／`MULT`／`FLAG`／`CAP` | `[契约已定]` |
| `Subject` | `FName` | 该行属于哪个域（`ENC`／`WEAR`／`DURA-BAND`／`REPAIR`／`MAINT`／`STACK`／`PROJ-CAP`／`SWAP`／`SC`／`CW`／`WP`／`TOOL-WEAR`／`PREREQ`）或哪个内容行 | `[契约已定]` |
| `Cause` | `TYP-WEAR-CAUSE` | 仅 `WEAR-*`／`TOOL-WEAR-*` 行用：损耗原因（十一 + 一成员，见 `61-enums` 第 2.5 节） | `[契约已定]` |
| `DamageType` | `TYP-DAMAGE-TYPE` | 仅 `WEAR-TYPED-HIT` 行用：**复用 B4 的十三成员**查材质 × 类型抗性倍率，不建第二套类型枚举 | `[契约已定]`（↑ `需/24-equip-item 第 3.2.1 节`） |
| `Band` | `FName` | `BAND_EDGE` 行对应的档成员名（`TYP-ENCUMBRANCE-BAND` 或 `TYP-DURA-BAND`，两台派生机共用一列） | `[契约已定]` |
| `Numer` / `Denum` | `int32` | 定点分子与分母（倍率、系数、千分比）——**耐久上限四因子、维修三系数、损耗量、叠加上限全走这两列** | `[契约已定]`（形状）；`MITIG-*` 组 ✅已解除〔`ADR-0028`〕`OPEN-0226` |
| `Lower` / `Upper` | `int32` | 仅 `BAND_EDGE` 用（区间开闭写在列名旁注，语义 ↑ 需求层档位表） | `[契约已定]`（形状） |
| `Seconds` | `int32` | 仅 `SWAP-*`／`MAINT-*`／`PERIOD` 行用：耗时或周期（**绝对模拟秒口径 ↑ `INT-GAME-DAY`**） | `[契约已定]`（形状） |
| `Flag` | `bool` | 仅 `FLAG` 用（例：堆叠键是否含品质段、是否含耐久段；"战斗内是否允许换装"） | `[契约已定]`（形状）；`STACK-KEY-*` 组 ⛔`OPEN-0066` |
| `RoundingMode` | `TYP-ROUNDING-MODE`（复用 `62`） | 求值舍入口径（维修体力"同制作三成向上取整"即一行 `CEIL`） | `[契约已定]`（形状）；✅已解除〔`ADR-0028`〕`OPEN-0223` 只卡**体力恢复**那一行，与本表无关 |
| `SourceRef` | `FString` | 逐行写需求层出处（`需/24-equip-item 第 3.2 节` / `↑ INT-DURA-MODEL` / `↑ OPEN-0229`），使"表里为什么是这个数"可机械审计 | `[契约已定]` |

- **四组空列 = 四个接缝**：`CW-*`／`WP-*` 行（✅已解除〔`ADR-0028`〕`OPEN-0229`：`需/24-equip-item 第 2.6 节` 把 CW 列为**首版全量实装 + 验收口径第一条**；**第二十八批更新**：逐件 CW/WP 值改由业务表列 `TAB-EQUIPMENT.cw`/`wp` 供给〔需求库 `ADR-0029` v2.1 补列，`63` 第 2.7 节已派生〕，本两组行不再是逐件值的必经之路）、`TOOL-WEAR-*` 行（✅已解除〔`ADR-0028`〕`OPEN-0230`）、`MITIG-*` 行（✅已解除〔`ADR-0028`〕`OPEN-0226`，装备逐件抗性档位的数值 owner 未指派；B8 复核：本层不编来源表、首版空集，注入路径待该号关闭）、`PROJ-CAP-*` 的**值**（⛔`OPEN-0026`）。本批**一行都不填**；`SEQ-BOOT` 读到 `API-ITEM-*` 所需行缺失 → 断言失败并报号，**禁止**回退默认值。
- `OPEN-0010`（"格"字三义）与 `OPEN-0133`（体积轨）**不落本表**：前者是术语消歧（改的是 `91-GLOSSARY` 与三个符号名），后者明令**零字段零行**。
- 与 `DT_PressureCfg`／`DT_CombatCfg`／`DT_GameCalendar` 同理：本表是**本层自有技术配置**，不是需求层 `30-SCHEMA` 的八类业务表，不参与 `TAB-ASSETS` 绑定口径。业务列（重量、价格、类别基准耐久、材质系数、品质系数、稀有度权重）**一律以 `30-SCHEMA` 的列名为准**，本层不改名（需求层 `ADR-0026` 的同一条纪律）。

## 5. 本批不定义（防越界清单）

- 物品业务表的**列与数值**（重量、价格、类别基准耐久、材质与品质系数、稀有度权重、逐件 CW/WP/SC 值）：↑ `需/30-DATA/30-SCHEMA.md`（v2.1）、`需/30-DATA/40-equipment.md`（**第二十八批建成**，逐件 cw/wp/sc/material_tier/obtain 在此）、`需/36a-armor`、`需/36b-weapons`、`需/32-recipes-materials`（分册保留逐件全文权威）；呈现与落地归内容批次（派生管线见 `ARC-DATAPIPELINE` D-2），绑定归 `64`。
- **经济定价与交易**（稀有度 × 品质 → 价格）：归 B12（`69-structs-economy`），本批只把 `TYP-RARITY`／`TYP-QUALITY` 作为**表行常量**引用。
- **设施侧两层耐久**（L2 耗材税 + L3 状态衰减）：归 B8，状态机是 `SM-FACILITY-STATE`（`40-STATE/44`，保持 `[未开工]`）；两侧**不共用 HP、不共用公式、不共用状态机**（↑ `需/24-equip-item 第 3.5 节`、↑ `ADR-0006`）。
- **维修的执行侧**（锻打台／缝纫架、工时、驱动、体力扣除节拍）与**弹药回收的产出结算**：归 B8；本批只出 `TYP-REPAIR-QUOTE` 与 `EVT-ITEM-005`。
- **增益位三独立槽**（↑ `需/24-equip-item 第 7.2 节` `[已定]`）：字段面归 B11 `RUN-BUFF-SLOTS`，本批**不预留节点**（同 `65` 第 5 节对 buff 的处置）。
- **失温档判定与后果**（冻伤扣 HP、移速降、DC 12 体质豁免、HP 上限临时下调）：✅已解除〔`ADR-0028`〕`OPEN-0229`，**owner = B9 `MOD-ECO`**（用户 2026-11-11 指派）⇒ 本批**一律不实现**，只出 `TYP-THERMAL-READOUT`，结算侧在 B9 落地。其中"扣 HP"与 `OPEN-0228` 同型（无伤害类型可填），两号建议 B9 开工时同批裁决。
- **换装的动作锁定与输入门控**、**移速比率的应用点**、**投射物消耗的触发点**、**"损毁件不可攻击"的判定**：归 B10；本批只出读数与贡献项。
- **重量条／耐久条／档色／预设缺口高亮／双轴分别显示**的呈现载荷：归 B14，本批只保证读数字段齐备。
