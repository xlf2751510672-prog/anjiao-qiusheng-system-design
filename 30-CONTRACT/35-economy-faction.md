# 契约组：价格与聚落关系契约组

<!--HEAD id="CG-ECON" kind="contract" status="契约已定" max_lines="330"
  upstream="INT-PRICE INT-PRICE-BUY INT-PRICE-SELL INT-FACTION-DIPLOMACY INT-BLACK-MARKET INT-DEMAND-DRIFT INT-RESTAURANT-PREMIUM INT-ATTR-MOD INT-RARITY-LADDER INT-GAME-DAY INT-SAVE INV-01 INV-07 INV-08 可运行必需"
  req_src="需/40-INTERFACE.md 第五节 需/20-SYSTEM/25-economy.md 第 2~7 节 需/20-SYSTEM/21-building.md 第 3.6 节 需/10-CORE/11-world.md 第 1.5 节 第 6.2.1 节"
  provides="API-ECON-001 API-ECON-002 API-ECON-003 API-ECON-004 API-ECON-005 API-ECON-006 API-ECON-007 API-ECON-DAILY EVT-ECON-001 EVT-ECON-002 EVT-ECON-003 EVT-ECON-004"
  consumes="MOD-ECON MOD-WRL MOD-BLD MOD-CHR MOD-ITEM MOD-CHT MOD-INP MOD-MGC"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 20-MODULE/30-economy.md 40-STATE/45-settlement-relation.md 60-DATA-MODEL/71-structs-economy.md 60-DATA-MODEL/61-enums.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0018-economy-faction.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/34-container-item.md 30-CONTRACT/36-magic-facility.md 50-SEQ/53-daily-tick.md"
  blocks="OPEN-0008 OPEN-0032 OPEN-0052 OPEN-0071 OPEN-0135 OPEN-0137 OPEN-0138 OPEN-0140 OPEN-0244 OPEN-0245 OPEN-0246 OPEN-0247"
-->

