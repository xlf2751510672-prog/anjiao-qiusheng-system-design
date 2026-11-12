# ADR-S-0014 · 设施与生产链口径：时间单位读法 / 腐坏与进度全派生 / 到期队列兑现生产节拍 / 设施身份与生成权 / SEC-FACILITY 面形状 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0014" kind="adr" status="已接受" max_lines="200"
  upstream="INT-DRIVE INT-TIER INT-DURA-MODEL INT-SPOILAGE-MODEL INT-CRAFT-MULT INT-HUNGER-RATE INT-GAME-DAY INT-FOOTPRINT INT-SAVE INV-04 INV-07 ADR-S-0004 ADR-S-0006 ADR-S-0008 ADR-S-0009 ADR-S-0011 ADR-S-0012 ADR-S-0013 可运行必需"
  req_src="需/20-SYSTEM/21-building.md 第 3 节 第 3.6 节 第 4.2.1 节 第 4.10 节 需/20-SYSTEM/22-food.md 第 1.2 节 第 1.4 节 第 2.4 节 第 5.4 节 第 6.0 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="ADR-S-0014 RUN-FACILITY-INSTANCE RUN-FACILITY-SLOTS RUN-FACILITY-WEAR RUN-FACILITY-STORAGE RUN-CRAFT-SLOTS RUN-FOOD-MONOTONY"
  consumes="MOD-BLD MOD-FOOD MOD-ITEM MOD-WRL MOD-SAV MOD-UI"
  load_with="00-ENTRY 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 30-CONTRACT/36-magic-facility.md 30-CONTRACT/39-food-craft.md 60-DATA-MODEL/67-structs-facility.md 95-DECISION/51-ADR/ADR-S-0008-game-clock.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008"
-->

**状态**：已接受（用户 2026-11-11「直接开始B8」＝授权按本层推荐推进；本 ADR 只定"设施与生产链的工程口径"，**不新增也不改动任何需求层数值**） ｜ **日期**：2026-11-11 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

B8 要把两张一直 `[未开工]` 的卡（`MOD-BLD`／`MOD-FOOD`）写实，而它们共同踩在四个已被前批锁死的口径上：`ADR-S-0008`（模拟秒唯一真源、禁实时秒、禁倒计时字段）、`ADR-S-0009`（next-due 绝对时刻 + 档位派生不落盘）、`ADR-S-0011`（到期队列复用、writer 唯一、发号器入档）、`ADR-S-0013`（新面三件套 + 迁移是纯字段操作）。四个口径都不为"设施"写过一条正文，而设施恰恰是**同时具备**"到点发生的事"（落成／出菜／焦糊／衰减）、"派生的档"（在建／运行／停产）、"持久身份"（位置／等级／在建进度）与"跨模块数据"（腐坏数据在 `MOD-ITEM`、结算在 `MOD-FOOD`、减缓倍率在 `MOD-BLD`）四类特征的节点。不先定口径，`36`／`39`／`67` 三份文件会各选一套，直接造出第二真源（L1）。

另有一处需求层事实必须先摆出来：↑ `需/22-food 第 1.4 节` 的单调窗口写"48 **小时**"且同句写"**跨游戏日**累计"，↑ 第 2.4 节 冷冻解冻写"12 **游戏时**"，↑ `需/21-building 第 4.10 节` 蒸汽房写"30**min**"。三处单位词不统一，R7（术语唯一）在需求层未消歧——这是 D-1 的起因。

## 结论（定案）

### D-1 · 时间单位读法：需求层的"小时／游戏时／min"一律读作**游戏内刻度**，且运行时一律经 `API-WRL-007` 换算为绝对模拟秒

