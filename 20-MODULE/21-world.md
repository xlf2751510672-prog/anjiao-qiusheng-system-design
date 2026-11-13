# 模块卡：世界/时间/区域/聚落势力基准 ｜ `MOD-WRL`

<!--HEAD id="MOD-WRL" kind="module" status="契约已定" max_lines="300"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INT-FACTION-DIPLOMACY INV-07 可运行必需"
  req_src="需/10-CORE/11-world.md 需/40-INTERFACE.md 第一节"
  provides="API-WRL-001 API-WRL-002 API-WRL-003 API-WRL-004 API-WRL-005 API-WRL-006 API-WRL-007 API-WRL-008 API-WRL-009 API-WRL-010 API-WRL-011 API-WRL-012 EVT-WRL-001 EVT-WRL-002 EVT-WRL-003 EVT-WRL-004"
  consumes="-"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md 10-ARCH/13-tick-scheduling.md 50-SEQ/53-daily-tick.md"
  blocks="-"
-->

> 一句话身份：**全游戏的日历、空间键与日结算节拍的唯一权威**。别的模块可以决定"发生了什么"，只有本模块决定"现在是什么时候、这是哪一格"。
> 状态：`[契约已定]`（2026-11-10 · B2）。⚠ 准入范围见第 8 节：`API-WRL-005`（季）与 `API-WRL-010`（区块）**仍是接缝，不准入实装**；本模块其余契约可交实现。
> 本文件**可以单独喂给 AI**：`load_with` 列出的就是它需要的其余文件（L5/第三章施工包）。契约正文一律在 `30-CONTRACT/31`，本卡只列 ID 与一句话（L1 层内版）。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. 持有并推进唯一时间真源 `SimSeconds`，把边界穿越转成事件 —— ↑ `INT-GAME-DAY`。
2. 提供日历/相位/季的**纯派生查询**与绝对截止时刻换算 —— ↑ `INT-GAME-DAY`、`ARC-TICK` D-5。
3. 提供世界坐标 ↔ 占地格/区块键的唯一换算 —— ↑ `INT-FOOTPRINT`、↑ `INT-UNIT-SCALE`；区块 ✅已解除〔`ADR-0028`〕`OPEN-0221`。
4. 提供位置 → 区域难度档的查表 —— ↑ `INT-ZONE-DIFFICULTY`。
5. 作为日结算链 `SEQ-DAILY-TICK` 的**发起者与顺序权威**，以及统一到期队列的宿主 —— ↑ `可运行必需`、↑ `INT-SAVE`（存档时机的投递方）。
6. 持有"已探索区块 / 各区块已采集"索引的**键面形状**（内容归 B7/B9）—— ↑ `需/11-world 第 6.2.1 节`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 任何规则与数值：口粮扣多少、袭击概率、枯竭阈值、账单金额 | `MOD-FOOD`/`MOD-ECON`/`MOD-BLD`/`MOD-ECO`（各按需求层权威节） | 本模块实现体里出现规则词或常量（`SEQ-DAILY-TICK` I-10） |
| 随机数 | `API-CHT-DIE`（`INV-01`，B4） | 本模块调用 `FRand`/`FMath::RandRange` |
| 伤害与耐久损失 | `API-CHT-DAMAGE` / `SM-FACILITY-STATE`（`INV-02`，B4/B8） | 日结算里直接改生命/耐久 |
| 存档的**写盘与迁移** | `MOD-SAV`（B7） | 本模块出现 `SaveGameToSlot` |
| 设施占位合法性判定 | `API-BLD-*`（B8）——`ARC-OWNERSHIP` D-4 把 spawn 与占位判定绑在一处 | 本模块提供"能不能放"的函数 |
| 聚落势力的**外交状态机与收费** | `MOD-ECON` + `SM-SETTLEMENT-RELATION`（B12）；本模块只出"现在是第几日/哪一季" | 本模块存好感度或账单状态 |
| UI 层的"几点几分"格式化文案 | `MOD-UI`（B14） | 本模块返回字符串 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-WRL-001` | 唯一真源：读 `SimSeconds` | ↑ `INT-GAME-DAY` | `30-CONTRACT/31` 第 2 节 |
| `API-WRL-002` | 日序（派生，从 1 起） | ↑ `INT-GAME-DAY` | 同上 |
| `API-WRL-003` | 当日钟点读数（**呈现用，非判定用**） | ↑ `INT-GAME-DAY` | 同上 |
| `API-WRL-004` | 当前相位 `DAY`/`NIGHT` | ↑ `INT-GAME-DAY` | 同上 |
| `API-WRL-005` | 当前季 ⛔ 推进未定 | ✅已解除〔`ADR-0028`〕`OPEN-0222` | 同上（接缝） |
| `API-WRL-006` | 当前相位的起止**绝对时刻** | ↑ `INT-GAME-DAY` | 同上 |
| `API-WRL-007` | "第 N 日的 H:M" → 绝对截止时刻 | ↑ `INT-GAME-DAY` `INV-07` | 同上 |
| `API-WRL-008` | 快进（休息/过夜），走同一条结算链 | ↑ `INT-GAME-DAY` | 同上 |
| `API-WRL-009` | 位置 → 区域难度档 | ↑ `INT-ZONE-DIFFICULTY` | 同上 |
| `API-WRL-010` | 位置 → 区块键 ⛔ 边长未定 | ✅已解除〔`ADR-0028`〕`OPEN-0221` | 同上（接缝） |
| `API-WRL-011` | 位置 → 占地格键 | ↑ `INT-FOOTPRINT` | 同上 |
| `API-WRL-012` | 尺度换算系数唯一出口 | ↑ `INT-UNIT-SCALE` | 同上 |
| `EVT-WRL-001` | 新的一天（日结算锚点后发） | ↑ `INT-GAME-DAY` | `30-CONTRACT/31` 第 3 节 |
| `EVT-WRL-002` | 拂晓（夜→昼） | ↑ `INT-GAME-DAY` | 同上 |
| `EVT-WRL-003` | 黄昏（昼→夜） | ↑ `INT-GAME-DAY` | 同上 |
| `EVT-WRL-004` | 季切换 ⛔ | ✅已解除〔`ADR-0028`〕`OPEN-0222` | 同上（接缝） |

## 3. 消费的 EVT-* / 上游依赖

- **不消费任何 `EVT-*` / 他模块 `API-*`**（自足头 `consumes="-"` 是本模块的边界声明，不是省略）：本模块是事件源头。若将来出现"`MOD-WRL` 订阅别人"，即为职责越界（第 1 节禁止清单），并会让"时钟依赖业务、业务依赖时钟"的环出现在追溯矩阵里。
- **谁消费本模块**不在本文件维护（那是第二事实源）——查 `03-TRACEABILITY.md` 的反向映射即可得。
- 依赖的**只读内容表**（由 B6 数据管线供给，运行期零写入）：`DT_GameCalendar` 的相位/锚点/季/空间参数行（形状见 `60-DATA-MODEL/62` 第 2.7 节）。这不是"消费他模块契约"，而是读内容快照（`ARC-OWNERSHIP` D-2 白名单第③件）。
- 初始化顺序：时钟子系统须在 `SEQ-BOOT`（B15）的世界生成之前就绪，否则首日结算会丢失（`SEQ-DAILY-TICK` S0 的锚点判定依赖已就绪的表）。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoClockSubsystem : UGameInstanceSubsystem` | **进程级**（跨 World 不销毁） | `AnjiaoSim`（实现在此，接口在 `AnjiaoCore`） | `RUN-GAME-CLOCK`、`RUN-EXPIRY-QUEUE`、四个 `JOB-*`、S0 的幂等锚点 | 001~008 的推进与发事件 |
| `AnjiaoTimeRules : 无状态纯函数集（`AnjiaoCore` 头 + `AnjiaoCore` 实现） | **纯数据级**（无 UObject） | `AnjiaoCore` 声明 + 实现（C3 落点修正，见下注） | 无状态（派生即算即返；缓存字段须可由 `SimSeconds` 重算） | 002~007 的换算体 |
| `UAnjiaoWorldIndexSubsystem : UWorldSubsystem` | **World 级** | `AnjiaoSim` | `RUN-CHUNK-KNOWLEDGE`（已探索/已采集索引，键 = `TYP-CHUNK-KEY`）、区域分区表 | 009~011 |
| `UAnjiaoUnitScaleProvider : 静态供给点` | 无宿主（编译期/启动期常量） | `AnjiaoCore` | `TYP-UNIT-SCALE` | 012 |

> **C3 落点修正（`AnjiaoTimeRules`）**：本表原写「`AnjiaoCore` 头、`AnjiaoSim` 实现」。实装发现 `ANJIAOCORE_API` 导出的自由函数**必须在导出模块内实现**——跨模块定义触发 MSVC C4273「dll 链接不一致」。故声明与实现同落 `AnjiaoCore`（`Public/Services/AnjiaoTimeRules.h` + `Private/Services/AnjiaoTimeRules.cpp`）。这是导出链接约束下的落点调整，非契约签名改动；记第四十六批回执。下方「实现只在 `AnjiaoSim`」指**服务接口**（时钟/空间索引等 UINTERFACE 实现体），纯函数集 `AnjiaoTimeRules` 不在此列。

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1/D-7）。本模块**不提供** Actor。
- 时钟子系统是 `ARC-OWNERSHIP` D-2 白名单第①件（跨 World 三件之一）；`UAnjiaoWorldIndexSubsystem` 是 World 级——**探索进度按 World 分仓**，主世界的已探索区块不因进地牢而丢失（↑ `需/11-world 第 6.2.1 节` 的世界状态面，具体存档字段归 B7）。
- 判定：本模块内出现 `SpawnActor` / `Destroy` 的调用点 = 0（本模块不生成任何实体）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-GAME-CLOCK`（`SimSeconds` + `SchemaVersion`） | `MOD-WRL`（唯一，`JOB-CLOCK-ADVANCE`） | 全体经 `API-WRL-001` | **Y**（B7 汇总，B16 落表） | `[契约已定]` |
| `RUN-EXPIRY-QUEUE`（统一到期队列） | `MOD-WRL` 维护容器；条目由各权威模块投递 | `JOB-EXPIRY-TICK` | **Y** | `[契约已定]`（类别由 B5/B9/B11/B12 填） |
| `RUN-CHUNK-KNOWLEDGE`（已探索区块 / 各区块已采集剩余量） | `MOD-WRL` | `MOD-ECO`（枯竭与补刷输入）、`MOD-UI`（地图） | **Y**（↑ 需求层世界状态行） | `[设计中]`：键形状本批定，值面与"采集剩余量"结构归 B9 |
| `TYP-CELL-KEY` / `TYP-CHUNK-KEY` 派生缓存 | `MOD-WRL` | 内部 | N（可重算） | 格 `[契约已定]` / 区块 ⛔ |
| 日结算幂等锚点（上次完成的 `AnchorSimSeconds`） | `MOD-WRL`（`SEQ-DAILY-TICK` S8 后写入） | `JOB-DAILY-TICK` | **Y**（否则读档后重跑一天） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 的自检）：上表每行"谁写"只有一个模块；本模块对外**只读**（`API-*` 全部 `const`，除 `API-WRL-008`）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| `JOB-CLOCK-ADVANCE` | 每帧（未暂停） | T0 帧内 | ≤ 0.05 ms（`ADR-S-0004` D-1） |
| `JOB-PHASE-TICK` | `EVT-WRL-002`/`003` 到达 | T4 事件驱动 | ≤ 2 ms（同上） |
| `JOB-DAILY-TICK` | 每游戏日日结算锚点（`CAL-ANCHOR-DAILY`，绝对截止时刻驱动） | T3 游戏节拍 | 单链峰值 ≤ 20 ms，**同帧完成**（`SEQ-DAILY-TICK` I-1） |
| `JOB-EXPIRY-TICK` | 队列最近项 `Deadline <= SimSeconds` | T2 1Hz | ≤ 3 ms，超预算按 `ADR-S-0004` D-1 分摊 |

