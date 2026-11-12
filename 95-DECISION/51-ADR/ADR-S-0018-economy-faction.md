# ADR-S-0018 · 经济与聚落关系口径：定价单函数三口径 / 好感落盘事实与派生轴 / 袭击判定相位档唯一掷骰 / 后果只转交 / SEC-ECON 三件套 / 金币归角色账本 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0018" kind="adr" status="已接受" max_lines="200"
  upstream="INT-PRICE INT-PRICE-BUY INT-PRICE-SELL INT-FACTION-DIPLOMACY INT-BLACK-MARKET INT-DEMAND-DRIFT INT-RESTAURANT-PREMIUM INT-SAVE INV-01 INV-07 INV-08 可运行必需"
  req_src="需/20-SYSTEM/25-economy.md 第 2~7 节 需/20-SYSTEM/21-building.md 第 3.6 节 需/10-CORE/11-world.md 第 1.5 节 第 6.2.1 节 需/40-INTERFACE.md INT-PRICE INT-FACTION-DIPLOMACY"
  provides="ADR-S-0018"
  consumes="MOD-ECON MOD-WRL MOD-BLD MOD-CHR MOD-ITEM MOD-CHT MOD-SAV MOD-INP MOD-MGC"
  load_with="00-ENTRY 30-CONTRACT/35-economy-faction.md 20-MODULE/30-economy.md 40-STATE/45-settlement-relation.md 60-DATA-MODEL/71-structs-economy.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0032 OPEN-0052 OPEN-0071 OPEN-0135 OPEN-0137 OPEN-0138 OPEN-0140 OPEN-0244 OPEN-0245 OPEN-0246 OPEN-0247"
-->

**状态**：已接受（用户 2026-11-12 批准 B12 施工清单「照单执行」＝授权按本层推荐推进；本 ADR 只定"经济系统怎么长"，**不新增也不改动任何需求层数值**） ｜ **日期**：2026-11-12 ｜ **决策人**：用户（授权） ｜ **执行**：助手

> 🧊 **第三十一批冻结补注（2026-11-13 · 需求库 `ADR-0030` D-8 · 本层 `ADR-S-0019`）**：用户裁定暂时全面取消阵营收税/袭击、阵营固定中立 ⇒ 本 ADR **D-2（好感落盘与派生轴）/D-3（袭击相位档）/D-4（后果转交与袭击队归 B13）/D-5 的关系面部分**冻结（`RUN-ECON-RELATION` 落盘值冻结为中立、面与 schema_version=6 保留）；**D-1（定价单函数）/D-6（金币归 CHR）/D-7 黑市部分/D-8 的 PRICE-KIND·MERCHANT-KIND 保留**。下方「复判触发 1–4」（OPEN-0244/0245/0246/0247 关闭）改为「**冻结恢复触发**」——须需求层另走 ADR 恢复阵营机制后本层再复判。原文 R10 留痕不删。

## 背景

B11 收口后，`MOD-ECON` 是三个 `[未开工]` 模块里唯一卡在"五条基础链之外、却是基地主压力源"的一个：需求层 `25-economy` 简约版已成稿（`OPEN-0059` 结，唯一定价契约入口），`21-building 第 3.6 节` 给了保护费/好感/袭击的完整表格，`11-world 第 1.5 节` 给了阵营与势力范围定义。但开工取证发现四处不裁就会各长一套的问题：

- **定价入口几个**：买/卖/黑市三口径是三个函数还是一个？需求层 `25-economy 第 3/5 节` 把三口径写在同一稿，`02-REGISTRY` 早已预留 `API-ECON-PRICE` 占位名（"三口径同函数"），但黑市"不受好感约束"与正规渠道"受好感倍率"若分函数实现，好感折扣就会漏进黑市（或反之）。
- **好感与 F 档谁落盘**：`INV-07` 点名"好感档、欠费期数、F 档"属存档面变更；但 F 档是双因子判定的**结论**（`21-building 第 3.6.2 节` 每日 06:00 结算），落盘即第二事实源。好感五档与"戒备期"是不是一回事？概率表里"戒备期（未欠费但关系差）"与好感档"戒备"同词，极易被实现成一个枚举。
- **袭击判定挂哪档**：`10-ARCH/13` §3.2 自 B2 预登记 `JOB-RAID-ROLL`（T3 相位档，每游戏夜），但"每游戏夜判一次"与日结算链的"每 7 日账单"是两条周期；掷骰走不走 `API-CHT-DIE`、后果（砸设施/抢仓储）由谁执行，需求层只给了语义没给分工。
- **金币归谁**：金币是角色资源（初始 20 金在背包，`12-character 第 3.1.2d 节`）还是经济模块的账本？`MOD-ECON` 若自持金币，就与 `MOD-CHR` 的角色账本出现第二事实源；但交易/缴费/死亡惩罚都要动金币，写入口归谁需要定死。

