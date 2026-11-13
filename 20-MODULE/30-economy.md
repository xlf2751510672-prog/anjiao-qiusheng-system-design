# 模块卡：价格/收购/黑市/好感执行 ｜ `MOD-ECON`

<!--HEAD id="MOD-ECON" kind="module" status="契约已定" max_lines="300"
  upstream="INT-PRICE INT-PRICE-BUY INT-PRICE-SELL INT-FACTION-DIPLOMACY INT-BLACK-MARKET INT-DEMAND-DRIFT INT-RESTAURANT-PREMIUM INT-GAME-DAY INT-SAVE INV-01 INV-07 可运行必需"
  req_src="需/20-SYSTEM/25-economy.md 需/20-SYSTEM/21-building.md 第 3.6 节 需/10-CORE/11-world.md 第 1.5 节"
  provides="API-ECON-001 API-ECON-002 API-ECON-003 API-ECON-004 API-ECON-005 API-ECON-006 API-ECON-007 API-ECON-DAILY EVT-ECON-001 EVT-ECON-002 EVT-ECON-003 EVT-ECON-004 RUN-ECON-RELATION JOB-RAID-ROLL"
  consumes="API-WRL-001 API-WRL-002 API-WRL-007 API-WRL-009 API-CHR-001 API-CHR-002 API-CHR-015 API-CHT-DIE API-BLD-007 API-BLD-DAILY-ASSESS API-ITEM-001 API-ITEM-002 API-INP-005 API-MGC-012"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/35-economy-faction.md 40-STATE/45-settlement-relation.md 60-DATA-MODEL/71-structs-economy.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0018-economy-faction.md 50-SEQ/53-daily-tick.md"
  blocks="OPEN-0008 OPEN-0032 OPEN-0052 OPEN-0071 OPEN-0135 OPEN-0137 OPEN-0138 OPEN-0140 OPEN-0244 OPEN-0245 OPEN-0246 OPEN-0247"
-->

