# 调度分层与帧预算：事件驱动 / 10Hz / 1Hz / 每游戏日 ｜ `ARC-TICK` 架构决定

<!--HEAD id="ARC-TICK" kind="arch" status="契约已定" max_lines="400"
  upstream="INT-GAME-DAY INT-ACTION-SPEED INT-UNIT-SCALE INT-FOOTPRINT INT-SAVE INV-07 可运行必需"
  req_src="需/40-INTERFACE.md 第一节 需/10-CORE/11-world.md 需/20-SYSTEM/21-building.md 需/20-SYSTEM/23-ecology.md"
  provides="JOB-CLOCK-ADVANCE JOB-PHASE-TICK JOB-DAILY-TICK JOB-EXPIRY-TICK JOB-ACTION-TICK"
  consumes="MOD-WRL MOD-BLD MOD-ECON MOD-ECO MOD-CHR MOD-FOOD MOD-MGC MOD-SAV MOD-INP"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0004-frame-budget.md 95-DECISION/51-ADR/ADR-S-0008-game-clock.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B2）。**本文件是调度现状契约**：档位表 + 任务表 + 判据 + 断言。理由与备选比较在 `ADR-S-0004`（帧预算与频率档）与 `ADR-S-0008`（游戏时钟口径），本文件**不重抄**其表格与论证。
> 本文件不含任何游戏规则：它只回答"多久看一次、谁有权看、按什么顺序看"。昼夜**时长**一律 `↑ INT-GAME-DAY`。

## 1. 决定（每条都可判定）

### D-1 · 节拍只有四档 + 一个帧内推进档，档位名是唯一可写词汇
`T0 帧内` / `T1 10Hz` / `T2 1Hz` / `T3 游戏节拍` / `T4 事件驱动`，定义与各档帧预算 = `ADR-S-0004` D-1（`[技术值]` 的唯一来源）。
**判定**：本层任何文件出现"每 X 秒刷新一次"这类**自设周期**表述，或 `AnjiaoSim` 内出现 `TickInterval` / 裸周期常量 → 违规（`ADR-S-0004` D-2）。

### D-2 · `JOB-*` 的宿主只有两种，且必须登记在本文件第 3 节任务表
| 允许的宿主 | 用于 | 依据 |
|---|---|---|
| `UGameInstanceSubsystem` | 跨 World 的节拍：时钟推进、日结算、到期队列 | `ARC-OWNERSHIP` D-2 白名单第①件 |
| `UTickableWorldSubsystem` | World 内的节拍：移动应用、生物刷新判定 | `ARC-OWNERSHIP` D-1 第二级 |

**禁止**：`AActor::Tick()` 内做任何**模拟**推进（呈现层的动画/特效除外）；`UActorComponent::TickComponent()` 承载规则节拍。
**为什么**：Actor 级 Tick 的顺序由引擎决定，跨存档不可复现；且远征切 World 时会被整体回收。
**判定**：**GWT-TICK-03**。

### D-3 · 时钟真源是单个单调递增的 `int64 SimSeconds`，日历量一律派生
口径、备选与存档面见 `ADR-S-0008` D-1/D-2/D-7。本文件只锁调度侧后果：
- 一切"到没到"的判定 = `SimSeconds >= 绝对截止时刻`（D-5），**没有第二种时间比较写法**。
- 暂停 = 停止累加（T0 不跑），因此**不存在**"暂停时偷偷推进的计时器"。
- 掉帧/帧率变化不改变日历结果：推进按整数进位保留余数（`ADR-S-0008` D-1）。
- **判定**：模拟层 grep `GetRealTimeSeconds|GetTimeSeconds` 命中 = 0；grep `Day\s*=|Phase\s*=` 的赋值点只允许出现在 `MOD-WRL`（`ARC-OWNERSHIP` D-5）。

