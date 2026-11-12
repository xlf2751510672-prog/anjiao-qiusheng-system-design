# ADR-S-0015 · 生态结算口径：尸体四阶段与种群窗口全派生 / 到期队列兑现腐坏与补刷 / 生态身份不另立发号器 / SC 与刀具只消费不定义 / SEC-WORLD 一面两节点 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0015" kind="adr" status="已接受" max_lines="200"
  upstream="INT-BODY-SIZE INT-SC-TRAILEFFECT INT-ZONE-DIFFICULTY INT-SPOILAGE-MODEL INT-HOSTILITY INT-GATHER-METHOD INT-CARCASS-SPOIL INT-GAME-DAY INT-SAVE INV-04 INV-07 ADR-S-0004 ADR-S-0008 ADR-S-0009 ADR-S-0011 ADR-S-0012 ADR-S-0013 ADR-S-0014 可运行必需"
  req_src="需/20-SYSTEM/23-ecology.md 第 1.4 节 第 1.5 节 第 1.7 节 需/40-INTERFACE.md INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT 待立项清单 需/20-SYSTEM/24-equip-item.md 第 2.4 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="ADR-S-0015 RUN-WORLD-STATE RUN-ECO-POPULATION"
  consumes="MOD-ECO MOD-WRL MOD-ITEM MOD-FOOD MOD-CHR MOD-CHT MOD-SAV MOD-UI"
  load_with="00-ENTRY 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 30-CONTRACT/37-ecology-gathering.md 30-CONTRACT/34-container-item.md 30-CONTRACT/39-food-craft.md 60-DATA-MODEL/68-structs-ecology.md 60-DATA-MODEL/66-structs-container.md 95-DECISION/51-ADR/ADR-S-0008-game-clock.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md"
  blocks="OPEN-0008 OPEN-0234"
-->

**状态**：已接受（用户 2026-11-11「开 B9」＋「取消基地卫生这一概念，本作不采用卫生机制；其余全按推荐执行，尽量按简单的方式」＝授权按本层推荐推进；本 ADR 只定"生态结算的工程口径"，**不新增也不改动任何需求层数值**；基地卫生取消是**用户裁定**，按 L4 登记 `OPEN-0234`，需求库 `23-ecology 第 1.5 节` 正文的作废留痕**待授权**、本批不擅改） ｜ **日期**：2026-11-11 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

B9 要把一直 `[未开工]` 的 `MOD-ECO` 卡写实，它踩在五个已被前批锁死的口径上：`ADR-S-0008`（模拟秒唯一真源、禁实时秒、禁倒计时字段）、`ADR-S-0009`（next-due 绝对时刻 + 档位派生不落盘）、`ADR-S-0011`（到期队列复用、writer 唯一、发号器入档）、`ADR-S-0013`（新面三件套 + 迁移是纯字段操作）、`ADR-S-0014`（腐坏三层全派生、生产节拍折进到期队列、一面多节点按 writer 分册）。生态恰恰是**同时具备**"到点发生的事"（尸体腐坏／种群补刷）、"派生的档"（尸体四阶段／枯竭／可采）、"持久身份"（区块种群／采集节点）与"跨模块数据"（尸体本体在 `MOD-ITEM`、SC 合计在 `MOD-ITEM`、CW/WP 合计在 `MOD-ITEM`、结算在 `MOD-ECO`）四类特征的节点。不先定口径，`37`／`68` 两份文件会各选一套，直接造出第二真源（L1）。

另有两处需求层事实必须先摆出来：① ↑ `需/23-ecology 第 1.5 节`「理智联动」一行（基地 15 米内堆放腐坏尸体 >2 天每晚扣 1 理智）标 `[已定]`，但**用户本批裁定取消基地卫生**——本 ADR 据此**不实装该相位档**，按 L4 登记 `OPEN-0234`（否决项 D）；**尸体四阶段腐坏计时本身仍交**（它是 `INT-SPOILAGE-MODEL` ① 层 `[已定]`，独立于卫生惩罚）。② ↑ `需/40-INTERFACE.md` 待立项清单里 `INT-HOSTILITY`／`INT-GATHER-METHOD`／`INT-CARCASS-SPOIL` 三项仍 `[待立项]`（经 `OPEN-0210` 体检降级），取值域未重列 ⇒ 本层**只留接缝、不冻结枚举**（否决项 C）。