> 🧊 **第三十一批冻结（2026-11-13 · 需求库 `ADR-0030` D-8 · 本层 `ADR-S-0019`）**：用户裁定暂时全面取消阵营收税/袭击、阵营固定中立 ⇒ 本模块**职责 3/4/5/6（关系面/保护费账单/袭击判定/S7）冻结**，`JOB-RAID-ROLL` 停、`SM-SETTLEMENT-RELATION` 冻结、`API-ECON-003~007`/`DAILY` 停 `[设计中]`。**保留职责 1/2（定价/交易）+ 黑市 + 金币转交**。主世界改建筑/生存/适应期（需求库 11-world §1.5.0），威胁来自生态生物与地牢、不再来自阵营。原文 R10 留痕，恢复须另走 ADR。
>
> 一句话身份：**全工程唯一的"钱怎么流、价怎么算、聚落关系怎么变"的执行权威**——定价单函数三口径、保护费账单、好感五档、袭击判定；别的模块决定"该不该收/该不该打"，只有本模块决定"收多少、关系第几档、今夜判没判中"。〔🧊 第三十一批：聚落关系/保护费/袭击冻结，仅留定价/交易〕
> 状态：`[契约已定]`（2026-11-12 · B12）〔🧊 第三十一批：关系/账单/袭击面降 `[设计中]`，定价/交易面仍 `[契约已定]`〕。⚠ 准入范围见第 8 节：四处条目级接缝（卖价范围/归属判定/级别映射/月度窗口）+ 任务系统零调用方；其余条目可交实现。
> 本文件**可以单独喂给 AI**：`load_with` 列出的就是它需要的其余文件（L5/第三章施工包）。契约正文一律在 `30-CONTRACT/35`，本卡只列 ID 与一句话（L1 层内版）。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. 提供**唯一定价服务**（买/卖/黑市三口径同函数），好感折扣与限购作用域单点 —— ↑ `INT-PRICE` `INT-PRICE-BUY` `INT-PRICE-SELL`（`ADR-S-0018` D-1）。
2. 执行交易（买入入包/卖出移除/黑市被骗骰/限购计数），金币与库存只转交 —— ↑ `INT-PRICE` `INT-BLACK-MARKET`。
3. 持有聚落关系面（好感档/欠费/账单/戒备期/限购/任务键集），出关系读数 —— ↑ `INT-FACTION-DIPLOMACY`（`ADR-S-0018` D-2）。
4. 执行保护费账单（出账/缴费/欠费推进/跨档问询），周期经绝对截止时刻 —— ↑ `INT-FACTION-DIPLOMACY` `INT-GAME-DAY`。
5. ~~每游戏夜袭击判定（`JOB-RAID-ROLL`，T3 相位档），掷骰唯一经 `API-CHT-DIE`、后果只转交~~ 🧊 **第三十一批冻结停跑**（`ADR-S-0019`，触发点 = 0）—— ↑ `INT-FACTION-DIPLOMACY` `INV-01`（`ADR-S-0018` D-3/D-4，原文留痕）。
6. 作为 `SEQ-DAILY-TICK` **S7** 的被调用方（账单到期/欠费推进/问询触发）—— ↑ `可运行必需`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 金币余额的持有与写入 | `MOD-CHR`（`RUN-CHR-ATTRIBUTES.GoldBalance`，经 `API-CHR-015`，`ADR-S-0018` D-6） | 本模块出现金币字段或余额赋值 |
| 掷骰（袭击概率/黑市被骗） | `API-CHT-DIE`（`INV-01`） | 本模块调 `FRand`/`FMath::RandRange` |
| 砸毁设施/抢仓储/扣 HP 的执行 | `API-BLD-007`/`API-ITEM-002`（后果转交，`INV-02` 同向） | 本模块写 `RUN-FACILITY-*`/`RUN-ITEM-*`/`RUN-CHT-VITALS` |
| 袭击队 Actor（兵种/编成）生成 | B13（`MOD-DUN`/表现侧，`ADR-S-0016` D-3） | 本模块 `SpawnActor` |
| F 档双因子判定 | `MOD-BLD`（`API-BLD-DAILY-ASSESS`，S6 出输入面） | 本模块自算占地格/Tier 总和 |
| 基地归属判定式（中心格 vs 多数） | 需求层裁决 ⛔`OPEN-0244` | 本模块自择判定式 |
| 战斗态/增益槽/叠加合算 | `API-INP-005`/`API-MGC-012`/`API-CHT-003`（B11 交下三条） | 本模块自持战斗态/增益槽/合算分支 |
| 存档写盘与迁移 | `MOD-SAV`（B7） | 本模块出现写盘调用 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-ECON-001` | 唯一定价服务（买/卖/黑市三口径同函数） | ↑ `INT-PRICE*` | `30-CONTRACT/35` 第 2 节 |
| `API-ECON-002` | 执行交易（入包/移除/被骗骰/限购计数） | ↑ `INT-PRICE` `INT-BLACK-MARKET` | 同上 |
| `API-ECON-003` | 聚落关系读数（事实 + 派生） | ↑ `INT-FACTION-DIPLOMACY` | 同上 |
| `API-ECON-004` | 缴保护费（金币 + 实物、欠费归零） | ↑ `INT-FACTION-DIPLOMACY` | 同上 |
| `API-ECON-005` | 阵营任务奖励入口（⛔ 任务系统接缝，零调用方） | ⛔ `OPEN-0247` | 同上（接缝） |
| `API-ECON-006` | 袭击判定读数（准入 + 概率行 + 候选级） | ↑ `INT-FACTION-DIPLOMACY` | 同上 |
| `API-ECON-007` | 跨档问询结算（登记/承诺/拒绝） | ↑ `INT-FACTION-DIPLOMACY` | 同上 |
| `API-ECON-DAILY` | 账单到期/欠费推进/问询触发（S7） | ↑ `INT-FACTION-DIPLOMACY` `INT-PRICE` | 同上 |
| `EVT-ECON-001` | 好感变化沿 | ↑ `INT-FACTION-DIPLOMACY` | `30-CONTRACT/35` 第 4 节 |
| `EVT-ECON-002` | 账单出账/结清沿 | 同上 | 同上 |
| `EVT-ECON-003` | 袭击命中沿（只带事实，不带后果） | 同上 | 同上 |
| `EVT-ECON-004` | 交易完成沿 | ↑ `INT-PRICE` | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`EVT-WRL-003`（黄昏）**：~~`JOB-RAID-ROLL` 的唯一触发沿（每游戏夜判一次，`ARC-TICK` D-4）~~ 🧊 第三十一批冻结、本消费点停跑留痕（`ADR-S-0019`）；**禁止**轮询 `GetDayPhase()==NIGHT` 做沿检测。
- **`API-WRL-001/002/007`**：时间真源、日序、绝对截止时刻换算（账单周期/同盟挡袭周期）。
- **群系读数**：基地中心格群系由 `MOD-WRL` 区域分区表（`API-WRL-009` 同源的位置→区域映射）+ `DT_EconCfg.FACTION-*` 的群系行 ID 清单查得 → 势力范围归属输入（⛔`OPEN-0244` 判定式留接缝；**不新增 `API-WRL-*`**，群系是内容表行标签）。
- **`API-CHR-001/002`**：魅力实时值与调整值（买入折扣）；**`API-CHR-015`**：金币唯一写入口（交易/缴费转交）。
- **`API-CHT-DIE`**：袭击概率骰与黑市被骗骰（`SAMPLING` 域，`INV-01`）。
- **`API-BLD-DAILY-ASSESS`（S6）**：F 档双因子输入面（本模块只读结论，不自算）；**`API-BLD-007`**：砸毁设施转交。
- **`API-ITEM-001/002`**：交易入包/移除、抢仓储转交。
- **`API-INP-005`**：战斗态只读（不自持）；**`API-MGC-012`**：增益类效果转交（不自持槽）。
- **只读内容表**：`DT_EconCfg`（定价/账单/好感/袭击/限购行，形状见 `71` 第 3 节）+ `63` 第 2.1 节 `BaseValueGold`（逐物基准价值）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoEconomySubsystem : UGameInstanceSubsystem` | **进程级**（跨 World 不销毁，关系面 World 级一份但宿主进程级以保跨地牢连续） | `AnjiaoSim`（接口在 `AnjiaoCore`） | `RUN-ECON-RELATION`、`JOB-RAID-ROLL`、S7 入口 | 001~007、`DAILY` |
| `UAnjiaoEconomyRules : 无状态纯函数集（`AnjiaoCore` 头，`AnjiaoSim` 实现） | **纯数据级**（无 UObject） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态（定价/倍率/概率派生即算即返） | 001/003/006 的求值体 |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1/D-7）。本模块**不提供** Actor。
- 判定：本模块内 `SpawnActor`/`DestroyActor` 调用点 = 0（袭击队 Actor 归 B13）。
- 判定：本模块内 `FRand`/`FMath::RandRange` 命中 = 0（掷骰归 `API-CHT-DIE`）；`GoldBalance`/`RUN-FACILITY-*`/`RUN-ITEM-*`/`RUN-CHT-VITALS` 赋值点 = 0（转交）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-ECON-RELATION`（逐阵营好感档/欠费/账单截止/戒备期/问询键/同盟挡袭/限购/任务键） | `MOD-ECON`（唯一：`API-ECON-004`/`005`/`007`/`DAILY`/`JOB-RAID-ROLL`） | 本模块 `API-ECON-003`/`006`；他模块经 `API-*` 或订阅 `EVT-ECON-*` | **Y**（`SEC-ECON` #19，B12） | `[契约已定]`（值 ⛔`OPEN-0008`） |
| F 档/缴费倍率/买价折扣/袭击概率/限购上限/账单金额 | **无人写**（查 `DT_EconCfg` + S6 输入面现算） | 同上 | **N**（`ADR-S-0018` D-2：派生量不落盘） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 的自检）：上表每行"谁写"只有一个模块；金币不在本表（归 `MOD-CHR`）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| `JOB-RAID-ROLL` 🧊 | ~~`EVT-WRL-003`（黄昏）到达，每游戏夜判一次~~ **冻结停跑**（第三十一批 `ADR-S-0019`，触发点 = 0） | T3 相位档（`ADR-S-0004`，预登记留痕） | ≤ 2 ms（`ADR-S-0004` D-1 T3 份额） |