- **这不是选择，是被迫的**：若把"48 小时"读作**实时**小时，按 ↑ `INT-GAME-DAY` 的一日之长换算会得出数十游戏日，与同句"跨游戏日累计"直接矛盾；只有读作**游戏小时**才自洽。`min` 按同一时钟的更小刻度（游戏分钟）读，`游戏时` 即游戏小时——三者是同一个量的三种写法。
- **落地**：一切时长在**入表时**就以 `DT_FoodCfg`／`DT_FacilityCfg` 的行给出游戏内刻度，在**运行时**经 `API-WRL-007` 换成绝对模拟秒；`AnjiaoSim` 内禁实时秒、禁倒计时字段（`ADR-S-0008` D-3/D-5）。三个模块（BLD／FOOD／ITEM）**不得各自写一份换算**。
- **不因此立号**：按 B7 处理 `save_version`／`schema_version` 的同型手法，三处单位词按**等价**登记进 `91-GLOSSARY`，属 R7 消歧在本层内可完成的情形，不回需求库立 `OPEN-*`（只在回执里报为"措辞问题"）。
- **复判触发 1**：需求层若把三处单位词统一改写，本条降为"照抄"，不改任何签名与字段。

### D-2 · 腐坏三层、剧毒、单调、建造进度、生产进度**一律是派生读数**：本层零腐坏字段、零进度字段

- **决定**：层 = `f(now, Deadline, span)` 的纯函数。span = `TYP-FOOD-ROW.ShelfLifeDays` 经 `API-WRL-007` 换算 × `SPOIL-EXCEPT-*` 的例外倍率 × `SlowdownSourceRowId` 指的减缓倍率；剩余比例 = `(Deadline − now) ÷ span`；层查 `SPOIL-BAND-*` 行。`MOD-FOOD` **零腐坏字段**，且**不得写 `RUN-SPOILAGE` 的任何字段**（`ARC-OWNERSHIP` D-5：writer 唯一 = `MOD-ITEM`）。
- **推论一 · 临期沿不发事件**：需求层对临期的三条后果（恢复打折、理智修正、增益失效）**全部在摄入时求值**（`API-FOOD-010`），没有订阅方需要在"变成临期的那一刻"被通知。发沿等于凭空造一个无人消费的事件（L2 无孤儿的反面）。
- **推论二 · 剧毒不占层位、不占到期项**：↑ `需/22-food 第 2.4 节` 明写剧毒"不占层位"，它是**摄入判定**，由 `API-FOOD-014` 现算"是否已过腐败沿 + N 日"给出。
- **推论三 · 同型手法覆盖建造与生产**：只存一条绝对截止模拟秒，进度条与剩余时长都是 `Deadline − now`；被打断时**重写截止时刻**（新截止 = `now + 剩余 × 降速系数`），**不存累计工时**——存累计量就是存倒计时的镜像，同违 `ADR-S-0008` D-5，且读档后无法与"降速 50%"自洽。
- **冷冻例外**（跳过临期）与**罐装例外**（拉长保质期 + 额外倍率）由 `SPOIL-EXCEPT-*` 的 FLAG 行与倍率行表达，**不是代码分支**（`ADR-S-0012` D-2：表为准）。
- **复判触发 3**：若 UI 日后要"快坏了／快落成"的主动提示，则在读数侧**加一条沿事件**，**不改任何现有签名、不加任何字段**。

### D-3 · 生产与建造的"到点发生"全部由 `JOB-EXPIRY-TICK` 兑现：本批**零新 `JOB-*`**，只新增 `EXP-BUILD`／`EXP-PRODUCTION` 两类别