### D-4 · 边界穿越由时钟**唯一**检测，转成事件后分发
`JOB-CLOCK-ADVANCE`（T0）在每次推进后**只检测两类边界**，按固定顺序：① 跨昼/夜边界 → 发布 `EVT-WRL-002`（拂晓）/ `EVT-WRL-003`（黄昏）；② 越过日结算锚点（`CAL-ANCHOR-DAILY`）→ 调起 `JOB-DAILY-TICK`，`EVT-WRL-001` **只由后者发布**（它是"日账已结完"的广播，不是"过了零点"的广播）。两者在同一刻重合时（首版口径 = 06:00）**先发相位、后发 `EVT-WRL-001`**。任何模块**不得**自己轮询"现在是不是晚上"来触发逻辑（查询当前相位可以，用 `API-WRL-004`；把查询当触发器不行）。
**判定**：某模块的 `JOB-*` 里出现 `if (GetDayPhase()==NIGHT)` 形式的**沿检测**（即无状态的重复判断）→ 违规。正确写法是订阅 `EVT-WRL-003`。
**为什么要区分**：沿检测写在订阅方 = 同一个"入夜"被算 N 次，且启动/读档时会误触发一次。

### D-5 · 周期任务一律换算成**绝对截止时刻**
`JOB-*` 与业务模块登记周期时，用 `API-WRL-007(游戏日偏移, 锚点小时)` 得到一个 `SimSeconds` 值并存下来；到点后**再算下一个绝对值**。
**禁止**：持久化"剩余秒数/剩余天数"这类倒计时字段（`ADR-S-0008` D-5，`INV-07` 的迁移面考虑）。
**幂等键**：日级任务的幂等键 = 目标 `SimSeconds`（不是"今天有没有跑过"的布尔位）→ 同一刻不会被结算两次，读档重放也安全。

### D-6 · 快进（休息/过夜/读档补算）复用同一条结算链
`API-WRL-008` 把目标时刻交给时钟，时钟按 D-4 的检测顺序**逐个补齐**跨界，每补一个边界就跑一次对应的 `SEQ-DAILY-TICK` / 相位分发。**不存在"快进专用"的简化结算**。
**判定**：**GWT-TICK-04**（等价性）。补算步数上限 `[技术值]` 见 `ADR-S-0008` D-3。

### D-7 · 日结算顺序由 `SEQ-DAILY-TICK` 冻结，任务表只登记"谁挂哪档"
`JOB-DAILY-TICK` 的执行体**只是按 `SEQ-DAILY-TICK` 第 2 节的步序逐个调用各模块的权威入口**；它自己不含规则、不含数值、不判断后果。顺序改动 = 改 `50-SEQ/53` + 本批回执，不许在代码里调换。
**判定**：`SEQ-DAILY-TICK` 的步序表是本层唯一权威；`JOB-DAILY-TICK` 实现体若出现需求层规则词（如"保护费""理智"）→ 违规。

### D-8 · 地牢 World 与主世界共用同一时钟，地牢内不得另造
远征期间 `SimSeconds` 连续推进（`ARC-TOPOLOGY` GWT-TOPO-03 的正面实现）；地牢 World 的 `UTickableWorldSubsystem` 只跑 World 内节拍（T1/T2），日结算链仍由进程级时钟驱动并**广播给地牢**（四路压力之一"时间"，见 `需/26-dungeon 第 4 节`）。
**判定**：地牢相关的 Subsystem 内不得出现"自己的天数/自己的计时器"字段。

### D-9 · 首版不做离线推进
读档后从存档里的 `SimSeconds` 继续，**不补算**关机期间经过的游戏日（`ADR-S-0008` D-3 末段）。
**为什么**：需求层未要求，且"离线也在长腐坏/掉口粮"会改变三大压力的语义，属于规则改动 → 若将来要做，先回需求层立项。

## 2. 备选与否决（调度侧；帧预算与档位备选见 `ADR-S-0004`，时钟形态见 `ADR-S-0008`）