- `API-ECON-DAILY` **不是** `JOB-*`：它是 `SEQ-DAILY-TICK`（`50-SEQ/53`）的 S7 步，由 `JOB-DAILY-TICK` 调用。
- 账单到期走 `JOB-EXPIRY-TICK` 的 `EXP-BILL` 类别（B2 预登记，本批写实），**零新 `EXP-*`**。
- 档位与预算的定义处是 `ADR-S-0004`，登记处是 `ARC-TICK`（`10-ARCH/13`）§3 任务表第七行，**本卡不重抄**其表。

## 7. 接缝与状态机 / 时序落点

- **状态机**：`SM-SETTLEMENT-RELATION`（`40-STATE/45-settlement-relation.md`）——好感五档迁移（任务 +1/拒许可 −1/钳 0–4）；戒备期与欠费是独立轴。
- **时序**：`SEQ-DAILY-TICK` S7（`50-SEQ/53`）；`JOB-RAID-ROLL` 在相位档（不在日链，I-9）。
- **架构**：`ARC-TICK`（`10-ARCH/13`）§3 第七行 + §3.1 `EXP-BILL`；`ARC-OWNERSHIP` D-2/D-5；`ARC-SAVEPIPELINE`（`10-ARCH/15`）`SEC-ECON` #19。
- **口径决策**：`ADR-S-0018`（D-1 定价单函数 / D-2 好感事实与派生轴 / D-3 袭击相位档 / D-4 后果转交 / D-5 三件套 / D-6 金币归 CHR / D-7 黑市与缺口 / D-8 行 ID 与配置表）。
- **下游指针**：金币写入口 → `MOD-CHR`（`API-CHR-015`）；砸毁/抢掠 → `MOD-BLD`/`MOD-ITEM`；袭击队生成 → B13；存档面 → `MOD-SAV`（B7）；关系面板 → `MOD-UI`（B14）。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B12 |
|---|---|---|---|
| 卖价适用范围（全体 NPC vs 仅注册商人） | `OPEN-0032`（`[待玩测/实装期]`） | `API-ECON-001` 按"仅注册商人"保守实现标 ⛔ | 不阻塞（保守值可跑） |
| 基地归属判定式（中心格 vs 占地格多数两稿互斥） | `OPEN-0244`（本批 L4 新立，`[待系统设计]`） | `API-ECON-006`/`JOB-RAID-ROLL` 守卫只读"已登记归属"，判定式留接缝 | 卡归属判定；不阻塞其余 |
| 袭击级别↔触发映射（两稿冲突） | `OPEN-0245`（本批 L4 新立，`[待系统设计]`） | 只交"命中→候选级"形状，级别选择留接缝 | 卡级别选择；概率四行可交 |
| 限购"月度"窗口无定义体 | `OPEN-0246`（本批 L4 新立，`[待系统设计]`） | `QuotaWindowAnchorSimSeconds` 照落盘、`QUOTA-WINDOW-*` 行留空，`API-ECON-DAILY` 刷新分支停 `[设计中]` | 卡窗口刷新；计数与超限转黑市可交 |
| 阵营任务系统全库零定义体 | `OPEN-0247`（本批 L4 新立，`[待系统设计]`） | `TaskKeys` 空集接缝、`API-ECON-005` 只交奖励入口形状、零调用方 | 卡任务接取/进度；奖励入口形状可交 |
| 袭击编成/后果比例/保护费数值/敌视断供/枯竭浮动/餐馆溢价/行值 | `OPEN-0137`/`0138`/`0135`/`0140`/`0071`/`0052`/`OPEN-0008` | 各走 `DT_EconCfg` 空列组，缺行断言报号 | 不阻塞契约形状 |

> 四号新立（`OPEN-0244`~`0247`）的登记与证据在需求库 `52-OPEN` T 组（第三十批 · 2026-11-12，提出方＝系统设计层），本库镜像在 `95-DECISION/97-OPEN-S.md`。**本层不代用户裁决、不代需求层立项**（L4）。

## 9. 可运行验收

- **GWT-ECON-M1**（定价单函数）：`API-ECON-001` 三口径可在不构造 Actor 前提下单测；全工程定价公式 grep = 1 处（`GWT-ECON-01`）。
- **GWT-ECON-M2**（唯一 writer）：Given 全工程，When 扫描 `RUN-ECON-RELATION` 赋值点，Then 全部命中本模块写入口；他模块直改 = 0 处。
- **GWT-ECON-M3**（零旁路）：Given 本模块实现体，When grep `FRand|GoldBalance 赋值|RUN-FACILITY-* 赋值|SpawnActor`，Then 四处命中均 = 0（掷骰/金币/后果/生成全转交）。
- **GWT-ECON-M4**（夜判等价）：Given 同一存档，When 分别以「逐帧推进 N 夜」与「快进 N 夜」，Then 袭击判定次数与命中序列逐项相等（`GWT-TICK-04` 在本模块的实例）。