## 结论（定案）

### D-1 · 尸体四阶段、取空、污物转化、种群枯竭、采集再生**一律是派生读数**：本层零腐坏字段、零进度字段、零死亡时刻字段

- **决定**：尸体阶段 = `f(now, Deadline, span)` 的纯函数（同 `ADR-S-0014` D-2 的食材三层）。span = 尸体存在时长（by 体型，↑ `需/23-ecology 第 1.5 节` 大 4／中 3／小 2 天，走 `DT_EcoCfg` 的 `CORPSE-SPAN-*` 行经 `API-WRL-007` 换算）× `SlowdownSourceRowId` 指的减缓倍率；剩余比例 = `(Deadline − now) ÷ span`；阶段查 `CORPSE-STAGE-*` 行。**尸体本体 = `66` 的 `RUN-ITEM-INSTANCE` + `RUN-SPOILAGE` 绑定（`Settler = MOD-ECO`）**，`MOD-ECO` **零腐坏字段**、**不得写 `RUN-SPOILAGE` 任何字段**（`ARC-OWNERSHIP` D-5：writer 唯一 = `MOD-ITEM`）。时间单位读法沿用 `ADR-S-0014` D-1（"天／游戏日"经 `API-WRL-007` 换绝对模拟秒，禁实时秒）。
- **推论一 · 中间阶段沿不发事件**：待腐（第 2 天）／腐坏（第 3 天）是派生读数，需求层对它们的后果（肉类标签转污物）**全部在处理时求值**（`API-ECO-GATHER`），无订阅方需要在"变成腐坏的那一刻"被通知（同 `39` 的临期沿不发事件，L2 无孤儿的反面）。
- **推论二 · 污物转化不是阶段字段**：进入腐坏后肉类标签食材 → 污物（↑ `第 1.5 节`），是 `API-ECO-GATHER` 处理时按当前阶段现算的**读判定**，不在实例上存"已转污物"标志位。
- **推论三 · 尸体到白骨仍持久、不删实例**：同 `66` 装备"损毁不删实例"、`39` 的 `014`"它没被删"——白骨是末阶段读数，尸体实例仍在（取空判定需骨架仍在）。**跨模块删实例**（`MOD-ECO` 删 `MOD-ITEM` 的实例）违 writer 唯一，故不删（否决项 F）。
- **推论四 · 种群与采集同型手法**：枯竭只存 `DepletionEndSimSeconds`（绝对秒事实），是否枯竭 = `now < 该值`（派生）；补刷只存 `RespawnDeadlineSimSeconds`；采集节点只存 `RegenDeadlineSimSeconds`，可采 = `now ≥ 该值`。**不存累计倒计时、不存"是否枯竭/可采"标志位**（存了即第二事实源，违 `ADR-S-0008` D-5）。
- **复判触发 1**：若 UI 日后要"快腐坏／快补刷"的主动提示，则在读数侧**加一条沿事件**，**不改任何现有签名、不加任何字段**。

### D-2 · 尸体腐坏与种群补刷的"到点发生"全部由 `JOB-EXPIRY-TICK` 兑现：本批**零新 `JOB-*`、零新 `EXP-*` 类别**