> 🧊 **第三十一批冻结（2026-11-13 · 需求库 `ADR-0030` D-8 · 本层 `ADR-S-0019`）**：用户裁定**暂时全面取消 NPC 阵营收税/袭击，阵营固定中立**，好感/限购/任务一并冻结。**本组冻结面**：`API-ECON-003`（关系读数）/`004`（缴保护费）/`005`（任务奖励）/`006`（袭击读数）/`007`（问询）/`API-ECON-DAILY` 的账单·欠费·问询·限购分支、§3 `JOB-RAID-ROLL` 执行体、`EVT-ECON-001/002/003`、`SM-SETTLEMENT-RELATION`、`RUN-ECON-RELATION` 关系面、`DT_EconCfg` 的 `BILL-*`/`RELATION-*`/`RAID-*`/`QUOTA-*`/`QUEST-*`/`SCALE-*` 行组。**保留面**：`API-ECON-001 QuotePrice`（去好感折扣/限购分支）/`002 ExecuteTrade`（去限购计数）/`EVT-ECON-004`、黑市、金币 `API-CHR-015`、`PRICE-*`/`FACTION-*` 行组。**冻结＝条目级停 `[设计中]`、原文 R10 留痕不删、签名与号段不动**；恢复须需求层另走 ADR + 本层复判（`ADR-S-0018` 复判触发 1–4 改为「冻结恢复触发」）。下方原 B12 正文保留作历史快照。
>
> 本文件的定义体是 `API-ECON-*` / `EVT-ECON-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。号段 `API-ECON-001~099`／`EVT-ECON-001~099` **由本批（B12）自己声明**（L10）。
> **状态：`[契约已定]`**（2026-11-12 · B12）——本批写实转正（原 `[未开工]` 骨架留痕不删，R10）。口径依据（定价单函数三口径、好感落盘事实与派生轴、袭击相位档唯一掷骰、后果只转交、`SEC-ECON` 面、金币归 CHR）在 `ADR-S-0018`，字段名在 `71-structs-economy`，枚举在 `61-enums` 第 2.12 节，本文件不重抄。
> **占位名兑现**：`02-REGISTRY` 与 `63`/`91` 原预留的 `API-ECON-PRICE`（"三口径同函数"）⇒ 兑现为 **`API-ECON-001 QuotePrice`**（原行留痕、号不回收，同 B10 `API-CLS-XP` 手法）。
> ⚠ **准入范围**：本组**没有整条不准入实装的契约条**，只有**四处条目级接缝**（均 `[待系统设计]`/`[待玩测]`、不需用户拍板）——① ⛔`OPEN-0032` 卖价适用范围按"仅注册商人"保守实现标 ⛔；② ⛔`OPEN-0244` 基地归属判定式（中心格 vs 占地格多数两稿互斥）⇒ `API-ECON-006`/`JOB-RAID-ROLL` 守卫只读"已登记归属"；③ ⛔`OPEN-0245` 袭击级别↔触发映射两稿冲突 ⇒ 只交"命中→候选级"形状；④ ⛔`OPEN-0246` 限购月度窗口无定义体 ⇒ `API-ECON-DAILY` 刷新分支停 `[设计中]`；⑤ ⛔`OPEN-0247` 任务系统零定义体 ⇒ `API-ECON-005` 只交奖励入口形状、零调用方。另有既有 ⛔`OPEN-0137`（袭击编成）/`OPEN-0138`（后果比例）/`OPEN-0135`（保护费数值）/`OPEN-0140`（敌视断供）/`OPEN-0071`（枯竭浮动）/`OPEN-0052`（餐馆溢价）/`OPEN-0008`（行值）。**其余条目全数可交实装**；缺口关闭后**只填表或补一条守卫**，签名与调用方一字不动。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-PRICE` / `-BUY` / `-SELL` | `[已定 · 局部待定]` / `[已定]` | `API-ECON-001 QuotePrice`（**唯一定价服务，三口径同函数**）+ `API-ECON-002 ExecuteTrade` | 买/卖/黑市由 `TYP-PRICE-KIND` 区分；好感折扣与限购**只作用正规渠道**、黑市不受好感约束（`ADR-S-0018` D-1）；卖价适用范围 ⛔`OPEN-0032` |
| `INT-FACTION-DIPLOMACY` | `[已定 · 数值部分待定]` | `SM-SETTLEMENT-RELATION`（`40-STATE/45`）+ `API-ECON-003`/`004`/`005`/`006`/`007` + `API-ECON-DAILY` + **`JOB-RAID-ROLL`** | 定义 WRL（群系/势力范围）、执行 ECON、后果落 BLD/ITEM；好感五档倍率 `[初值]`、袭击编成 ⛔`OPEN-0137`、后果比例 ⛔`OPEN-0138` |
| `INT-BLACK-MARKET` | `[已定]`（`OPEN-0040`/`OPEN-0106` ✅已决，结构已定只等玩测值） | `API-ECON-001`（`BLACK_MARKET` 口径）+ `API-ECON-002`（被骗骰） | **本批撤除陈旧 ⛔**：卖出 ×0.65、8% 被骗、奇物三倍价限量走 `PRICE-*` 行；被骗经 `API-CHT-DIE`（`INV-01`） |
| `INT-DEMAND-DRIFT` | ⛔`[待立项]` | 接缝：`DRIFT-*` 整组空列 | `OPEN-0071`；判定归 `MOD-ECO`（B9），本组只取曲线形状 |
| `INT-RESTAURANT-PREMIUM` | ⛔`[待立项]` | 接缝：`PREMIUM-*` 整组空列 | `OPEN-0052`；本组只定列形状 |
| `INT-ATTR-MOD`(CHA) | `[已定]` | `API-ECON-001` 读 `API-CHR-001`/`002`（魅力调整值） | 魅力折扣只作用买价、不改好感档（↑ `需/11-world 第 1.5.4 节`） |
| `INT-RARITY-LADDER` | `[已定]` | `API-ECON-001` 读稀有度档（基准价上探方向） | 档位→金币对照 `[初值]` ⛔`OPEN-0004`/`OPEN-0008`；本组只引用不复述 |
| `INT-GAME-DAY` | `[已定]` | 账单周期/同盟挡袭周期经 `API-WRL-007` 换绝对模拟秒；账单到期投 `EXP-BILL` | `ARC-TICK` D-5：禁倒计时字段；**袭击每游戏夜判走相位档、不在日结算链**（I-9） |
| ~~`INT-EXPOSURE`~~ | `[作废]` | **禁止实现**，留痕即可 | `ADR-0007`/`0012` |
| `INT-DAILY-BALANCE` | `[已上提 INV-*]` | 归 `MOD-WRL` 校验断言 | 不单独成 API（第三十六批拼写更正） |

