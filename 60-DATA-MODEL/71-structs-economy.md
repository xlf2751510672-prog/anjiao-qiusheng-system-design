# 数据模型：结构体与运行时状态：聚落关系 / 经济配置表

<!--HEAD id="RUN-ECON-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-PRICE INT-PRICE-BUY INT-PRICE-SELL INT-FACTION-DIPLOMACY INT-BLACK-MARKET INT-DEMAND-DRIFT INT-RESTAURANT-PREMIUM INT-SAVE INV-07 可运行必需"
  req_src="需/20-SYSTEM/25-economy.md 第 2~7 节 需/20-SYSTEM/21-building.md 第 3.6 节 需/10-CORE/11-world.md 第 1.5 节 第 6.2.1 节 需/40-INTERFACE.md INT-PRICE INT-FACTION-DIPLOMACY"
  provides="TYP-* RUN-*" consumes="MOD-ECON MOD-WRL MOD-BLD MOD-CHR MOD-ITEM MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/35-economy-faction.md 20-MODULE/30-economy.md 40-STATE/45-settlement-relation.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/63-table-mapping.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0018-economy-faction.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0032 OPEN-0052 OPEN-0071 OPEN-0135 OPEN-0137 OPEN-0138 OPEN-0140 OPEN-0244 OPEN-0245 OPEN-0246 OPEN-0247"
-->

> 🧊 **第三十一批冻结（2026-11-13 · 需求库 `ADR-0030` D-8 · 本层 `ADR-S-0019`）**：`RUN-ECON-RELATION` 关系面**冻结保留**（落盘值冻结为好感中立 2/欠费 0/账单哨兵/各键集空集，`SEC-ECON` #19 与 `schema_version=6` 不变、不新增迁移）；`DT_EconCfg` 的 `BILL-*`/`RELATION-*`/`RAID-PROB-*`/`RAID-COMP-*`/`QUOTA-*`/`QUEST-*`/`SCALE-*` 行组**冻结**（不消费）；**保留** `FACTION-*`（势力范围群系清单，中心格判定 `OPEN-0244` ✅）/`PRICE-*`（定价）/`DRIFT-*`/`PREMIUM-*`（仍待立项）。`TYP-RAID-TIER` 冻结留痕。原文 R10 留痕，恢复须另走 ADR。
>
> 状态：`[设计中]`（2026-11-12 · B12）。本文件是 `62`／`65`／`66`／`67`／`68`／`69`／`70` 的**同族第八分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物，`68` = 生态，`69` = 成长与输入，`70` = 法术与增益，`71` = 经济与聚落关系）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与同族各分册同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**（`ADR-S-0018` D-2）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。
> ⚠ **本面只存关系与经济事实**：好感档／欠费期数／账单截止／限购已用／任务键集（↑ `需/11-world 第 6.2.1 节`「关系与经济」类）。**金币余额不在本文件**（在 `62` 第 2.8 节 `RUN-CHR-ATTRIBUTES.GoldBalance`，writer `MOD-CHR`，`ADR-S-0018` D-6）；**账单到期项不在本文件**（在 `62` 第 2.6 节 `RUN-EXPIRY-QUEUE` 的 `EXP-BILL` 项，随 `SEC-EXPIRY` #2 落盘）；**F 档结论不在本文件**（由 S6 输入面现算，`ADR-S-0018` D-2）。

