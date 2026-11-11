# 时序：制作/工艺链时序（驱动五类→工时→产出） ｜ `SEQ-CRAFT`

<!--HEAD id="SEQ-CRAFT" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-DRIVE INT-CRAFT-MULT INT-TIER INT-FOOTPRINT INT-SPOILAGE-MODEL INT-GAME-DAY INT-HUNGER INT-VIGOR INV-01 INV-02 INV-04"
  req_src="需/20-SYSTEM/21-building.md 第 3 节 第 3.5 节 第 4.2.1 节 第 5 节 需/20-SYSTEM/22-food.md 第 5.4 节 需/20-SYSTEM/24-equip-item.md 第 3.4.1 节 第 3.4.2 节"
  provides="SEQ-CRAFT" consumes="MOD-BLD MOD-FOOD MOD-ITEM MOD-INP MOD-CHR MOD-WRL"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 30-CONTRACT/39-food-craft.md 40-STATE/44-facility-equip-dura.md 50-SEQ/53-daily-tick.md 10-ARCH/13-tick-scheduling.md 60-DATA-MODEL/67-structs-facility.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md"
  blocks="OPEN-0008 OPEN-0231 OPEN-0232 OPEN-0233"
-->

> 状态：`[契约已定]`（2026-11-11 · B8）。**本文件是"玩家发起的一次制作"的顺序唯一权威**：三条尾链（建造／料理／非料理生产）共用同一段前置，分叉只发生在写入步。
> 本文件**不含任何规则与数值**：每步"做什么"由 `30-CONTRACT/36`（`API-BLD-*`）与 `30-CONTRACT/39`（`API-FOOD-*`）的权威契约决定，本处只锁定**谁在什么时候被调用**、以及**步骤之间不可调换的理由**（同 `53-daily-tick` 的分工）。
> ⚠ **本链由玩家动作驱动，不是节拍链**：它与 `SEQ-DAILY-TICK` 的分界 = 「谁发起」。日结算的 S3（`API-BLD-DAILY`）**不是本链的第二条路径**，它只对账与补算（I-9 一周期一处结算）；S2 的 `API-FOOD-DAILY` 同理。
> ⚠ **到点发生的事不在本链**：`EXP-BUILD`／`EXP-PRODUCTION` 的回调由 `JOB-EXPIRY-TICK` 驱动（`10-ARCH/13` §3.1）。本链只负责**投项**；A3／P3 两行写在表里是为了让闭环可见，**不构成本链的一步**（否则"到点发生"就依赖玩家动作，快进等价当场失效）。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **发起**：玩家动作（`MOD-INP`）→ `MOD-UI` 的对应面板。**本链无 `JOB-*` 发起方**。
- **共用前置的被调用方**：`MOD-BLD`（设施可用性、补料、占地、报价）、`MOD-FOOD`（料理报价）、`MOD-CHR`（体力与饥饿前置）。
- **三条尾链的写入方**：`MOD-BLD`（建造段 A、生产段 P，写 `RUN-FACILITY-*`）／`MOD-FOOD`（料理段 F，写 `RUN-CRAFT-SLOTS`、`RUN-FOOD-MONOTONY`）。两者**互不写对方的节点**（`ARC-OWNERSHIP` D-5）。
- **只读参与**：`MOD-ITEM`（库存遍历、扣料、产出入库、腐坏绑定的数据面）、`MOD-WRL`（`API-WRL-007` 换算绝对模拟秒、`API-WRL-011` 的格键**形状**）。
- **广播**：`EVT-BLD-001`／`002`／`003`／`004`、`EVT-FOOD-001`（发布点与载荷见 `36` 第 3 节、`39` 第 3 节，本处不重抄）。
- **不在本链**：① 进食（`API-FOOD-009`~`011`）——那是"吃"不是"做"，其动作锁定同样归 B10；② 维修／保养的**报价**（`API-ITEM-014`／`015`，B5）——本链只有 P5 的**执行**；③ 袭击判定（B12）与 F 档结论（`MOD-ECON`）；④ 弹药回收（`API-BLD-017`）——它是**战斗后现场结算**与弹药产业的一条配方，不是"玩家发起的一次制作"，本链**不为它留步骤**（作产业配方时走 P1~P5；回收率行值 ⛔`OPEN-0008`，叠加上限 ⛔`OPEN-0026` 归 `MOD-ITEM`）。