**通用约定**（本组共守，逐条不再重复）：
- 本组**零自掷骰**：袭击概率骰与黑市被骗骰唯一经 `API-CHT-DIE`（`SAMPLING` 域，`INV-01`）；**零自算伤害**：砸毁/抢掠后果转交 `API-BLD-007`/`API-ITEM-002`（`INV-02` 同向，袭击不扣 HP 条 ↑ `ADR-0006`）。
- 本组**零金币字段**：金币余额在 `RUN-CHR-ATTRIBUTES.GoldBalance`（writer `MOD-CHR`），一切金币变动经 `API-CHR-015 ApplyGoldDelta`（`ADR-S-0018` D-6）。
- 本组**零战斗态自持**（只读 `API-INP-005`）、**零增益槽**（增益类效果转交 `API-MGC-012`）、**零叠加合算**（唯一 `API-CHT-003`）——B11 交下三条口径。
- 本组**零新 `EXP-*` 类别**：账单到期复用 B2 预登记的 `EXP-BILL`（`10-ARCH/13` §3.1）；**新增一个 `JOB-*`**（`JOB-RAID-ROLL`，兑现 §3.2 预登记，本层第七个）。
- 数值一律 `↑` 或走 `DT_EconCfg`，正文零裸数字（grep 到 = 违 L1，`GWT-ECON-04`）；金额 `double` 只进求和、比率千分比定点、时刻 `int64` 绝对模拟秒、好感档/F 档 `int32`、阵营/商人/任务 `FName` 行 ID。

## 2. 定义体

### API-ECON-001  `QuotePrice`  [契约已定]（**唯一定价服务，三口径同函数**；🧊 好感折扣/限购分支冻结）
- 上游：↑ `INT-PRICE` `INT-PRICE-BUY` `INT-PRICE-SELL` · `需/25-economy 第 3/5 节`
> 🧊 第三十一批（需求库 D-8）：**保留**买/卖/黑市三口径定价；**好感折扣（友善 ×0.6）与限购约束分支冻结**——阵营固定中立 ×1.0，`RELATION-*`/`QUOTA-*` 行不消费，`bQuotaExceeded` 恒 false。签名不变。
- 签名：`TYP-PRICE-QUOTE QuotePrice(FName ItemRowId, TYP-PRICE-KIND Kind, TYP-MERCHANT-KIND MerchantKind, FName FactionRowId, int32 Quantity) const`
- 前置条件：`ItemRowId` 是内容表实存行（基准价值读 `63` 第 2.1 节 `BaseValueGold`）；`MerchantKind` 与 `Kind` 合法组合（黑市口径只配 `BLACK_MARKET` 商人）；**纯查询、零扣料、零金币变动**
- 后置条件：返回逐件单价与总价；**作用域单点**——好感折扣（友善档买价 ×0.6，查 `RELATION-*` 行）与限购约束**只作用正规渠道**（`REGISTERED`/`SETTLEMENT`/`RESTAURANT`），`BLACK_MARKET` 不受好感约束（↑ `需/25-economy 第 5 节`）；买入折率（魅力斜率 + 下限）/卖出折半/黑市折价一律查 `PRICE-*` 行；卖出超限标记 `bQuotaExceeded`（F3 限购，查 `QUOTA-*` 行 + `QuotaUsed`）
- 幂等 / 副作用：幂等，纯查询，无副作用（结果不落盘）
- 失败语义：`ItemRowId` 缺行、`PRICE-*`/`RELATION-*` 行缺失 → Development 断言并报号；**禁止**回退"原价"或"折率=1"
- 调用方清单：`MOD-UI`（交易预览）、`API-ECON-002`（执行前复核）
- ⛔ 缺口：`OPEN-0032`（卖价适用范围，按"仅注册商人"保守实现标 ⛔）；`OPEN-0071`（枯竭浮动，`DRIFT-*` 空列）；`OPEN-0052`（餐馆溢价，`PREMIUM-*` 空列）；`OPEN-0008`（行值）

