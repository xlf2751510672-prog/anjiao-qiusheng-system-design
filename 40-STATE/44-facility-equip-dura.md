# 状态机：设施状态机（含两层损耗）｜ `SM-FACILITY-STATE`

<!--HEAD id="SM-FACILITY-STATE" kind="state" status="契约已定" max_lines="150"
  upstream="INT-DURA-MODEL INT-DRIVE INT-TIER INT-FOOTPRINT INT-CRAFT-MULT INT-GAME-DAY INT-SAVE INV-04 INV-07"
  req_src="需/20-SYSTEM/21-building.md 第 1.3 节 第 3 节 第 3.5 节 第 4.0.5 节 第 5 节"
  provides="SM-FACILITY-STATE" consumes="MOD-BLD MOD-FOOD MOD-ITEM MOD-WRL MOD-UI MOD-ECON"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 40-STATE/47-equip-dura.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/67-structs-facility.md 10-ARCH/13-tick-scheduling.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md"
  blocks="OPEN-0008"
-->

> 状态：`[契约已定]`（2026-11-11 · B8）。B5 交下的三条待写项——**损耗层 L2 耗材税、损耗层 L3 状态衰减、设施侧不共用 `API-ITEM-011`**——本批写实（口径在 `ADR-S-0014` D-3，字段名在 `67-structs-facility` 第 2.1／2.4 节，写入口在 `36` 的 `API-BLD-*`，本文件只定态与守卫，不重抄）。
> ⚠ **留痕（B5）**：本文件自 B5 起收为 `SM-FACILITY-STATE` 独占，`SM-EQUIP-DURA` 已迁至 `40-STATE/47-equip-dura.md`（`[契约已定]`）——理由是需求层明令两侧**彻底解耦**（↑ `需/24-equip-item 第 3.5 节`＋↑ `ADR-0006`）。**节点 ID 未变**，那次是定义位置迁移、不是改派；**文件名不改**（B8 亦不改）。
> **本机是派生态机**（`ADR-S-0014` D-3，手法同 `ADR-S-0009` D-2 与 `47` 的派生档位机）：四态里只有 `RUBBLE` 由落盘事实 `IsRubble` 直接给，其余三态一律由 `(BuildDeadlineSimSeconds, FuelSlotItemInstanceId → 该实例的 Quantity, WEAR-L3-* 档)` **现算**；"迁移"的唯一意义是**沿** = `EVT-BLD-001` 的发布点。**本机零状态位、零持久化字段**。
> 表内**不写任何数字**（L1）：停产档与档边界一律以 `WEAR-L3-*`／`BUILD-*`／`DEMOLISH-*` 行 ID 表达；退料率、降速系数、工时阈值语义 ↑ `需/21-building 第 3 节`。
> 态名在 `61-enums` 第 2.8 节的 `TYP-FACILITY-STATE` 定死。**本机是逐件的**：每件设施各自一台，态与沿都带 `FacilityInstanceId`（不是格键、不是数组下标，`ADR-S-0014` D-4）。
> **记号纪律**：一律写"损耗层 L2／L3"与"火源线（L1 线）"，**禁止**裸写 `L1`／`L2`／`L3`——它与需求层的升级线 `L1~L23` 是两套完全不同的记号（↑ `需/21-building 第 4.0.5 节` 命名冲突警示）。

## 1. 状态集与初态

| SM | 态数 | 态集（`TYP-FACILITY-STATE` 成员） | 初态（`API-BLD-003` 发号那一刻） | 初态依据 |
|---|---|---|---|---|
| `SM-FACILITY-STATE` | 4 | `UNDER_CONSTRUCTION` / `OPERATIONAL` / `HALTED` / `RUBBLE` | `UNDER_CONSTRUCTION` | ↑ `需/21-building 第 3.1 节`（选位 → 预览 → 确认 → 开工锁工时）；**预览不建态**——零实例号零占格（`API-BLD-001`） |