## 1. 清单（B12）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-ECON-RELATION` | `USTRUCT`（World 级一份，内含逐阵营条目） | 第 2.1 节 | **Y** | `MOD-ECON` | `[契约已定]`（值 ⛔`OPEN-0008`；归属判定 ⛔`OPEN-0244`、月度窗口 ⛔`OPEN-0246`、任务系统 ⛔`OPEN-0247`） |
| `TYP-FACTION-RELATION` | `USTRUCT`（载荷成员，逐阵营一条） | 第 2.1 节 | **Y**（随 `RUN-ECON-RELATION`） | `MOD-ECON` | `[契约已定]`（形状） |
| 查询值与事件载荷（读数列于第 2.2 节） | `USTRUCT`（临时） | 第 2.2 节 | **N** | `MOD-ECON` 派生 | `[契约已定]` |
| `DT_EconCfg` | DataTable RowStruct | 第 3 节 | N（随包静态） | 内容表管线 B6 + `MOD-ECON` 读 | `[契约已定]`（形状）；全部行值 ⛔`OPEN-0008`，四组 ⛔ 接缝见第 3 节 |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-ECON-RELATION  `FAnjiaoEconRelation`  [契约已定]（🧊 第三十一批冻结保留）
> 🧊 **冻结说明（2026-11-13 · 需求库 `ADR-0030` D-8／本层 `ADR-S-0019`）**：阵营机制全面冻结 ⇒ 本面**落盘值中立、面与字段面不变、不新增迁移**；下文 `JOB-RAID-ROLL`/`API-ECON-004~007`/`DAILY` 等 writer/reader 标注为**冻结前口径留痕**，冻结期触发点 = 0。恢复须另走 ADR。
> **聚落关系面的唯一事实源。** 需求层「两阵营好感档／欠费期数／已接任务与进度／黑市限购额度已用」四项待存（↑ `需/11-world 第 6.2.1 节`，`10-ARCH/15` 第 2.2 节 `SEC-ECON` 行）。**好感档存 int32 序号事实**（0=敌视 … 4=同盟，↑ `需/21-building 第 3.6.4 节` 五档表；**不建枚举**，`ADR-S-0018` D-8，同 B10 等级先例）；**F 档／戒备期／缴费倍率／袭击概率全派生**（D-2）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Factions` | `TMap<FName, TYP-FACTION-RELATION>` | 键 = 阵营行 ID（两阵营，行 ID 落 `DT_EconCfg.FACTION-*` 行，↑ `需/11-world 第 1.5.1 节` 已定名）；值 = 该阵营关系条目。**两阵营各一条、互不影响**（一基地一阵营的归属判定 ⛔`OPEN-0244`，本面两条照存） | `MOD-ECON`（唯一：`API-ECON-004`/`005`/`007`/`API-ECON-DAILY`） | `API-ECON-003`（读数）、`JOB-RAID-ROLL`、`MOD-UI`、`MOD-SAV` | **Y** | ↑ `INT-FACTION-DIPLOMACY` · `需/11-world 第 6.2.1 节` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-FACTION-RELATION  `FAnjiaoFactionRelation`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `RelationTier` | `int32` | 好感档序号（0–4，语义 ↑ `需/21-building 第 3.6.4 节` 五档表）；**事实、落盘**；迁移补 **2**（中立 = 默认档，声明过的初值）。**不建枚举**（D-8） | `MOD-ECON`（`API-ECON-005` 任务 +1 档／`API-ECON-007` 拒许可 −1 档；钳在 0–4） | `API-ECON-003`、`API-ECON-001`（友善档买价折扣）、`JOB-RAID-ROLL` | **Y** | ↑ `INT-FACTION-DIPLOMACY` · `需/21-building 第 3.6.4 节` |
| `ArrearsPeriods` | `int32` | 欠费期数（≥0，事实）；迁移补 **0**。账单到期未缴 ⇒ +1（`API-ECON-DAILY`）；缴清 ⇒ 归 0（`API-ECON-004`）。**延期 1 期**是许可语义（↑ `需/21-building 第 3.6.3 节`），不设部分缴纳 | 同上 | `JOB-RAID-ROLL`（概率档输入）、`API-ECON-003` | **Y** | ↑ `需/21-building 第 3.6.3/3.6.4 节` |
| `BillDeadlineSimSeconds` | `int64` | 当期账单截止**绝对模拟秒**（经 `API-WRL-007` 换算，周期 ↑ `需/21-building 第 3.6.3 节`）；**−1 = 无账单**（F0/F1 或已缴清，哨兵）；到期投 `EXP-BILL` 项。**零倒计时字段** | `MOD-ECON`（`API-ECON-DAILY` 出账时写、`API-ECON-004` 缴清置哨兵） | `JOB-EXPIRY-TICK`（经队列）、`API-ECON-003` | **Y** | ↑ `INT-GAME-DAY` · `ARC-TICK` D-5 |
| `bAlertActive` | `bool` | 戒备期标志（事实）：拒缴／拒许可置真（↑ `需/21-building 第 3.6.4/3.6.7 节`）；**戒备期是独立轴、不是好感档**（D-2）；缴清当期账单即清（`API-ECON-004`） | `MOD-ECON`（`API-ECON-007`／`API-ECON-DAILY`） | `JOB-RAID-ROLL`（戒备期概率行） | **Y** | ↑ `需/21-building 第 3.6.4 节` |
| `InquiryDoneKeys` | `TArray<FName>` | 跨档问询已发键集（键 = `INQUIRY-*` 行 ID × 档位）；**只增不减**（F0→F1 与 F2→F3 各一次，↑ `需/21-building 第 3.6.7 节`）；迁移补**空集** | `MOD-ECON`（`API-ECON-007`） | `API-ECON-DAILY`（S7 判是否触发问询） | **Y** | ↑ `需/21-building 第 3.6.7 节` |
| `AllianceBlockDeadlineSimSeconds` | `int64` | 同盟挡袭的下次可用**绝对模拟秒**（每 30 日 1 次，↑ `需/21-building 第 3.6.4 节`）；**−1 = 可用**（哨兵）；挡袭发生后写 now+周期（经 `API-WRL-007`）。**非同盟档不消费本字段** | `MOD-ECON`（`JOB-RAID-ROLL` 挡袭分支） | `JOB-RAID-ROLL`、`API-ECON-003` | **Y** | ↑ `需/21-building 第 3.6.4 节` |
| `QuotaUsed` | `TMap<FName, int32>` | 限购已用计数（键 = `QUOTA-*` 行 ID：奇物／T3 回收件两类；值 = 本窗口已转售件数）；迁移补**空 `TMap`**（= 零已用）。额度上限查 `QUOTA-*` 行派生、**不落盘**；同盟翻倍是派生倍率 | `MOD-ECON`（`API-ECON-002` 卖出时 ++） | `API-ECON-002`（超限转黑市）、`API-ECON-003` | **Y** | ↑ `需/21-building 第 3.6.5 节` · `需/25-economy 第 4 节` |
| `QuotaWindowAnchorSimSeconds` | `int64` | 限购窗口锚点**绝对模拟秒**；**窗口长度 ⛔`OPEN-0246`**（"月度"无定义体：季长已定 24 日、月≠季、日历无月概念）⇒ 本批**字段照落盘、窗口长度走 `QUOTA-WINDOW-*` 行留空**，`API-ECON-DAILY` 的刷新分支停 `[设计中]`；−1 = 窗口未初始化 | `MOD-ECON`（`API-ECON-DAILY`，裁决后） | 同上 | **Y** | ⛔`OPEN-0246` |
| `TaskKeys` | `TArray<FName>` | 已接任务键集（**空集接缝**）：任务系统全库零定义体 ⛔`OPEN-0247`（无任务表／接取／进度条文）⇒ 本批**只存形状、零写入方**（同 B11 记忆窗口先例）；`API-ECON-005` 只交奖励入口形状 | `MOD-ECON`（裁决后） | `API-ECON-003`、`API-ECON-005` | **Y** | ⛔`OPEN-0247` · ↑ `需/11-world 第 6.2.1 节`（已接任务与进度待存） |

> **不落盘的经济侧派生量**：F 档结论（S6 输入面现算）、缴费倍率（查 `RELATION-*` 行）、买价折扣（友善档 ×0.6 查行）、袭击概率（查 `RAID-PROB-*` 行）、限购额度上限与剩余、账单金额（查 `BILL-*` 行）、"是否可被袭击"（F 档 + 归属 + 欠费/戒备合成）。**无发号器**——关系面 World 级一份、以阵营行 ID 寻址、任务以键寻址。
> **账单到期项不在本结构持字段**：`EXP-BILL` 项在 `RUN-EXPIRY-QUEUE`（`62` 第 2.6 节），随 `SEC-EXPIRY` 落盘；本结构的 `BillDeadlineSimSeconds` 是**当期账单的事实截止**，与队列项同值同源（出账时一次写两处，缴清时一次清两处）。
> **金币不在本结构**：`GoldBalance` 在 `62` 第 2.8 节（writer `MOD-CHR`，经 `API-CHR-015`），本面只引用不复制（D-6）。

### 2.2 查询值与事件载荷（**一律不落盘**）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-PRICE-QUOTE` | 定价报价（三口径同函数） | `double UnitPrice`（逐件单价）、`double TotalPrice`、`TYP-PRICE-KIND Kind`、`FName MerchantRowId`、`bool bQuotaExceeded`（卖出超限 ⇒ 转黑市标记） | `API-ECON-001`（纯函数） | `MOD-UI`、`API-ECON-002` |
| `TYP-RELATION-READOUT` | 聚落关系读数 | 逐阵营：`int32 RelationTier`、`int32 ArrearsPeriods`、`int32 ScaleTier`（F 档，派生）、`double PayMultiplier`（派生）、`bool bAlertActive`、`int64 BillDeadlineSimSeconds`、限购已用/上限（派生）、`bool bCanRaid`（派生） | `API-ECON-003` | `MOD-UI`、`JOB-RAID-ROLL` |
| `TYP-RAID-READOUT` | 袭击判定读数 | `bool bEligible`（F2/F3 ∧ 归属 ∧ 欠费/戒备）、`FName ProbRowId`（命中的概率行）、`TYP-RAID-TIER Tier`（⛔`OPEN-0245` 映射未定 ⇒ 本批只出"候选级"不出结论）、`bool bAllianceBlocked`（同盟挡袭可用） | `API-ECON-006` | `MOD-UI`、`JOB-RAID-ROLL` |
| `TYP-TRADE-OUTCOME` | 交易执行回报 | `bool bSuccess`、`double GoldDelta`、`TArray<int64> InstanceIds`（买入新件/卖出移除件）、`bool bScammed`（黑市被骗，经 `API-CHT-DIE`）、`FName ReasonRowId` | `API-ECON-002` | `MOD-UI` |
| `TYP-BILL-OUTCOME` | 缴费回报 | `bool bSuccess`、`double GoldPaid`、`TArray<TYP-ITEM-AMOUNT> GoodsPaid`（实物）、`int32 ArrearsAfter`、`FName ReasonRowId` | `API-ECON-004` | `MOD-UI` |
| `TYP-ECON-DAILY-OUTCOME` | S7 回报 | 出账数、欠费推进数、问询触发数、未完成项数（桩计数） | `API-ECON-DAILY` | `SEQ-DAILY-TICK` S8 |
| `TYP-RELATION-CHANGED` / `TYP-BILL-GENERATED` / `TYP-RAID-ROLLED` / `TYP-TRADE-COMPLETED` | 四条经济侧事件载荷 | 见 `30-CONTRACT/35` 第 4 节（**只带身份 + 绝对时刻，不带派生倍率/结算后果**） | `MOD-ECON` | 订阅方见 `35` 第 4 节 |

