# 契约组：生态·采集·索敌契约组

<!--HEAD id="CG-ECO" kind="contract" status="契约已定" max_lines="200"
  upstream="INT-BODY-SIZE INT-SC-TRAILEFFECT INT-ZONE-DIFFICULTY INT-SPOILAGE-MODEL INT-HOSTILITY INT-GATHER-METHOD INT-CARCASS-SPOIL INT-GAME-DAY INT-DIE-ROLL INT-QUALITY-TIER INV-01 INV-04 ADR-S-0015 可运行必需"
  req_src="需/20-SYSTEM/23-ecology.md 第 1.4 节 第 1.4.1 节 第 1.4.2 节 第 1.5 节 第 1.6 节 第 1.7 节 需/40-INTERFACE.md INT-SPOILAGE-MODEL 待立项清单 需/20-SYSTEM/24-equip-item.md 第 2.4 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-ECO-001 API-ECO-003 API-ECO-005 API-ECO-008 API-ECO-009 API-ECO-GATHER API-ECO-TRAIL API-ECO-CARCASS API-ECO-THERMAL API-ECO-DAILY EVT-ECO-001 EVT-ECO-002 EVT-ECO-003"
  consumes="MOD-ECO"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0015-ecology-settlement.md 60-DATA-MODEL/68-structs-ecology.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/66-structs-container.md 30-CONTRACT/34-container-item.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/31-time-space.md 50-SEQ/53-daily-tick.md"
  blocks="OPEN-0008 OPEN-0234"
-->