- 档位与预算的定义处是 `ADR-S-0004`，宿主限制的定义处是 `ARC-TICK` D-2，**本卡不重抄**其表。
- 本模块**不得**新增第五个 `JOB-*`：任何"还想每 X 秒看一眼"的需求，先归入 `JOB-EXPIRY-TICK` 的类别或让相关模块自己挂 World 级节拍。

## 7. 接缝与状态机 / 时序落点

- **时序**：`SEQ-DAILY-TICK`（`50-SEQ/53`）——本模块是发起者，顺序权威在该文件。
- **架构**：`ARC-TICK`（`10-ARCH/13`，四档与任务表）、`ARC-OWNERSHIP` D-2/D-5、`ARC-TOPOLOGY` D-4（World 划分与跨 World 时间连续）。
- **口径决策**：`ADR-S-0008`（时钟）、`ADR-S-0004`（帧预算）。
- **本模块没有状态机**：`DAY`/`NIGHT` 与两季是**查表派生的分类**，不是状态机——没有"迁移守卫"，只有"越过某个绝对时刻"。故 `40-STATE/` 下不为其建档；若将来出现"需要守卫的相位迁移"（如"入夜时若玩家在地牢则……"），那属于订阅方模块自己的 `SM-*`，不落本模块。
- **下游指针**：存档面 → `10-ARCH/15` + `MOD-SAV`（B7）；表落地 → `60-DATA-MODEL/63` + `10-ARCH/14`（B6）；HUD 时钟显示 → `MOD-UI`（B14）。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B2 |
|---|---|---|---|
| 两季"昼夜日照时长"与固定昼夜切分冲突 | `OPEN-0220` ✅ **已决**（2026-11-10 需求层 `ADR-0027` · 用户择 **A+C**） | **接缝已转正**：昼夜时长唯一 `↑ INT-GAME-DAY`，本模块按固定口径出相位；边界小时仍**从 `DT_GameCalendar` 读**（不写死，这是本层的表示选择而非过渡实现）。生态那张日照表降为呈现口径 → 天色/光照曲线归 `ADR-S-0007` 的母材质通道（选项 C 的落点）。若将来翻案为 B：只加表列，`API`/`JOB`/`SEQ` 形状全不变 | **无**（B2 已收口，本模块无残留等待） |
| "区块"无尺寸、未立 `INT-*` | `OPEN-0221`（`[待系统设计 · 需求层补定义体]`） | `TYP-CHUNK-KEY` 只定键形状；`API-WRL-010` 的边长从 `CAL-SPACE-CHUNK` 行读，**缺行即启动期断言失败**（`GWT-TS-07`），禁止猜值 | 阻塞 `API-WRL-010`/`RUN-CHUNK-KNOWLEDGE` 的**转正与实装**；不阻塞其余 11 条 `API` |
| 两季制缺"1 季 = 多少游戏日" | `OPEN-0222`（同上） | `API-WRL-005`/`EVT-WRL-004`/`CAL-SEASON-*` 只定形状与失败语义（缺列即报错，不得默认"永远生长季"） | 阻塞 `API-WRL-005`/`EVT-WRL-004` 转正；不阻塞本批其余 |
| 体积轨 / 品质档等 | `OPEN-0133` `OPEN-0066` | 与本模块无关（归 B5），此处仅声明**不在本模块留任何接缝** | — |