## 2. 主路径（编号步骤，每步标注调用与归属）

### 2.1 共用前置 C1~C6（三条尾链都从这里进）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **C1** | `API-BLD-008 GetFacilityReadout`（**料理段与生产段**；建造段此时还没有实例 ⇒ 跳过，改由 C3 的占地判定把关） | `MOD-BLD` | 出状态档（**派生**）：`RUBBLE`／`UNDER_CONSTRUCTION` ⇒ 整链在扣料前终止；`HALTED` ⇒ 转 C2 | ↑ `INT-DRIVE` · `SM-FACILITY-STATE`（`40-STATE/44`） |
| **C2** | `API-BLD-010 FeedFuel`（**仅当 C1 报 `HALTED` 且玩家选择补料**） | `MOD-BLD` | **驱动五类相容校验在此**（投入件行 ID vs 该件驱动类）；损耗层 L2 槽重新有指向。**这是三条尾链唯一的驱动落点**——`MOD-FOOD` 不碰燃料 | ↑ `INT-DRIVE` · ↑ `需/21-building 第 1.3 节` |
| **C3** | `API-BLD-001 CanPlaceAt`（**仅建造段**：选位 → 预览） | `MOD-BLD` | 逐格冲突清单与可放判定（含"残骸仍占格"与多格占地）。**占地判定唯一入口，不在 `MOD-WRL`**；**预览零扣料、零占用、零实例号** | ↑ `INT-FOOTPRINT` · `ARC-OWNERSHIP` D-4 |
| **C4** | 报价：`API-BLD-002 QuoteBuild`（建造，新建与升级同一口）／`API-FOOD-002 QuoteRecipe`（料理）／`API-BLD-006 QuoteTeardown`（拆除段） | `MOD-BLD`／`MOD-FOOD` | 材料清单、工时、体力与饥饿成本、**是否可分段**、扣料来源计划。**纯查询、零扣料**；工艺档只作**分类与过滤标签、不参与乘法** | ↑ `INT-CRAFT-MULT` · `ADR-S-0014` 备选 D |
| **C5** | `API-CHR-006`（体力与饥饿前置校验） | `MOD-CHR` | 体力非零 ∧ 饥饿达标 ⇒ 可开工；**不足即无法开工**，整链终止且**已锁定的动作立即释放** | ↑ `需/21-building 第 3.2 节` · ↑ `INT-VIGOR` `INT-HUNGER` |
| **C6** | 动作锁定与输入门控（`SM-ACTION-LOCK`） | `MOD-INP`（**B10**；本链只声明位置、不实现） | **锁的是这一次动作，不是整个人**；工时锁定期间能否移动归 B10。三处契约（`API-BLD-003`／`010`、`API-FOOD-005`）均写明"动作时长与体力成本由 B10 执行" | ↑ `需/22-food 第 5.4 节` · ↑ `INT-ACTION-SPEED`（B10） |