> 本文件的定义体是 `API-ECO-*` / `EVT-ECO-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。号段 `API-ECO-001~099`／`EVT-ECO-001~099` **由本批自己声明**（L10）；此前 `02`／`34`／`66`／`53`／`97` 预引用的 `API-ECO-TRAIL`／`GATHER`／`DAILY` 是本号段内的**具名 ID**，本批兑现（`63` 第 2.4 节 `Drops` 读方 `API-DUN-LOOT` 归 B13，本组只读 `YieldTotalKg`/`Drops` 形状做野外采集产出，不定义掉落权重结算）。
> 状态：`[契约已定]`（2026-11-11 · B9）。口径依据（尸体四阶段与种群窗口全派生、到期队列兑现腐坏与补刷、生态身份不另立发号器、SC／刀具／CW-WP 只消费不定义、`SEC-WORLD` 一面两节点）在 `ADR-S-0015`，字段名在 `68-structs-ecology`，枚举成员在 `61-enums` 第 2.9 节，本文件不重抄。
> ⚠ **准入范围**：本组有三处后果／取值域路径不准入实装——✅已解除〔`ADR-0028`〕`OPEN-0229`（CW/WP 失温四档后果无定义体）使 `API-ECO-THERMAL` 的**后果判定侧**停在 `[设计中]`：只交"消费 `API-ITEM-010` 合计 + 环境需求档比较形状"，**不建 `TYP-CW-BAND`/`TYP-WETNESS`、不填 `THERMAL-*` 值、不动 `API-CHR-007`**。⛔`INT-HOSTILITY` `[待立项]`（敌意取值域待重列、"夜袭"已作废）使 `API-ECO-TRAIL` 的**掠食者筛选**只读 `Hostility` `FName` 占位、**不冻结 `TYP-HOSTILITY` 成员**；SC→追踪距离的调制形状照常可交（↑ `第 1.4.1 节` `[已定]`）。⛔`INT-GATHER-METHOD` `[待立项]`（六路径未立项）使 `API-ECO-GATHER` 的 `GatherPath` 用 `FName` 占位、**不冻结路径枚举**；植物采集与尸体处理两条基础链照常可交。另有 ⛔`OPEN-0234`（**基地卫生已由用户裁定取消，本作不采用卫生机制**）⇒ 本组**零"腐坏尸体每晚扣理智"相位档、零每游戏夜结算**；尸体四阶段腐坏计时本身仍交（`INT-SPOILAGE-MODEL` ① `[已定]`，独立于卫生惩罚）。✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232`（仓储减缓两轴／烘干同轴两值）只卡"尸体**有减缓**"那一条路径——野外 `SlowdownSourceRowId` 为空即无减缓、span 直接取 `CORPSE-SPAN-*` 基准 ⇒ 野外尸体路径可跑；就地分解 `[待定]`（腌制台／风干架／堆肥）留接缝不实现。✅已解除〔`ADR-0028`〕`OPEN-0221`（区块边长）使种群"按区块管理"的**分母待回填**，形状可定、密度不可算。✅已解除〔`ADR-0028`〕`OPEN-0222`（季长）使 `SEASON-YIELD-*` 空列、季节产量倍率不可算。⛔`OPEN-0008`（行数据导入执行面）使 `DT_EcoCfg` 各行值留空。缺口关闭后**只填表**，签名与调用方一字不动。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-SPOILAGE-MODEL` ① 尸体层 | `[已定]` | `API-ECO-CARCASS`（① 层唯一结算方）+ `API-ECO-005` 读数 + `EVT-ECO-001` | 尸体本体与腐坏绑定在 `MOD-ITEM` 的 `RUN-ITEM-INSTANCE`/`RUN-SPOILAGE`（B5 已交，`Settler = MOD-ECO`），本组**只读不写数据面、零腐坏字段**（`ADR-S-0015` D-1/D-2）；② 食材层归 `MOD-FOOD`（`39`）、③ 仓储减缓归 `MOD-BLD`（`36`） |
| `INT-CARCASS-SPOIL` | `[待立项]`（内容已并入 ①） | 经 `INT-SPOILAGE-MODEL` ① 消费，**不消费独立条目** | 独立链已作废、待并链立项（`OPEN-0210` 体检降级，R7 术语唯一）；本组消费 ① 层 `[已定]`，尸体四阶段计时可交 |
| `INT-BODY-SIZE` | `[已定]` | `TYP-CREATURE-ROW.BodySize`（`63`）→ `CORPSE-SPAN-*` 查尸体存在时长 | 体型档复用 B2 已定 `TYP-BODY-SIZE`，本组不建第二套 |
| `INT-SC-TRAILEFFECT` | 数值 `[已定]`（24-equip-item 第 2.4 节）/ 结算 `[已定]`（23-ecology 第 1.4.1 节） | `API-ECO-TRAIL`（**结算 owner**） | SC 合计经 `API-ITEM-009 GetTrailReadout`（`66` `TYP-TRAIL-READOUT`，B5 已交）；系数走 `TRAIL-*` 行，本组不自定义；教学链"裹生皮→被狼群找上门→学鞣革" `[已定]` 不得删 |
| `INT-HOSTILITY` | `[待立项]`（`OPEN-0210` 降级） | `API-ECO-TRAIL` 的掠食者筛选（读 `TYP-CREATURE-ROW.Hostility` `FName` 占位） | 敌意七类取值域待重列、"夜袭"已随暴露度作废 ⇒ `TYP-HOSTILITY` 保持**零成员**（`61` 第 2.6 节），筛选留接缝、不冻结 |
| `INT-GATHER-METHOD` | `[待立项]`（`OPEN-0210` 降级） | `API-ECO-GATHER` 的 `GatherPath`（`FName` 占位） | 六路径 `[初值]`、刀具钩子已 ✅（第 1.4.2 节）但路径枚举未立项 ⇒ 不冻结枚举；植物采集 + 尸体处理两条基础链可交 |
| `INT-QUALITY-TIER` | `[已定]` | `API-ECO-GATHER` 的刀具品质档（复用 `TYP-QUALITY` + `TAB-WEAPONS.DT1~DT3` 行 ID） | 第 1.4.2 节 `OPEN-0041`✅/`OPEN-0195`✅：徒手/DT1/DT2 = 普通、DT3 = 优良（+1 档，唯一提档）；损伤降档与刀具品质档**两条独立结算**，不改掉落数量/概率/单件重/鲜度 |
| `INT-ZONE-DIFFICULTY` | `[已定]` | `RUN-WORLD-STATE.ExploredChunks`（区块键）+ 种群按区块管理 | 区块难度档由位置查得（`TYP-REGION-DIFFICULTY`，`61` 第 2.1 节），本组**只消费读数、不写区域难度判定**（归 B13 `MOD-DUN`）；区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221` |
| `INT-GAME-DAY` | `[已定]` | 尸体 span、补刷周期、枯竭窗口、再生周期一律经 `API-WRL-007` 换绝对模拟秒 | 需求层"天／游戏日"读作游戏内刻度（`ADR-S-0014` D-1 同型）；`AnjiaoSim` 内禁实时秒、禁倒计时字段（`ADR-S-0008` D-5） |
| `INT-DIE-ROLL` / `INV-01` | `[已定]` | 采集品质概率、掠食者拖拽概率经 `API-CHT-DIE` | 概率段是骰子表达式（`TYP-DICE-EXPR`），本组**零随机数自掷** |
| `INV-04` | `[已定]` | `API-ECO-DAILY`（S5 对账）+ 种群击杀/补刷计数 | 日结算一周期一处（I-9），S5 **不是**第二条腐坏/补刷结算路径 |
| ⛔ **CW/WP 失温后果** | 需求层给了梯度/后果表但无 `INT-*` 条目、无结算 owner 定义体 | `API-ECO-THERMAL` 后果判定侧 `[设计中]` | `OPEN-0229`；本组是 owner（用户指派）但**只交一半**（消费形状），不建枚举、不填值、不动三压力闸门 |
| ⛔ **基地卫生** | 需求层 第 1.5 节 `[已定]` 但**用户裁定取消** | **不在本组**（零实装） | `OPEN-0234`；本作不采用卫生机制，尸体四阶段计时仍交 |
| ⛔ **仓储减缓两轴/烘干两值** | 需求层 `[已定]` 与 `[待定]` 各给一轴/同轴两值 | `API-ECO-CARCASS` 减缓入参**只收来源行 ID** | `OPEN-0231`/`0232`；野外空减缓可跑，有减缓路径留接缝（值归 B8 `MOD-BLD` 只读读数） |
| ⛔ **区块边长 / 季长 / 行值** | 需求层未定/未导入 | `CAL-SPACE-CHUNK.CellsPerEdge` / `SEASON-YIELD-*` / `DT_EcoCfg` 各行 | `OPEN-0221`/`0222`/`0008`；形状可定、值留空，缺行即 `SEQ-BOOT` 断言报号 |