- **完备且互斥**：四态覆盖一件设施从发号到移除的整个生命期，任一时刻恰属一态。**判定优先级 = `RUBBLE` ＞ `UNDER_CONSTRUCTION` ＞ `HALTED` ＞ `OPERATIONAL`**（残骸件即使槽空也不是"停产"，在建件即使槽空也还没到"出不出活"的问题）；优先级写死在本机，**不落盘、不入表**。
- **无 `UNKNOWN`**：`WEAR-L3-*`／`PRODUCTION-*`／`BUILD-*` 缺行 = 配置未就绪 → `SEQ-BOOT` 断言失败并报号，**不得**默认 `OPERATIONAL`（同 `47` 第 1 节手法，`ADR-S-0012` D-1）。
- **无「预览」「已拆除」两态**：拆除／清理残骸**移除整条实例**（`API-BLD-007`，发号器不回退）⇒ 本机对它**不再建态**，这不是"进入终态"。终态在本机不存在——只有"有实例"与"无实例"。
- **无 `DAMAGED`／`DISREPAIR`／`DEACTIVATED`**：损耗层 L1（结构耐久）已取消（↑ `ADR-0006`，`OPEN-0096` ✅）⇒ 设施**没有 HP 条**，也就没有"受损档"与"失修档"（`61-enums` 第 2.8 节同条）；不出活只有 `HALTED` 一个派生态。
- **残骸仍占格**：`RUBBLE` 不清 `OccupiedCells` ⇒ 清理前 `API-BLD-001` 对该格恒报冲突；重建走第 2 节第 1 行、拿到**新实例号**（旧号不复用）。
- **损耗层 L3 不是本机的态轴**：逐维度（窑壁／炉衬／滤芯／菌种／地力／弦／舒适度…）的值与档在 `RUN-FACILITY-WEAR`，沿由 `EVT-BLD-004` 单独发；它**只在一种情形下影响本机**——某维度衰减到行声明的停产档 ⇒ 本机守卫读到即 `HALTED`。**L3 自身不构成本机的态**（否则每加一件设施就要改一次状态机，而维度集合是随行增删的，`67` 第 2.4 节）。

## 2. 迁移表

**通用列口径**：`触发` 只允许三类源——① `API-BLD-*` 的写入口（`003`／`004`／`005`／`007`／`010`／`011`~`013`）② `EXP-BUILD`／`EXP-PRODUCTION` 的到期回调（`10-ARCH/13` §3.1，**本模块零新 `JOB-*`**）③ `SEQ-DAILY-TICK` 的 S3（`API-BLD-DAILY` 的损耗层 L2 每日税）。`守卫` 必须是**可判定谓词**：写成"某字段等于哨兵值"或"某读数落入某行"，禁止"快塌了"这类不可判定条件（L3）。