- **事实**：B2 在 `10-ARCH/13` §3.2 预登记了「生产链进度推进 ｜ T2 ｜ World 级 ｜ 定义处 `30-CONTRACT/36` ｜ B8」，但**那一行没有 `JOB-*` 号**（它是描述，不是 ID）。而 `ADR-S-0011` D-5 已把腐坏／锈蚀／冻裂／久置四类到期折进统一队列，B5 据此零新 `JOB-*`。
- **决定**：该 T2 节拍**由 `JOB-EXPIRY-TICK` 兑现**。本批在 `10-ARCH/13` §3.1 新增两行类别——`EXP-BUILD`（建造落成与分段完工，权威处理方 `MOD-BLD`）、`EXP-PRODUCTION`（**非料理生产链**的周期完成 → 产出入库，权威处理方 `MOD-BLD`）。**不发新 `JOB-*` 号**，留痕手法同 `JOB-SPOILAGE-TICK`（号不改派、不复活）；§3.2 那一行改为指向 §3.1。
- **料理侧不投队列**：出锅槽的"可取"与"焦糊"**都是派生读数**（`now` vs `ReadySimSeconds` 与 `BURNT-*` 宽限行），因为 `API-FOOD-005` 由**玩家动作**驱动、无副作用需要在"到点那一刻"发生。⇒ `MOD-FOOD` 向 `RUN-EXPIRY-QUEUE` **只投 `EXP-SPOILAGE` 一类**（判据 `GWT-FOOD-01`）。两类的分界不是"哪个模块"，而是**"到点有没有副作用"**。
- **建造侧必须投队列**：落成有副作用（材料 → 设施、扣一次饥饿、发事件），且 ↑ `需/21-building 第 3.4 节` 允许工时≥阈值时分段与被打断 ⇒ 需要一条 `EXP-BUILD` 项，打断时**重写其截止时刻**（D-2 推论三）。
- **为何不另开节拍**：一个设施一条 `SetTimer` ⇒ 快进等价（I-6／`GWT-DAILY-03`）要求把 N 个计时器逐个补算，而统一队列已经做了"按 deadline 排序 + 批量补算 + 帧预算分摊"（`ADR-S-0004` D-1）。另开节拍等于把同一件事实现两遍（L1）。
- **与日结算的边界（I-9 一周期一处结算）**：**S3 `API-BLD-DAILY` 不是第二条生产结算路径**——它只做三件可断言的事：① 对账与补算（未结算的到期项**经同一入口**补算，不另开链）② **损耗层 L3 里标为"每游戏日"的那些维度**推进 ③ 回报"N 项未完成"给 S8。生产产出本身发生在 `EXP-PRODUCTION` 的回调里。
- **L3 的推进节拍按维度分行，不是"每日一次"**：↑ `需/21-building 第 1.3 节` 明写 L3"每个衰减维度独立数值，见各设施条目"，而条目里的节拍是**混的**（窑壁按次 firing、滤芯按次失效、菌种按批重养、地力按季）。⇒ `DT_FacilityCfg` 的 `WEAR-L3-*` 行带一列**触发标签**（每游戏日／每次产出／每次使用／每季），S3 只推进标为"每游戏日"的维度（无此维度的设施在 S3 里**零动作**），其余由对应入口推进；标"每季"的挂 `EVT-WRL-004`。**因此 `53-daily-tick` 的 S3 措辞"设施 L3 衰减"须按维度收窄**——本批只在该行加一句括注，**不调换步序**（I-8）。
- **损耗层 L2 零字段**：↑ `需/21-building 第 1.3 节` 明写 L2"不需要计时器、不需要 HP 条，只需要'槽空了就不出活'"。⇒ 燃料／耗材槽的**内容就是一个物品实例**（`FuelSlotItemInstanceId`），剩余量 = 该实例的 `Quantity`（派生）；**每日税在 S3 扣一次**（`INV-04` 的对账点），本层**不给 L2 建 next-due 字段**（那会与日锚点各算一遍）。
- **L2 空槽停产**：燃料／耗材槽为空 ⇒ 设施**不产生新的到期项**。停产**不是一个新状态位**，而是 `SM-FACILITY-STATE` 的一个**派生态**（守卫 = "L2 槽空 ∨ L3 衰减到停"），**不落盘**（同 `ADR-S-0009` D-2 的档位派生手法）；恢复 = 补料后重投一项。
- **复判触发 5**：若玩测发现一帧内到期项过多（例如一次快进 30 日 × 数十设施），处置顺序按 `ADR-S-0004` D-5：**先分摊、再降频、最后才允许改结构**；禁止改成异步／跨帧（那会打开"半条链被读档"的窗口）。