**通用约定**（本组共守，逐条不再重复）：
- 本组**零新 `JOB-*`、零新 `EXP-*` 类别**：尸体腐坏走 `EXP-SPOILAGE`（`Settler = MOD-ECO`）、种群补刷走 `EXP-RESPAWN`，均由 `JOB-EXPIRY-TICK` 回调兑现（`ADR-S-0015` D-2）；可采／再生中／枯竭／尸体阶段一律是绝对模拟秒的**派生读数**，本组不投非腐坏/补刷到期项、不开进度节拍。
- **一切系数、概率、时长、档位边界、体型 span 一律 `↑` 需求层或走 `DT_EcoCfg`**：本组正文与实现里不出现任何具体点数、倍率与百分比（grep 到裸数字 = 违 L1，`GWT-ECO-02`）。
- 重量用 `double`（kg）、计数/体力/理智用 `int32`、比率型千分比定点、时刻 `int64` 绝对模拟秒（同 `68`）。
- **生态身份不另立发号器**：尸体复用 `MOD-ITEM.NextInstanceId`、种群是计数、采集节点以格键为身份、区块以区块键为键（`ADR-S-0015` D-3）；`MOD-ECO` **不 `SpawnActor`**（`AnjiaoSim` grep = 0）。

## 2. 定义体

### 2.1 种群与刷新面