> 三条缺口的登记与证据在需求库 `52-OPEN` Q 组（提出方＝系统设计层，2026-11-10 第十五批），本层镜像在 `95-DECISION/97-OPEN-S.md` 第一章。**`OPEN-0220` 已于同日第十六批由用户裁 A+C 结案**（需求层 `ADR-0027`）→ 本模块该项接缝转正，剩 `OPEN-0221`/`0222` 仍待需求层补定义体。**本层不代用户裁决、不代需求层立项**（L4）。

## 9. 可运行验收

- **GWT-WRL-01**（B2 判据）：Given 新游戏，When 推进 `↑ INT-GAME-DAY` 的一日之长，Then `GetGameDay()` 由 1→2、`EVT-WRL-002`/`003` 各恰 1 次、`JOB-DAILY-TICK` 恰 1 次（完整断言：`ARC-TICK` GWT-TICK-02）。
- **GWT-WRL-02**（唯一 writer）：Given 全工程代码，When 扫描 `SimSeconds` 的赋值点与 `DayIndex`/`Phase` 的存储字段，Then 赋值点 = 1（本模块 `JOB-CLOCK-ADVANCE`）且无任何第二处日历存储（`ARC-OWNERSHIP` D-5）。
- **GWT-WRL-03**（跨 World 连续）：Given 主世界已推进若干游戏日，When 进入并退出一次地牢远征，Then `SimSeconds` 单调不减、主世界日序不变、地牢内"时间压力"读的是同一真源（`ARC-TICK` D-8）。
- **GWT-WRL-04**（暂停与离线）：Given 暂停 N 分钟或关闭进程 N 分钟，When 读档，Then `SimSeconds` 不变，没有任何游戏日被补算（`ARC-TICK` D-9）。
- **GWT-WRL-05**（快进等价）：见 `SEQ-DAILY-TICK` GWT-DAILY-03；补充断言 `API-WRL-008` 在目标早于当前时直接拒绝且不改变任何状态。
- **GWT-WRL-06**（换算唯一出口）：`CG-TIME` GWT-TS-06 —— 全工程长度换算字面量命中 = 1 处供给点。
- **GWT-WRL-07**（接缝不猜值）：`CAL-SPACE-CHUNK` 或季列为空时启动即失败并指名对应 `OPEN` 号；**禁止**回退到内置默认值。
- **GWT-WRL-08**（幂等重放）：Given 同一存档读两次，When 各自推进到同一 `SimSeconds`，Then 日结算次数、事件序列与到期处理结果完全一致（`SEQ-DAILY-TICK` I-5）。
