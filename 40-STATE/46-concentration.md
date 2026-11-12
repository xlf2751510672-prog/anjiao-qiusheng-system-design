# 状态机：专注与中断状态机 ｜ `SM-CONCENTRATION`

<!--HEAD id="SM-CONCENTRATION" kind="state" status="契约已定" max_lines="150"
  upstream="INT-CONCENTRATION INT-SPELL-COOLDOWN FORM-STACK-01 INV-01"
  req_src="需/10-CORE/14-magic.md 第 4.3 节 需/10-CORE/11-world.md 第 6.1 节"
  provides="SM-CONCENTRATION TYP-CONCENTRATION-STATE"
  consumes="MOD-MGC MOD-CHT MOD-CHR EVT-CHT-001 EVT-CHT-002 EVT-CHR-002"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/70-structs-magic.md 30-CONTRACT/36-magic-facility.md 95-DECISION/51-ADR/ADR-S-0017-magic-buff-slots.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-12 · B11）。**派生态机**：专注态由 `RUN-SPELL-SLOTS.ConcentrationSpellRowId` **派生**（空 ⇒ `NONE`、非空 ⇒ `CONCENTRATING`），**零持久化状态位**（落盘的只有行 ID 这个事实，`ADR-S-0017` D-3）。口径在 `ADR-S-0017` D-3，字段在 `70-structs-magic` 第 2.1 节，枚举在 `61-enums` 第 2.11 节。
> ✅ **准入范围（第三十一批更新）**：受击中断**单次 ≥20% MaxHp 即触发**（✅`OPEN-0241` 已决，需求库 `ADR-0030` D-1：30%→20%、单次不累计、无窗口）；~~原单次 ≥30% 下界、累计窗口不实现~~ 作废留痕。互斥/替换/死亡清空/到期清空照常可交。

## 1. 状态集与初态
- 枚举 `TYP-CONCENTRATION-STATE`（`61-enums` 第 2.11 节）**只两成员**：`NONE`（无专注）、`CONCENTRATING`（专注中）。
- **初态**：`NONE`（新角色/读档后 `ConcentrationSpellRowId` 为空即 `NONE`）。
- **态 = `f(ConcentrationSpellRowId)` 纯派生**：行 ID 空 ⇒ `NONE`，非空 ⇒ `CONCENTRATING`。`now` 与到期时刻的比较只决定**何时迁移**、不决定当前属哪一态（同 `SM-ACTION-LOCK` 手法）。