| 现态 | 触发（`API-*`/回调/链步） | 守卫（必须可判定） | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| —（无实例） | `API-BLD-003 BeginBuild` | `API-BLD-001` 可放 ∧ `API-BLD-002` 报价仍成立 ∧ `API-CHR-006` 体力非零且饥饿达标 | **原子**扣全部材料（任一料失败即整单回滚）＋发实例号（`NextFacilityInstanceId` 进位）＋写 `OccupiedCells`＋经 `API-WRL-007` 写 `BuildDeadlineSimSeconds`＋投一项 `EXP-BUILD` | `UNDER_CONSTRUCTION` | ↑ `需/21-building 第 3.1／3.2／3.4 节` · `INT-FOOTPRINT` |
| `UNDER_CONSTRUCTION` | `EXP-BUILD` 到期回调 → `API-BLD-005 FinishBuild` | `BuildDeadlineSimSeconds ≤ now`（回调本身即证；**只准由回调调用**） | 清截止为哨兵＋**此时才扣一次饥饿**（`API-CHR-008`）＋发 `EVT-BLD-002`＋同步 `RUN-FACILITY-STORAGE`（若该件是仓储宿主） | `OPERATIONAL`；**若落成本刻 L2 槽即为空则直接判 `HALTED`**（同一次求值，只发一条沿） | ↑ 第 3.4 节 · `ADR-S-0014` D-2 推论三 |
| `UNDER_CONSTRUCTION` | `API-BLD-004 InterruptBuild`（移除路径） | `ReasonRowId` 区分**玩家放弃**与**被砸**（两条退料率不同，B12 调被砸路径） | 按 `DEMOLISH-*` 行退料＋撤 `EXP-BUILD` 项＋**移除整条实例** | —（本机对该实例终止；发号器不回退） | ↑ 第 3.1／3.4 节 |
| `UNDER_CONSTRUCTION` | `API-BLD-004`（降速路径，**非移除**） | 体力为零 ∧ 未完工（体力不足 ⇒ 降速，↑ 第 3.2 节） | **重写** `BuildDeadlineSimSeconds` = `now ＋ 剩余 × 降速系数`（系数 ↑ `BUILD-*` 行）＋撤旧到期项、投新项。**不存累计工时、不存剩余量** | `UNDER_CONSTRUCTION`（**本态不变**） | ↑ 第 3.2 节 · `ADR-S-0014` D-2 推论三 |
| `OPERATIONAL` | S3 `API-BLD-DAILY` 的损耗层 L2 每日税 | 税扣后 `FuelSlotItemInstanceId` 指向的实例 `Quantity` 归零，或该字段已为哨兵（空槽） | **只发沿、不写任何状态位**；停产期间**不产生新的到期项** | `HALTED` | ↑ 第 1.3 节「槽空了就不出活」· `ADR-S-0014` D-3 |
| `HALTED` | `API-BLD-010 FeedFuel`（**损耗层 L2 的唯一入口**） | 投入件行 ID 与该件驱动类相容（`TYP-DRIVE`，行常量）∧ 槽未满 ∧ `Count ≥ 1` | 换 `FuelSlotItemInstanceId` 指向（**旧件余量不并入**——并入即自建第二份堆叠规则，归 `API-ITEM-004`）＋从库存移除投入件＋重投到期项 | `OPERATIONAL` | ↑ `INT-DRIVE` · 第 1.3 节 |
| `OPERATIONAL`／`HALTED` | `API-BLD-014 SettleWear`（**损耗层 L3 唯一 writer**） | 某维度 `CurrentValue` 落入 `WEAR-L3-*` 行声明的**停产档** | 发 `EVT-BLD-004`（L3 自己的沿）＋本机守卫重判后发 `EVT-BLD-001` | `HALTED` ⛔`OPEN-0008`：档边界无值 ⇒ **本行守卫可写不可判**，缺行即断言报号、**不猜** | ↑ 第 1.3 节 · `ADR-S-0014` D-3 |
| 任一态 | B12 聚落袭击的离散后果（写 `IsRubble`） | `IsRubble` 由 `false` → `true`（**本机只读它、不判它**） | 撤该件名下所有到期项与槽＋发 `EVT-BLD-001`；`OccupiedCells` **保留** | `RUBBLE` | ↑ 第 3.5／3.6 节（判定与选中权重归 B12） |
| `RUBBLE` | `API-BLD-007 ExecuteTeardown(CLEAR_RUBBLE)` | `IsRubble = true`（对非残骸件调本模式 = 断言） | 扣工时对应体力（`API-CHR-009`）＋按 `DEMOLISH-*` 行退料（含废料）＋**移除整条实例**＋撤到期项与槽＋同步 `RUN-FACILITY-STORAGE`＋发 `EVT-BLD-001` | —（本机对该实例终止） | ↑ 第 3.5 节 |
| `OPERATIONAL`／`HALTED` | `API-BLD-007 ExecuteTeardown(DEMOLISH)` | 件存在（`RUBBLE` 件走上一行的 `CLEAR_RUBBLE`） | 同上退料与移除 | —（终止） | ↑ 第 3.5 节 |
| `OPERATIONAL`／`HALTED` | `API-BLD-007 ExecuteTeardown(DOWNGRADE)` | `Tier` 高于最低档（对最低档调降级 = 断言） | 改 `Tier`＋退**该级升级所用材料的一部分**（不是退回上一档的全部建价）＋撤产能相关到期项。**实例保留、实例号不变** | `OPERATIONAL`（**本态不变**——降档改的是产能，不是态） | ↑ 第 3.5 节 |
| 任一态 | `API-BLD-011`~`013`（**非料理生产链**）＋`EXP-PRODUCTION` 回调 | `011`：槽空 ∧ 料齐 ∧ 非 `HALTED`；`013`：只准由回调调用 | 写 `RUN-FACILITY-SLOTS`＋投／撤 `EXP-PRODUCTION`＋产出入库（经 `API-ITEM-001`）＋推进触发标签为 `PER_OUTPUT` 的 L3 维度（经 `014`）＋发 `EVT-BLD-003` | **本态不变**（生产是槽的事，不是设施状态的事） | ↑ `需/21-building 第 5 节` · `INT-CRAFT-MULT` · `INV-04` |
| 任一态 | `API-BLD-014` 的 `PER_USE`／`PER_SEASON` 两类触发 | 触发标签与该维度行声明一致（不一致 = 调用方用错入口，断言） | 推 L3＋必要时进位 `CycleCount`＋跨档发 `EVT-BLD-004`；**`PER_SEASON` 由 `EVT-WRL-004` 订阅驱动，不投到期项** | 本态不变（除非命中停产档 ⇒ 走上面第 7 行） | `61-enums` 第 2.8 节 `TYP-WEAR-TRIGGER` |

