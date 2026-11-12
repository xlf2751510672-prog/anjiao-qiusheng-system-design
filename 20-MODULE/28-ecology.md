# 模块卡：生物刷新/产出/索敌/采集/尸体腐坏结算 ｜ `MOD-ECO`

<!--HEAD id="MOD-ECO" kind="module" status="契约已定" max_lines="300"
  upstream="INT-BODY-SIZE INT-SC-TRAILEFFECT INT-ZONE-DIFFICULTY INT-SPOILAGE-MODEL INT-HOSTILITY INT-GATHER-METHOD INT-CARCASS-SPOIL INT-GAME-DAY INT-QUALITY-TIER INT-DIE-ROLL INV-01 INV-04 ADR-S-0015 可运行必需"
  req_src="需/20-SYSTEM/23-ecology.md 第 1.4 节 第 1.4.1 节 第 1.4.2 节 第 1.5 节 第 1.6 节 第 1.7 节 第 16.2 节 需/40-INTERFACE.md INT-SPOILAGE-MODEL 待立项清单 需/20-SYSTEM/24-equip-item.md 第 2.2 节 第 2.3 节 第 2.4 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-ECO-001 API-ECO-003 API-ECO-005 API-ECO-008 API-ECO-009 API-ECO-GATHER API-ECO-TRAIL API-ECO-CARCASS API-ECO-THERMAL API-ECO-DAILY EVT-ECO-001 EVT-ECO-002 RUN-ECO-POPULATION TYP-CARCASS-STAGE"
  consumes="MOD-ITEM MOD-WRL MOD-CHR MOD-CHT MOD-SAV MOD-UI API-ITEM-001 API-ITEM-002 API-ITEM-009 API-ITEM-010 API-ITEM-018 API-CHR-009 API-CHT-DIE API-WRL-007 API-WRL-010 API-WRL-011 JOB-EXPIRY-TICK JOB-DAILY-TICK EVT-ITEM-005 INV-01 INV-04 INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT INT-QUALITY-TIER"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/37-ecology-gathering.md 95-DECISION/51-ADR/ADR-S-0015-ecology-settlement.md 60-DATA-MODEL/68-structs-ecology.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/66-structs-container.md 30-CONTRACT/34-container-item.md 50-SEQ/53-daily-tick.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md"
  blocks="OPEN-0008 OPEN-0234"
-->