| 备选 | 否决代价 |
|---|---|
| 各 Actor 自己 `Tick`（UE 教程默认写法） | 顺序不可控 + 远征切 World 即丢失状态 + 快进无法复用 → 本表 D-2/D-6 全部失效，返工面 = 全部模块 |
| 用引擎 `FTimerManager` 承载所有周期任务 | 它跑在实时时钟上，与暂停/倍率耦合；且计时器是 World 级的，跨 World 不连续（D-8 冲突） |
| 全局单一大 `Tick` 里按 if 分派 | 边界规则（`ARC-TOPOLOGY` B-1~B-5）被绕过，唯一 writer（`ARC-OWNERSHIP` D-5）无判据 |
| 日结算用异步/多线程摊平 | 违反 D-7 的确定性顺序，"同一存档同一序列"不再成立（`ADR-S-0004` D-4） |
| 用 GAS 的 GameplayAbility 计时器承载冷却/增益时限 | `ADR-S-0005` 已决定不启用 GAS；改由 `JOB-EXPIRY-TICK` 的统一到期队列 |

## 3. 任务表（本层唯一"有哪些节拍"的答案）

| `JOB-*` | 档 | 宿主级别 | 触发条件 | 做什么 | 发布 | 权威边界（不许做） | 归属批次 |
|---|---|---|---|---|---|---|---|
| **`JOB-CLOCK-ADVANCE`** | T0 帧内 | 进程级（`UAnjiaoClockSubsystem`） | 每帧（未暂停） | 累加 `SimSeconds`、检测边界穿越 | `EVT-WRL-002`/`003`（`EVT-WRL-001` 归 `JOB-DAILY-TICK`） | 不含任何规则；不查表决定后果 | **B2** |
| **`JOB-PHASE-TICK`** | T4 事件驱动 | 进程级 | `EVT-WRL-002`/`003` 到达 | 把"入昼/入夜"分发给已登记订阅方；按 `需/11-world 第 6.2.2 节` 向 `MOD-SAV` 投递存档请求 | — | 不算袭击概率、不扣口粮、不改压力值 | **B2** |
| **`JOB-DAILY-TICK`** | T3 游戏节拍 | 进程级 | 每游戏日的**日结算锚点**（`DT_GameCalendar` 行 `CAL-ANCHOR-DAILY`，首版＝06:00，见 `ADR-S-0008` D-4） | 严格按 `SEQ-DAILY-TICK` 第 2 节步序调用各模块权威入口 | `EVT-WRL-001` 之后逐步发 | 本体不含规则分支，只做顺序与幂等 | **B2** |
| **`JOB-EXPIRY-TICK`** | T2 1Hz | 进程级 | 队列最近一项 `deadline <= SimSeconds` | 扫描统一到期队列，逐项调用其**权威模块**入口并广播；同帧处理项数超预算则按 D-1 分摊（`ADR-S-0004`） | 各模块 `EVT-*` | 只判"到没到"，不改别人的值 | **B2**（类别由 B5/**B8**/B9/B11/B12 填） |
| **`JOB-ACTION-TICK`** | **T1 10Hz** | **World 级**（`UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`，`AnjiaoSim`） | 门控**自持**的 next-due 绝对模拟秒 `<= SimSeconds`（= `RUN-INP-ACTION-GATE.ExecEndSimSeconds`；无进行中动作时置哨兵、空转零成本） | 到点调 **`API-INP-002 EndAction()`** 解锁：清 `ActiveActionRowId` + `ExecEndSimSeconds` 置哨兵 | `EVT-INP-001`（**恰一次**） | **只解锁**：不掷骰、不扣 HP／体力、不判命中、不判战斗态进入/退出（✅已解除〔`ADR-0028`〕`OPEN-0238`）、**不投 `RUN-EXPIRY-QUEUE`、零新 `EXP-*`**（纯解锁无额外副作用，第 3.1 节分界） | **B10**（`ADR-S-0016` D-5；兑现第 3.2 节 T1 预登记） |
| ~~**`JOB-RAID-ROLL`**~~ 🧊**冻结** | **T3 相位档** | **进程级**（`UAnjiaoEconomySubsystem`，`AnjiaoSim`） | 🧊 冻结：袭击全面取消（需求库第三十一批 `ADR-0030` D-8），**零触发**、停 `[设计中]` | ~~守卫→掷骰→转交~~ 冻结 | ~~`EVT-ECON-003`~~ 不再发布 | 🧊 原文留痕：只判定与转交、不自掷骰、不写设施/库存/HP、不生成袭击队 Actor；恢复须另走 ADR（`ADR-S-0019`） | **B12**（`ADR-S-0018` D-3）〔🧊 第三十一批冻结〕 |