### 2.2 建造段 A（尾链＝新建／升级／拆除，↑ `需/21-building 第 3 节`）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **A1** | `API-BLD-003 BeginBuild` | `MOD-BLD` | **原子**扣全部材料（任一料失败即整单回滚）＋发实例号（`NextFacilityInstanceId` 进位）＋写 `OccupiedCells`＋经 `API-WRL-007` 写 `BuildDeadlineSimSeconds`＋**投一项 `EXP-BUILD`**；态 → `UNDER_CONSTRUCTION`。**体力按实际工时结算，不预扣**；饥饿**此时不扣** | ↑ 第 3.1／3.4 节 |
| **A2** | 工时推进（**本链零步**） | — | 进度与剩余时长 = `BuildDeadlineSimSeconds − now` 的**派生读数**；**不存累计工时、不存剩余量**；被打断时**重写截止时刻** | ↑ 第 3.2 节 · `ADR-S-0014` D-2 推论三 |
| **A3** | ⚠ `EXP-BUILD` 到期回调 → `API-BLD-005 FinishBuild`（**不在本链内**，由 `JOB-EXPIRY-TICK` 驱动） | `JOB-EXPIRY-TICK` → `MOD-BLD` | 清截止为哨兵＋**此时才扣一次饥饿**＋发 `EVT-BLD-002`＋同步 `RUN-FACILITY-STORAGE`；态 → `OPERATIONAL`（落成本刻槽空则 `HALTED`，同一次求值只发一条沿） | `10-ARCH/13` §3.1 |
| **A4** | `API-BLD-004 InterruptBuild`（**分支**，两路径） | `MOD-BLD` | **移除路径**（玩家放弃／被砸，`ReasonRowId` 区分，两条退料率不同）＝退料＋撤项＋移除整条实例；**降速路径**（体力为零）＝重写截止时刻＋撤旧项投新项，**态不变** | ↑ 第 3.1／3.2／3.4 节 |
| **A5** | `API-BLD-007 ExecuteTeardown`（**分支**，三模式 `TYP-TEARDOWN-MODE`） | `MOD-BLD` | 拆除／清理残骸＝退料＋**移除整条实例**（发号器不回退，残骸仍占格到此解除）；降级＝改 `Tier`＋退**该级升级料的一部分**＋**实例保留、态不变**。搬迁**不是第四模式**＝拆 ＋ 建两次调用 | ↑ 第 3.5 节 · `61-enums` 第 2.8 节 |

### 2.3 料理段 F（尾链＝扫描式烹饪七步，↑ `需/21-building 第 4.2.1 节`、↑ `需/22-food 第 5.4 节`）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **F1** | ① 扫描 `API-FOOD-001 ScanCraftableRecipes` | `MOD-FOOD` | 扫描半径与逐设施菜系过滤走 `SCAN-*` 行；**库存遍历经 `MOD-ITEM` 只读面**，本模块不持容器索引 | ↑ 第 4.2.1 节 |
| **F2** | ②③ 匹配与高亮（**F1 的同一次返回，不另调**） | `MOD-FOOD` | 逐食谱 `(行 ID, TYP-CRAFT-HIGHLIGHT 档, 缺项清单)`；三档**互斥且完备**（`61-enums` 第 2.8 节）。**一套 UI 逻辑、五套过滤规则** | ↑ `需/22-food 第 5.4 节` |
| **F3** | ④ 选择 → **C4** 的 `API-FOOD-002 QuoteRecipe` | `MOD-FOOD` | 出 `(逐料需求, 扣料来源计划, 节拍时长, 预计恢复读数)`；**扣料顺序计划在此一次算出**（背包 → 最近仓储 → 同容器内优先临期），F4 只执行不重排 | ↑ 第 4.2.1 节 |
| **F4** | ⑤ 扣料 `API-FOOD-003 CommitCraft` | `MOD-FOOD` | **原子**扣料（经 `API-ITEM-002`）＋占一个出锅槽（`RUN-CRAFT-SLOTS`）＋写 `ReadySimSeconds`＋记 `RefundPlan`＋**耗材税转 `API-BLD-010`**（本模块不扣燃料）。**投料即时、无动作成本** | ↑ `需/22-food 第 5.4 节` |
| **F5** | ⑥ 计时（**本链零步、零到期项**） | — | "可取"与"焦糊"**都是派生读数**（`now` vs `ReadySimSeconds` 与 `BURNT-*` 宽限行）⇒ **不投队列、不发沿事件**；焦糊**不删槽、不丢料**，此后恢复与理智修正改走 `BURNT-*` 行、增益请求返回**空集** | ↑ `需/22-food 第 5.4 节` · `ADR-S-0014` D-3 |
| **F6** | ⑦ 出菜 `API-FOOD-005 CollectCraft`（**在 C6 的锁定内**：取菜是一次工具动作） | `MOD-FOOD` | 生成成品实例（经 `API-ITEM-001`）＋按 `API-FOOD-006 EvaluateMeal` 求值＋投腐坏绑定（经 `API-ITEM-018`）＋发 `EVT-FOOD-001`。**事件发在取菜那一次调用**，不发在出菜时刻 | ↑ `需/22-food 第 5.4 节` · `39` 第 3 节发布纪律② |
| **F7** | 取消（**分支**）`API-FOOD-004 CancelCraft` | `MOD-FOOD` | 按 `RefundPlan` **原额退还全部**＋释放槽；**无到期项可撤**（对照 P4） | ↑ 第 4.2.1 节 |

