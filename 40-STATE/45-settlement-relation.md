# 状态机：聚落好感/保护费/袭击状态机 ｜ `SM-SETTLEMENT-RELATION`

<!--HEAD id="SM-SETTLEMENT-RELATION" kind="state" status="契约已定" max_lines="150"
  upstream="INT-FACTION-DIPLOMACY INT-GAME-DAY INT-SAVE INV-07 可运行必需"
  req_src="需/20-SYSTEM/25-economy.md 第 6 节 需/20-SYSTEM/21-building.md 第 3.6 节 需/10-CORE/11-world.md 第 1.5 节"
  provides="SM-SETTLEMENT-RELATION" consumes="MOD-ECON MOD-WRL MOD-BLD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/71-structs-economy.md 30-CONTRACT/35-economy-faction.md 95-DECISION/51-ADR/ADR-S-0018-economy-faction.md"
  blocks="OPEN-0244 OPEN-0245 OPEN-0247"
-->

> 🧊 **第三十一批冻结（2026-11-13 · 需求库 `ADR-0030` D-8 · 本层 `ADR-S-0019`）**：用户裁定暂时全面取消阵营收税/袭击、阵营固定中立 ⇒ **本机整体冻结**：好感固定 `2`（中立），五档迁移（任务 +1/拒许可 −1）停止、欠费/戒备/账单/限购/任务轴全部停。状态词降 `[设计中]`，`RUN-ECON-RELATION` 面保留落盘（值冻结为中立/0/空集）、`schema_version=6` 不变。原文 R10 留痕，恢复须另走 ADR。
>
> 状态：`[契约已定]`（2026-11-12 · B12）〔🧊 第三十一批降 `[设计中]`〕。**本机是"关系轴"状态机**：好感五档的迁移与沿。**欠费期数与戒备期是独立轴**（`ADR-S-0018` D-2，否决 C），不并入好感枚举；F 档是 S6 输入面的派生结论，不是本机的态。
> 好感档**不建枚举**（`int32` 0–4 + `DT_EconCfg.RELATION-*` 行，`ADR-S-0018` D-8，同 B10 等级先例）；本机只引用 `71` 的 `RelationTier` 字段，不另立 `TYP-RELATION-TIER`。

## 1. 状态集与初态

- **五档**（↑ `需/21-building 第 3.6.4 节`，语义不重抄）：`0=敌视`／`1=戒备`／`2=中立`／`3=友善`／`4=同盟`。
- **初态**：`2`（中立 = 默认档，声明过的初值；迁移补 2，`ADR-S-0013` D-5）。
- **态是落盘事实**（`RUN-ECON-RELATION.Factions[阵营].RelationTier`）——与三条压力的"派生档位机"不同：好感档由离散事件（任务/拒许可）驱动、无连续值可重算，故落盘（`INV-07` 点名）。
- **逐阵营一份**：两阵营各一条迁移，互不影响（一基地一阵营的归属 ⛔`OPEN-0244`，但两条关系照存）。

## 2. 迁移表

| 现态 | 触发（`EVT-*`/`API-*`/输入） | 守卫（必须可判定） | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 任意 <4 | `API-ECON-005` 任务奖励（+1 档） | 任务已接取且未结算（⛔`OPEN-0247` 任务系统接缝，本批零调用方） | `RelationTier++`，发 `EVT-ECON-001` | 现态+1 | ↑ `需/21-building 第 3.6.4 节` |
| 4（同盟） | `API-ECON-005` 任务奖励 | 已同盟（免缴） | **不叠加超过免缴**：改给限购额度 +1 档或减免凭证 | 4（不变） | ↑ `需/21-building 第 3.6.4 节` |
| 任意 >0 | `API-ECON-007` 拒许可 | 问询已触发且键未发 | `RelationTier--` + `bAlertActive=true`（立即戒备期），发 `EVT-ECON-001` | 现态−1 | ↑ `需/21-building 第 3.6.7 节` |
| 0（敌视） | `API-ECON-007` 拒许可 | 已敌视 | 钳 0（不再降）+ `bAlertActive=true` | 0 | ↑ 同上 |
| 任意 | 读档 | — | 逐字恢复 `RelationTier`（不重算） | 档内值 | ↑ `INV-07` |

**独立轴（不是本机的态迁移，但同面持有）**：
- **欠费期数** `ArrearsPeriods`：`EXP-BILL` 到期未缴 ⇒ ++（`API-ECON-DAILY`）；缴清 ⇒ 归 0（`API-ECON-004`）。**与好感档无迁移关系**（可好感中立但欠费 2 期）。
- **戒备期** `bAlertActive`：拒缴/拒许可置真；缴清当期账单清零。**概率表的"戒备期"读它**，不读好感档"戒备"（两轴分立，`ADR-S-0018` D-2）。
- **F 档**：S6 双因子现算（`API-BLD-DAILY-ASSESS`），**不落盘、不是本机的态**；袭击守卫读它（F2/F3）。

## 3. 禁区（不允许的迁移及理由）

- **好感档与戒备期互推**：禁止（两轴独立，否决 C）；"好感戒备"≠"欠费戒备期"。
- **每日自然漂移**：禁止（需求层无"好感每日 ±N"条文，好感只由任务/拒许可驱动）。
- **F 档落盘成本机态**：禁止（派生结论，落盘即第二事实源，`GWT-ECON-03`）。
- **袭击命中改好感档**：禁止（袭击是欠费轴后果，不改关系轴；需求层无此条文）。
- **任务奖励超免缴**：禁止（同盟档已免缴，改给限购/凭证，↑ `需/21-building 第 3.6.4 节`）。
- 守卫条件写不出来的迁移 = 未定，转 ⛔`OPEN`（L3）：任务接取/进度守卫 ⛔`OPEN-0247`。

## 4. 存档面

- 本机落盘字段全在 `RUN-ECON-RELATION`（`71` 第 2.1 节）：`RelationTier`/`ArrearsPeriods`/`bAlertActive`/`BillDeadlineSimSeconds`/`InquiryDoneKeys`/`AllianceBlockDeadlineSimSeconds`/`QuotaUsed`/`QuotaWindowAnchorSimSeconds`/`TaskKeys`。
- 面 = `SEC-ECON` #19（writer `MOD-ECON`，`10-ARCH/15` 第 2.1 节）；`schema_version` 5→6 + `Migrate_v5_to_v6`（好感补 2/欠费补 0/各键集空集，`ADR-S-0018` D-5）。
- **派生量零入档**：F 档/缴费倍率/袭击概率/限购上限/账单金额（`GWT-ECON-03`）。