> **不改 `65` 的战斗载荷**：袭击掷骰经 `API-CHT-DIE`（`SAMPLING` 域，`TYP-DICE-EXPR` 从 `RAID-PROB-*` 行读出）；袭击后果的 HP/伤害**不在本组**（砸毁设施走 `API-BLD-007`、抢仓储走 `API-ITEM-002`，`ADR-S-0018` D-4）。

### 2.3 枚举（定义在 `61` 第 2.12 节，本文件只引用）

- 本批切**三条**：`TYP-PRICE-KIND`（三成员 `BUY`/`SELL`/`BLACK_MARKET`，↑ `需/25-economy 第 3/5 节` 三口径）· `TYP-MERCHANT-KIND`（四成员 `REGISTERED`/`SETTLEMENT`/`BLACK_MARKET`/`RESTAURANT`，↑ `需/25-economy 第 4 节` 四类商人）· `TYP-RAID-TIER`（三成员 `ALERT`/`TAX`/`PILLAGE`，↑ `需/21-building 第 3.6.5 节` 三级；**级别↔触发映射 ⛔`OPEN-0245` 不卡成员集**）。
- **不建** `TYP-RELATION-TIER`（好感档 = `int32` 0–4，值域包装零信息量，`ADR-S-0018` D-8）／`TYP-SCALE-TIER`（F 档 = `int32` 0–3，S6 输入面现算）／`TYP-FACTION-ID`（阵营 = `FName` 行 ID）。**先攻零枚举**（⛔`OPEN-0235` ✅已决）。