> 一句话身份：**全工程唯一的"这片区块还有几只、这具尸体坏到哪一阶段、这一采/这一处理产出什么、裹了生皮会不会被狼群找上门"四问的权威**——别的模块决定"尸体本体怎么存、SC/CW/WP 单件值是多少、失温了扣什么"，只有本模块决定"种群计数与补刷的事实、尸体①层腐坏的结算、采集基础链的产出、SC 索敌的结算"。
> 状态：`[契约已定]`（2026-11-11 · B9）。⚠ **准入范围**：① **一条后果路径不准入实装**——✅已解除〔`ADR-0028`〕`OPEN-0229`（CW/WP 失温四档后果无定义体）使 `API-ECO-THERMAL` 的**后果判定侧**停在 `[设计中]`：只交"消费 `API-ITEM-010` 合计 + 环境需求档比较形状"，**不建 `TYP-CW-BAND`/`TYP-WETNESS`、不填 `THERMAL-*` 值、不动 `API-CHR-007`**（本模块是 owner，用户 2026-11-11 指派，但需求层未裁后果）。② **两处取值域不冻结**——⛔`INT-HOSTILITY` `[待立项]`（敌意取值域待重列、"夜袭"已作废）使 `TYP-HOSTILITY` 保持**零成员**、`API-ECO-TRAIL` 掠食者筛选只读 `Hostility` `FName` 占位；⛔`INT-GATHER-METHOD` `[待立项]`（六路径未立项）使 `GatherPath` 用 `FName` 占位、**不冻结路径枚举**。③ **基地卫生已由用户裁定取消**（⛔`OPEN-0234`，本作不采用卫生机制）⇒ 本模块**零"腐坏尸体每晚扣理智"相位档、零每游戏夜结算**；尸体四阶段腐坏计时本身仍交（`INT-SPOILAGE-MODEL` ① `[已定]`，独立于卫生惩罚）。其余 `API-ECO-*`（种群/补刷/采集基础链/尸体结算/SC 索敌）+ 1 条日结算 + 2 条 `EVT-ECO-*` 可交实装。
> 契约正文一律在 `30-CONTRACT/37`（**号段 `API-ECO-001~099`／`EVT-ECO-001~099` 由 B9 自己声明**，L10），本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0015`（D-1 尸体四阶段与种群窗口全派生／D-2 到期队列兑现腐坏与补刷／D-3 生态身份不另立发号器／D-4 SC·刀具·CW-WP 只消费不定义／D-5 `SEC-WORLD` 一面两节点），字段名在 `68-structs-ecology`，枚举成员在 `61-enums` 第 2.9 节。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **区块种群与补刷的唯一权威**（`API-ECO-001`/`003`/`008`）：`CurrentCount` 与枯竭窗口计数**落盘**（事实），种群上限／是否枯竭／补刷剩余**不落盘**（查 `SPAWN-*` 行现算）；击杀 −−、补刷 ++、过度捕猎进入枯竭（补刷周期 ×倍率）—— ↑ `需/23-ecology 第 1.7 节`。**养殖个体不在此**（枯竭不影响养殖，第 1.2 节归后续批次）。
2. **尸体四阶段腐坏（① 层）的唯一结算方** + 阶段读数（`API-ECO-CARCASS`/`005`）：**② 食材层归 `MOD-FOOD`（B8）、③ 仓储减缓归 `MOD-BLD`（B8）**；尸体本体与腐坏绑定明细在 `MOD-ITEM` 的 `RUN-ITEM-INSTANCE`/`RUN-SPOILAGE`（B5 已交，`Settler = MOD-ECO`），本模块**只读不写**；**本模块零腐坏字段、零死亡时刻字段**——阶段与剩余比例是"`now` vs 一条绝对截止时刻"的纯派生读数（`ADR-S-0015` D-1）—— ↑ `INT-SPOILAGE-MODEL` ①。
3. **采集基础链的入口**（`API-ECO-GATHER`/`009`）：植物采集（格键寻址）+ 尸体处理（实例号寻址）两条链；产出数量/概率**读 `TYP-CREATURE-ROW.YieldTotalKg`/`Drops`**（`63`），概率段经 `API-CHT-DIE`；刀具品质档**复用 `TYP-QUALITY` + `TAB-WEAPONS.DT1~DT3`**（DT3 唯一 +1 档），损伤降档与刀具品质档**两条独立结算**；植物再生写绝对截止秒 —— ↑ `需/23-ecology 第 1.4/1.4.2/1.6 节`、↑ `INT-QUALITY-TIER`。
4. **SC 索敌的结算 owner**（`API-ECO-TRAIL`）：消费 `API-ITEM-009` 的 `ScTotal` 合计，追踪距离 = 基准索敌 ×(1 + SC 总值 × 系数)、夜间遭遇修正，**系数走 `TRAIL-*` 行**（本模块不自定义单件值）；教学链"裹生皮 → 被狼群找上门 → 学鞣革" `[已定]` **不得删** —— ↑ `INT-SC-TRAILEFFECT`（数值 24-equip-item 第 2.4 节 / 结算 23-ecology 第 1.4.1 节）。
5. **CW/WP 环境需求档的只读消费**（`API-ECO-THERMAL`，**只交一半**）：消费 `API-ITEM-010` 的 `CwTotal`/`WpTotal` 合计 + 环境需求档的**比较形状**；**失温四档后果、环境需求档值一律 ✅已解除〔`ADR-0028`〕`OPEN-0229`**（不建枚举、不填值、不动三压力闸门）—— ↑ `需/24-equip-item 第 2.2/2.3 节`（需求层无 `INT-*` 条目）。
6. **`SEQ-DAILY-TICK` 的 S5 入口**（`API-ECO-DAILY`）：只做四件可断言的事——到期对账与补算（**走 `CARCASS`/`008` 同一入口**，不另开链）／植物再生节点推进／枯竭窗口归零与恢复／回报未完成项数给 S8 —— ↑ `INV-04`。**不做**日代谢（S4）、生产产出（S3）、基地卫生（**已取消 `OPEN-0234`**）。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 尸体本体、腐坏绑定明细（`RUN-SPOILAGE`）、库存增删与堆叠 | `MOD-ITEM`（B5，`API-ITEM-001`/`002`/`018`） | 本模块写 `RUN-SPOILAGE`/`RUN-ITEM-INSTANCE` 任一字段（`ARC-OWNERSHIP` D-5） |
| **已探索区块集**（`RUN-WORLD-STATE`） | `MOD-WRL`（B2，探索入口） | 本模块写 `RUN-WORLD-STATE`（一面两节点按 writer 分家，`ADR-S-0015` D-5） |
| 食材三层（② 层）腐坏结算 | `MOD-FOOD`（B8，`30-CONTRACT/39`） | 本模块结算食材层或持 `TYP-FOOD-LAYER` |
| 仓储减缓的**倍率值与作用轴** | `MOD-BLD` 出来源行 ID（值 ✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232`） | 本模块择轴、填倍率，或按"倍率 = 1"续跑 |
| **CW/WP 失温四档后果、环境需求档值** | ✅已解除〔`ADR-0028`〕`OPEN-0229`（本模块是 owner 但需求层未裁后果） | 本模块建 `TYP-CW-BAND`/`TYP-WETNESS`、填 `THERMAL-*` 值、动 `API-CHR-007` |
| **敌意取值域、采集路径枚举冻结** | ⛔`INT-HOSTILITY`/`INT-GATHER-METHOD` `[待立项]` | 给 `TYP-HOSTILITY` 补成员、冻结六路径枚举（`ADR-S-0015` 否决 C） |
| 区域难度判定 | B13 `MOD-DUN`（本模块只消费 `INT-ZONE-DIFFICULTY` 读数） | 本模块写区域难度档判定 |
| 掉落权重结算 | B13 `API-DUN-LOOT`（⛔`OPEN-0139`） | 本模块定义掉落权重（只读 `YieldTotalKg`/`Drops` 形状做野外采集产出） |
| 骰子、伤害、叠加合算 | `MOD-CHT`（B4，`INV-01`/`INV-02`/`API-CHT-003`） | 本模块出现 `FMath::Rand`/`FRandomStream`、任何 HP 加减、自求和或自实现"池内取最高" |
| 体力闸门与恢复取整 | `MOD-CHR`（B3，`API-CHR-007`/`009`，✅已解除〔`ADR-0028`〕`OPEN-0223`） | 本模块自判体力档或自算恢复量（只经 `API-CHR-009` 回报消耗） |
| 动作锁定与输入门控（采集/处理时长） | B10 `MOD-INP`（`SM-ACTION-LOCK`） | 本模块自己锁输入、为采集时长起节拍 |
| 生物个体实例化、养殖（第 1.2 节）、非伤害产出/陷阱路径 | 后续批次 | 本模块给生物另立发号器或 `SpawnActor`（种群是聚合计数） |
| **基地卫生**（"腐坏尸体 > N 日每晚扣理智"） | **已取消**（⛔`OPEN-0234`，用户裁定） | 本模块任何每游戏夜相位档结算、卫生订阅、基地卫生来源的理智贡献项 |
| 料理增益位面 / 定价交易 / 存档落盘迁移 / UI 呈现 | B11 / B12 / `MOD-SAV`（B7）/ `MOD-UI`（B14） | 本模块持增益槽、出现价格字段、写盘或操作控件 |
| 一切**行值**（产量/概率/倍率/时长/系数/体型 span/档边界） | 内容导入批次（`ADR-S-0012` D-2；⛔`OPEN-0008`） | 本模块正文或实现里出现裸数值（`GWT-ECO-02`） |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-ECO-001` | `GetChunkPopulation`：区块逐物种 `(当前数, 上限派生, 枯竭派生, 补刷绝对秒)` | ↑ `需/23-ecology 第 1.7 节` | `30-CONTRACT/37` 第 2.1 节 |
| `API-ECO-003` | `OnCreatureKilled`：生成尸体 + 投腐坏绑定 + 种群 −− + 枯竭窗口 + 投/重写 `EXP-RESPAWN` | ↑ `需/23-ecology 第 1.7 节` | 同上 |
| `API-ECO-008` | `RespawnSettle`：`EXP-RESPAWN` 回调，未达上限则 ++（唯一补刷入口） | ↑ `INV-04` | 同上 |
| `API-ECO-009` | `GetGatherNodeReadout`：采集节点 `(行 ID, 可采派生, 再生绝对秒, 产出预览)` | ↑ `需/23-ecology 第 1.4 节` | 同上（第 2.2 节） |
| `API-ECO-GATHER` | `Gather`：植物采集 + 尸体处理两条基础链（产出入库 + 刀具品质档 + 体力 + 再生/取空） | ↑ `INT-QUALITY-TIER` `INT-DIE-ROLL` | 同上（`GatherPath` ⛔`INT-GATHER-METHOD` `[待立项]`） |
| `API-ECO-005` | `GetCarcassReadout`：尸体阶段与剩余比例**现算**（允许查白骨件） | ↑ `INT-SPOILAGE-MODEL` ① | 同上（第 2.3 节） |
| `API-ECO-CARCASS` | `SettleCarcass`：**① 层腐坏的唯一结算入口**（`Settler = MOD-ECO`） | ↑ `INT-SPOILAGE-MODEL` ① | 同上 |
| `API-ECO-TRAIL` | `GetTrailEffect`：SC 索敌结算（消费 `API-ITEM-009` 合计；掠食者筛选 ⛔`INT-HOSTILITY`） | ↑ `INT-SC-TRAILEFFECT` | 同上（第 2.4 节） |
| `API-ECO-THERMAL` | `GetThermalDemand`：CW/WP 环境需求档**只读消费**（**只交一半**） | ↑ `需/24-equip-item 第 2.2/2.3 节` | 同上（后果判定侧 `[设计中]` ✅已解除〔`ADR-0028`〕`OPEN-0229`） |
| `API-ECO-DAILY` | **S5**：到期对账补算（走 `CARCASS`/`008` 同一入口）+ 再生推进 + 枯竭恢复 | ↑ `INV-04` | 同上（第 2.5 节） |
| `EVT-ECO-001` | 尸体到期结算沿（**逐项各发一条**，快进不合并；**中间阶段沿不发**） | ↑ `INT-SPOILAGE-MODEL` ① | `37` 第 3 节 |
| `EVT-ECO-002` | 种群进入枯竭沿（同一区块快进中只发最终一条） | ↑ `需/23-ecology 第 1.7 节` | 同上 |

## 3. 消费的 `EVT-*` / 上游依赖

- **`API-ITEM-001`（B5）**：尸体生成（`003`）与采集产出（`GATHER`）入库的唯一出口。**禁止**在这两处之外产出入库。
- **`API-ITEM-002`/`003`（B5）**：库存只读遍历与移除（`GATHER` 处理时的件数操作，`34` 第 48 行已列 `MOD-ECO` 为调用方）；**尸体到白骨不删实例**（取空判定需骨架仍在，`ADR-S-0015` D-1 推论三）。
- **`API-ITEM-018`（B5）**：尸体腐坏绑定的投递口（`003` 投一项 `EXP-SPOILAGE`，`SlowdownSourceRowId` 野外为空；`Settler` 由 `MOD-ITEM` 按尸体行类别派生 = `MOD-ECO`，**本模块不传 `Settler`、不写 `RUN-SPOILAGE`**）。
- **`API-ITEM-009`（B5）**：SC 合计的**只读消费**（`TRAIL`）。本模块不发明任何 SC 单件值（数值 owner 在装备侧）。
- **`API-ITEM-010`（B5）**：CW/WP 合计的**只读消费**（`THERMAL`，**只交一半**）。✅已解除〔`ADR-0028`〕`OPEN-0229` ⇒ 后果判定侧不实现；`API-ITEM-010` 的合法消费方自 B9 起 = 本模块 `THERMAL`（`34` 第 81/88 行同批同步）。
- **`API-CHR-009`（B3）**：采集体力消耗的回报口（`GATHER`）。**闸门与恢复取整归 `MOD-CHR`**（✅已解除〔`ADR-0028`〕`OPEN-0223`），本模块只报消耗量。
- **`API-CHT-DIE`（B4）**：采集品质概率与掠食者拖拽概率的唯一入口（`INV-01`）。概率走 `GATHER-*`/`TRAIL-*` 行，**本模块不自掷**。
- **`API-WRL-007`/`010`/`011`（B2）**：绝对模拟秒换算、区块键、格键的唯一来源。**禁止**读实时秒（`ADR-S-0008` D-5）；区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`。
- **`JOB-EXPIRY-TICK`（B2）**：`API-ECO-CARCASS`（`EXP-SPOILAGE`，`Settler = MOD-ECO`）与 `API-ECO-008`（`EXP-RESPAWN`）的**唯一合法驱动方**。本模块**零新 `JOB-*`、零新 `EXP-*` 类别**。
- **`JOB-DAILY-TICK`（B2）**：S5（`API-ECO-DAILY`）的唯一驱动方。
- **消费的 `EVT-*`（一条）**：`EVT-ITEM-005`（声响与惊动）——采掘/投射噪音引怪的索敌侧（↑ `需/23-ecology 第 16.2 节` 采掘噪音、听觉索敌；噪音值 ⛔`OPEN-0008`、掠食者筛选 ⛔`INT-HOSTILITY`）。**不订阅 `EVT-ITEM-004`**：尸体结算经 `JOB-EXPIRY-TICK` 的**直接 `Settler` 回调**（`API-ECO-CARCASS`），不是事件订阅（避免双路径，`GWT-ECO-03`，同 `GWT-FOOD-06`）；`34` 第 168 行原列 `MOD-ECO`/`MOD-FOOD` 为订阅方属 B5 陈旧表述，本批已校正为 `MOD-UI`/`MOD-SAV`。**除此之外不订阅任何事件**。
- **只读内容表**：`DT_EcoCfg`（行组 `CORPSE-SPAN-*`/`CORPSE-STAGE-*`/`SPAWN-*`/`GATHER-*`/`REGEN-*`/`TRAIL-*`，⛔`SEASON-YIELD-*`/`THERMAL-*` 空列；形状见 `68` 第 3 节）+ `TYP-CREATURE-ROW`（`63`，只读 `YieldTotalKg`/`Drops`/`BodySize`/`Hostility`）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoEcoSubsystem : UWorldSubsystem` | **World 级**（单实例，随 World 生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | `RUN-ECO-POPULATION` | 003、008、CARCASS、GATHER、DAILY + 两条 `EVT-ECO-*` 的唯一发布点 |
| `UAnjiaoEcoRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 001、005、009、TRAIL、THERMAL（五条皆可静态单测） |
| （**不设** Actor 级组件） | — | — | — | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。
- **为什么是 World 级而不是 Actor 级**：种群按**区块键**管理（全局一份）、采集节点以**格键**寻址、尸体以**物品实例号**寻址，三者都不是 Actor 引用（`ARC-OWNERSHIP` D-3）。挂到角色 Actor 上会让"换角色后种群是否重置""区块跨角色共享"无处安放。
- **为什么不设 Actor 级组件、不 `SpawnActor`**：生物 Actor 的生成／销毁归**表现层**（`AnjiaoPresentation`／`AnjiaoGame`），按"区块键 + 物种行 ID ↔ Actor"的非持久化映射工作；`AnjiaoSim` 内 grep `SpawnActor` = 0（`ADR-S-0015` D-3）。读档先按行 ID + 计数重建 `RUN-*`，再由表现层补生成。
- **为什么"求值"与"写入"分两个对象**：种群读数、尸体阶段、采集节点读数、SC 索敌、CW/WP 需求档全是"表值 + 现算"的纯函数，分开才能不构造 World 就单测（同 B4 `UAnjiaoStackRules`、B5 `UAnjiaoItemRules`、B8 `UAnjiaoFacilityRules`）；写入侧集中在 Subsystem 才能守住 `RUN-ECO-POPULATION` 的 writer 唯一。
- **判定（可 grep）**：① 本模块 `SpawnActor|DestroyActor` 命中 = 0；② 随机函数调用点 = 0（`INV-01`）；③ HP 加减点 = 0（`INV-02`，本模块无扣血）；④ 对 `RUN-SPOILAGE`／`RUN-WORLD-STATE`／`RUN-ITEM-INSTANCE`／`RUN-INVENTORY` 的赋值点 = 0；⑤ `TYP-HOSTILITY` 成员数 = 0、采集路径无冻结枚举、无 `TYP-CW-BAND`/`TYP-WETNESS`。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-ECO-POPULATION`（`ChunkPopulations` 逐区块逐物种计数 + 枯竭窗口 + 补刷/枯竭绝对截止秒；`GatherNodes` 逐格键采集节点 + 再生绝对秒） | `MOD-ECO`（唯一：003／008／GATHER／DAILY） | `API-ECO-*`、`MOD-UI`、`MOD-ECON`（B12 枯竭→收购价接缝）、`MOD-SAV` | **Y** | `[契约已定]` |
| 尸体阶段与剩余比例、是否枯竭/达上限、种群上限、补刷剩余、可采状态、失温档、区块难度档、SC 追踪距离 | **无人写**（每次现算：内容表 + `now` + `API-WRL-*` + 注入方持有的绝对截止秒） | 经 `API-ECO-*` 查询 | **N**（`ADR-S-0015` D-1；`GWT-ECO-04` 的 grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：`RUN-ECO-POPULATION` 只有 `MOD-ECO`；`RUN-WORLD-STATE`（已探索区块集）只有 `MOD-WRL`，**本模块零写**；`RUN-SPOILAGE`（尸体腐坏绑定）只有 `MOD-ITEM`，**本模块零写**。三者按 writer 分家，同面不同 writer 拆成两个节点（`ADR-S-0015` D-5，同 `67` 的 `SEC-FACILITY` 手法）。
**无发号器**：尸体复用 `MOD-ITEM.NextInstanceId`、种群是 `int32` 计数、采集节点以格键为身份、区块以区块键为键——`RUN-ECO-POPULATION` **零 `Next*Id` 字段**（`ADR-S-0015` D-3）。
**存档面**：`SEC-WORLD`（`10-ARCH/15` 第 2 节清单第 **15** 面，**两个节点** `RUN-WORLD-STATE`＋`RUN-ECO-POPULATION`，本批新增）；`schema_version` 自 **3** 起，v2 槽经 `Migrate_v2_to_v3` 补空集读回**没探索过、没种群事实的世界**（**不得**从 `DT_*` 反推）。**尸体腐坏进度收窄到 `SEC-SPOILAGE`**（#11，B5 已交，writer `MOD-ITEM`）⇒ `SEC-WORLD` **零尸体字段**。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`，`ADR-S-0015` D-2） | — | — | — |