### API-ECON-002  `ExecuteTrade`  [契约已定]（🧊 限购计数分支冻结）
- 上游：↑ `INT-PRICE` `INT-BLACK-MARKET` · `需/25-economy 第 3/4/5 节` · `需/21-building 第 3.6.5 节`（限购）
> 🧊 第三十一批（需求库 D-8）：**保留**买入入包/卖出移除/黑市被骗骰/金币转交；**F3 限购计数 `QuotaUsed++` 与超限转黑市分支冻结**（限购取消）。签名不变。
- 签名：`TYP-TRADE-OUTCOME ExecuteTrade(FName ItemRowId, TYP-PRICE-KIND Kind, TYP-MERCHANT-KIND MerchantKind, FName FactionRowId, int32 Quantity, int64 InstanceId)`
- 前置条件：`API-ECON-001` 报价仍成立；买入须金币足额（读 `API-CHR-015` 余额读数）；卖出须 `InstanceId` 实存且件数足；**黑市奇物只卖不直买**（↑ `OPEN-0171` ✅）
- 后置条件：买入 = 经 `API-CHR-015` 扣金币 + 经 `API-ITEM-001 AcquireItem` 入包；卖出 = 经 `API-ITEM-002 RemoveItem` 移除 + 经 `API-CHR-015` 加金币 + 正规渠道 F3 限购计数 `QuotaUsed++`（超限部分转黑市口径）；**黑市被骗**经 `API-CHT-DIE`（`SAMPLING` 域，概率查 `PRICE-*` 行）掷一次，命中则金币两失（`bScammed=true`）；发 `EVT-ECON-004`
- 幂等 / 副作用：非幂等；副作用 = 改库存（经 ITEM）+ 改金币（经 CHR）+ 改限购计数 + 发事件。**原子**：任一步失败整单回滚
- 失败语义：金币不足/件数不足/缺行 → 返回 `bSuccess=false` + `ReasonRowId`，**零写入**；被骗是合法结果（非失败）
- 调用方清单：`MOD-UI`（交易确认）、聚落贡品台/黑市交易桌设施交互（B8 设施侧转交）
- ⛔ 缺口：`OPEN-0032`（卖价范围）；`OPEN-0246`（限购窗口刷新停 `[设计中]`，但**计数与超限转黑市可交**）；`OPEN-0008`（行值）

### API-ECON-003  `GetRelationReadout`  🧊[设计中·冻结]（需求库第三十一批 `ADR-0030` D-8，好感固定中立）
> 🧊 冻结：好感/欠费/账单/戒备/限购/袭击读数随阵营机制冻结；阵营固定中立 ×1.0，本接口停 `[设计中]`、零调用方。原文留痕。
- 上游：↑ `INT-FACTION-DIPLOMACY` · `需/21-building 第 3.6.2/3.6.4 节`
- 签名：`TYP-RELATION-READOUT GetRelationReadout(FName FactionRowId) const`
- 前置条件：只读；F 档输入面已由 S6 产出（`API-BLD-DAILY-ASSESS`）
- 后置条件：出好感档/欠费期数/戒备期/账单截止（落盘事实）+ F 档/缴费倍率/买价折扣/限购上限与剩余/是否可被袭击（**全派生**）；**不改任何状态**
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：阵营行 ID 未登记 → 断言报号；F 档输入面缺失 → 返回"未判定"标记（不猜档）
- 调用方清单：`MOD-UI`（关系面板）、`JOB-RAID-ROLL`（守卫）、`API-ECON-001`（好感折扣）
- ⛔ 缺口：`OPEN-0244`（归属判定式，F 档归属只读"已登记"）