- **事实**：`ADR-S-0011` D-5 已把腐坏四类到期折进统一队列；`10-ARCH/13` 第 3.1 节的 `EXP-SPOILAGE`（B5）与 `EXP-RESPAWN`（B2 预登记、B9 兑现）两类**已存在**。B8 又加了 `EXP-BUILD`／`EXP-PRODUCTION`，故该表现为**七类**。
- **决定**：尸体腐坏走 `EXP-SPOILAGE`（`Settler = MOD-ECO`）、种群补刷走 `EXP-RESPAWN`，**不发新 `JOB-*` 号、不新增 `EXP-*` 类别**。**三个腐坏结算方**（`MOD-ITEM` 持数据面 / `MOD-FOOD` ② 食材 / `MOD-ECO` ① 尸体）**共享同一条 `RUN-EXPIRY-QUEUE`**，按 `Settler` 标签分派回调。
- **`API-ECO-CARCASS` = `Settler = MOD-ECO` 的唯一结算入口**，由 `JOB-EXPIRY-TICK` 回调驱动（**镜像 `39` 的 `API-FOOD-013`**，唯一驱动方 = `JOB-EXPIRY-TICK`）；副作用只有两项：发 `EVT-ECO-001`（一次）+ 回报结算事实。**结算只经 `Settler` 回调，不经 `EVT-ITEM-004` 订阅**——`MOD-ITEM` 在回调分派后通用播报 `EVT-ITEM-004`（`34` 第 168 行原列 `MOD-ECO`/`MOD-FOOD` 为订阅方属 B5 陈旧表述，本批已校正为 `MOD-UI`/`MOD-SAV`），那是**通知**不是第二条结算路径（避免双路径，同 `GWT-FOOD-06`）。
- **刷新／枯竭对账走 S5 `API-ECO-DAILY`，不是第二条结算路径**（I-9 一周期一处结算）：它只做①对账补算（未结算的 `EXP-RESPAWN`/`EXP-SPOILAGE` 项**经同一入口**补算）②植物再生节点推进③枯竭窗口归零与恢复④回报"N 项未完成"给 S8。补刷产出本身发生在 `EXP-RESPAWN` 回调里。
- **掠食者拖拽**（↑ `第 1.5 节` 野外 >6 小时 +25 米内 Ⅲ 级掠食者 40% 拖走）：概率掷骰经 `API-CHT-DIE`（`INV-01`，值 ⛔`OPEN-0008`），拖走后尸体实例的位置改写与血迹追踪属**表现层／B13**，本批只交"是否被拖走"的判定形状。
- **复判触发 2**：若玩测发现一帧内到期项过多（一次快进 30 日 × 数十区块），处置顺序按 `ADR-S-0004` D-5：**先分摊、再降频、最后才允许改结构**；禁止异步／跨帧。

### D-3 · 生态身份：尸体复用 `MOD-ITEM` 发号器、种群是计数、采集节点以格键为身份；`MOD-ECO` **不另立发号器、不 `SpawnActor`**