### D-4 · 设施身份 = `int64` 实例号 + 行 ID；`MOD-BLD` 是**设施 Actor** 的唯一 `SpawnActor` 调用方；占地判定唯一入口在 `API-BLD-*`

- **另立一台发号器**：`RUN-FACILITY-INSTANCE.NextFacilityInstanceId`（`int64`、World 级、单调、**入档**），与 `ADR-S-0011` D-7 的物品发号器**互不共用**。理由：两台进位节奏差三个数量级（物品每局数百、设施每局数十），共用会让 `GWT-ITEM-06` 的"逐项不回退、不撞号"判据被设施侧扰动，且读档校验无法分别断言。
- **Actor 只在表现层存在**：`MOD-BLD` 是唯一允许 `SpawnActor`／`DestroyActor` **设施 Actor** 的调用方，且落在 `AnjiaoPresentation`／`AnjiaoGame`，只按"实例号 ↔ Actor"的**一张非持久化映射表**工作（`ARC-OWNERSHIP` D-3：持久化字段里禁 `TObjectPtr<AActor>`）。判据：`AnjiaoSim` 内 grep `SpawnActor` = 0。读档顺序沿用 `ADR-S-0013` D-9——先按行 ID + 实例号重建 `RUN-*`，再由表现层按映射补生成 Actor。
  > **B10 范围收窄留痕（2026-11-12，不改本 D 的结论）**：本条原文写"全工程唯一"，取证发现**角色 Pawn（B15 `SEQ-CHAR-CREATE`）与怪物／地牢物件（B13）也必须 spawn**，"全工程唯一"在那两批交付时必然被违。故把范围收窄到**设施 Actor**；**唯一不变的硬约束是"`AnjiaoSim` 内零 spawn"**（`ARC-OWNERSHIP` D-3 的机械面）。同批同步 `30-CONTRACT/36` 第 35/183 行、`20-MODULE/26` 第 22/100/170 行、`10-ARCH/12` `GWT-OWN-05`。**不立 `OPEN-*`**（本层分工与判据范围问题，非需求层缺口）。
- **占地**：`MOD-BLD` 消费 `API-WRL-011` 的格键**形状**，但**占地判定不在 `MOD-WRL`**（`ARC-OWNERSHIP` D-4）；唯一入口 = `API-BLD-*` 的 `CanPlaceAt`。`MOD-WRL` 只答"哪一格"，不答"能不能占"。
- **复判触发 6**：若日后裁定"设施也要有结构耐久"，与需求层 `ADR-0006`（无结构耐久）冲突 ⇒ **必须先回需求层**，本 ADR 不预置任何接缝。

### D-5 · `SEC-FACILITY` 面形状：**一面四节点** + 新增 `SEC-FOOD` 一面；`schema_version` 1 → 2；`Migrate_v1_to_v2` 只做字段级增补

按 `10-ARCH/15` D-3 的三件套同批交付：

| # | 交付件 | 内容 |
|---|---|---|
| ① | `10-ARCH/15` §2.1 加两行 | **#13 `SEC-FACILITY`**（载荷 = `RUN-FACILITY-INSTANCE`＋`RUN-FACILITY-SLOTS`＋`RUN-FACILITY-WEAR`＋`RUN-FACILITY-STORAGE`，writer = `MOD-BLD`，批次 B8）；**#14 `SEC-FOOD`**（载荷 = `RUN-FOOD-MONOTONY`＋`RUN-CRAFT-SLOTS`，writer = `MOD-FOOD`，批次 B8）。§2.2 的 `SEC-FACILITY` 待交行同批删除 |
| ② | 版本递增 | `RUN-SAVE-HEADER.schema_version` 由 **1 → 2** |
| ③ | 迁移纯函数 | `Migrate_v1_to_v2(const FAnjiaoSaveSlot&, FAnjiaoSaveSlot&) -> TYP-MIGRATE-OUTCOME`：v1 槽**没有这两个面** ⇒ 迁移**补空集**（四个 map 为空、`Monotony` 为空、两台发号器补 `Next*Id` 的声明初值），返回 `OK`。**不得**从行数据反推任何设施（那等于在迁移里跑结算，违 `ADR-S-0013` D-4） |