### API-ECON-004  `PayProtection`  🧊[设计中·冻结]（需求库第三十一批 `ADR-0030` D-8，收税取消）
> 🧊 冻结：保护费/收税全面取消，本接口停 `[设计中]`、零调用方。原文留痕。
- 上游：↑ `INT-FACTION-DIPLOMACY` · `需/21-building 第 3.6.3 节`（金币 + 实物、延期 1 期）
- 签名：`TYP-BILL-OUTCOME PayProtection(FName FactionRowId, TArray<TYP-ITEM-AMOUNT> GoodsOffered)`
- 前置条件：当期账单存在（`BillDeadlineSimSeconds` 非哨兵）；金币足额（读 CHR 余额）；实物须该阵营范围内产出（↑ `需/21-building 第 3.6.3 节`，等价加工料折算查 `BILL-*` 行）；**不允许部分缴纳后再补**
- 后置条件：经 `API-CHR-015` 扣金币 + 经 `API-ITEM-002` 扣实物 + `ArrearsPeriods` 归 0 + `bAlertActive` 清零 + `BillDeadlineSimSeconds` 置哨兵 + 撤对应 `EXP-BILL` 项；发 `EVT-ECON-002`（账单结清沿）
- 幂等 / 副作用：非幂等；副作用 = 改金币/库存/关系面 + 撤到期项 + 发事件。**原子**：任一步失败整单回滚
- 失败语义：金币/实物不足 → `bSuccess=false` + `ReasonRowId`，零写入；账单不存在 → 断言报号
- 调用方清单：聚落贡品台设施交互（B8 设施侧转交）、`MOD-UI`
- ⛔ 缺口：`OPEN-0135`（保护费数值，`BILL-*` 行值 ⛔`OPEN-0008`）

### API-ECON-005  `ApplyFactionTaskReward`  🧊[设计中·冻结]（需求库第三十一批 `ADR-0030` D-8，阵营任务取消）
> 🧊 冻结：阵营任务系统全面取消（原 `OPEN-0247` 接缝失去宿主），本接口停 `[设计中]`、零调用方。原文留痕。
- 上游：↑ `INT-FACTION-DIPLOMACY` · `需/21-building 第 3.6.4 节`（任务 +1 档或当期减半）· `需/11-world 第 1.5.5 节`
- 签名：`bool ApplyFactionTaskReward(FName FactionRowId, FName TaskRowId, FName RewardKindRowId)`
- 前置条件：`TaskRowId` 已接取（`TaskKeys` 含该键）；`RewardKindRowId` ∈ `QUEST-REWARD-*` 行（+1 档／当期减半二选一，玩家交付时选；**不建枚举**，行 ID 承载，`ADR-S-0018` D-8）
- 后置条件：+1 档 ⇒ `RelationTier++`（钳 0–4，发 `EVT-ECON-001`）；当期减半 ⇒ 当期账单金额减半（查 `BILL-*` 行）；**不叠加超过免缴**（同盟档已免缴 ⇒ 改给限购额度 +1 档或减免凭证，↑ `需/21-building 第 3.6.4 节`）
- 幂等 / 副作用：非幂等；同一 `TaskRowId` 只准结算一次（幂等键 = 任务键）
- 失败语义：任务未接取/已结算 → 返回 false；**任务系统零定义体 ⛔`OPEN-0247`** ⇒ 本批**只交奖励入口形状、零调用方**（同 B11 记忆窗口先例），`QUEST-*` 整组空列
- 调用方清单：**本批零调用方**（任务接取/进度归需求层补定义体后接）
- ⛔ 缺口：`OPEN-0247`（任务系统全库零定义体）

### API-ECON-006  `GetRaidReadout`  🧊[设计中·冻结]（需求库第三十一批 `ADR-0030` D-8，袭击取消）
> 🧊 冻结：袭击机制全面取消（原 `OPEN-0244`/`0245` 接缝失去宿主），本接口停 `[设计中]`、零调用方。原文留痕。
- 上游：↑ `INT-FACTION-DIPLOMACY` · `需/21-building 第 3.6.4/3.6.5 节`
- 签名：`TYP-RAID-READOUT GetRaidReadout(FName FactionRowId) const`
- 前置条件：只读；F 档与归属已判定
- 后置条件：出 `bEligible`（F2/F3 ∧ 归属 ∧ 欠费/戒备）+ 命中的概率行 `ProbRowId` + 候选级 `Tier`（⛔`OPEN-0245` 映射未定 ⇒ 只出候选不出结论）+ 同盟挡袭可用位；**不掷骰、不改状态**
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：归属未登记 → `bEligible=false` + 标记（不猜归属）
- 调用方清单：`MOD-UI`（威胁预警）、`JOB-RAID-ROLL`（判定前读）
- ⛔ 缺口：`OPEN-0244`（归属判定式）；`OPEN-0245`（级别映射）