### 3.1 `JOB-EXPIRY-TICK` 的队列类别（结构先定，规则归各批）

| 类别 ID | 语义 | 权威处理方 | 原登记名（**留痕不重派**，L10） | 批次 |
|---|---|---|---|---|
| `EXP-SPOILAGE` | 腐坏/保质到期 | `MOD-FOOD`（②食材链）+ `MOD-ECO`（①尸体链，B9）+ `MOD-ITEM`（持数据） | `JOB-SPOILAGE-TICK`（`02-REGISTRY` 34 组）——由本 JOB 统一驱动，档位与宿主以本表为准 | B5 **B8** B9 |
| `EXP-COOLDOWN` | 单法术冷却（戏法全局冷却项 `OwnerId=CANTRIP-GLOBAL`／单法术项） | `MOD-MGC`（回调 `API-MGC-009`/`010` 准入；冷却"可用"是派生读数） | `JOB-COOLDOWN-TICK`（36 组）——同上；冷却**不是**全局 CD（↑ `INT-SPELL-COOLDOWN`）；加速只缩冷却、施放时定值（`ADR-S-0017` D-2） | **B11 已写实** |
| `EXP-BUFF` | 增益/食物效果时限（料理/药剂/灵药三槽 + 法术增益列表 + 专注法术到期） | `MOD-MGC`（回调 `API-MGC-012`/`013` 清槽；`MOD-FOOD`/`MOD-ITEM` 只转交请求不持槽） | 新增类别；合算共用 `FORM-STACK-01`（唯一 `API-CHT-003`）；到期/顶替/长休死亡清空全在 `MOD-MGC`（`ADR-S-0017` D-4） | **B11 已写实** |
| **`EXP-RECOVERY`** | **法术位恢复完成**（到点 `SpentSlots[环]--`，有副作用 ⇒ 必须投队列） | **`MOD-MGC`**（回调唯一入口 `API-MGC-005 SettleSlotRecovery`） | **新增类别（B11，第八类）**；显式请求 `API-MGC-006` 扣饥饿后投此项（截止 now+5×N）；多请求调度/长休批量 ⛔`OPEN-0242`（`ADR-S-0017` D-2） | **B11** |
| `EXP-RESPAWN` | 区块补刷计时 | `MOD-ECO` | 新增类别；**分母（区块尺寸）✅已解除〔`ADR-0028`〕`OPEN-0221`** | B9 |
| `EXP-BILL` 🧊冻结 | 周期性账单（保护费等） | 🧊 冻结：收税取消（需求库第三十一批 D-8），`MOD-ECON` 不再出账/投此项；类别保留留痕、零消费 | 原文留痕：周期 `↑` 需求层 + `API-WRL-007` 换算（`ADR-S-0018` D-2/D-5）；恢复须另走 ADR | **B12 已写实**〔🧊 第三十一批冻结〕 |
| **`EXP-BUILD`** | **在建工程落成**（到点有副作用 ⇒ 必须投队列） | **`MOD-BLD`**（回调唯一入口 `API-BLD-005 FinishBuild`） | **新增类别（B8）**；被打断时**重写截止时刻**、不存累计工时（`ADR-S-0014` D-2 推论三） | **B8** |
| **`EXP-PRODUCTION`** | **非料理生产链的周期完成**（产出入库） | **`MOD-BLD`**（回调唯一入口 `API-BLD-013 CollectProduction`） | **新增类别（B8）**；兑现 §3.2 原登记的「生产链进度推进 T2」，**不发新 `JOB-*` 号**（`ADR-S-0014` D-3）。**料理侧不投队列**：出锅槽的"可取"与"焦糊"都是派生读数（取菜由玩家动作驱动，`30-CONTRACT/39`） | **B8** |