外部约束（不可选）：零第三方 C++ 依赖；`ADR-S-0013` D-3 新面三件套；`INV-01` 随机唯一入口；`INV-02` 伤害唯一管线；`ARC-OWNERSHIP` D-5 writer 唯一；B11 交下三条口径（`SEC-MGC` 已交 schema_version=5、疾病态本体归 B8、增益合算唯一 `API-CHT-003`）。

## 备选与否决

| 方案 | 否决/采纳理由 |
|---|---|
| A **买/卖/黑市三个定价函数** | ❌ 否。好感折扣与限购约束的作用域（黑市不受好感约束）会在三处各判一遍，漏一处即第二事实源；`02-REGISTRY` 预留的"三口径同函数"占位正是为防此 |
| B **F 档结论落盘** | ❌ 否。F 档 = 双因子（占地格 + Tier 总和）每日现算的结论，落盘后读档即与设施真实状态不一致（拆一件设施 F 档不降）；违 `ADR-S-0013` D-4"派生量不落盘"与 `GWT-SAV-07` |
| C **好感档与戒备期合成一个枚举** | ❌ 否。概率表"戒备期（未欠费但关系差）"是**欠费轴上的状态**（拒缴触发），好感"戒备"是**关系轴上的档**（任务/拒许可升降）；两轴独立变化（可好感中立但欠费戒备），合成即丢一轴 |
| D **袭击判定放日结算链 S7** | ❌ 否。需求层明写"每游戏夜判一次"（`21-building 第 3.6.4 节`），日结算锚点是 06:00（拂晓）；放 S7 会把夜判变成日判，且与 `SEQ-DAILY-TICK` I-9"一周期一处结算"冲突（账单在 S7、袭击在相位档） |
| E **MOD-ECON 自持金币余额** | ❌ 否。金币是角色资源（初始 20 金、死亡扣 20% 都挂在角色上），`MOD-CHR` 已是角色账本唯一 writer；ECON 自持即第二份金币账，交易/缴费/死亡三处对不上 |
| F **MOD-ECON 自掷袭击骰 / 自算砸毁伤害** | ❌ 否。违 `INV-01`/`INV-02`；袭击概率骰与黑市被骗骰都必须经 `API-CHT-DIE`，砸毁设施走 `API-BLD-007`、抢仓储走 `API-ITEM-002` |
| G **本层自定月度窗口 / 自造任务表 / 自择归属判定式** | ❌ 否。"月度"无定义体（季长 24 日、月≠季）、任务系统全库零定义体、基地归属"中心格 vs 占地格多数"两稿 `[已定]` 互斥 ⇒ 三者均 L4 回流（`OPEN-0246`/`0247`/`0244`），本层只留接缝 |
| H **定价单函数三口径 + 好感落盘事实/派生轴 + 袭击相位档唯一掷骰 + 后果只转交 + SEC-ECON 三件套 + 金币归 CHR**（本 ADR 采） | ✅ **采**。定价作用域单点、F 档零落盘、两轴分立、夜判与日账分档、随机与伤害不旁路、金币单一账本 |

## 结论（定案）

### D-1 · 定价单函数三口径：`API-ECON-001 QuotePrice` 是全工程唯一定价出口

- 买/卖/黑市三口径由 `TYP-PRICE-KIND`（`BUY`/`SELL`/`BLACK_MARKET`）入参区分，**同一函数**（占位名 `API-ECON-PRICE` 兑现为 `API-ECON-001`，原行留痕）。
- **作用域单点**：好感折扣（友善档买价 ×0.6）与限购约束**只作用于正规渠道**（`REGISTERED`/`SETTLEMENT`/`RESTAURANT`），黑市（`BLACK_MARKET`）**不受好感约束**（↑ `需/25-economy 第 5 节`）——这一判别在 `API-ECON-001` 内一处完成，消费方不得各自再判。
- 基准价值读 `63` 第 2.1 节 `BaseValueGold` 列（逐物），折率/斜率/下限读 `DT_EconCfg.PRICE-*` 行；**本层不重抄任何系数**（L1）。卖价适用范围 ⛔`OPEN-0032`：按"仅注册商人"保守实现标 ⛔（↑ `需/40-INTERFACE INT-PRICE-SELL` 备注）。
- **判定**：全工程 grep 定价公式（`1 − 魅力调整值/25`、`÷2`、`×0.65`）命中 = 1 处（`API-ECON-001`）；`GWT-ECON-01`。

