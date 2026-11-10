# 契约组：时间空间基准契约组

<!--HEAD id="CG-TIME" kind="contract" status="契约已定" max_lines="200"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INV-07 可运行必需"
  req_src="需/40-INTERFACE.md 第一节"
  provides="API-WRL-001 API-WRL-002 API-WRL-003 API-WRL-004 API-WRL-005 API-WRL-006 API-WRL-007 API-WRL-008 API-WRL-009 API-WRL-010 API-WRL-011 API-WRL-012 EVT-WRL-001 EVT-WRL-002 EVT-WRL-003 EVT-WRL-004"
  consumes="MOD-WRL"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 10-ARCH/13-tick-scheduling.md 95-DECISION/51-ADR/ADR-S-0008-game-clock.md"
  blocks="OPEN-0221 OPEN-0222"
-->

> 本文件的定义体是 `API-WRL-*` / `EVT-WRL-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。
> 状态：`[契约已定]`（2026-11-10 · B2）。`blocks` 列的两项**只卡住两条节点的取值**（`API-WRL-005` 的季推进速度、`API-WRL-010` 的区块边长），不卡本组其余契约的准入——这两条按 L3 只给形状 + `⛔`，实装前必须等需求层回填。
> 时钟口径（为什么是一个 `int64`、为什么边界走表）在 `ADR-S-0008`；档位与幂等在 `ARC-TICK`。本文件不重抄。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 |
|---|---|---|---|
| `INT-GAME-DAY` | `[已定]` | `API-WRL-001`~`008` + `EVT-WRL-001`~`004` + `JOB-*`（`10-ARCH/13`） | `MOD-WRL` |
| `INT-UNIT-SCALE` | `[已定]` | `API-WRL-012`（换算唯一出口）+ `TYP-UNIT-SCALE` | `MOD-WRL` |
| `INT-FOOTPRINT` | `[已定]` | `API-WRL-011`（世界坐标 ↔ 格坐标）+ `TYP-CELL-KEY` | `MOD-WRL` 出键；**占位合法性判定归 `API-BLD-*`**（B8）——见第 9 节末条 |
| `INT-ZONE-DIFFICULTY` | `[已定]` | `API-WRL-009` + `TYP-REGION-DIFFICULTY` | `MOD-WRL` 出难度档；下游 `MOD-ECO`/`MOD-DUN`/`MOD-CLS` 消费 |
| `INT-SAVE`（时间面） | `[已定]` | `RUN-GAME-CLOCK`（`60-DATA-MODEL/62`）+ `API-WRL-001` 读写口 | `MOD-WRL` 写，`MOD-SAV` 持久化（B7） |
| ⛔ 无 `INT-*`：**区块尺寸** | 需求层**未立项** | `API-WRL-010` + `TYP-CHUNK-KEY` | 接缝，见 `OPEN-0221` |
| ⛔ 无 `INT-*`：**一季多少游戏日** | 需求层**未定义** | `API-WRL-005` + `EVT-WRL-004` | 接缝，见 `OPEN-0222` |

**通用约定**（本组全部函数共守，逐条不再重复）：
- 全部时间查询**只接受/返回 `SimSeconds`（`int64`）或其派生值**，不接受实时秒、不接受 `float` 时刻。
- 全部为**只读纯函数**：同一 `SimSeconds` 输入必得同一输出（`ARC-RNG` 无关，本组零随机）。
- 除 `API-WRL-008` 外**零副作用**；`API-WRL-008` 的副作用是"按序补算"，见其定义体。
- 调用方**不得**缓存返回值超过一帧；需要"某个沿"时订阅 `EVT-WRL-*`（`ARC-TICK` D-4）。

## 2. 定义体

### API-WRL-001  `GetSimSeconds()`  [契约已定]
- 上游：↑ `INT-GAME-DAY`、↑ `INT-SAVE`（时间面）
- 签名：`int64 GetSimSeconds() const`
- 前置条件：无（时钟子系统在 `GameInstance` 创建时即存在，见 `MOD-WRL` 第 4 节）
- 后置条件：返回值**单调不减**；暂停期间不变；跨 World（主世界↔地牢）不重置
- 幂等 / 副作用：幂等，无副作用
- 失败语义：不存在失败分支；若时钟未初始化 → 装配顺序错误，由 `SEQ-BOOT`（B15）保证
- 调用方清单：`API-WRL-002`~`008`（内部）、`JOB-EXPIRY-TICK`、`MOD-SAV`（存档面）、`MOD-UI`（只读时钟显示）
- ⛔ 缺口：-

### API-WRL-002  `GetGameDay()`  [契约已定]
- 上游：↑ `INT-GAME-DAY`
- 签名：`int32 GetGameDay() const`（**从 1 起算**）
- 前置条件：无
- 后置条件：= `SimSeconds / 日长 + 1`（日长 `↑ INT-GAME-DAY`，不在此重述）；**派生值，不落存储**
- 幂等 / 副作用：幂等，无副作用
- 失败语义：-
- 调用方清单：`MOD-BLD`（日结算锚点显示）、`MOD-ECON`（账单周期文案）、`MOD-SAV`（存档概要）、`MOD-UI`
- ⛔ 缺口：-

### API-WRL-003  `GetClockOfDay()`  [契约已定]
- 上游：↑ `INT-GAME-DAY`
- 签名：`TYP-GAME-CLOCK GetClockOfDay() const`（载荷含 `Hour`、`Minute`、`Phase`；见 `61-enums`/`62-structs`）
- 前置条件：无
- 后置条件：`Hour`/`Minute` 由 `SimSeconds % 日长` 按 `↑ INT-GAME-DAY` 的"1 游戏小时 = 2 min"口径换算；**这是呈现用的日历读数，不是判定依据**——判定一律用 001/006/007
- 幂等 / 副作用：幂等，无副作用
- 失败语义：-
- 调用方清单：`MOD-UI`（HUD 时钟）、`MOD-CHR`（休息界面"还要多久天亮"）、`MOD-DUN`（远征时长汇报）
- ⛔ 缺口：-

### API-WRL-004  `GetDayPhase()`  [契约已定]
- 上游：↑ `INT-GAME-DAY`
- 签名：`TYP-DAY-PHASE GetDayPhase() const`（`DAY` / `NIGHT`）
- 前置条件：无
- 后置条件：查 `DT_GameCalendar` 的相位区间行（`ADR-S-0008` D-4）得到；**首版两相位互斥且完备**（任一时刻恰属其一）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：查表缺行 → 数据错误，启动期 `SEQ-BOOT` 断言失败（不许回退到硬编码默认档）
- 调用方清单：`MOD-ECO`（↑ `INT-SC-TRAILEFFECT` 的"夜间"窗口条件）、`MOD-CHR`（夜行压力）、`MOD-UI`（天色）、`MOD-BLD`（夜结算前置查询）
- 缺口已闭 ✅：需求层 `ADR-0027`（2026-11-10 · 用户择 **A+C**）裁定相位边界为**正式口径**——昼夜时长唯一 `↑ INT-GAME-DAY`，`需/23-ecology` 的日照表只作呈现。翻案路径：若将来改选"季节可变日照"，本函数改为按季查表；**签名与调用方不变**

### API-WRL-005  `GetSeason()`  [接缝：签名已定，推进未定]
- 上游：↑ `需/23-ecology 第 1.8 节`（两季制：生长季 / 枯季，E1 `[已定]`）
- 签名：`TYP-SEASON GetSeason() const`（`GROWING` / `BARREN`）
- 前置条件：无
- 后置条件：⛔ **季长（1 季 = 多少游戏日）需求层未定义** → 本函数只能返回"由 `DT_GameCalendar` 的季列查得的当前季"；若该列为空，实现必须在启动期断言失败而不是猜一个值
- 幂等 / 副作用：幂等，无副作用
- 失败语义：季列缺失 → 视为配置未就绪，`SEQ-BOOT` 报错；**不得**默认"永远是生长季"（会让枯季机制静默失效）
- 调用方清单：`MOD-ECO`（产出乘算）、`MOD-FOOD`（储备压力）、`MOD-BLD`（牧场枯季失效）、`MOD-UI`
- ⛔ 缺口：**`OPEN-0222`**（季长未定义，需需求层补定义体）；本条**不准入实装**，直到 `OPEN-0222` 关闭

### API-WRL-006  `GetPhaseWindow()`  [契约已定]
- 上游：↑ `INT-GAME-DAY`
- 签名：`TYP-PHASE-WINDOW GetPhaseWindow() const`（载荷 `Phase` + `StartSimSeconds` + `EndSimSeconds`，均为绝对时刻）
- 前置条件：无
- 后置条件：返回**当前相位的完整起止绝对时刻**；窗口长度由表决定，本层不写时长数字
- 幂等 / 副作用：幂等，无副作用
- 失败语义：同 `API-WRL-004`
- 调用方清单：`MOD-ECO`（夜间遭遇窗口的分母）、`MOD-SAV`（存档时机判定）、`JOB-PHASE-TICK`
- 缺口已闭 ✅：原随 `OPEN-0220` 的窗口长度问题，由需求层 `ADR-0027`（用户择 **A+C**）裁定为**固定口径**；若将来翻案为 B（季节可变日照），改的只是 `DT_GameCalendar` 的表行，**本函数签名不变**

### API-WRL-007  `DeadlineOf(DayOffset, Hour)`  [契约已定]
- 上游：↑ `INT-GAME-DAY`；`ARC-TICK` D-5（绝对截止时刻模型）
- 签名：`int64 DeadlineOf(int32 DayOffset, int32 Hour, int32 Minute) const`
- 前置条件：`Hour`/`Minute` 必须落在 `DT_GameCalendar` 已定义的钟点值域内；`DayOffset` 为"相对当前日序的天数"（0 = 今天）
- 后置条件：返回一个**绝对 `SimSeconds`**；调用方存它而不是存倒计时（`INV-07` 迁移面的前提）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：锚点小时不在表内（如季节可变口径下不存在该钟点）→ 取该日内**最近的已定义边界**并在返回值同批写出"已吸附"标记字段，禁止静默
- 调用方清单：`MOD-ECON`（↑ 保护费周期账单）、`MOD-BLD`（↑ 日结算锚点、同盟挡袭周期）、`MOD-ECO`（补刷计时）、`JOB-DAILY-TICK`（自算下一个锚点）
- ⛔ 缺口：-

### API-WRL-008  `RequestFastForward(TargetSimSeconds)`  [契约已定]
- 上游：↑ `INT-GAME-DAY`；`需/10-CORE/13-combat 第 2.3.8 节`（短休/长休的时长口径，本层不重述）
- 签名：`int64 RequestFastForward(int64 TargetSimSeconds) const` → 实际到达的 `SimSeconds`
- 前置条件：**只准在暂停模拟渲染的结算界面调用**（休息、"睡到…"）；`Target >= 当前值`（倒退请求直接拒绝）
- 后置条件：按 `ARC-TICK` D-6 逐个补齐跨界，**每补一次就跑一次对应的 `SEQ-DAILY-TICK` / 相位分发**；返回后 `SimSeconds == Target`（除非触到补算步数上限，见 `ADR-S-0008` D-3）
- 幂等 / 副作用：**非幂等**；副作用 = 触发全部在途事件与到期结算。同一天重复请求不产生第二次日结算（幂等键见 `ARC-TICK` D-5）
- 失败语义：超上限 → 截断到实际可算到的时刻并返回该值，由 `MOD-UI` 提示"还需继续休息"；**不得**部分结算后崩回原时刻
- 调用方清单：`MOD-CHR`（短休/长休入口）、`MOD-DUN`（地牢内扎营）、`MOD-SAV`（读档后补算——**首版为 0**，D-9 不做离线推进）
- ⛔ 缺口：-

### API-WRL-009  `GetRegionDifficulty(WorldPosition)`  [契约已定]
- 上游：↑ `INT-ZONE-DIFFICULTY`（三区难度档，敌人不缩放）
- 签名：`TYP-REGION-DIFFICULTY GetRegionDifficulty(const FVector& WorldPosition) const`
- 前置条件：位置须属已登记分区（分区表由 `MOD-WRL` 第 4 节的区域划分持有）
- 后置条件：返回该位置所属**区**的难度档；同一位置的返回值**不随玩家等级/时间变化**（↑ 需求层"固定难度、敌人不缩放"口径）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：位置在分区表外（如未生成的地牢实例）→ 返回"未定义"枚举值，调用方必须显式处理，**不得**默认最低档
- 调用方清单：`MOD-ECO`（刷怪强度）、`MOD-DUN`（层级映射）、`MOD-CLS`（经验曲线入口的输入）
- ⛔ 缺口：-

### API-WRL-010  `GetChunkKey(WorldPosition)`  [接缝：形状已定，边长未定]
- 上游：⛔ 需求层**无 `INT-*`**（"区块"一词被 `需/23-ecology`、`需/11-world 第 6.2.1 节`、`需/24-equip-item` 与 `INT-SC-TRAILEFFECT` 定义体引用，却无尺寸）
- 签名：`TYP-CHUNK-KEY GetChunkKey(const FVector& WorldPosition) const`（键 = 二维整型格坐标，见 `61-enums`）
- 前置条件：`DT_GameCalendar` 之外的空间参数表已给出边长
- 后置条件：⛔ **边长来自配置表行 `CAL-SPACE-CHUNK`**，本层不写数值；换算仍走 `API-WRL-011` 的格坐标（`↑ INT-FOOTPRINT`）以保证"键 = 格坐标 / 每边格数"
- 幂等 / 副作用：幂等，无副作用
- 失败语义：边长未配置 → 启动期断言失败；**禁止**在 C++ 里出现边长常量（那会造成"改了表但代码还记着旧值"的第二事实源）
- 调用方清单：`MOD-ECO`（种群/枯竭/补刷的分母）、`MOD-WRL`（已探索与已采集的持久化主键面）、`MOD-DUN`
- ⛔ 缺口：**`OPEN-0221`**（需求层须立 `INT-CHUNK` 并给尺寸）；本条**不准入实装**，直到该项关闭

### API-WRL-011  `GetCellKey(WorldPosition)`  [契约已定]
- 上游：↑ `INT-FOOTPRINT`（1 格 = 2 m × 2 m，本层不重抄）
- 签名：`TYP-CELL-KEY GetCellKey(const FVector& WorldPosition) const`
- 前置条件：无
- 后置条件：`格坐标 = floor(世界坐标 / 格边长)`，格边长取自 `API-WRL-012`（**不在本函数内写死**）；负坐标向 −∞ 取整（不用截断取整，否则原点两侧格宽不对称）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：-
- 调用方清单：`MOD-BLD`（占位与升级线替换，判定本体归 `API-BLD-*`）、`MOD-ECO`（区块键的输入）、`MOD-DUN`、`MOD-ITEM`（掉落落位）
- ⛔ 缺口：-

### API-WRL-012  `GetUnitScale()`  [契约已定]
- 上游：↑ `INT-UNIT-SCALE`（距离用米、检定用尺）、↑ `INT-FOOTPRINT`
- 签名：`TYP-UNIT-SCALE GetUnitScale() const`（载荷：米↔UE 单位系数、尺↔米系数、格↔米系数）
- 前置条件：无
- 后置条件：**全工程唯一的换算系数出口**；`AnjiaoSim` 内 grep `0.3048` / 裸 `2.0f` 类字面量命中 = 0（`ADR-S-0008` D-6）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：-
- 调用方清单：`API-WRL-010`/`011`、`MOD-BLD`（占地校验）、`MOD-CHT`（射程/移动距离换算）、`MOD-UI`（尺度显示）
- ⛔ 缺口：-

## 3. 本组事件（`EVT-WRL-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-WRL-001` `OnDayAdvanced` | `TYP-DAY-ADVANCED`（新日序 + 本次日结算的锚点绝对时刻） | `JOB-DAILY-TICK` | `MOD-BLD`、`MOD-ECON`、`MOD-ECO`、`MOD-CHR`、`MOD-SAV` |
| `EVT-WRL-002` `OnDawn`（夜→昼） | `TYP-PHASE-CHANGED`（`Phase` + 边界绝对时刻 + 窗口） | `JOB-CLOCK-ADVANCE` → `JOB-PHASE-TICK` 分发 | `MOD-SAV`（↑ 存档时机）、`MOD-UI`、`MOD-ECO`、`MOD-CHR` |
| `EVT-WRL-003` `OnDusk`（昼→夜） | `TYP-PHASE-CHANGED`（同上） | 同上 | `MOD-SAV`、`MOD-BLD`（夜结算入口）、`MOD-ECO`（夜间遭遇） |
| `EVT-WRL-004` `OnSeasonChanged` | `TYP-SEASON-CHANGED`（`Season` + 起止日序） | `JOB-DAILY-TICK`（仅当日序跨过季边界） | `MOD-ECO`、`MOD-FOOD`、`MOD-BLD`、`MOD-UI` |

**发布纪律**（三条，全组共用）：
1. 事件只携带**身份与绝对时刻**（`TYP-*` / `FName` 行 ID / `SimSeconds`），不携带"该怎么反应"——反应规则归订阅方所属模块。
2. 发布点唯一：`EVT-WRL-001` 只由 `JOB-DAILY-TICK` 发，`EVT-WRL-002`/`003` 只由 `JOB-CLOCK-ADVANCE` 发（`ARC-TICK` D-4）。
3. 顺序确定：相位边界事件（`EVT-WRL-002`/`003`）**早于** `EVT-WRL-001`。首版口径下日结算锚点 `CAL-ANCHOR-DAILY` 与拂晓同为 06:00（`ADR-S-0008` D-4），两件事在同一刻发生 → 本条锁死"天亮在前、日账在后"，订阅方不得假设 `EVT-WRL-001` 先到。日界（00:00）本身不发事件，只改变派生日序。

## 8. 可验收断言（GWT-TS-*，交实装转自动化测试）

- **GWT-TS-01**（B2 判据的时间面）：Given `SimSeconds = 0`，When 推进 `↑ INT-GAME-DAY` 的一日之长，Then `GetGameDay()` 由 1 → 2，且 `EVT-WRL-002`/`003` 各恰好 1 次（完整断言见 `ARC-TICK` GWT-TICK-02）。
- **GWT-TS-02**（纯函数）：Given 任意 `SimSeconds`，When 重复调用 001~004、006、007、011、012 各 100 次，Then 全部返回同一值且无副作用。
- **GWT-TS-03**（沿 vs 查询）：Given 某模块用 `GetDayPhase() == NIGHT` 做沿检测（无状态轮询），When 静态扫描 `JOB-*` 体，Then 命中 = 0；正确写法是订阅 `EVT-WRL-003`。
- **GWT-TS-04**（负坐标格对称）：Given 世界坐标 ±1.9 m 各一点，When 调 `API-WRL-011`，Then 两点落在相邻而非同一格（floor 语义，`↑ INT-FOOTPRINT`）。
- **GWT-TS-05**（快进等价）：见 `ARC-TICK` GWT-TICK-04；额外断言 `API-WRL-008` 返回后 `GetGameDay()` 与逐帧推进结果一致。
- **GWT-TS-06**（换算唯一出口）：Given 全工程，When grep 长度换算字面量（`0.3048`、`↑ INT-FOOTPRINT` 的格边长），Then 命中只在 `AnjiaoCore` 的 `TYP-UNIT-SCALE` 供给点一处。
- **GWT-TS-07**（接缝不猜值）：Given `CAL-SPACE-CHUNK` 边长为空，When 启动 `SEQ-BOOT`，Then 断言失败并报出 `OPEN-0221`；**不得**以默认边长继续运行。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*`）；给需求层未定项拍值（L3）——本组只有一条这样的红线：**不得给 `OPEN-0221`/`0222`/`0220` 猜一个实现值**。
- 跨组引用具体实现类名（应引用 `MOD-*`）；本组文件内不得出现 `UCLASS` 名（宿主细节归 `MOD-WRL` 第 4 节）。
- 用 `float`/`double` 表示时刻，或把 `FDateTime`、引擎实时时钟引入模拟层。
- 在 `API-*` 定义体内写业务规则：难度档**不决定**刷几只怪（那是 `MOD-ECO`）、相位**不决定**扣多少口粮（那是 `MOD-FOOD`/`MOD-CHR`）。
- **占地校验不在本组**：格坐标换算归 `API-WRL-011`，"这块地能不能放"归 `API-BLD-*`（B8）——`ARC-OWNERSHIP` D-4 已把 spawn 与占位判定定在同一处以杜绝两处判定不一致。这是对 `02-REGISTRY` 31 组原"占地校验落 WRL"表述的**修正**，已同批回写注册表。