**两类别的分界不是"哪个模块"，而是"到点有没有副作用"**（`ADR-S-0014` D-3）：落成与产出入库都有必须发生的副作用 ⇒ 投队列；"可取／焦糊／临期／停产"都是可现算的读数 ⇒ 不投队列、不发沿事件。损耗层 L3 的推进也不投队列，它按 `WEAR-L3-*` 行的**触发标签**分派（每游戏日 → `API-BLD-DAILY`；每季 → 订阅 `EVT-WRL-004`；每次产出／使用 → 对应入口调 `API-BLD-014`）。

**B11 法术三类同此分界**（`ADR-S-0017` D-2）：恢复完成（`SpentSlots--`）与增益到期（清槽/清专注）有副作用 ⇒ 投队列（`EXP-RECOVERY`/`EXP-BUFF`）；**冷却"可用"是派生读数**（`now >= EXP-COOLDOWN 项截止`），但冷却截止本身须随存档落盘且到点要发沿 ⇒ 仍投 `EXP-COOLDOWN` 项（与动作冷却"可用即派生、不投队列"不同：动作冷却无到期副作用，法术冷却到点发 `EVT-MGC` 沿）。**`TYP-EXPIRY-CATEGORY` 七→八成员**（`61` 第 2.1 节补 `RECOVERY`），**零新 `JOB-*`**。

### 3.2 他批节拍在本表的登记（本批只定档位，不写正文）

| `JOB-*` | 档 | 宿主 | 定义处 | 批次 |
|---|---|---|---|---|
| ~~`JOB-RAID-ROLL`（征税/洗劫队判定）~~ | **T3 相位档**（预登记档位不变） | 进程级 | **`30-CONTRACT/35-economy-faction.md`** 第 3 节（执行体）· `20-MODULE/30` 第 6 节（节拍） | **B12 已兑现**：转第 3 节任务表**第七行**（本行留痕不删，L10 同 `JOB-SPOILAGE-TICK` 手法）；**零新 `EXP-*`**（账单复用 `EXP-BILL`），`ADR-S-0018` D-3 |
| **`JOB-PRESSURE-TICK`**（三大压力周期推进：体力恢复、黑暗扣理智、归零级联） | T2 1Hz（每项按 `PRS-PERIOD-*` 行的 **next-due 绝对模拟秒** 批量补算，`ADR-S-0009` D-1） | World 级（玩家角色组件挂载） | 口径 = `ADR-S-0009` D-1/D-5；入口 = `30-CONTRACT/32-attributes.md`；迁移 = `40-STATE/41` | **B3** |
| 生物刷新/枯竭判定 | T3 日档 + `EXP-RESPAWN` | World 级 | `30-CONTRACT/37-ecology-gathering.md` | B9 |
| ~~生产链进度推进~~ | ~~T2~~ → **折进 `JOB-EXPIRY-TICK` 的 `EXP-PRODUCTION`／`EXP-BUILD` 两类别（第 3.1 节）** | World 级 | `30-CONTRACT/36-magic-facility.md`（**B8 已写实**） | **B8**（留痕：**不发新 `JOB-*` 号**，同 `JOB-SPOILAGE-TICK` 手法，L10） |
| ~~动作锁定窗口~~ | **T1**（预登记档位不变） | World 级 | **`40-STATE/43-action-lock.md`**（态与守卫）· `30-CONTRACT/40-input-action.md`（入口）· `20-MODULE/33-input.md` 第 6 节（节拍） | **B10 已兑现**：转第 3 节任务行的 **`JOB-ACTION-TICK`**（本行留痕不删，L10 同 `JOB-SPOILAGE-TICK` 手法）；**零新 `EXP-*`**，`EXP-COOLDOWN` 原登记一行不动（`ADR-S-0016` D-5） |