### D-2 · 好感档是落盘事实，F 档/戒备期/倍率/概率全派生；两轴分立

- **落盘**（`RUN-ECON-RELATION`，`71` 第 2.1 节）：好感档 `RelationTier`（int32 0–4）、欠费期数 `ArrearsPeriods`、账单截止 `BillDeadlineSimSeconds`、戒备期标志 `bAlertActive`、问询键集、同盟挡袭截止、限购已用 + 窗口锚点、任务键集（空集接缝）。
- **派生不落盘**：F 档结论（S6 输入面现算，`API-BLD-DAILY-ASSESS` 出双因子）、缴费倍率（查 `RELATION-*` 行）、买价折扣、袭击概率（查 `RAID-PROB-*` 行）、限购额度上限与剩余、账单金额（查 `BILL-*` 行）。
- **两轴分立**（否决 C）：好感档（关系轴，任务 +1/拒许可 −1）与戒备期（欠费轴，拒缴置真/缴清清零）是**两个独立字段**；概率表的"戒备期"读 `bAlertActive`、"敌视且 F3"读 `RelationTier==0 ∧ F档==3`，不得互推。
- **好感档不建枚举**（int32 + 表行，同 B10 等级先例，D-8）；迁移补 **2**（中立 = 声明过的默认档，`ADR-S-0013` D-5）。
- **判定**：`RUN-ECON-RELATION` grep `ScaleTier|PayMultiplier|RaidProbability|QuotaCap|BillAmount` 命中 = 0；`GWT-ECON-03`。

### D-3 · 袭击判定 = `JOB-RAID-ROLL`（T3 相位档），掷骰唯一经 `API-CHT-DIE`

- 兑现 `10-ARCH/13` §3.2 自 B2 的预登记：`JOB-RAID-ROLL` 转 §3 任务表**第七行**（本层第七个 `JOB-*`），**T3 相位档、进程级**，订阅 `EVT-WRL-003`（黄昏）触发，**每游戏夜判一次**（↑ `需/21-building 第 3.6.4 节`）。
- **准入守卫**（全部可判定）：F2/F3 ∧ 基地归属该阵营 ∧（欠费 ∨ 戒备期）；F0/F1 与无保护区域（极寒/地牢）不判（↑ `需/11-world 第 1.5.1 节`）。**归属判定式 ⛔`OPEN-0244`**（中心格 vs 占地格多数两稿互斥）⇒ 本批守卫只读"已登记归属"，判定式留接缝。
- **掷骰**：概率行（戒备 5%/欠 1 期 15%/欠 2 期 30%/敌视且 F3 50%）从 `RAID-PROB-*` 读出 `TYP-DICE-EXPR`，经 `API-CHT-DIE`（`SAMPLING` 域）掷一次；**本模块零自掷**（`INV-01`）。**级别↔触发映射 ⛔`OPEN-0245`**（两稿冲突）⇒ 本批只交"命中→候选级"形状，级别选择留接缝。
- **同盟挡袭**：同盟档每 30 日 1 次（`AllianceBlockDeadlineSimSeconds`），命中时若可用则挡下并写下次可用时刻（↑ `需/21-building 第 3.6.4 节`）。
- **判定**：`MOD-ECON` 内 grep `FRand|FMath::RandRange` 命中 = 0；`JOB-RAID-ROLL` 不在 `SEQ-DAILY-TICK` 链内（I-9）；`GWT-ECON-05`/`06`。

### D-4 · 袭击后果只转交不执行；生成袭击队 Actor 归 B13

- **砸毁设施** → `API-BLD-007 ExecuteTeardown`（被砸路径，退料率 ↑ `需/21-building 第 3.6.6 节`：成品掉建价 50% 建材、在建骨架掉已投材料 30%）；**抢仓储** → `API-ITEM-002 RemoveItem`（按比例向下取整、价格高者优先，保险柜分档 ↑ `OPEN-0199` ✅）。比例值 ⛔`OPEN-0138`（`[待玩测]`）走 `RAID-COMP-*` 行。
- **MOD-ECON 零设施写入、零库存写入、零 HP 写入**：它只发 `EVT-ECON-003 OnRaidRolled`（命中事实 + 候选级）并**转交**上述入口；后果的离散结算归 BLD/ITEM（`INV-02` 同向：袭击不扣 HP 条，↑ `ADR-0006`）。
- **袭击队 Actor（兵种/编成）生成归 B13**（`MOD-DUN`/表现侧，`ADR-S-0016` D-3 逐类型权威）；编成数值 ⛔`OPEN-0137`（`[待系统设计]`）⇒ 本批 `RAID-COMP-*` 整组空列，B13 消费。
- **判定**：`MOD-ECON` 内 grep `RUN-FACILITY-*|RUN-ITEM-*|RUN-CHT-VITALS` 赋值点 = 0；`GWT-ECON-07`。