### 2.4 生产段 P（尾链＝**非料理**生产链，↑ `需/21-building 第 5 节`）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **P1** | `API-BLD-016 GetDeductionOrder` | `MOD-BLD` | 逐料取用计划（容器行 ID＋物品实例号＋数量）；**不扣料**；族序走 `STORAGE-ORDER-*`、"最近"由格键与 `OccupiedCells` **现算**、"同容器内优先临期"经 `API-FOOD-014` 排序 | ↑ 第 4.2.1 节 |
| **P2** | `API-BLD-011 CommitProduction` | `MOD-BLD` | **原子**扣料＋写 `InputPlan`＋经 `API-WRL-007` 写 `CompleteSimSeconds`＋**投一项 `EXP-PRODUCTION`** | ↑ 第 5 节 · ↑ `INV-04` |
| **P3** | ⚠ `EXP-PRODUCTION` 到期回调 → `API-BLD-013 CollectProduction`（**不在本链内**，同 A3） | `JOB-EXPIRY-TICK` → `MOD-BLD` | 产出入库（经 `API-ITEM-001`）＋推进触发标签为 `PER_OUTPUT` 的损耗层 L3 维度（经 `API-BLD-014`）＋发 `EVT-BLD-003`。**禁止在 `013` 之外产出入库** | `10-ARCH/13` §3.1 |
| **P4** | `API-BLD-012 CancelProduction`（**分支**） | `MOD-BLD` | 按 `InputPlan` **原额退还**＋释放槽＋**撤到期项**（对照 F7：料理段无项可撤） | ↑ 第 4.2.1 节 |
| **P5** | 维修／保养的**执行** `API-BLD-018`／`019`（**同型分支**：同样过 C1→C6） | `MOD-BLD` | 成本**一律取自** `API-ITEM-014`／`API-ITEM-015` 的报价，本段**不得自建第二份公式**；回写装备侧 `RepairCount`（**只能加一**）；**不写 `CurrentDura`**；同步推进该设施的损耗层 L3 维度 | ↑ `需/24-equip-item 第 3.4.1／3.4.2 节` · `GWT-ITEM-02` |

**顺序为何不可调换**（每条都是"反了会怎样"，不是偏好）：

- **C1 先于 C2**：`HALTED` 是 C1 的派生读数；先补料再查态等于让补料自己决定要不要补。
- **C3 先于 C4**：报价含"是否可分段"与材料清单；放不下的位置报出来的价是废价（玩家会被要求为一处放不下的设施备料）。
- **C4 先于 C5**：报价里的体力与饥饿成本是 C5 校验的**输入**；反过来就成了"先判够不够、再算要多少"。
- **C5 先于 C6**：锁定是一次**有成本的动作**（占住输入）；体力为零时进锁定 = 把玩家卡在一段永不推进的工时里（↑ 第 3.2 节 明写体力为零无法开工）。
- **F3／P1 的扣料计划必须先于 F4／P2 的执行**：计划一次算出、执行只执行不重排——否则"同容器内优先临期"会在扣除途中被库存变化改掉，`INV-04` 的左端不再等于计划值。
- **F4／P2／A1 的"投项"必须与"写槽／写截止"在同一次原子写里**：先写槽再投项 ⇒ 崩溃窗口里出现"有槽无到期项"的永不出菜件；先投项再写槽 ⇒ 回调找不到槽（判据 `GWT-CRAFT-04`）。
- **A3／P3 不得写成本链的步骤**：见文首 ⚠ 第二条。

## 3. 失败与回滚路径