**登记的唯一例外（B7）**：`MOD-SAV` 的"每若干实时分钟自动存档"计时器（↑ `需/11-world 第 6.2.2 节`）**不是 `JOB-*`、不进本表的任务行**——它跑在**实时**时钟上，而 D-3 明令模拟层禁读实时秒。处置＝分层：该计时器只准待在 `AnjiaoSave`／`AnjiaoPresentation`，**只能产生存档请求**（`API-SAV-001`），不得读写任何 `RUN-*`、不得被任何 `SEQ-*`／`JOB-*` 依赖，因此不影响确定性（`GWT-TICK-04` 快进等价不破）。口径正文见 `10-ARCH/15` D-6，判据见其 `GWT-SAV-05`；`AnjiaoSim` 内的实时读点仍须 grep = 0（D-3 判定不变）。

**B14 留痕（零新 `JOB-*`／零新 `EXP-*`）**：`MOD-UI`（HUD/菜单）刷新由事件驱动、不承载规则节拍；采集侧与移动组件（`AnjiaoPresentation`）只读键值/执行移动，**不进本表任务行**（呈现层动画/特效除外，D-2）；战斗态完整判据（`API-INP-005`/`007`）由锚点直调 + 现算派生，**不新建节拍**（`ADR-S-0021` D-3/D-4）。全库 `JOB-*` 计数不变（七个，含 🧊 冻结停跑的 `JOB-RAID-ROLL`）。

## 4. 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `30-CONTRACT/31`（`CG-TIME`） | 12 条 `API-WRL-*` 的时间语义与时钟对齐；4 条 `EVT-WRL-*` 是本表 D-4 的产物 | 本批已写实 |
| `50-SEQ/53`（`SEQ-DAILY-TICK`） | D-7 的步序权威落点 | 本批已写实 |
| `20-MODULE/21`（`MOD-WRL`） | 第 4 节宿主清单、第 6 节调度表 = 本表 **B2 的四个** `JOB-*` 的实现归属（B10 新增的 `JOB-ACTION-TICK` 是**第 3 节任务表第五行**、归 `MOD-INP`；连第 3.2 节的 `JOB-PRESSURE-TICK` 计，**全库共六个 `JOB-*`**） | 本批已写实 |
| `20-MODULE/22`（`MOD-CHR`，B3） | `JOB-PRESSURE-TICK` 的档位与宿主登记在第 3.2 节；其"同帧至多一次、不跨日结算边界"沿用 D-1 与 `ADR-S-0004` T2 行的分摊口径 | B3 已同步 |
| `60-DATA-MODEL/61`/`62` | `TYP-DAY-PHASE`/`TYP-SEASON`/`TYP-GAME-CLOCK`/`TYP-CELL-KEY`/`TYP-CHUNK-KEY` + `RUN-GAME-CLOCK`/`RUN-EXPIRY-ENTRY` | 本批填时间空间子集（其余子集 `[设计中]`） |
| `10-ARCH/12` D-5 表 | "时间/昼夜 → `MOD-WRL`"由本批给出实现载体（`UAnjiaoClockSubsystem`） | 已对齐 |
| `10-ARCH/15` + `MOD-SAV`（B7） | 存档面只存 `SimSeconds` + 绝对截止时刻；自动存档触发点由 `JOB-PHASE-TICK`/`JOB-DAILY-TICK` 投递 | **B7 已写实**：投递折成 `API-SAV-001 RequestSave(Trigger, Key)`（`10-ARCH/15` D-5 触发表）；写盘只发生在**帧边界且链外**（`SEQ-SAVE-WRITE` W4），故本表四个 `JOB-*` **零新增**；实时档计时器按第 3.2 节末的例外登记 |
| `02-CONTRACT-REGISTRY` 34/36 组 | 两个 `JOB-*` 改登记为 `JOB-EXPIRY-TICK` 的类别（留痕，不删号） | 本批已同步 |
| **`20-MODULE/33`（`MOD-INP` 门控侧）+ `40-STATE/43` + `30-CONTRACT/40`（B10）** | **本表自 B2 以来第一次新增任务行**：`JOB-ACTION-TICK`（T1／World 级／宿主 `UAnjiaoActionGateSubsystem`），兑现第 3.2 节的 T1 预登记。**D-1~D-9 一字未改**：它仍是"绝对截止时刻 + 自持 next-due"（D-5）、仍禁 Actor Tick（D-2）、仍不读实时秒（D-3）、快进复用同一比较（D-6）。**零新 `EXP-*`**（第 3.1 节七类保持原样，`EXP-COOLDOWN` 仍归 B11——法术冷却到点有副作用，动作冷却"可用"是派生读数） | **B10 已同步**（`ADR-S-0016` D-5；判据 `GWT-INP-M4` 末项） |
| 需求层 | **零改动**。缺口按 L4 回流为 `OPEN-0220`/`0221`/`0222`（需求库 `52-OPEN` Q 组，B2）；B3 同组续立 `OPEN-0223`（体力恢复取整口径） | 已回流 |