### API-ECON-007  `ResolveInquiry`  🧊[设计中·冻结]（需求库第三十一批 `ADR-0030` D-8，跨档问询取消）
> 🧊 冻结：跨档问询随收税/好感冻结，本接口停 `[设计中]`、零调用方。原文留痕。
- 上游：↑ `INT-FACTION-DIPLOMACY` · `需/21-building 第 3.6.7 节`（跨档问询：登记缴费/承诺规模上限/拒绝）
- 签名：`bool ResolveInquiry(FName FactionRowId, FName InquiryRowId, FName ChoiceRowId)`
- 前置条件：问询已由 S7 触发（`InquiryDoneKeys` 不含该键）；F0→F1 与 F2→F3 各一次；`ChoiceRowId` ∈ `INQUIRY-CHOICE-*` 行（登记缴费/承诺规模上限/拒绝，**不建枚举**，行 ID 承载）
- 后置条件：登记缴费/承诺 ⇒ 记键、无好感变化；**拒绝 ⇒ `RelationTier--`（钳 0–4）+ `bAlertActive=true`（立即进入戒备期）**；记 `InquiryDoneKeys`（只增不减）；发 `EVT-ECON-001`
- 幂等 / 副作用：非幂等；同一问询键只准结算一次
- 失败语义：问询键已存在/未触发 → 返回 false
- 调用方清单：聚落使者交互（B8 设施侧/表现层转交）、`MOD-UI`
- ⛔ 缺口：-

### API-ECON-DAILY  `DailySettlement(AnchorSimSeconds)`（= **S7**）  🧊[设计中·冻结]（需求库第三十一批 `ADR-0030` D-8）
> 🧊 冻结：S7 的账单到期/欠费推进/问询触发/限购窗口刷新四分支随阵营机制冻结，本接口停 `[设计中]`；`SEQ-DAILY-TICK` S7 步同批冻结（`50-SEQ/53`）。原文留痕。
- 上游：↑ `INT-FACTION-DIPLOMACY` `INT-PRICE` · `50-SEQ/53` S7 · `需/21-building 第 3.6.2/3.6.3/3.6.7 节`
- 签名：`TYP-ECON-DAILY-OUTCOME DailySettlement(int64 AnchorSimSeconds)`
- 前置条件：S0~S6 已按 `53` 跑完（**S6 先于 S7**：F 档在 S6 才最终确定）；幂等键 = S0 的 `AnchorSimSeconds`
- 后置条件：① **账单到期判定**：读 S6 的 F 档结论，F2/F3 且当期无账单 ⇒ 出账（金额查 `BILL-*` 行 × 缴费倍率，写 `BillDeadlineSimSeconds` + 投 `EXP-BILL` 项，发 `EVT-ECON-002`）；② **欠费推进**：`EXP-BILL` 到期未缴 ⇒ `ArrearsPeriods++` + `bAlertActive=true`；③ **问询触发**：F 档跨档（F0→F1/F2→F3）且键未发 ⇒ 触发问询；④ **限购窗口刷新** ⛔`OPEN-0246`（停 `[设计中]`，窗口长度走 `QUOTA-WINDOW-*` 行留空）。**好感漂移不在本步**（好感只由任务/拒许可驱动，无每日自然漂移，↑ 需求层无此条文）
- 幂等 / 副作用：非幂等但重放安全（同锚点短路）；副作用 = 写关系面 + 投/撤到期项 + 发事件
- 失败语义：链内错误按 `53` 第 3 节处置；**禁止**在 S7 内调任何存档写入口（I-7）
- 调用方清单：`JOB-DAILY-TICK`（唯一，经 `53` 步序）
- ⛔ 缺口：`OPEN-0246`（限购窗口刷新分支）；`OPEN-0135`/`OPEN-0008`（行值）

## 3. 袭击判定（`JOB-RAID-ROLL`，T3 相位档）🧊[冻结]（需求库第三十一批 `ADR-0030` D-8，袭击全面取消）