## 3. 禁区（不允许的迁移及理由）

1. **禁止把态落盘**：`RUN-FACILITY-*` 出现 `StateBand`／`IsHalted`／`Progress`／`RemainingSeconds` 任一字段即违 `ADR-S-0014` D-2/D-3（判据 `GWT-BLD-03`）。落盘的只有事实：`BuildDeadlineSimSeconds`、`IsRubble`、`FuelSlotItemInstanceId`、`OccupiedCells`、`Tier`，加 L3 的 `CurrentValue`／`CycleCount`／`NextDueSimSeconds`。
2. **禁止第二个 L3 写入口**：L3 三字段的赋值点必须只有 `API-BLD-014`（`GWT-BLD-04`，与 `INV-02` 的"唯一管线"同型）；`MOD-UI` 与 S3 都**只能调** `014`，S3 不得代劳 `PER_OUTPUT`／`PER_USE`／`PER_SEASON` 三类。
3. **禁止与装备侧共用**：本机不引用 `TYP-DURA-BAND`、不读 `RUN-ITEM-INSTANCE.CurrentDura`、不经 `API-ITEM-011`、不共用 HP／公式／档位枚举／状态机（↑ `需/24-equip-item 第 3.5 节`、↑ `ADR-0006`、`ADR-S-0011` D-3；判据 `GWT-BLD-06`）。**唯一交叉点** = `API-BLD-018` 回写装备侧 `RepairCount`（且只能加一），那是 `MOD-ITEM` 的字段，本机不读不写；维修的**报价求值**归 `API-ITEM-014`／`API-ITEM-015`，两侧不各写一份公式。
4. **禁止给设施加 HP 条／结构耐久／失修档／损毁档**：损耗层 L1 已取消 ⇒ `DAMAGED`／`DISREPAIR`／`DEACTIVATED` 三态**不得新增**；`RUBBLE` 是**袭击的离散后果**（一个 bool 事实），不是 HP 归零的连续结果——把它实现成"血量掉到底"就等于把 L1 偷回来。
5. **禁止逐级爬行**：快进或一次跨多档 ⇒ 沿检测 = **首末态比较**，中间态不发 `EVT-BLD-001`（同 `47` 禁区③）。**但到期项例外**：`EXP-BUILD`／`EXP-PRODUCTION` **逐项各结算一次、各发一条 `EVT-BLD-003`**（产出是玩家要逐件看见的事实，`36` 第 3 节发布纪律③）。
6. **禁止用帧或实时秒驱动任何迁移**：只有第 2 节的三类源能触发；`AnjiaoSim` 内 grep 实时秒 = 0（`ADR-S-0008` D-5），一切时长经 `API-WRL-007` 换绝对模拟秒。**没有「每日一次」的统一节拍**——L3 的推进按维度分行（`ADR-S-0014` D-3）。
7. **禁止给 `HALTED` 的 L3 守卫猜值**：⛔`OPEN-0008` 使 `WEAR-L3-*` 的档边界无定义体 ⇒ 该守卫**留位不留值**，缺行即 `SEQ-BOOT` 断言报号。**在此之前「损耗层 L2 槽空」是 `HALTED` 唯一可判定的成因**，但不得因 L3 无值就把 `HALTED` 整个不实现（L2 那条已 `[已定]`）。
8. **禁止在本机做袭击判定、结算或 F 档结论**：`IsRubble` 的**写入权**归 B12（↑ 第 3.6 节的选中权重与判定）；S6 的 F 档双因子结论与 `SM-SETTLEMENT-RELATION` 写入归 `MOD-ECON`（B12），本机只经 `API-BLD-DAILY-ASSESS` 出**输入面读数**。
9. **禁止裸写 `L1`／`L2`／`L3`**，也禁止把**升级线号**当损耗层号引用（↑ `需/21-building 第 4.0.5 节`）。
10. **禁止让料理侧走本机的生产迁移**：出锅槽归 `MOD-FOOD` 的 `RUN-CRAFT-SLOTS`（`30-CONTRACT/39`），且**不投到期项**（"可取"与"焦糊"都是派生读数，`ADR-S-0014` D-3）⇒ 料理件**不经** `API-BLD-011`~`013`；两张槽表按 writer 分家（`ARC-OWNERSHIP` D-5），`MOD-BLD` 只读料理槽的并行上限。
11. **禁止在本机求产能或 F 档的合算**：态只答"能不能出活"，产能、`Tier` 总和、件数一律以**读数**表达，合算走 `API-BLD-009`／`API-BLD-DAILY-ASSESS`。