| 情形 | 处置 | 是否入档 |
|---|---|---|
| C1 报设施不可用（`RUBBLE`／`UNDER_CONSTRUCTION`） | 整链**在扣料前**终止并回报原因；**零副作用** | — |
| C2 驱动类不相容／槽已满 | 断言并报号；**禁止**静默截断投入量 | 不入档 |
| C3 锚点格键越界／占地冲突 | 返回逐格冲突清单，**禁止**回退"默认可放" | — |
| C4 报价所依据的行缺失（`BUILD-*`／`DEMOLISH-*`／`PRODUCTION-*`／`SCAN-*`／食谱行） | Development／`SEQ-BOOT` 断言并报号；**禁止**回退"工时为零""半径为 0""全部高亮" | 不入档 |
| C5 体力为零或饥饿不足 | 无法开工，整链终止；**已锁定的动作立即释放**（不得留着锁） | 不入档 |
| A1／F4／P2 扣料途中某一件失败 | **整单回滚**：库存逐项等于调用前、槽仍为空、**不投到期项**；禁止留半成品（↑ 第 4.2.1 节「避免玩家做出半成品后卡在锅里」） | 不入档（回滚后无差异） |
| 写入步成功之后、写盘之前崩溃 | **不回滚、不重放**：一致点 = 上一次 `SEQ-SAVE-WRITE` 完成的存档（同 `53` 第 3 节手法）；读档后该件回到"未开工"，材料仍在库存 | 存档点是唯一一致点 |
| A4／F7／P4／A5 的退还路径 | 按 `ReasonRowId`／`RefundPlan`／`InputPlan`／`DEMOLISH-*` 行**原额或按率退还**；`ReasonRowId` 区分玩家放弃与被砸（两条退料率不同，**不得静默改模式**） | 退还结果入档（它是库存事实） |
| P5 报价与执行之间状态变化（件已损毁丢弃、材料已被移走） | **整单回滚**并断言报号；**禁止**扣了材料不修 | 不入档 |
| ⛔ 行组为空列（`SLOWDOWN-*`／`MEDICAL-*`／`RECOVERY-*`） | 缺行即断言并报出 `OPEN-0231`／`OPEN-0232`／`OPEN-0233`／`OPEN-0008`；**不得**按任何默认值继续跑（L3，判据 `GWT-BLD-07`） | 不入档 |

**一致点定义**：本链是**玩家动作驱动**，没有链级一致点——一致点仍是上一次 `SEQ-SAVE-WRITE`（`50-SEQ/51` 第 2.3 节）完成的存档。**本链内禁止调用任何存档写入口**（同 `53` 的 I-7 手法）：一次制作不产生存档请求，`TYP-SAVE-TRIGGER` 里**没有**"制作完成"这个成员（`61-enums` 第 2.7 节，8 成员已定死）。

## 4. 时序不变量（红线）