> 🧊 **整节冻结**：`JOB-RAID-ROLL` 停 `[设计中]`、零触发（`10-ARCH/13` 任务表第七行同批冻结）；`EVT-ECON-003` 不再发布；袭击队 Actor 生成（原归 B13）取消。原文留痕，恢复须另走 ADR。
>
> **本节是 `JOB-RAID-ROLL` 的执行体契约**（档位/宿主登记在 `10-ARCH/13` §3 任务表第七行，本文件不重抄）。每游戏夜判一次（订阅 `EVT-WRL-003` 黄昏沿），**不在日结算链内**（`SEQ-DAILY-TICK` I-9）。

- **守卫**（全部可判定，缺一不判）：① F 档 ∈ {F2, F3}（读 S6 结论）② 基地归属该阵营（⛔`OPEN-0244` 判定式留接缝，只读"已登记归属"）③ 欠费 ∨ 戒备期（`ArrearsPeriods>0 ∨ bAlertActive`）④ 非无保护区域（极寒/地牢不判，↑ `需/11-world 第 1.5.1 节`）。
- **掷骰**：按状态查 `RAID-PROB-*` 行（四行概率 ↑ `需/21-building 第 3.6.4 节`，本处不重抄）得 `TYP-DICE-EXPR`，经 `API-CHT-DIE`（`SAMPLING` 域）掷一次；**本模块零自掷**（`INV-01`）。
- **同盟挡袭**：同盟档且 `AllianceBlockDeadlineSimSeconds` 可用（≤now）⇒ 挡下本次袭击 + 写下次可用时刻（now+周期，经 `API-WRL-007`）；不发后果。
- **命中后果（只转交不执行）**：发 `EVT-ECON-003 OnRaidRolled`（命中事实 + 候选级 ⛔`OPEN-0245`）→ 砸毁设施经 `API-BLD-007`（被砸路径）、抢仓储经 `API-ITEM-002`（比例 ⛔`OPEN-0138` 走 `RAID-COMP-*` 行）；**袭击队 Actor 生成归 B13**（编成 ⛔`OPEN-0137`）。**MOD-ECON 零设施/库存/HP 写入**（`ADR-S-0018` D-4）。
- **幂等**：同一游戏夜只判一次（幂等键 = 黄昏边界 `SimSeconds`）；快进 N 夜 = 逐夜判 N 次（`GWT-TICK-04` 等价）。

## 4. 本组事件（`EVT-ECON-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-ECON-001` `OnRelationChanged` 🧊冻结 | `TYP-RELATION-CHANGED`（阵营行 ID + 前后好感档 + 原因行 ID + 绝对时刻） | 🧊 冻结：好感固定中立，`API-ECON-005`/`007` 停，本沿不再发布（需求库第三十一批 D-8） | `MOD-UI`、`MOD-BLD`（原订阅，冻结期不消费） |
| `EVT-ECON-002` `OnBillGenerated` 🧊冻结 | `TYP-BILL-GENERATED`（阵营行 ID + 账单截止绝对秒 + 出账/结清标记 + 绝对时刻） | 🧊 冻结：收税取消，`API-ECON-DAILY`/`004` 停，本沿不再发布 | `MOD-UI`、`MOD-SAV`（冻结期不消费） |
| `EVT-ECON-003` `OnRaidRolled` 🧊冻结 | `TYP-RAID-ROLLED`（阵营行 ID + 命中布尔 + 候选级 + 绝对时刻；**不带后果结算**） | 🧊 冻结：袭击取消，`JOB-RAID-ROLL` 停，本沿不再发布；B13 袭击队生成取消 | `MOD-BLD`、`MOD-ITEM`、`MOD-UI`、B13（冻结期不消费） |
| `EVT-ECON-004` `OnTradeCompleted` | `TYP-TRADE-COMPLETED`（物品行 ID + 口径 + 金币增量 + 被骗布尔 + 绝对时刻） | `MOD-ECON`（`API-ECON-002`） | `MOD-UI`（交易反馈）、`MOD-SAV`（诊断导出，不存载荷） |