### D-5 · `SEC-ECON` #19 三件套：一面单节点，schema_version 5→6

- 新增 **#19 `SEC-ECON`**（`RUN-ECON-RELATION` 单节点，writer `MOD-ECON`，World 级一份）；`10-ARCH/15` 第 2.1 节加行 + `schema_version` **5→6** + `Migrate_v5_to_v6`（补好感档 2/欠费 0/账单哨兵 −1/各键集空集/限购空 TMap/窗口锚点 −1，**不反推配置表**）。
- **金币字段同批一次递增**：`RUN-CHR-ATTRIBUTES.GoldBalance`（`62` 第 2.8 节加列，writer `MOD-CHR`）随 `SEC-CHR-ATTR` #3 落盘，与 `SEC-ECON` **共用一次** 5→6（同 B8/B10 两面一递增先例）；迁移补 **0**（声明零值；初始 20 金由创建链 B15 注入，不在迁移里造）。
- **冗余副本 14→15 处**（`71` 第 2.1 节 `RUN-ECON-RELATION.SchemaVersion` 一处）；待交面剩 **2 面**（`SEC-UNIQUE`/`SEC-DUN`，B13）。
- **判定**：`GWT-SAV-03`（三件套）+ `GWT-ECON-09`（迁移纯字段、不反推）。

### D-6 · 金币归角色账本：`GoldBalance` writer = `MOD-CHR`，经 `API-CHR-015`

- 金币是角色资源（↑ `需/12-character 第 3.1.2d 节` 初始 20 金、`需/11-world 第 6.2.3 节` 死亡扣 20%）⇒ 落 `RUN-CHR-ATTRIBUTES.GoldBalance`（`double`，只进求和），**writer 唯一 `MOD-CHR`**。
- 新增 **`API-CHR-015 ApplyGoldDelta(Delta, CauseId)`**（全工程唯一金币写入口，同 `API-CHR-014` 请求式）；`MOD-ECON` 交易/缴费、B13 死亡惩罚都**经它请求**，不自持余额。
- **判定**：全工程 grep `GoldBalance` 赋值点 = 1 处（`API-CHR-015`）；`MOD-ECON` 内零金币字段；`GWT-ECON-08`。

### D-7 · 黑市三接口现状转已定结构；月度/任务/归属三缺口只留接缝

- **黑市**：`INT-BLACK-MARKET` 的 `OPEN-0040`/`OPEN-0106` **已✅已决**（需求层 2026-11-10 简约版成稿：卖出 ×0.65、8% 被骗、奇物三倍价限量，结构已定只等玩测值）⇒ 本批**撤除注册表与 `71` 的陈旧 ⛔**，黑市口径走 `PRICE-*` 行可交实装；被骗骰经 `API-CHT-DIE`。`INT-DEMAND-DRIFT`（`OPEN-0071`）/`INT-RESTAURANT-PREMIUM`（`OPEN-0052`）仍 `[待立项]` ⇒ `DRIFT-*`/`PREMIUM-*` 整组空列。
- **三处 L4 回流**（均 `[待系统设计]`、不需拍板）：`OPEN-0244`（基地归属判定式两稿互斥）/`OPEN-0245`（袭击级别↔触发映射两稿冲突）/`OPEN-0246`（限购"月度"窗口无定义体）/`OPEN-0247`（阵营任务系统全库零定义体）⇒ 本层只留接缝 + ⛔，裁决后只填表或补一条守卫，签名不动。
- **既有号承载**：袭击编成 `OPEN-0137`、后果比例 `OPEN-0138`、保护费数值 `OPEN-0135`、卖价范围 `OPEN-0032`、敌视断供 `OPEN-0140`、行值 `OPEN-0008`——本批不新立、只引用。

### D-8 · 行 ID + int32 不冻结枚举；DT_EconCfg 第十一张