- **不另立发号器**：尸体 = 物品实例，复用 `ADR-S-0011` D-7 的 `MOD-ITEM.NextInstanceId`；种群是 `int32` 计数、采集节点以 `TYP-CELL-KEY`（格键）为身份、区块以 `TYP-CHUNK-KEY` 为键——**三者都不是需要单调发号的实例身份**，故 `RUN-WORLD-STATE`／`RUN-ECO-POPULATION` **零 `Next*Id` 字段**（与 `67` 设施另立发号器的情形相反：设施是逐件持久实体，种群是聚合计数）。
- **Actor 只在表现层**：生物 Actor 的生成／销毁归表现层（`AnjiaoPresentation`／`AnjiaoGame`），按"区块键 + 物种行 ID ↔ Actor"的非持久化映射工作；`AnjiaoSim` 内 grep `SpawnActor` = 0（`ARC-OWNERSHIP` D-3）。读档先按行 ID + 计数重建 `RUN-*`，再由表现层补生成。
- **区块键边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`**：`TYP-CHUNK-KEY` = 格坐标 ÷ 每边格数（`62` 第 2.4 节），边长唯一来源 `CAL-SPACE-CHUNK.CellsPerEdge`，需求层未定 ⇒ 种群"按区块管理"的**分母待回填**，形状可定、密度不可算。
- **复判触发 3**：✅已解除〔`ADR-0028`〕`OPEN-0221` 关闭 ⇒ 只填 `CAL-SPACE-CHUNK.CellsPerEdge`，`TYP-CHUNK-KEY` 形状与 `API-ECO-*` 签名**一字不动**。

### D-4 · SC 索敌、刀具品质档、CW/WP **只消费不定义**：数值 owner 在装备侧，结算 owner 在本组

- **SC**：数值定义体在 ↑ `需/24-equip-item 第 2.4 节`，合计读数经 `API-ITEM-009 GetTrailReadout()`（`66` 的 `TYP-TRAIL-READOUT`，B5 已交）；**结算 owner = 本组 `API-ECO-TRAIL`**（↑ `INT-SC-TRAILEFFECT` 主归属：数值 24-equip-item、结算 23-ecology 第 1.4.1 节）。追踪距离 = 基准索敌 ×(1 + SC 总值 ×0.2)、夜间遭遇 +10%/SC（相对值），**系数走 `DT_EcoCfg` 的 `TRAIL-*` 行**（数值口径 ⛔`INT-SC-TRAILEFFECT` 待定、值 ⛔`OPEN-0008`），本组不自定义。仅主动／夜行敌对掠食者受调制（↑ `第 1.4.1 节`）。教学链"裹生皮 → 被狼群找上门 → 学鞣革"`[已定]` 不得删。
- **刀具品质档**：↑ `第 1.4.2 节` `OPEN-0041`✅／`OPEN-0195`✅ `[已定]`——徒手/DT1/DT2 = 普通、DT3 = 优良（+1 档，唯一提档），**复用 `TYP-QUALITY`（B5）+ `TAB-WEAPONS.DT1~DT3` 行 ID**，引用 `INT-QUALITY-TIER`，**不新造档名/倍率**；损伤降档与刀具品质档**两条独立结算**，不改掉落数量/概率/单件重/鲜度。
- **CW/WP 失温只交一半**（用户已批准，同 B8 `API-BLD-015`/`020` 手法）：`API-ECO-THERMAL` 只交**只读消费形状**——消费 `API-ITEM-010 GetThermalReadout()` 的 CW/WP 合计（`66` 的 `TYP-THERMAL-READOUT`，B5 已交）+ 环境需求档的**比较形状**；**失温四档后果、CW-*/WP-* 环境需求档值一律 ✅已解除〔`ADR-0028`〕`OPEN-0229`**（本组是 owner 但需求层未裁后果），**不建 `TYP-CW-BAND`/`TYP-WETNESS` 枚举**、不填 `DT_EcoCfg` 的 `THERMAL-*` 值。
- **复判触发 4**：✅已解除〔`ADR-0028`〕`OPEN-0229` 关闭 ⇒ 只填 `THERMAL-*` 行 + 补四档后果判定，`API-ECO-THERMAL` 签名与消费形状**不变**。

### D-5 · `SEC-WORLD` 面形状：**一面两节点**；`schema_version` 2 → 3；`Migrate_v2_to_v3` 只做字段级增补

按 `10-ARCH/15` D-3 的三件套同批交付：

| # | 交付件 | 内容 |
|---|---|---|
| ① | `10-ARCH/15` §2.1 加一行 | **#15 `SEC-WORLD`**（载荷 = `RUN-WORLD-STATE`＋`RUN-ECO-POPULATION`，writer = `MOD-WRL`／`MOD-ECO`，批次 B9）。§2.2 的 `SEC-WORLD` 待交行同批留痕删除 |
| ② | 版本递增 | `RUN-SAVE-HEADER.schema_version` 由 **2 → 3** |
| ③ | 迁移纯函数 | `Migrate_v2_to_v3(const FAnjiaoSaveSlot&, FAnjiaoSaveSlot&) -> TYP-MIGRATE-OUTCOME`：v2 槽**没有这两个节点** ⇒ 迁移**补空集**（`ExploredChunks` 为空、`ChunkPopulations`/`GatherNodes` 为空、两节点 `SchemaVersion` 与 header 写 3），返回 `OK`。**不得**从行数据反推任何种群或已探索区块（那等于在迁移里跑结算，违 `ADR-S-0013` D-4） |

- **"一面两节点"按 writer 分册**（同 `ADR-S-0014` D-5 的 `SEC-FACILITY` 手法）：`RUN-WORLD-STATE`（已探索区块集，writer `MOD-WRL`）与 `RUN-ECO-POPULATION`（种群/补刷/枯竭/采集，writer `MOD-ECO`）同面不同 writer，拆成两个节点；**不拆成两面**（那会让清单长出无信息量的重复行）。
- **尸体腐坏进度收窄到 `SEC-SPOILAGE`**（#11，B5 已交，writer `MOD-ITEM`）：`SEC-WORLD` **不存任何尸体字段**——尸体本体在 `SEC-ITEM`、腐坏绑定在 `SEC-SPOILAGE`，本面只存"区块种群 + 采集节点 + 已探索区块"。
- **派生量零入档**（`ADR-S-0013` D-9）：尸体阶段、剩余比例、是否枯竭、是否达上限、种群上限、补刷剩余、可采状态、区块难度档、失温档**一律不落盘**。

## 备选与否决

| 备选 | 否决理由 |
|---|---|
| **A** · 由 `MOD-ECO` 自建一张 `RUN-ECO-CARCASS` 面存尸体四阶段进度 | 把同一件尸体的腐坏数据拆到两个模块，反掉 `ADR-S-0011` D-5 的"ITEM 持数据、结算方只读"分工，造第二真源（L1）；且旧档无法恢复 span（同 `ADR-S-0014` 备选 A） |
| **B** · 为尸体腐坏／种群补刷各开一个 T2 `JOB-*` | 与统一到期队列实现同一件事两遍，快进等价要自己再补一套批量补算（L1，同 `ADR-S-0014` 备选 C） |
| **C** · 给 `TYP-HOSTILITY` 补七成员／冻结采集六路径枚举 | `INT-HOSTILITY`／`INT-GATHER-METHOD` 需求层仍 `[待立项]`（`OPEN-0210` 降级），敌意取值域待重列（"夜袭"已作废）、采集刀具钩子虽 ✅ 但路径枚举未立项 ⇒ 冻结即抢跑（L3/R6）。**本条显式推翻 B8 回执三第 7 项"TYP-HOSTILITY 补成员"的展望**：需求层未立项，本批保持**零成员** |
| **D** · 实装基地卫生"腐坏尸体 >N 日每晚扣理智"相位档 | **用户 2026-11-11 裁定取消基地卫生**（⛔`OPEN-0234`，本作不采用卫生机制）。尸体四阶段腐坏计时本身仍交（`INT-SPOILAGE-MODEL` ① `[已定]`，独立于卫生惩罚）；`13` 第 3.1 节**不加任何卫生相位档**，B9 **零每游戏夜结算** |
| **E** · 给 CW/WP 失温四档后果拍值／建 `TYP-CW-BAND` 枚举 | ✅已解除〔`ADR-0028`〕`OPEN-0229` 未裁，本组虽是 owner 但后果无定义体 ⇒ **只交一半**（消费形状），后果留接缝（L3）；同 B8 `API-BLD-020` 防疫效果侧手法 |
| **F** · 尸体到白骨即删实例 | 跨模块删除写（`MOD-ECO` 删 `MOD-ITEM` 的实例）违 writer 唯一（`ARC-OWNERSHIP` D-5）；且取空判定需骨架仍在 ⇒ 白骨是末阶段读数、实例持久（D-1 推论三） |

## 影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `30-CONTRACT/37-ecology-gathering.md`（`CG-ECO`） | **本批新建**：D-1~D-4 的落地定义体（`API-ECO-001`/`003`/`005`/`008`/`009` + `API-ECO-GATHER`/`TRAIL`/`CARCASS`/`THERMAL`/`DAILY` + `EVT-ECO-001`/`002`） | 号段 `API-ECO-001~099`／`EVT-ECO-001~099` 由 B9 自己声明（L10） |
| `60-DATA-MODEL/68-structs-ecology.md` | **本批新建**：两个 `RUN-*` + 全部 `TYP-*` 载荷 + `DT_EcoCfg` 行组形状 | `61-enums` 第 2.9 节、`62` 第 3 节指针、`02-CONTRACT-REGISTRY` §二 |
| `60-DATA-MODEL/61-enums.md` | 第 2.9 节切 `TYP-CARCASS-STAGE` 四成员（`[已定]` via ①）；`TYP-HOSTILITY` 保持零成员；**修正 B8 遗漏**：第 2.1 节 `TYP-EXPIRY-CATEGORY` 五 → 七成员 | `62` 第 2.6 节"五成员"、`91-GLOSSARY`"EXP-* 五类"同批修正 |
| `10-ARCH/13-tick-scheduling.md` | 第 3.1 节 `EXP-SPOILAGE` 权威处理方补 `MOD-ECO`（尸体四阶段）；**零新 `JOB-*`、零新类别、零卫生相位档** | `EXP-RESPAWN` 批次列 B9 兑现 |
| `10-ARCH/15-save-pipeline.md` | §2.1 加 #15、§2.2 删 `SEC-WORLD` 待交行；`schema_version` 2→3 与 `Migrate_v2_to_v3`；D-2 落盘节点八 → 十处 | 第四层 B16 的输入面 |
| `20-MODULE/28-ecology.md` | `[未开工]` 卡转 `[契约已定]`（失温后果 ✅已解除〔`ADR-0028`〕`OPEN-0229` 局部 `[设计中]`） | `01-MODULE-MAP`、`04-BACKLOG` |
| `30-CONTRACT/39-food-craft.md` | **四处基地卫生留痕**（第 23/115/136/161 行）：取消 `MOD-ECO` 的卫生订阅、改尸体 ① 层自结算措辞、引 ⛔`OPEN-0234` | `EVT-FOOD-002` 订阅方清单 |
| 需求层 | **正文零改动**。基地卫生取消按 L4 登记 `OPEN-0234`（✅已决·执行未开工，引 `OPEN-0153` 先例）；`23-ecology 第 1.5 节` 理智联动行与设计意图的作废留痕**待授权**；待立项清单 `INT-GATHER-METHOD` 降级理由"刀具钩子未闭合"已 ✅ 属陈旧表述 ⇒ **只报不改** | 回执第 ⑤⑥⑨ 项 |

## 复判触发

1. UI 要主动的"快腐坏／快补刷"提示 ⇒ 加沿事件，**不改签名、不加字段**（D-1 推论一的反面）。
2. 一帧内到期项过多 ⇒ 按 `ADR-S-0004` D-5 顺序处置（分摊 → 降频 → 改结构），**禁止异步化**（D-2）。
3. ✅已解除〔`ADR-0028`〕`OPEN-0221`（区块边长）关闭 ⇒ 只填 `CAL-SPACE-CHUNK.CellsPerEdge`，签名不动（D-3）。
4. ✅已解除〔`ADR-0028`〕`OPEN-0229`（CW/WP 失温后果）关闭 ⇒ 只填 `THERMAL-*` 行 + 补四档后果，`API-ECO-THERMAL` 签名不变（D-4）。
5. ⛔`OPEN-0234`（基地卫生取消）的需求库正文作废留痕获授权 ⇒ 改 `23-ecology 第 1.5 节`，本层**零改动**（已不实装）。
6. `INT-HOSTILITY`／`INT-GATHER-METHOD` 需求层立项 ⇒ 才冻结 `TYP-HOSTILITY` 成员／采集路径枚举，`API-ECO-*` 签名不变（D-4／否决 C）。
7. ⛔`OPEN-0008`（行数据导入）开工 ⇒ `DT_EcoCfg` 行值落表；本批只交列与行 ID 形状，缺行即 `SEQ-BOOT` 断言报号（`ADR-S-0012` D-1/D-2）。