- **本模块只向到期队列投两类**：`EXP-SPOILAGE`（尸体腐坏，`Settler = MOD-ECO`）与 `EXP-RESPAWN`（种群补刷），**均既有类别**（`10-ARCH/13` 第 3.1 节）。
- **尸体阶段/可采/枯竭/补刷剩余都是派生读数，不投非腐坏/补刷到期项、不开进度节拍**：`now` vs 绝对截止秒现算即得（`ADR-S-0015` D-1）；中间阶段（待腐/腐坏）沿不发事件，后果在 `GATHER` 处理时求值。
- S5 由 `JOB-DAILY-TICK`（B2）调用，**本模块不为其新开节拍**；链内**禁止**调任何存档写入口（I-7）。
- **基地卫生取消**（⛔`OPEN-0234`）⇒ 本模块**零每游戏夜相位档结算**（"腐坏尸体每晚扣理智"不实装）；尸体四阶段腐坏计时照常经 `EXP-SPOILAGE` 结算。
- 采集/处理的动作时长归 B10 的 `SM-ACTION-LOCK`，本模块只回报"这是一次工具动作"与体力消耗量。

## 7. 接缝与状态机 / 时序落点

- **状态机**：**本模块不持任何状态机**。尸体四阶段**不是状态机**（阶段是 `f(now, Deadline, span)` 的派生读数，落盘即第二事实源）；枯竭/可采**不是态**（派生 `bool`）。失温档**不建状态机**（✅已解除〔`ADR-0028`〕`OPEN-0229` 后果未裁）。
- **时序**：`SEQ-DAILY-TICK`（`50-SEQ/53`）的 **S5 = `API-ECO-DAILY`**（本批写实）。`SEQ-BOOT`（`50-SEQ/51`）是本批空列的断言落点。**采集/处理不在日链内**（它是独立玩家动作，归 B10 的动作锁定链）；击杀沿（`003`）由 `MOD-CHT`/`SEQ-*`（B10）驱动。
- **架构**：`ARC-OWNERSHIP` D-1（宿主级别）／D-3（禁 Actor 引用 ⇒ 区块键/格键/实例号寻址）／D-5（唯一写入方）／D-7（持久化归属）；`ARC-TOPOLOGY` D-2／D-7；`ARC-TICK` D-4／D-5（到期队列）；`ARC-SAVEPIPELINE`（B7 汇总 + B9 的 `SEC-WORLD` 面）；`ARC-DATAPIPELINE` D-2（本层只定列与类型，行值归内容批次）。
- **口径决策**：`ADR-S-0015`（D-1~D-5，本批新建）；与 `ADR-S-0008`／`0009`／`0011`／`0013`／`0014` 同构（真源最少、派生全算、比率一律千分比定点、缺行即断言）。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7，`schema_version = 3`）；`DT_EcoCfg` 行值落地 → 内容导入批次（⛔`OPEN-0008`）；**CW/WP 失温四档后果** → ✅已解除〔`ADR-0028`〕`OPEN-0229`（本模块 owner，需求层裁后只填 `THERMAL-*` 行 + 补后果判定，签名不变）；**敌意取值域/采集路径枚举** → 需求层立项（⛔`INT-HOSTILITY`/`INT-GATHER-METHOD`）；区块边长 → ✅已解除〔`ADR-0028`〕`OPEN-0221`；季长 → ✅已解除〔`ADR-0028`〕`OPEN-0222`；生物个体实例化/养殖/非伤害产出/陷阱 → 后续批次；区域难度判定/掉落权重 → B13；动作锁定 → B10；料理增益 → B11；定价交易/枯竭→收购价（`INT-DEMAND-DRIFT` `[待立项]`）→ B12；UI 呈现 → B14。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B9 |
|---|---|---|---|
| CW/WP 失温四档后果无定义体（给了梯度/后果表、无 `INT-*` 条目、无结算 owner 定义体） | **`OPEN-0229`**（B9 owner，用户指派） | `API-ECO-THERMAL` 后果判定侧 `[设计中]`：**只交消费形状**，`THERMAL-*` 空列、不建枚举、不动 `API-CHR-007`；缺行即断言报号 | **局部阻塞**：`THERMAL` 后果侧不可交实装；↑ `需/24-equip-item 第 2.6 节` 把 CW 列为首版全量实装 + 验收第一条 ⇒ **首版验收在本号关闭前无法闭合** |
| 敌意取值域待重列（"夜袭"已随暴露度作废） | **`INT-HOSTILITY`** `[待立项]`（`OPEN-0210` 降级） | `TYP-HOSTILITY` **零成员**；`TRAIL` 掠食者筛选读 `Hostility` `FName` 占位 | 不阻塞：SC→追踪距离调制形状照常可交 |
| 采集六路径未立项 | **`INT-GATHER-METHOD`** `[待立项]`（`OPEN-0210` 降级） | `GatherPath` 用 `FName` 占位、**不冻结枚举** | 不阻塞：植物采集 + 尸体处理两条基础链可交 |
| 尸体独立链待并链立项 | **`INT-CARCASS-SPOIL`** `[待立项]`（内容已并入 ①） | 经 `INT-SPOILAGE-MODEL` ① 消费、**不消费独立条目** | 不阻塞：① 层 `[已定]`，尸体四阶段计时可交 |
| 仓储减缓两轴互斥 / 烘干架同轴两值 | **`OPEN-0231`/`0232`**（B8 立） | `CARCASS` 减缓入参**只收来源行 ID**；野外 `SlowdownSourceRowId` 为空即无减缓、span 取 `CORPSE-SPAN-*` 基准 | 只卡**有减缓**那一条路径；野外尸体路径可跑 |
| 区块边长未定 | **`OPEN-0221`**（B2 立） | `CAL-SPACE-CHUNK.CellsPerEdge` 缺值，种群"按区块管理"的**分母待回填**，形状可定、密度不可算 | 不阻塞契约 |
| 季长未定 | **`OPEN-0222`**（B2 立） | `SEASON-YIELD-*` 空列，季节产量倍率不可算 | 不阻塞（首版无季相推进） |
| **基地卫生取消**（用户裁定，本作不采用卫生机制） | **`OPEN-0234`**（本批 L4 新立） | **零实装**：无每游戏夜相位档、无卫生订阅、无基地卫生理智贡献项；尸体四阶段计时仍交 | 不阻塞（已取消即不实装；需求库 `23-ecology 第 1.5 节` 正文作废留痕**待授权**） |
| 一切行值（产量/概率/倍率/时长/系数/体型 span/档边界） | **`OPEN-0008`**（✅已决·**执行已完成**〔需求库第二十八批 `ADR-0029`〕；生物**业务表** `TAB-CREATURES` 162 行已建成可导入〔drops 概率段 ⛔`OPEN-0139`〕，但本表是**本层技术配置表**，其行值仍留空待内容导入批次） | `DT_EcoCfg` 各行组**只定列与行 ID 形状**；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值 | 不阻塞契约，阻塞**可玩** |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0229`/`0231`/`0232`/`0234` 的镜像登记在 `95-DECISION/97-OPEN-S.md`；需求层侧 `OPEN-0234` 由本批 L4 回流立号（`52-OPEN.md`），`OPEN-0221`/`0222`/`0008`/`0210` 是既有号。
>
> **B9 复核后"不登记"的两项**（取证发现需求层**已定**或属**本层工程自决/后续批次**，登记即造假缺口）：
> ① **生物个体实例身份、养殖（第 1.2 节）、非伤害产出/陷阱路径** —— 种群是**聚合计数**（↑ `需/23-ecology 第 1.7 节`），这些路径需要"活着的那一只"的实例身份，而全库无生物个体实例节点 ⇒ 属**后续批次**（生物个体实例化）+ 本层工程自决，**不是需求层缺口、不立号**；本批 `GATHER` 对这类路径返回失败原因 ID、不写表（留接缝）。
> ② **尸体四阶段计时的模型本身** —— ↑ `INT-SPOILAGE-MODEL` ① `[已定]` 已给三层链与尸体存在时长，`INT-CARCASS-SPOIL` 内容已并入 ① ⇒ 计时可交，本层只切 `TYP-CARCASS-STAGE` 四成员符号（不建第二套）。
> **另需报告两项（不立号，需求库正文陈旧表述）**：待立项清单 `INT-GATHER-METHOD` 的降级理由"刀具依赖与品质损失钩子未闭合"已 ✅（第 1.4.2 节 `OPEN-0041`/`0195` 结）；`INT-HOSTILITY` 取值域含已作废的"夜袭" ⇒ **只报不改**（需求库正文，除 L4 回流登记外不动）。

## 9. 可运行验收

**本卡不重抄 `GWT-ECO-01`~`10`**（唯一落点在 `30-CONTRACT/37` 第 8 节，两处并存即第二事实源，L1 层内版）。本卡只补**模块卡层**的四条装配与归属判据：

- **GWT-ECO-M1**（装配边界）：Given 全工程，When grep ① `AnjiaoSim` 的 `.Build.cs` 依赖列表 ② `MOD-ECO` 内的 `SpawnActor|DestroyActor` ③ `UAnjiaoEcoSubsystem` 的注入点，Then ① 不含 UMG／Slate ② 命中 = 0（生物 Actor 生成权唯一在表现层）③ 唯一命中装配根 `AnjiaoGame`。
- **GWT-ECO-M2**（writer 唯一 / 一面两节点）：Given 全工程，When grep ① `RUN-ECO-POPULATION` 的赋值点 ② `MOD-ECO` 内对 `RUN-WORLD-STATE`／`RUN-SPOILAGE`／`RUN-ITEM-INSTANCE` 的赋值点，Then ① 全部命中 `MOD-ECO` ② 命中 = 0（`RUN-WORLD-STATE` 只有 `MOD-WRL`、`RUN-SPOILAGE` 只有 `MOD-ITEM`）。
- **GWT-ECO-M3**（结算唯一入口 / 非订阅）：Given 一件尸体到期，When 追调用栈，Then 结算点只有 `API-ECO-CARCASS`；When grep `MOD-ECO` 内对 `EVT-ITEM-004` 的订阅，Then 命中 = 0（结算经 `JOB-EXPIRY-TICK` 直接 `Settler` 回调）；`API-ECO-DAILY` 的补算也走同一入口。
- **GWT-ECO-M4**（基地卫生零实装，`OPEN-0234`）：Given 全工程，When grep `MOD-ECO` 内的每游戏夜相位档／卫生订阅／"腐坏尸体扣理智"，Then 命中 = 0；`API-CHR-010` 无基地卫生来源的理智贡献项注入；尸体四阶段腐坏计时**照常结算**（与卫生惩罚解耦）。