- 阵营 = `FName` 行 ID（`FACTION-*`）、好感档/F 档 = `int32`（值域包装零信息量，同 B10 等级先例）；本批切**三条枚举**：`TYP-PRICE-KIND`（三口径）/`TYP-MERCHANT-KIND`（四类商人）/`TYP-RAID-TIER`（三级，映射 ⛔`OPEN-0245` 不卡成员集）。**不建** `TYP-RELATION-TIER`/`TYP-SCALE-TIER`/`TYP-FACTION-ID`；**先攻零枚举**（`OPEN-0235` ✅）。
- **`DT_EconCfg` 第十一张技术配置表**（`63:30` 十→十一）：`FACTION-*`/`PRICE-*`/`BILL-*`/`RELATION-*`/`RAID-PROB-*`/`QUOTA-*`/`SCALE-*`（开关映射，阈值唯一权威在 `DT_FacilityCfg.ASSESS-*`）+ 四组空列（`RAID-COMP-*`/`QUEST-*`/`DRIFT-*`/`PREMIUM-*`）。**七类业务表无商人表/任务表** ⇒ 不新建业务表。
- **判定**：`GWT-ECON-10`（缺行断言报号、不猜值）。

## 影响面

| 受影响 | 影响 |
|---|---|
| `30-CONTRACT/35`（CG-ECON） | 本批写实转正：`API-ECON-001~007` + `API-ECON-DAILY` + `EVT-ECON-001~004`；占位名 `API-ECON-PRICE` 兑现为 `001`（原行留痕） |
| `20-MODULE/30`（MOD-ECON） | 整卡转正：World 级 `UAnjiaoEconomySubsystem` + `UAnjiaoEconomyRules` 纯函数；`JOB-RAID-ROLL` 宿主；零 SpawnActor、零自掷、零增益槽 |
| `40-STATE/45`（SM-SETTLEMENT-RELATION） | 转正：好感五档迁移表（任务 +1/拒许可 −1/钳 0–4）；戒备期与欠费是独立轴不并入好感枚举 |
| `60-DATA-MODEL/71`（新建） | `RUN-ECON-RELATION` + `TYP-FACTION-RELATION` + 读数载荷 + `DT_EconCfg`；全派生不落盘、零倒计时、无发号器 |
| `60-DATA-MODEL/62` | `RUN-CHR-ATTRIBUTES` 加 `GoldBalance` 列（writer `MOD-CHR`），随本次 5→6 迁移补 0 |
| `60-DATA-MODEL/61` | 第 2.12 节三枚举（`TYP-PRICE-KIND`/`TYP-MERCHANT-KIND`/`TYP-RAID-TIER`） |
| `60-DATA-MODEL/63` | 技术配置表十→十一张（`DT_EconCfg`） |
| `10-ARCH/13` | §3.2 `JOB-RAID-ROLL` 预登记兑现为 §3 任务表第七行（T3 相位档）；§3.1 `EXP-BILL` 写实（零新 EXP 类别） |
| `10-ARCH/15` | `SEC-ECON` #19 三件套（5→6 + `Migrate_v5_to_v6`）；金币列随 #3 同批；冗余副本 14→15；待交面剩 2 |
| `50-SEQ/53` | S7 `API-ECON-DAILY` 写实（定义体落 `35`）；S6→S7 顺序不变 |
| `30-CONTRACT/32` + `20-MODULE/22` | 补 `API-CHR-015 ApplyGoldDelta`（金币唯一写入口） |
| `02-REGISTRY`/`01-MODULE-MAP`/`04-BACKLOG`/`00-ENTRY`/`05-HANDOFF`/`97-OPEN-S`/`91-GLOSSARY`/`98-CHANGELOG-S` | 治理面同步（35 组转正、MOD-ECON 行、B12 收口、快照换 B13、镜像四号、词条、三份回执） |
| 需求层 | **零规则改动**。L4 回流四号 `OPEN-0244`~`0247`（需求库第三十批 T 组登记）；黑市三接口陈旧 ⛔ 撤除属状态同步 |

## 复判触发

1. `OPEN-0244` 关闭（归属判定式裁中心格或多数）→ D-3 守卫补判定式，签名不动。
2. `OPEN-0245` 关闭（级别↔触发映射统一）→ D-3 补级别选择，`RAID-PROB-*` 行不动。
3. `OPEN-0246` 关闭（月度窗口定义）→ D-2 限购窗口刷新分支转正，`QUOTA-WINDOW-*` 填行。
4. `OPEN-0247` 关闭（任务系统定义体）→ D-2 任务键集接写入方，`API-ECON-005` 补进度守卫。
5. `OPEN-0032` 关闭（卖价适用范围）→ D-1 撤"仅注册商人"保守标记，签名不动。
6. 若将来引入第二货币或浮动汇率（↑ `需/25-economy 第 2 节` 明写首版无）→ 须整体重议 D-1/D-6（不是局部修补）。