## 4. 存档面

- 本机**零持久化字段**（态、进度、剩余工时、停产标志都不落盘）。读档后首次查 `API-BLD-008 GetFacilityReadout` 即得正确态——这是 D-2 换来的"读档即自洽"，也是"改档边界不迁存档"的直接收益。
- 支撑本机迁移的存储全在 `60-DATA-MODEL/67-structs-facility.md`：`RUN-FACILITY-INSTANCE`（含发号器）、`RUN-FACILITY-WEAR`（损耗层 L3）、`RUN-FACILITY-SLOTS`／`RUN-CRAFT-SLOTS`（两张槽表，按 writer 分家）、`RUN-FACILITY-STORAGE`（宿主与减缓来源行）。装备侧的存储面见 `66-structs-container.md`，**本机不得复用其字段**。
- 面归属：`SEC-FACILITY` #13（**一面四节点**，writer `MOD-BLD`）；出锅槽与单调计数在 `SEC-FOOD` #14（writer `MOD-FOOD`）。两面自 `schema_version = 2` 起存在（B8）；v1 槽经 `Migrate_v1_to_v2` **补空集** ⇒ 读回一个**无设施的基地**，这是正确结果，**不得**从 `DT_*` 反推任何设施（`10-ARCH/15` 第 2.4 节、`ADR-S-0013` D-4）。
- 时刻一律是**绝对模拟秒**（↑ `INT-SAVE`、`INV-07`）：读档后按 `SimSeconds` 自然补算，**不需要**"重算剩余"字段，也不产生迁移规则。`NextFacilityInstanceId` 必须**逐字恢复**，`MOD-SAV` 禁止用"当前实例数 ＋ 1"重算；它与 `SEC-ITEM.NextInstanceId` 是**两台各自单调的发号器**（`ADR-S-0014` D-4，判据 `GWT-BLD-10`）。
- ⛔ 未定：`WEAR-L3-*` 逐维度的每步量与档边界（`OPEN-0008`，缺行即断言）；袭击的选中权重与判定（归 B12，**无号**）；医疗防疫四件的**效果侧**（`OPEN-0233`，本机不建态，只经 `API-BLD-020` 出产能读数）；弹药回收（`API-BLD-017` 为 `[契约已定]`，回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，只等 `RECOVERY-*` 行值 `OPEN-0008`；叠加上限 `OPEN-0026` 归 `MOD-ITEM`、不影响本机）；仓储减缓倍率与作用轴（`OPEN-0231`／`OPEN-0232`，不影响本机任何守卫）。