## 2. 迁移表
| 现态 | 触发（`EVT-*`/`JOB-*`/输入） | 守卫（必须可判定） | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| `NONE` | `API-MGC-010` 施放专注法术 | 该法术 `bConcentration` 为真 ∧ 施法成功 | 写 `ConcentrationSpellRowId` = 新法术 + 投 `EXP-BUFF`（该法术增益到期）+ 发 `EVT-MGC-002` | `CONCENTRATING` | ↑ `INT-CONCENTRATION` |
| `CONCENTRATING` | `API-MGC-010` 施放**另一个**专注法术 | 新法术 `bConcentration` 为真 | **替换**：旧专注法术效果撤销（经 `API-MGC-013`）+ 写新行 ID + 发 `EVT-MGC-002`（中断原因 = 新专注替换） | `CONCENTRATING` | ↑ `需/14-magic 第 4.3 节` 中断条件③ |
| `CONCENTRATING` | `EVT-CHT-001`（受击） | 目标 = 自己 ∧ **单次伤害 ≥ 20% MaxHp**（✅`OPEN-0241` 已决，需求库第三十一批 D-1：单次不累计） | 做一次体质豁免（DC = max(10, 该次伤害/2)，经 `API-CHT-DIE` + `API-CHR-002` CON + 熟练若 proficient）；**失败** ⇒ 清 `ConcentrationSpellRowId` + 撤该法术增益 + 发 `EVT-MGC-002`（中断原因 = 受击豁免失败）；成功 ⇒ 不变 | 失败 → `NONE`／成功 → `CONCENTRATING` | ↑ `需/14-magic 第 4.3 节` 中断条件①（本作改良，第三十一批 20%） |
| `CONCENTRATING` | `EVT-CHT-002`（HP 跨零沿） | 目标 = 自己 ∧ 方向 = 跨零 | 清 `ConcentrationSpellRowId` + 撤该法术增益 + 发 `EVT-MGC-002`（中断原因 = 死亡） | `NONE` | ↑ `需/14-magic 第 4.3 节` 中断条件②（HP 归零即死，昏迷分支被死亡覆盖） |
| `CONCENTRATING` | `EXP-BUFF` 到期回调（专注法术增益到期） | 该法术增益 `ExpireSimSeconds ≤ now` | 清 `ConcentrationSpellRowId` + 发 `EVT-MGC-002`（中断原因 = 到期） | `NONE` | ↑ `需/14-magic 第 4.3 节`（持续法术到期） |
| `CONCENTRATING` | `API-MGC-013` 撤销该法术增益 / `EVT-CHR-002`（长休） | 撤销 `SourceId` = 专注法术 ／ 长休到达 | 清 `ConcentrationSpellRowId` + 发 `EVT-MGC-002` | `NONE` | ↑ `需/22-food 第 4.1 节`（长休清空）· `ADR-S-0017` D-3 推论三 |
| `NONE` | `EVT-CHT-001`/`EVT-CHT-002`/到期回调 | 无专注 | **幂等短路**（无操作、不发沿） | `NONE` | — |

## 3. 禁区（不允许的迁移及理由）
- **不得同时两个专注**：`ConcentrationSpellRowId` 是单值 `FName`，结构上不可能共存；施放新专注**必替换**旧的（不得静默共存，`GWT-MGC-01`）。
- **单次口径、无窗口**（✅`OPEN-0241` 已决，需求库第三十一批 D-1）：受击中断按**单次伤害 ≥20% MaxHp** 判定、**不累计、无滚动窗口**（`CONCENTRATION-*` 窗口组不再需要）；~~原"不得自定窗口 N 秒、只交单次 ≥30% 下界"~~ 作废留痕（需求层已裁单次 20%，本层照引）。
- **不得把专注态落盘成状态位**：态由行 ID 派生，`RUN-SPELL-SLOTS` 出现 `ConcentrationState` 字段即违例（`GWT-MGC-03`）。
- **不得自建豁免骰**：专注中断的体质豁免经 `API-CHT-DIE`（`INV-01`），DC 经 `API-MGC-001` 同式（max(10, 伤害/2) 是 ↑ 需求层已定，本层不重抄数值）。
- **麻痹等无助状态**：HP 归零即死已覆盖"昏迷"分支；麻痹态属状态效果系统（内容批次），本批**不建麻痹态**、只交死亡清空路径。
- ~~**守卫条件写不出来的迁移 = 未定**：累计窗口判定（⛔`OPEN-0241`）转接缝~~ ✅已决（需求库第三十一批 D-1：单次 20%、无累计窗口，守卫可判定）。

## 4. 存档面
- **本机零持久化状态位**：专注态派生自 `ConcentrationSpellRowId`（在 `RUN-SPELL-SLOTS`，随 `SEC-MGC` #18 落盘，`70` 第 2.1 节）。
- 专注法术的**增益到期时刻**在 `RUN-BUFF-SLOTS.SpellBuffs` 的 `TYP-BUFF-ENTRY.ExpireSimSeconds`（随 `SEC-MGC` 落盘）+ `RUN-EXPIRY-QUEUE` 的 `EXP-BUFF` 项（随 `SEC-EXPIRY` 落盘）。
- 读档后专注态由行 ID 重算；到期项按绝对时刻自然到期（无需重建计时器，`ADR-S-0008` D-5）。