- **I-C1 · 本链零节拍、零新 `JOB-*`**：链内不得出现 `FTimerHandle|SetTimer|Tick(` 驱动的周期结算。建造落成走 `EXP-BUILD`、生产周期走 `EXP-PRODUCTION`、腐坏走 `EXP-SPOILAGE`，三类都在 `JOB-EXPIRY-TICK`（`10-ARCH/13` §3.1）。**料理段一类都不投**（判据 `GWT-FOOD-01`／`GWT-CRAFT-05`）。
- **I-C2 · 随机唯一入口**：本链**零随机**——制作与建造不含掷骰。进食的风险骰在 `39` 的 `API-FOOD-010` 经 `API-CHT-DIE`，**不在本链**（`INV-01`）。本链**显式声明它没有旁路**：`MOD-BLD`／`MOD-FOOD` 内 grep `FMath::Rand|FRandomStream` = 0。
- **I-C3 · 伤害唯一管线**：本链**零 HP 加减**（`INV-02`）。P5 的维修**不写** `CurrentDura`（耐久值的实际恢复仍由 `MOD-ITEM` 走它自己的路径），只回写 `RepairCount` 且只能加一；设施侧**没有 HP 条**（↑ `ADR-0006`：损耗层 L1 已取消）。
- **I-C4 · 净产出可断言**：`INV-04` 的等式在本链有**两个可断言点**——① F4／P2／A1 扣料后：`RefundPlan`／`InputPlan`／材料清单之和 = 库存减少量；② A3／P3／F6 产出后：成品实例数 = 配方行声明的产出数。**第②点不在本链内结算**（在回调），本链只保证"投出的项带着可对账的左端"。
- **I-C5 · 一步一权威**：料理段只写 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY`（writer `MOD-FOOD`），建造与生产段只写 `RUN-FACILITY-*`（writer `MOD-BLD`）；两个模块**互不写对方的节点**（`ARC-OWNERSHIP` D-5，`67` 第 4 节）。
- **I-C6 · 无实时秒**：一切工时、节拍、周期经 `API-WRL-007` 换**绝对模拟秒**；`AnjiaoSim` 内禁实时秒、禁倒计时字段（`ADR-S-0008` D-5、`ADR-S-0014` D-1）。需求层的"小时／游戏时／min"一律读作游戏内刻度。
- **I-C7 · 顺序即契约**：调换 C1~C6 或任一段内步骤 = 改本文件 ＋ 出 L8 三份回执 ＋ 更新 `98-CHANGELOG-S`；不得由配置开关或代码顺序决定。
- **I-C8 · 本链不含游戏规则**：链内出现"多少工时""退料几成""焦糊宽限多久""并行几份"作为常量或分支 → 违 L1，应下沉到 `36`／`39` 与 `DT_FacilityCfg`／`DT_FoodCfg` 的行（判据 `GWT-CRAFT-08`）。
- **I-C9 · 记号纪律**：本链一律写"损耗层 L2／L3"，**禁止**裸写 `L1`／`L2`／`L3`——它与升级线 `L1~L23` 是两套记号（↑ `需/21-building 第 4.0.5 节`）。

## 5. 可运行验收（Given/When/Then，对齐需求层 R11）

- **GWT-CRAFT-01**（共用前置顺序）：Given 一件 `HALTED` 的设施，When 跳过 C2 直接调 F4／P2，Then 断言失败并报"设施停产"；Given 体力为零，When 走完 C1~C4 到 C5，Then 整链终止、**库存与槽零变化**、未进入锁定。
- **GWT-CRAFT-02**（三段分家）：Given 一次料理制作，When 追调用栈，Then 命中的写入口只有 `API-FOOD-003`／`005`，且 grep `MOD-FOOD` 内对 `RUN-FACILITY-*` 的赋值点 = 0；Given 一次非料理生产，Then 命中的写入口只有 `API-BLD-011`／`013`，且 grep `MOD-BLD` 内对 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY` 的赋值点 = 0。
- **GWT-CRAFT-03**（扣料原子）：Given 一份投入清单里有一件在扣除途中被移走，When 调 A1／F4／P2，Then 整单回滚、库存逐项等于调用前、槽仍为空、`RUN-EXPIRY-QUEUE` 里**没有**新增项。
- **GWT-CRAFT-04**（投项与写入同一步）：Given 任一次 A1／P2 成功，When 查 `RUN-EXPIRY-QUEUE`，Then 恰有一项 `EXP-BUILD`／`EXP-PRODUCTION`，其 `Deadline` 与该件的 `BuildDeadlineSimSeconds`／`CompleteSimSeconds` **逐字相等**；不存在"有槽无项"或"有项无槽"。
- **GWT-CRAFT-05**（料理段零到期项）：Given 一次完整的 F1→F6，When 枚举本次向 `RUN-EXPIRY-QUEUE` 投递的项，Then 数量 = 0；`RUN-CRAFT-SLOTS` 里 grep `Progress|Remaining|IsBurnt` = 0。
- **GWT-CRAFT-06**（退还原额／按率）：Given 一次已扣料的 F4／P2，When 调 F7／P4，Then 库存逐项等于调用前、槽释放、（P4 另）到期项已撤；Given 一次 A4 的**放弃**与一次 A4 的**被砸**，Then 两条退料量按 `DEMOLISH-*` 的两行**分别**得出、互不相等。
- **GWT-CRAFT-07**（三轨等价）：Given 同一起点，When 分别走 ①逐帧推进到落成／出菜 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的设施态、槽内容、到期项结算次数、成品实例号清单逐项相等（同 `GWT-BLD-08`／`GWT-FOOD-08`）。
- **GWT-CRAFT-08**（无裸数值）：Given 本文件与 `MOD-BLD`／`MOD-FOOD`／`MOD-INP` 的本链实现，When grep 工时／退料率／倍率／宽限／并行份数类字面量（不含 `[技术值]` 与行 ID），Then 命中 = 0；每个数都能指到 `↑` 或 `DT_FacilityCfg`／`DT_FoodCfg` 的一行（I-C8）。