## 5. 可验证断言（交实装时转成自动化测试）

- **GWT-TICK-01**（帧预算）：Given 空场景 + 60 FPS，When 连续运行 **1 游戏日**（`↑ INT-GAME-DAY`）的实时长度，Then T0+T1+T2+T3 合计帧均模拟耗时不超过 `ADR-S-0004` D-1 的 4 ms 份额 `[技术值]`。
- **GWT-TICK-02**（**B2 完成判据**）：Given `SimSeconds = 0`（纪元 ≡ 第 1 日 00:00，见 `ADR-S-0008` D-4）且 `GetGameDay() == 1`，When 推进 **`↑ INT-GAME-DAY` 一日之长**（即 48 min ＝ 2880 模拟秒 `[技术值]`：48×60，不含任何游戏规则），Then：① `JOB-CLOCK-ADVANCE` 触发次数 = 帧数；② `EVT-WRL-002`（拂晓 06:00）与 `EVT-WRL-003`（黄昏 21:00）各**恰好 1 次**，顺序为**先拂晓后黄昏**；③ `JOB-DAILY-TICK` 恰好 1 次（首个日结算落在第 1 日 06:00 的锚点上，与拂晓同刻 → 相位事件在前）、`EVT-WRL-001` 恰 1 次、幂等键 `AnchorSimSeconds` 唯一；④ 终点 `GetGameDay() == 2` 且 `GetDayPhase() == NIGHT`（00:00 属夜，见 D-4 的相位窗口）。
- **GWT-TICK-03**（宿主）：Given 全部 `AActor` 子类，When 静态扫描其 `Tick()` 内对 `RUN-*` 字段的写操作，Then 命中 = 0（D-2）。
- **GWT-TICK-04**（快进等价）：Given 同一初始存档处于 22:00（夜），When 分别用「逐帧自然推进到次日 07:00」与「`API-WRL-008` 一次快进到 07:00」，Then 两者的 `(日序, 各 `JOB-*` 触发序列, 各到期项结算结果)` 逐项相等（D-6）。
- **GWT-TICK-05**（唯一真源）：Given 任一模块，When 静态扫描"日序/相位/季"的存储字段与赋值点，Then 全部指回 `RUN-GAME-CLOCK`（读派生）或 `MOD-WRL`（唯一 writer）——出现第二处计数器 = 违 D-3 与 `ARC-OWNERSHIP` D-5。
- **GWT-TICK-06**（绝对截止时刻）：Given 一个"每 7 游戏日一期"的账单任务（周期口径 ↑ 需求层，本处只做机制），When 存档 → 读档 → 再推进同样秒数，Then 触发次数与时刻与不存读完全一致；且存档载荷内**不含**任何倒计时字段（D-5）。
- **GWT-TICK-07**（暂停/离线）：Given 暂停 10 分钟与直接关闭进程 10 分钟两种情形，When 读档，Then `SimSeconds` 与暂停前一致，**没有**经过的游戏日被补算（D-3/D-9）。
- **GWT-TICK-08**（跨 World 连续）：Given 玩家在主世界推进若干部游戏日，When 进入并退出一次地牢远征，Then `SimSeconds` 单调不减且地牢内四路压力之一"时间"读的是同一值（D-8、`ARC-TOPOLOGY` GWT-TOPO-03）。