#### API-ECO-001 / 003 / 008  `GetChunkPopulation` ｜ `OnCreatureKilled` ｜ `RespawnSettle`  [契约已定]
- 上游：↑ `需/23-ecology 第 1.7 节`（区块种群、补刷周期、种群上限、过度捕猎枯竭）· ↑ `INT-BODY-SIZE` · ↑ `INT-ZONE-DIFFICULTY` · ↑ `INV-04`
- 签名：`TYP-POPULATION-READOUT GetChunkPopulation(TYP-CHUNK-KEY ChunkKey)`；`int64 OnCreatureKilled(FName CreatureRowId, TYP-CELL-KEY DeathCell)`；`void RespawnSettle(TYP-CHUNK-KEY ChunkKey, FName CreatureRowId)`
- 前置条件：`001` 纯查询；`003` 由战斗击杀沿驱动（`MOD-CHT`／`SEQ-*`，B10），`DeathCell` 经 `API-WRL-011` 取得、区块键经 `API-WRL-010` 现算（边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`）；`008` 是 `EXP-RESPAWN` 里 `Settler = MOD-ECO` 的唯一回调入口，由 `JOB-EXPIRY-TICK` 驱动。种群上限/补刷周期/枯竭窗口/阈值/持续/倍率一律走 `SPAWN-*` 行，**不在代码写死**
- 后置条件：`001` 出逐物种 `(当前数, 上限派生, 枯竭派生, 补刷绝对秒)`，上限/枯竭/剩余一律现算不落盘。`003` 依次做：① 尸体生成（`API-ITEM-001 AcquireItem`，尸体内容行由 `CreatureRowId` 派生、映射走内容表）② 尸体腐坏绑定（`API-ITEM-018 BindExpiry`，`SlowdownSourceRowId` 野外为空；`Settler` 由 `MOD-ITEM` 按尸体行类别派生 = `MOD-ECO`，**本组不写 `RUN-SPOILAGE`**）③ 种群 `CurrentCount` −− ④ 枯竭窗口 `WindowKillCount` ++／重锚，`>` 上限 × 阈值即写 `DepletionEndSimSeconds` 并发 `EVT-ECO-002` ⑤ 投／重写 `EXP-RESPAWN`（`RespawnDeadlineSimSeconds`，枯竭期按倍率重写）。`008` 回调：若 `CurrentCount <` 上限则 ++，否则不补刷（达上限不补刷）；补刷后按周期重投下一项
- 幂等 / 副作用：`001` 幂等纯查询；`003` 非幂等（生成尸体 + 改种群 + 投队列 + 发事件）；`008` 按 `(ChunkKey, CreatureRowId, 到期时刻)` 幂等（同项重复回调只 ++ 一次，靠队列项被消费保证）
- 失败语义：`SPAWN-*` 行缺失或区块边长缺值 → `SEQ-BOOT` 断言并报 `OPEN-0221`/`OPEN-0008`；`CreatureRowId` 缺行 → Development 断言；**禁止**回退"上限 = 0"或"永不枯竭"
- 调用方清单：`001` ← `MOD-UI`（种群面板）、`MOD-ECON`（B12 枯竭→收购价接缝 `INT-DEMAND-DRIFT` `[待立项]`）；`003` ← `MOD-CHT`（击杀沿）、`SEQ-*`（B10）；`008` ← `JOB-EXPIRY-TICK`（唯一驱动方）、`API-ECO-DAILY`（S5 对账补算走同一入口）
- ⛔ 缺口：`OPEN-0221`（区块边长→分母）、`OPEN-0008`（`SPAWN-*` 行值）；非伤害产出/陷阱路径所需的**生物个体实例身份**与养殖（第 1.2 节）归后续批次，本批种群是聚合计数

### 2.2 采集面

#### API-ECO-009 / GATHER  `GetGatherNodeReadout` ｜ `Gather`  [契约已定]（`GatherPath` 取值域 ⛔`INT-GATHER-METHOD` `[待立项]`）
- 上游：↑ `需/23-ecology 第 1.4 节`（六路径）· `第 1.4.2 节`（刀具品质档，`OPEN-0041`✅/`OPEN-0195`✅）· `第 1.6 节`（产出七字段）· `第 1.7 节`（植物再生）· ↑ `INT-QUALITY-TIER` · ↑ `INT-DIE-ROLL`
- 签名：`TYP-GATHER-NODE-READOUT GetGatherNodeReadout(TYP-CELL-KEY NodeCell)`；`TYP-GATHER-RESULT Gather(FName GatherPath, int64 TargetInstanceId, TYP-CELL-KEY NodeCell)`
- 前置条件：`009` 纯查询。`GATHER` 的 `GatherPath` ∈ 六路径（`FName` 占位，`INT-GATHER-METHOD` 待立项不冻结）；**植物采集路径用 `NodeCell`**（`TargetInstanceId` = 哨兵）、**尸体处理路径用 `TargetInstanceId`**（`NodeCell` = 哨兵）；动作时长与体力成本的**执行归 B10 动作锁定**，本组只回报体力消耗量（经 `API-CHR-009 SpendVigor`）与"这是一次工具动作"；耗时/体力/刀具品质档映射走 `GATHER-*` 行，植物再生周期走 `REGEN-*` 行
- 后置条件：`009` 出 `(节点行 ID, 可采派生, 再生绝对秒, 产出预览)`。`GATHER`：① 植物采摘 → 产出入库（`API-ITEM-001`）+ 写 `RegenDeadlineSimSeconds`（经 `API-WRL-007`）；连根 → 产出入库 + **移除整条 `GatherNodes`**（资源消失不再生）② 尸体处理（击杀处理/快速宰取）→ 读尸体阶段（`API-ECO-005`）判肉类标签是否已转污物 + 按手持刀具行 ID（`TAB-WEAPONS.DT1~DT3`／徒手）查品质档（复用 `TYP-QUALITY`，DT3 唯一 +1 档）+ 产出入库 + 取空判定；快速宰取按 ↑ `第 1.4 节` 损失骨角内脏、皮毛降一档 ③ 产出数量/概率读 `TYP-CREATURE-ROW`（`63`）的 `YieldTotalKg`/`Drops`，概率段经 `API-CHT-DIE`（`INV-01`），单件重/鲜度/标签查内容行 ④ 体力经 `API-CHR-009`。**损伤降档与刀具品质档两条独立结算，不合并**
- 幂等 / 副作用：`009` 幂等纯查询；`GATHER` 非幂等（产出入库 + 改节点/尸体 + 扣体力 + 掷骰流水进位）
- 失败语义：`GATHER-*`/`REGEN-*` 行缺失 → `SEQ-BOOT` 断言并报 `OPEN-0008`；`GatherPath` 非六路径占位 → 断言；**禁止**回退"品质 = 普通"或"必掉"；非伤害产出/陷阱路径若需生物个体实例而该身份未立项 → 返回失败原因 ID、**不写表**（留接缝，不猜实现）
- 调用方清单：`009` ← `MOD-UI`（采集点高亮）、`GATHER`；`GATHER` ← `MOD-UI`（采集/处理动作）、`SEQ-*`（B10 动作锁定）
- ⛔ 缺口：`INT-GATHER-METHOD` `[待立项]`（路径枚举不冻结，`OPEN-0210` 降级）；`OPEN-0008`（行值）；非伤害产出/陷阱的生物个体实例与养殖归后续批次；就地分解 `[待定]` 不实现

### 2.3 尸体腐坏结算面（`INT-SPOILAGE-MODEL` 的 ① 层）

#### API-ECO-005 / CARCASS  `GetCarcassReadout` ｜ `SettleCarcass`  [契约已定]
- 上游：↑ `INT-SPOILAGE-MODEL` ① 层 · ↑ `需/23-ecology 第 1.5 节`（尸体存在时长 by 体型、四阶段、腐坏惩罚、掠食者拖拽）· ↑ `ADR-S-0015` D-1/D-2 · ↑ `ADR-S-0011` D-5（到期队列复用）
- 签名：`TYP-CARCASS-READOUT GetCarcassReadout(int64 InstanceId)`；`TYP-CARCASS-SETTLE SettleCarcass(int64 InstanceId)`
- 前置条件：**`CARCASS` 是 `EXP-SPOILAGE` 里 `Settler = MOD-ECO` 的唯一结算入口**（`13` 第 3.1 节），由 `JOB-EXPIRY-TICK` 回调驱动（**镜像 `39` 的 `API-FOOD-013`**），本组零新 `JOB-*`；绑定明细（`DeadlineSimSeconds`、`SlowdownSourceRowId`、`Settler`）由 `MOD-ITEM` 的 `RUN-SPOILAGE` 持有（B5 已交），本组**只读不写**；`005` 允许查白骨件（它没被删）。**结算只经 `Settler` 回调，不经 `EVT-ITEM-004` 订阅**——那是 `MOD-ITEM` 回调分派后的通用通知，不是第二条结算路径（避免双路径，同 `GWT-FOOD-06`）
- 后置条件：**阶段与剩余比例是"当前模拟秒 vs 一条绝对截止时刻"的纯派生读数**（`ADR-S-0015` D-1）——span = `CORPSE-SPAN-*`（by 体型，经 `API-WRL-007`）× `SlowdownSourceRowId` 指的减缓倍率（野外为空即无减缓），剩余比例 = `(Deadline − now) ÷ span`，阶段查 `CORPSE-STAGE-*` 行（`TYP-CARCASS-STAGE` 四成员，`61` 第 2.9 节）；**本组零腐坏字段、不持进度、不持死亡时刻**。`CARCASS` 副作用只有两项：发 `EVT-ECO-001`（一次）+ 回报结算事实；**中间阶段（待腐/腐坏）沿不发事件**（后果在处理时求值）；**腐坏惩罚**（肉类标签食材→污物）是 `GATHER` 处理时的读判定、不是阶段字段；**尸体到白骨仍持久不删实例**（取空判定需骨架仍在）。掠食者拖拽（野外超时 + 半径内高等级掠食者）概率经 `API-CHT-DIE`（值 ⛔`OPEN-0008`），拖走后位置改写与血迹追踪归表现层/B13，本组只交"是否被拖走"判定形状
- 幂等 / 副作用：`CARCASS` **按到期时刻幂等**（同实例同截止重复调用只发一次事件，靠队列项被消费保证）；`005` 幂等纯查询
- 失败语义：`CORPSE-SPAN-*`/`CORPSE-STAGE-*` 行缺失或档区间不连续 → `SEQ-BOOT` 断言并报号；`SlowdownSourceRowId` 非空而减缓倍率缺行 → 断言并报 `OPEN-0231`/`OPEN-0232`，**禁止**按"倍率 = 1"继续跑；`SlowdownSourceRowId` **为空即无减缓**，span 直接取 `CORPSE-SPAN-*` 基准 ⇒ 野外路径不受两号影响；**不可腐坏**清单里的行**根本没有绑定**（表行差异，不是 `CARCASS` 的分支）
- 调用方清单：`CARCASS` ← `JOB-EXPIRY-TICK`（唯一驱动方）、`API-ECO-DAILY`（S5 对账补算走同一入口）；`005` ← `GATHER`（处理时判阶段与污物）、`MOD-UI`（尸体阶段条）
- ⛔ 缺口：`OPEN-0231`/`0232`（只卡有减缓那一条路径）；`OPEN-0008`（行值）；就地分解 `[待定]`（腌制台/风干架/堆肥延长存在时长）留接缝不实现；基地卫生"腐坏尸体每晚扣理智"**已取消**（`OPEN-0234`），本组零实装

### 2.4 索敌与失温面

#### API-ECO-TRAIL / THERMAL  `GetTrailEffect` ｜ `GetThermalDemand`  [契约已定] · **TRAIL 的掠食者筛选 ⛔`INT-HOSTILITY` `[待立项]`** · **THERMAL 的后果判定侧 `[设计中]`**（✅已解除〔`ADR-0028`〕`OPEN-0229`）
- 上游：↑ `INT-SC-TRAILEFFECT`（数值 24-equip-item 第 2.4 节 / 结算 23-ecology 第 1.4.1 节）· ↑ `需/23-ecology 第 1.4.1 节`（SC 调制、教学链）· ↑ `需/24-equip-item 第 2.2/2.3 节`（CW/WP，需求层无 `INT-*` 条目）· ↑ `ADR-S-0015` D-4
- 签名：`TYP-TRAIL-EFFECT GetTrailEffect(int64 CharacterInstanceId, FName CreatureRowId)`；`TYP-THERMAL-DEMAND GetThermalDemand(int64 CharacterInstanceId)`
- 前置条件：两者都是**只读消费**——`TRAIL` 消费 `API-ITEM-009 GetTrailReadout` 的 `ScTotal`（`66` `TYP-TRAIL-READOUT`，B5 已交），`THERMAL` 消费 `API-ITEM-010 GetThermalReadout` 的 `CwTotal`/`WpTotal`（`66` `TYP-THERMAL-READOUT`，B5 已交）；本组不发明任何单件值。`TRAIL` 的掠食者筛选读 `TYP-CREATURE-ROW.Hostility`（`FName` 占位，⛔`INT-HOSTILITY` 待立项、取值域待重列）；SC 调制系数/基准索敌走 `TRAIL-*` 行。`THERMAL` 的环境需求档（群系 + 昼夜 + 天气合成）与失温四档后果一律 ✅已解除〔`ADR-0028`〕`OPEN-0229`
- 后置条件：`TRAIL` 出 `(追踪距离 = 基准索敌 ×(1 + ScTotal × 系数), 夜间遭遇修正, 是否掠食者派生)`——**仅主动/夜行敌对掠食者受调制**（筛选待 `INT-HOSTILITY` 立项），温顺/中立/警戒/护崽/群卫不受 SC 影响；教学链"裹生皮→SC 提高→追踪距离提高→当晚被狼群找上门→学鞣革" `[已定]` 不得删；鞣制后 SC 归零、香腺覆盖剂降 SC 并持续一定游戏日（数值 ↑ `INT-SC-TRAILEFFECT`，`OPEN-0175`✅生态口径）。`THERMAL` **只出** `(CwTotal/WpTotal 合计转交, 环境 CwDemand/WpDemand 比较形状)`——**四档后果 ⛔ 不建枚举、不填值、不投递任何后果**（不建状态、不动 `API-CHR-007`、不加 `TYP-*` 成员）
- 幂等 / 副作用：两者幂等纯查询，无副作用；**读数一律不落盘**
- 失败语义：`TRAIL-*` 行缺失 → 断言报 `OPEN-0008`；`THERMAL` 的 `CW-*`/`WP-*` 或环境需求档行缺失 → `SEQ-BOOT` 断言并报 `OPEN-0229`，**禁止**按"需求档 = 0"继续跑（那等于宣布永不失温）；`OPEN-0229` 未关闭前 `THERMAL` 后果侧只交比较形状、**不产生任何状态变化**（L3/L7，`GWT-ECO-06`）
- 调用方清单：`TRAIL` ← `MOD-ECO` 索敌（掠食者追踪距离与夜间遭遇概率）、`MOD-UI`；`THERMAL` ← `MOD-UI`（合计显示，⛔ 后果 `OPEN-0229`）；`API-ITEM-010` 的合法消费方自 B9 起 = 本组 `THERMAL`（`34` 第 81/88 行同批同步）
- ⛔ 缺口：`OPEN-0229`（`THERMAL` 后果判定侧，**局部阻塞**）；`INT-HOSTILITY` `[待立项]`（`TRAIL` 掠食者筛选取值域，`OPEN-0210` 降级）；`OPEN-0008`（`TRAIL-*` 行值）

### 2.5 日结算面

#### API-ECO-DAILY  `DailySettlement(AnchorSimSeconds)`  [契约已定]（= `SEQ-DAILY-TICK` **S5**）
- 上游：↑ `INT-SPOILAGE-MODEL` · ↑ `需/23-ecology 第 1.7 节` · `50-SEQ/53` S5 行（**B9 已写实**）· ↑ `INV-04`
- 签名：`TYP-ECO-DAILY-OUTCOME DailySettlement(int64 AnchorSimSeconds)`
- 前置条件：幂等键 = S0 的 `AnchorSimSeconds`（已处理即短路，同 `API-CHR-DAILY`/`API-FOOD-DAILY`）
- 后置条件：**S5 不是第二条腐坏/补刷结算路径**（I-9 一周期一处结算）——只做四件可断言的事：① **对账补算**：断言所有 `Settler = MOD-ECO` 且 `Deadline ≤ Anchor` 的 `EXP-SPOILAGE`/`EXP-RESPAWN` 项均已结算，未结算的**经同一入口**（`API-ECO-CARCASS`/`008`）补算，不另开链 ② **植物再生节点推进**（`GatherNodes` 里 `RegenDeadline ≤ Anchor` 的转可采，派生读数）③ **枯竭窗口归零与恢复**（`WindowKillCount` 超窗重锚、`DepletionEnd ≤ Anchor` 的恢复补刷周期）④ 回报"N 项未完成"给 S8。**明确不做**：日代谢（S4 经 `API-FOOD-016`）、生产产出（S3 经 `API-BLD-DAILY`）、基地卫生"腐坏尸体每晚扣理智"（**已取消 `OPEN-0234`**，且那是每游戏夜相位档不是日链）
- 幂等 / 副作用：按 `AnchorSimSeconds` 幂等；副作用 = 补算所经的 `CARCASS`/`008` 的副作用
- 失败语义：对账不平（有过期项未结算且补算失败）→ Development 断言、Shipping 记入 S8 未完成计数（同 `53` 第 4 节）；**禁止**静默把过期项标记为已结算
- 调用方清单：`JOB-DAILY-TICK`（唯一）
- ⛔ 缺口：`OPEN-0222`（季长→`SEASON-YIELD-*` 空列，季节产量倍率不可算；S5 首版无季相推进）

## 3. 本组事件（`EVT-ECO-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-ECO-001` `OnCarcassSettled` | `TYP-CARCASS-SETTLED`（实例号 + 行 ID + 结算前阶段 + 绝对时刻） | `MOD-ECO`（`API-ECO-CARCASS` 的到期沿，唯一发布点） | `MOD-UI`（尸体阶段提示）、`MOD-BLD`（堆肥／炼金线入料校验） |
| `EVT-ECO-002` `OnPopulationDepleted` | `TYP-POPULATION-DEPLETED`（区块键 + 物种行 ID + 枯竭到期绝对秒） | `MOD-ECO`（`API-ECO-003` 进入枯竭沿，唯一发布点） | `MOD-UI`（枯竭提示）、`MOD-ECON`（B12 枯竭→收购价，`INT-DEMAND-DRIFT` `[待立项]` 接缝） |
| `EVT-ECO-003` `OnCreatureAggro` | `TYP-CREATURE-AGGRO`（生物实例号 + 物种行 ID + 目标角色实例号 + 索敌进入绝对模拟秒；**只带事实，不带追踪距离/伤害**） | `MOD-ECO`（索敌进入沿，唯一发布点，**B14 新增**） | `MOD-INP` 门控侧（**同刻直调** `API-INP-007 ReportCombatAnchor(ENEMY_AGGRO,...)`，战斗态锚点③，`ADR-S-0021` D-4）· `MOD-UI`（索敌提示）。⚠ 「敌对」筛选沿用 `FName Hostility` 占位 + ⛔`INT-HOSTILITY`（取值域未立项）；门控**不订阅本事件**（直调，保持零订阅） |

**发布纪律**：① 载荷只带**事实**（谁、什么、何时），**不带结算结果**——`EVT-ECO-001` 不带"这次产出多少肉"（那是 `GATHER` 的返回值）。② **中间阶段沿不发事件**（待腐/腐坏是派生读数，后果在处理时求值，见 `CARCASS` 后置）；尸体"可处理"本身也不发事件（派生读数），`EVT-ECO-001` 发在**到期结算**那一次回调。③ 快进跨多个到期项 → **逐项各发一条**（与 `EVT-ITEM-004`/`EVT-FOOD-002` 同口径：腐坏是玩家要逐件看见的事实）；同一区块快进中多次进入枯竭只发最终一条 `EVT-ECO-002`。④ 载荷**一律不落盘**（`68` 第 2.3 节）。⑤ **基地卫生取消**（`OPEN-0234`）⇒ 本组不发任何"腐坏尸体扣理智"事件、`MOD-FOOD` 的 `EVT-FOOD-002` 不再订阅 `MOD-ECO` 卫生（`39` 第 136 行同批同步）。

## 8. 可验收断言（GWT-ECO-*，交实装转自动化测试）

- **GWT-ECO-01**（零新 `JOB-*`、零新 `EXP` 类别）：Given `MOD-ECO`，When grep `JOB-` 与任何 `FTimerHandle|SetTimer|Tick(` 驱动的周期结算，Then 命中 = 0；When 枚举本组向 `RUN-EXPIRY-QUEUE` 投递的类别，Then **只有 `EXP-SPOILAGE`（`Settler = MOD-ECO`）与 `EXP-RESPAWN` 两种**（均既有类别）；尸体阶段/可采/枯竭/补刷剩余均能按绝对模拟秒**现算**，`RUN-ECO-POPULATION`/`RUN-WORLD-STATE` 里 grep `Progress|Remaining|IsDepleted|IsAtCap|IsGatherable|CarcassStage` 命中 = 0。
- **GWT-ECO-02**（无裸数值）：Given 本组正文、`20-MODULE/28` 与 `MOD-ECO` 实现，When grep 恢复量/概率/倍率/时长/系数/体型 span 类字面量（不含 `[技术值]` 与行 ID），Then 命中 = 0；每个数都能指到 `↑` 或 `DT_EcoCfg` 的一行。
- **GWT-ECO-03**（尸体结算唯一入口）：Given 一件尸体到期，When 追调用栈，Then 结算点只有 `API-ECO-CARCASS`；`MOD-ITEM` 只持数据不结算、`API-ECO-DAILY` 补算也走同一入口、**不经 `EVT-ITEM-004` 订阅结算**（grep 第二条结算路径 = 0）。
- **GWT-ECO-04**（派生量不落盘）：Given 全工程，When grep `RUN-*` 中名为 `CarcassStage|RemainingRatio|IsDepleted|IsAtCap|PopulationCap|RespawnRemaining|IsGatherable|ThermalBand|DeathSimSeconds` 的字段，Then 命中 = 0；持久化的生态面只有 `RUN-WORLD-STATE.ExploredChunks` 与 `RUN-ECO-POPULATION` 的事实字段（计数 + 绝对截止秒）。
- **GWT-ECO-05**（骰子唯一入口，`INV-01`）：Given 全工程，When grep `MOD-ECO` 内的 `FMath::Rand|FRandomStream`，Then 命中 = 0；采集品质概率与掠食者拖拽概率全部经 `API-CHT-DIE`。
- **GWT-ECO-06**（接缝不猜值）：Given `DT_EcoCfg` 的 `THERMAL-*`/`SEASON-YIELD-*`/`SPAWN-*` 为空列、`CAL-SPACE-CHUNK.CellsPerEdge` 缺值，When 启动 `SEQ-BOOT` 并分别触发 ①一次失温后果判定 ②一次按区块种群查询 ③一次季节产量求值，Then 三处断言失败并报出 `OPEN-0229`（第一处）、`OPEN-0221`（第二处）、`OPEN-0222`/`OPEN-0008`（第三处）；`THERMAL` 后果侧**不产生任何状态变化**；**不得**按任何默认值继续跑（L3）。
- **GWT-ECO-07**（三轨等价）：Given 同一起点，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的尸体结算次数、种群补刷次数、枯竭窗口、`EVT-ECO-*` 条数逐项相等；快进跨越 N 个到期时刻 → `CARCASS`/`008` 恰被调 N 次。
- **GWT-ECO-08**（基地卫生零实装，`OPEN-0234`）：Given 全工程，When grep `MOD-ECO` 内的"腐坏尸体扣理智"相位档/每游戏夜结算/卫生订阅，Then 命中 = 0；基地内堆放腐坏尸体**不产生任何理智贡献项**（`API-CHR-010` 无基地卫生来源的注入）；尸体四阶段腐坏计时**照常结算**（与卫生惩罚解耦）。
- **GWT-ECO-09**（SC/刀具/CW-WP 只消费不定义）：Given 全工程，When grep `MOD-ECO` 内的 SC 单件值定义/刀具品质倍率自定义/CW-WP 单件值定义，Then 命中 = 0；SC 合计经 `API-ITEM-009`、CW/WP 合计经 `API-ITEM-010`、刀具品质档复用 `TYP-QUALITY` + `TAB-WEAPONS.DT1~DT3`；`TYP-HOSTILITY` 成员数 = 0、采集路径无冻结枚举。
- **GWT-ECO-10**（S5 判据 + writer 唯一）：Given 一个锚点，When 连续两次调 `API-ECO-DAILY`，Then 第二次短路；When 链跑完，Then 不存在"已过期却未结算"的 `EXP-SPOILAGE`/`EXP-RESPAWN` 项；When grep `RUN-WORLD-STATE` 的 writer，Then 只有 `MOD-WRL`；`RUN-ECO-POPULATION` 只有 `MOD-ECO`；`RUN-SPOILAGE` 只有 `MOD-ITEM`（`MOD-ECO` 零写入）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*` 或指到 `DT_EcoCfg` 的一行）；给未定项拍值（L3）——本组红线：**不得给 `OPEN-0229` 填 CW/WP 环境需求档或失温四档后果**、**不得给 `OPEN-0221` 定区块边长**、**不得给 `OPEN-0222` 定季长**、**不得给 `OPEN-0231` 择轴**、**不得给 `OPEN-0232` 择值**、**不得给 `OPEN-0008` 提前落任何行值**、**不得实装 `OPEN-0234` 已取消的基地卫生**。
- 给 `TYP-HOSTILITY` 补成员（`INT-HOSTILITY` `[待立项]`，零成员接缝；**显式推翻 B8 回执三第 7 项展望**）；冻结采集六路径枚举（`INT-GATHER-METHOD` `[待立项]`，`FName` 占位）；建 `TYP-CW-BAND`/`TYP-WETNESS` 失温枚举。
- 自掷随机数（`INV-01`）；自算伤害或自建扣血通道（`INV-02`，本组无扣血）；在本模块求叠加或自实现"池内取最高"（唯一实现 `API-CHT-003`）。
- 新开 `JOB-*` 或新 `EXP-*` 类别；为尸体腐坏/种群补刷/采集再生各开一个节拍；把到期时刻存成剩余量而非绝对模拟秒；持尸体进度/死亡时刻字段；在 `AnjiaoSim` 内用实时秒（`ADR-S-0008` D-5）。
- 写 `RUN-SPOILAGE` 的任何字段（writer 唯一 = `MOD-ITEM`，`ARC-OWNERSHIP` D-5）；写 `RUN-WORLD-STATE`（writer = `MOD-WRL`）；给尸体或种群另立发号器；`SpawnActor`（`AnjiaoSim` grep = 0）；跨模块删尸体实例（白骨仍持久）。
- 在 S5 里做日代谢（S4）、生产产出（S3）或基地卫生（**已取消 `OPEN-0234`**）；实装"腐坏尸体每晚扣理智"相位档或任何每游戏夜结算。
- 用 `FString` 传阶段/路径/品质档/生物行 ID；把 `Readout`/`Band`/事件载荷塞进任何 `RUN-*`；用数组下标或 `TObjectPtr<AActor>` 当身份（只准 `FName` 行 ID + `int64` 实例号 + 格键/区块键）。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/28` 第 4 节）；在本文件写采集/处理的动作锁定与输入门控（归 B10）；写区域难度判定（归 B13 `MOD-DUN`，本组只消费 `INT-ZONE-DIFFICULTY` 读数）；写养殖个体（第 1.2 节归后续批次）；写料理增益位面（归 B11）；写定价与交易（归 B12）；写食材三层（归 `MOD-FOOD` `39`）。