- **"一面多节点"是本批明确的一处口径**：面按 **writer** 分册，不按 `RUN-*` 分册。既有 12 面恰好与 `RUN-*` 一一对应，那是巧合不是规则；`MOD-BLD` 的四个节点同批同 writer，拆成四面只会让清单长出三行无信息量的重复。
- **一处 writer 分家**（`ARC-OWNERSHIP` D-5）：**出锅槽（料理）归 `MOD-FOOD` 的 `RUN-CRAFT-SLOTS`**、**生产链周期槽归 `MOD-BLD` 的 `RUN-FACILITY-SLOTS`**。两者形状同族，但"同一张槽表被两个模块写"会让 writer 唯一判据失效，故按 writer 分成两个节点、**互不共用**；`MOD-FOOD` 只经 `API-BLD-*` 读设施的并行槽数上限，不写 `MOD-BLD` 的任何节点。
- **三处 B7 预登记范围的收窄**（写死，避免两个面各存一份）：
  - 「仓储内容」**不进 `SEC-FACILITY`**——它已在 `SEC-INVENTORY`（`RUN-INVENTORY`，writer `MOD-ITEM`）。`SEC-FACILITY` 只存"该设施是哪几个容器行 ID 的宿主 + 减缓来源行 ID"。
  - 「欠费期数」**不进 `SEC-FACILITY`**——归 `SEC-ECON`（B12）。
  - 「L2 燃料」**不存物品本体**——只存燃料槽指向的实例号与下次税的绝对模拟秒；物品本体在 `SEC-ITEM`。
- **派生量零入档**（`ADR-S-0013` D-9）：设施状态档、进度百分比、剩余工时、腐坏层、单调系数、产能合计、F 档规模判定结果**一律不落盘**。

## 备选与否决

| 备选 | 否决理由 |
|---|---|
| **A** · 给 B5 的 `TYP-SPOILAGE-BINDING` 加一个 `ShelfLifeSpanSimSeconds` 字段，让层可以直接除 | 改的是**已交结构**，且**旧档无法恢复 span**——迁移只能补 0 ⇒ 除零；补任何非零值都等于在迁移里编造游戏数值，违 `ADR-S-0013` D-4/D-5 |
| **B** · 由 `MOD-FOOD` 自建一张 `RUN-FOOD-SPOILAGE` 面存三层进度 | 把同一件食物的腐坏数据拆到两个模块，直接反掉 `ADR-S-0011` D-5 的"ITEM 持数据、FOOD 结算"分工，并造出第二真源（L1） |
| **C** · 为生产与建造各开一个 T2 `JOB-*` | 见 D-3：与统一到期队列实现同一件事两遍，且快进等价要自己再补一套批量补算 |
| **D** · 运行时把工艺倍率再乘一遍（`HungerRecover × CraftMult`） | ↑ `需/22-food 第 6.0 节` 明写恢复量**全部由第 1.2 节公式推出**，而 `TYP-FOOD-ROW.HungerRecover` 就是那条公式的**落表结果** ⇒ 再乘即重复计。判据 = `GWT-FOOD-03`（`CraftMult` 在料理求值路径上的消费方 = 0）；`CraftMult` 在本层只作**分类与过滤标签** |
| **E** · 用格键当设施身份（一格一设施） | ↑ `需/21-building 第 3.5 节` 要求砸毁后仍以**残骸**形式存在、且多格占地 ⇒ 格键无法表达"同一件的两个生命周期阶段"，也无法表达一件占多格 |