## 3. `DT_EconCfg`（RowStruct 形状本批定，**值一律留空**）

- 本表是**本层技术配置表**（第十一张，`63:30` 十→十一），不是需求层八类表 ⇒ 不参与 `30-SCHEMA` 列名口径、不参与 `TAB-ASSETS` 绑定口径（同 `DT_MgcCfg` 手法）。**七类业务表无商人表/任务表**（⛔`OPEN-0247`）⇒ 本表只承载"定价/账单/好感/袭击/限购"等**规则参数**，与逐物基准价值（`63` 第 2.1 节 `BaseValueGold` 列）分家。
- 审计列 `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）；比率类一律 `int32` **千分比定点**（`ADR-S-0012` D-3）；金额类 `double` 只进求和（同 `BaseValueGold`）。
- **全部行组只定"列与行 ID 形状"**，值由内容批次落表（⛔`OPEN-0008`）；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1）。

### 3.1 `DT_EconCfg`（RowStruct `FAnjiaoEconCfgRow`；行 ID `ECON-<Kind>-<域>-<档>`）

| 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|
| `FACTION-*` | `API-ECON-003`/`001` | 两阵营行：行 ID + 名称 + 势力范围群系行 ID 清单（↑ `需/11-world 第 1.5.1 节`）+ 征收偏好族清单（↑ `需/21-building 第 3.6.1 节`） | `[契约已定]` 形状（值 ⛔`OPEN-0008`；**归属判定 ⛔`OPEN-0244`**：中心格 vs 占地格多数两稿互斥，本组只存群系清单不择判定式） |
| `PRICE-*` | `API-ECON-001` | 买入斜率（÷25）与下限（6 折）／卖出折半系数／黑市折价（×0.65）与被骗率（8%）／奇物三倍价；**好感折扣（友善 ×0.6）在 `RELATION-*`** | `[契约已定]` 形状（公式 ↑ `需/25-economy 第 3/5 节` `[已定]`；值 `[初值]` ⛔`OPEN-0008`；**卖价适用范围 ⛔`OPEN-0032`**：本组按"仅注册商人"保守实现标 ⛔） |
| `BILL-*` | `API-ECON-004`/`API-ECON-DAILY` | F2/F3 金币基准 + 实物类数×单位数 + 周期（每 7 游戏日）；实物折算规则（等价加工料，↑ `需/21-building 第 3.6.3 节`） | `[契约已定]` 形状（值 `[初值]` ⛔`OPEN-0008`/`OPEN-0135`） |
| `RELATION-*` | `API-ECON-001`/`003`/`005` | 五档缴费倍率（×1.5/×1.2/×1.0/×0.6/免缴）+ 友善档买价折扣（×0.6）+ 任务奖励形状（+1 档或当期减半） | `[契约已定]` 形状（倍率 `[初值]` ⛔`OPEN-0008`；**敌视档断供 ⛔`OPEN-0140`** 留空列） |
| `RAID-PROB-*` | `JOB-RAID-ROLL`/`API-ECON-006` | 四行概率（戒备期 5%／欠 1 期 15%／欠 2 期 30%／敌视且 F3 50%）+ 掷骰表达式（`TYP-DICE-EXPR`，经 `API-CHT-DIE`） | `[契约已定]` 形状（概率 `[初值]` ⛔`OPEN-0008`；**级别↔触发映射 ⛔`OPEN-0245`**：两稿冲突，本组四行概率照存、级别选择留接缝） |
| `RAID-COMP-*` | ⛔ 消费方 B13 | 三级编成（人数/兵种/驮兽）+ 砸毁件数 + 抢掠比例；**敌人属性固定不缩放**（↑ `INT-ZONE-DIFFICULTY`） | ⛔`OPEN-0137`（兵种数值 `[待系统设计]`）/`OPEN-0138`（后果比例 `[待玩测]`）⇒ **整组空列**；本批只定列形状，B13 消费 |
| `QUOTA-*` | `API-ECON-002`/`003` | 奇物/T3 回收件月度额度（4 件/40 件）+ 同盟翻倍标记 | `[契约已定]` 形状（额度 `[初值]` ⛔`OPEN-0008`；**窗口长度 ⛔`OPEN-0246`**：`QUOTA-WINDOW-*` 行留空） |
| ⛔ `SCALE-*` | `API-ECON-DAILY`（S7 读 S6 输入） | F0–F3 双因子阈值（占地格 + Tier 总和，两因子同时满足） | **阈值唯一权威在 `DT_FacilityCfg.ASSESS-*`（B8 已交）**，本组**不建第二份阈值表**；本行组只存"档位→计费/问询/限购开关"映射（值 ⛔`OPEN-0008`） |
| ⛔ `QUEST-*` | `API-ECON-005` | 任务表形状（接取/进度/奖励） | ⛔`OPEN-0247`（任务系统零定义体）⇒ **整组空列**；本批只定列形状 |
| ⛔ `DRIFT-*` | `API-ECON-001` | 枯竭→收购价浮动曲线 | ⛔`OPEN-0071`（`INT-DEMAND-DRIFT` 待立项）⇒ **整组空列**；判定归 `MOD-ECO`（B9），本组只取曲线形状 |
| ⛔ `PREMIUM-*` | `API-ECON-001` | 餐馆溢价系数 | ⛔`OPEN-0052`（`INT-RESTAURANT-PREMIUM` 待立项）⇒ **整组空列**；本组只定列形状 |

> **黑市三接口现状**：`INT-BLACK-MARKET` 的 `OPEN-0040`/`OPEN-0106` **已✅已决**（需求层 2026-11-10 简约版成稿：黑市卖出 ×0.65、8% 被骗、奇物三倍价限量，结构已定只等玩测值）⇒ 本批**撤除注册表与本表的陈旧 ⛔ 标注**，黑市口径走 `PRICE-*` 行可交实装；`INT-DEMAND-DRIFT`/`INT-RESTAURANT-PREMIUM` 仍 `[待立项]`（`OPEN-0071`/`OPEN-0052`），只留接缝。

## 4. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线：**不得给 ⛔`OPEN-0244` 自择归属判定式（中心格 vs 多数）**、**不得给 ⛔`OPEN-0245` 自择袭击级别映射**、**不得给 ⛔`OPEN-0246` 自定月度窗口长度**、**不得给 ⛔`OPEN-0247` 自造任务表**、**不得给 ⛔`OPEN-0008` 提前落任何行值**。
- 把派生量塞进任一 `RUN-*`：`ScaleTier`／`PayMultiplier`／`BuyDiscount`／`RaidProbability`／`QuotaCap`／`BillAmount`／`bCanRaid`（grep 到即违例）。
- 在本文件存金币余额（在 `62` `RUN-CHR-ATTRIBUTES.GoldBalance`）；把账单到期时刻存成倒计时（在 `RUN-EXPIRY-QUEUE` 的 `EXP-BILL` 项）；给关系面另立发号器；把 F 档阈值写进本表（唯一权威在 `DT_FacilityCfg.ASSESS-*`）。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标当身份；用 `FString` 传阵营/好感档/F 档/商人类型；建 `TYP-RELATION-TIER`／`TYP-SCALE-TIER`／`TYP-FACTION-ID` 枚举；建任何**先攻**节点（⛔`OPEN-0235` ✅已决）。
- 让 `MOD-WRL`／`MOD-BLD`／`MOD-CHR` 写 `RUN-ECON-RELATION`（writer 唯一 `MOD-ECON`）；让 `MOD-ECON` 自掷骰（唯一 `API-CHT-DIE`）／自算伤害（唯一 `API-CHT-DAMAGE`）／自持战斗态（只读 `API-INP-005`）／自持增益槽（转交 `API-MGC-012`）；让 `MOD-ECON` 自实现叠加合算（唯一 `API-CHT-003`）。
- 在本文件写规则与数值（归 `30-CONTRACT/35`）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/30` 第 4 节）、写状态迁移守卫（归 `40-STATE/45`）。