**发布纪律**：① **只发事实沿**（好感变化/账单出账结清/袭击命中/交易完成），不发每帧进度；订阅方禁止轮询关系面自己做沿检测。② 载荷只带**身份 + 绝对时刻**，不带"该怎么反应"与派生倍率。③ 快进期间多次出账/命中 → **逐项各发一条**。④ 载荷**一律不落盘**（`71` 第 2.2 节）。

## 8. 可验收断言（GWT-ECON-*，交实装转自动化测试）

- **GWT-ECON-01**（定价单函数）：Given 同一物品与同一魅力值，When 分别以 `BUY`/`SELL`/`BLACK_MARKET` 调 `API-ECON-001`，Then 三口径各按 `PRICE-*` 行求值；且全工程 grep 定价公式命中 = 1 处（`ADR-S-0018` D-1）。
- **GWT-ECON-02**（黑市不受好感约束）：Given 好感友善档，When 分别以正规渠道与黑市买入同一物品，Then 正规渠道享 ×0.6 折扣、黑市**不享**（作用域单点）。
- **GWT-ECON-03**（派生量零落盘）：Given 一次写盘，When 检查 `RUN-ECON-RELATION` 字段名集合，Then 不含 `ScaleTier|PayMultiplier|RaidProbability|QuotaCap|BillAmount`（`ADR-S-0018` D-2）。
- **GWT-ECON-04**（零裸数值）：Given 本组正文与实现体，When grep 需求层系数（÷25、6 折、÷2、×0.65、8%、×1.5 等），Then 命中 = 0（一律 ↑ 或走表）。
- **GWT-ECON-05**（袭击唯一掷骰）：Given `JOB-RAID-ROLL` 执行体，When grep `FRand|FMath::RandRange`，Then 命中 = 0；掷骰只出现在 `API-CHT-DIE` 调用记录（`INV-01`）。
- **GWT-ECON-06**（夜判不在日链）：Given `SEQ-DAILY-TICK` S0~S8，When grep `JOB-RAID-ROLL` 调用点，Then 命中 = 0；袭击只在黄昏沿触发（I-9）。
- **GWT-ECON-07**（后果只转交）：Given 一次袭击命中，When grep `MOD-ECON` 内 `RUN-FACILITY-*|RUN-ITEM-*|RUN-CHT-VITALS` 赋值点，Then 命中 = 0；砸毁/抢掠只出现在 `API-BLD-007`/`API-ITEM-002` 调用记录。
- **GWT-ECON-08**（金币单一账本）：Given 全工程，When grep `GoldBalance` 赋值点，Then 命中 = 1 处（`API-CHR-015`）；`MOD-ECON` 内零金币字段。
- **GWT-ECON-09**（迁移纯字段）：Given `Migrate_v5_to_v6`，When 静态扫描其体，Then 不含随机/结算/写盘入口；好感档补 2、欠费补 0、各键集补空集，**不反推配置表**（`ADR-S-0013` D-4）。
- **GWT-ECON-10**（接缝不猜值）：Given `DT_EconCfg` 的 `RAID-COMP-*`/`QUEST-*`/`DRIFT-*`/`PREMIUM-*`/`QUOTA-WINDOW-*` 为空，When 启动 `SEQ-BOOT`，Then 断言失败并报出对应 `OPEN-*` 号；**不得**以默认值继续跑（L3）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*`）；给需求层未定项拍值（L3）——本组红线：**不得给 `OPEN-0244` 自择归属判定式**、**不得给 `OPEN-0245` 自择袭击级别映射**、**不得给 `OPEN-0246` 自定月度窗口**、**不得给 `OPEN-0247` 自造任务表**、**不得给 `OPEN-0008` 提前落行值**。
- 买/卖/黑市分三个定价函数（违 D-1 单函数）；把 F 档结论落盘（违 D-2）；好感档与戒备期合成一个枚举（违 D-2 两轴分立）；袭击判定放日结算链（违 D-3/I-9）。
- 自掷骰/自算伤害/自持金币/自持战斗态/自持增益槽/自实现叠加合算（违通用约定）；跨组引用具体实现类名（应引用 `MOD-*`）；在本文件写 `UCLASS` 名与宿主细节（归 `20-MODULE/30` 第 4 节）。