## 影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `30-CONTRACT/39-food-craft.md`（`CG-FOOD`） | **本批新建**：D-1/D-2/D-3 的落地定义体（16 条 `API-FOOD-*` + `API-FOOD-DAILY` + 4 条 `EVT-FOOD-*`） | 号段 `API-FOOD-001~099`／`EVT-FOOD-001~099` 由 B8 自己声明（L10） |
| `30-CONTRACT/36-magic-facility.md`（`CG-MAGIC`） | BLD 半边本批写实（D-3/D-4/D-5）；**MGC 半边仍 `[设计中]` 等 B11**，整卡状态因此不升 `[契约已定]` | `SM-FACILITY-STATE`（`40-STATE/44`）、`SEQ-CRAFT`（`50-SEQ/55`） |
| `60-DATA-MODEL/67-structs-facility.md` | **本批新建**：六个 `RUN-*` + 全部 `TYP-*` 载荷 + `DT_FacilityCfg`／`DT_FoodCfg` 的行组形状 | `61-enums` §2.8、`63-table-mapping`（占位读方名换具体号）、`91-GLOSSARY`（**损耗层 L2／L3** 与 **升级线 L1~L23** 是两套记号，↑ `需/21-building 第 4.0.5 节` 命名冲突警示） |
| `10-ARCH/13-tick-scheduling.md` | §3.1 加两行类别（`EXP-BUILD`／`EXP-PRODUCTION`）；§3.2 的「生产链进度推进」行改为**留痕指向 §3.1** | `EXP-SPOILAGE` 的批次列补 B8 |
| `10-ARCH/15-save-pipeline.md` | §2.1 加 #13/#14、§2.2 删 `SEC-FACILITY` 待交行；`schema_version` 1→2 与 `Migrate_v1_to_v2` | 第四层 B16 的输入面 |
| `20-MODULE/26-building.md`、`20-MODULE/27-food.md` | 两张 `[未开工]` 卡转 `[契约已定]`（`MOD-FOOD` 只转三面，**增益位面明确归 B11**） | `01-MODULE-MAP`、`04-BACKLOG` |
| 需求层 | **零改动**。三处时间单位词不统一按 D-1 在本层内消歧并登记 `91-GLOSSARY`，**不因此立号**；`21-building 第 4.10 节`「疾病系统唯一的落点」一句与 `22-food 第 2.4 节`／`24-equip-item` 的中毒条款并存 ⇒ 只报不改 | 回执第 ⑤⑥ 项 |

## 复判触发

1. 需求层统一"小时／游戏时／min"三处单位词 ⇒ D-1 降为照抄（不改签名）。
2. ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232` 关闭 ⇒ **只填** `DT_FacilityCfg` 的减缓列组，D-2 的 span 合成式与 `API-FOOD-013`／`API-BLD-*` 的签名**一字不动**。
3. UI 要主动的"快坏了／快落成"提示 ⇒ 加沿事件，**不改签名、不加字段**（D-2 推论一的反面）。
4. ✅已解除〔`ADR-0028`〕`OPEN-0233` 关闭 ⇒ 疾病后果的落点在 `MOD-BLD`（蒸汽房／隔离棚／焚化炉）与 B11（法术）两侧；`API-FOOD-010` 的那条分支由 `[设计中]` 转 `[契约已定]`，**签名不变**，D-2/D-3 不受影响。
5. 玩测发现一帧内到期项过多 ⇒ 按 `ADR-S-0004` D-5 的顺序处置（分摊 → 降频 → 改结构），**禁止异步化**（D-3）。
6. 若裁定"设施也要有结构耐久" ⇒ 与需求层 `ADR-0006` 冲突，**必须先回需求层**（L4），本 ADR 不预置接缝（D-4）。
7. ⛔`OPEN-0008`（行数据导入的执行面）开工 ⇒ `DT_FoodCfg`／`DT_FacilityCfg` 的**行值**落表；本批只交列与行 ID 形状，缺行即 `SEQ-BOOT` 断言报号（`ADR-S-0012` D-1/D-2）。
