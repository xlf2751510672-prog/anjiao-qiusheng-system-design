# 时序：短休与长休结算权威时序 ｜ `SEQ-REST`

<!--HEAD id="SEQ-REST" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-HUNGER INT-VIGOR INT-SANITY INT-SPELL-SLOT INT-CONCENTRATION INT-BUFF-SLOT INT-SAVE INT-GAME-DAY INT-LEVEL-CAP INV-02 INV-07 可运行必需"
  req_src="需/10-CORE/13-combat.md 第 2.3.8 节 需/10-CORE/12-character.md 第 3.5.1 节 第 3.5.2 节 需/10-CORE/15-class.md 第 5.4 节 需/10-CORE/14-magic.md 第 4.4 节"
  provides="SEQ-REST" consumes="MOD-CHR MOD-CLS MOD-MGC MOD-CHT MOD-WRL MOD-SAV MOD-UI MOD-INP API-WRL-008 API-CHR-016 API-CLS-011 API-MGC-005 API-CHT-005"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md 30-CONTRACT/32-attributes.md 30-CONTRACT/36-magic-facility.md 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/41-ui-intent.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md 95-DECISION/51-ADR/ADR-S-0022-char-create-five-chains.md"
  blocks="OPEN-0008"
-->

> 状态：`[契约已定]`（2026-11-13 · B15）。本时序是**休息结算的唯一权威步序**：短休（半量体力 + 生命骰回 HP）／长休（跨夜快进 + 大量 HP/理智 + 全环位 + 代谢减半）。口径在 `ADR-S-0022` D-3，各步"做什么"由 `30-CONTRACT/31`（`API-WRL-008`）、`32`（`API-CHR-016`）、`36`（`API-MGC-005`）、`38`（`API-CLS-011`）决定。
> 本文件**不含任何规则与数值**：休息时长/恢复比例/代谢系数/生命骰固定值一律 ↑ `需/13-combat 第 2.3.8 节` 与 `需/12-character 第 3.5 节`（`[已定]`、部分 `[初值]`），本处只锁**谁在什么时候被调用**与**为什么不能换序**。
> ⚠ **恢复一律经既有快进与节拍**：`API-WRL-008` 快进 + `JOB-PRESSURE-TICK` 批量补算（`ADR-S-0009` D-1）⇒ 本链**零新 `JOB-*`、零新 `EXP-*`、零自建结算**（自建即第二套算法、破 `GWT-TICK-04` 快进等价）。
> ⚠ **清零分工**（`ADR-S-0022` D-3／否决 F）：能力次数与法术环位由本链**按序直调**（B10/B11 明写 caller 归 B15）；**增益三槽与专注清空沿用 B11 既有订阅**（`36` `GWT-MGC-10`：长休 `EVT-CHR-002` LONG ⇒ 全清），本链**不直调、不另建第二条清空路径**，只保证 `EVT-CHR-002` 恰发一次。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **发起**：玩家在休息界面点"短休/长休" → `MOD-UI` 发 `EVT-UI-007 OnRestIntent`（`30-CONTRACT/41`，B15 新增）→ `MOD-CHR` 休息入口（`API-WRL-008` 的既有调用方）。
- **主导**：`MOD-CHR`（休息入口与 `EVT-CHR-002` 发布点，`20-MODULE/22` 第 7 节）。
- **转交方**：`MOD-WRL`（`API-WRL-008` 快进）· `MOD-CLS`（`API-CLS-011` 能力次数清零、`API-CLS-003` 生命骰固定值、`API-CLS-001` 等级）· `MOD-MGC`（`API-MGC-005` 长休批量环位、`API-MGC-008` 专注读数）· `MOD-CHT`（`API-CHT-005` 治疗侧）· `MOD-SAV`（`API-SAV-001` 存档时机）· `MOD-INP`（`API-INP-005` 战斗态只读）。
- **触发沿**：`EVT-CHR-002 OnRestSettled`（休息结算完成，**本链唯一发布点**）；订阅方 = `MOD-MGC`（长休清增益与专注，B11 既有）· `MOD-SAV`（存档时机）· `MOD-UI`（刷新）。
- **不在本链**：① 清醒态法术环位恢复（`API-MGC-006` 显式请求 + `EXP-RECOVERY`，B11——**恢复非自动**）② 进食（`API-FOOD-010`，B8）③ 地牢内扎营的撤离判定（`SEQ-EXTRACT`，B13）④ 休息设施条件（帐篷/睡袋的建造与占地，`MOD-BLD`，B8）。

## 2. 主路径（编号步骤，每步标注调用与归属）

### 2.1 短休段 S（`TYP-REST-KIND.SHORT`）

| # | 调用 | 归属模块 | 产出/断言 | 上游 |
|---|---|---|---|---|
| **S1** | 前置校验：读 `API-INP-005`（战斗态）+ 休息时长查表 | `MOD-CHR` | **战斗态 ⇒ 拒绝**（休息不是战斗中可做的事）；时长 ↑ 需求层 `[初值]`，**本链不写死** | ↑ `INT-COMBAT-STATE` · `需/13-combat 第 2.3.8 节` |
| **S2** | `API-WRL-008 RequestFastForward(TargetSimSeconds)` | `MOD-WRL` | 按序补算（体力/饥饿经 `JOB-PRESSURE-TICK` 同一段代码）；**返回实际到达时刻**（超上限则截断并由 UI 提示） | ↑ `INT-GAME-DAY` · `ADR-S-0009` D-1 |
| **S3** | 体力恢复：按 ↑ 需求层比例（半量最大体力）经 `MOD-CHR` 写入口结算 | `MOD-CHR` | 比例与上限一律 ↑／查 `DT_PressureCfg`；**本链零自算**；钳在域内 | ↑ `需/13-combat 第 2.3.8 节` · `需/12-character 第 3.5.2 节` |
| **S4** | **可选**生命骰回 HP：`API-CHR-016 SpendHitDie()`（每次一颗，玩家决定是否消耗） | `MOD-CHR` | 剩余 = 等级 − `HitDiceSpent`（现算）；恢复值 = **固定值 + 体质调整值、不掷骰**（`API-CLS-003` + `API-CHR-002`）→ 经 `API-CHT-005` 治疗侧投递；剩余不足 ⇒ 拒绝 + 零副作用 | ↑ `需/13-combat 第 2.3.8 节`（HD）· `需/15-class:42`（不掷骰）· `INV-02` |
| **S5** | `API-CLS-011 ResetFeatureUses(SHORT)` | `MOD-CLS` | 按 `FEATURE-*` 恢复节拍列清短休类；发 `EVT-CLS-002` 恰一次；**幂等**（同周期重复调用短路） | ↑ `需/15-class 第 5.4 节` |
| **S6** | 发 `EVT-CHR-002 OnRestSettled(SHORT, ArrivedSimSeconds)` → `API-SAV-001 RequestSave` | `MOD-CHR` → `MOD-SAV` | 沿**恰一次**；存档由 `SEQ-SAVE-WRITE` 在链尾 flush（链内零 `Flush`） | ↑ `INT-SAVE` · `ARC-SAVEPIPELINE` D-5 |

### 2.2 长休段 L（`TYP-REST-KIND.LONG`）

| # | 调用 | 归属模块 | 产出/断言 | 上游 |
|---|---|---|---|---|
| **L1** | 前置校验：战斗态（`API-INP-005`）+ **休息设施条件**（帐篷/睡袋，读 `MOD-BLD` 设施存在性）+ 专注维持（`API-MGC-008`） | `MOD-CHR` | 战斗态/无设施 ⇒ 拒绝；**长休条件 ↑ 需求层**（需求库第三十一批 `ADR-0030` D-2：帐篷/睡袋可长休，~~原需床铺~~ 作废留痕） | ↑ `需/13-combat 第 2.3.8 节` · `INT-CONCENTRATION` |
| **L2** | `API-WRL-008 RequestFastForward(次日清晨)` —— **直接跨夜快进** | `MOD-WRL` | 目标时刻经 `API-WRL-006`/`CAL-PHASE-*` 取拂晓边界（**不写死点数**）；按序补算、跨日则跑 `SEQ-DAILY-TICK`；~~原长休实时等待 18 min~~ 作废留痕 | ↑ `需/13-combat 第 2.3.8 节`（`ADR-0030` D-2）· `ADR-S-0008` D-4 |
| **L3** | **睡眠期代谢减半**：由 `MOD-CHR` 在补算时按 ↑ 系数应用 | `MOD-CHR` | **长休不直接把饥饿加满**——醒来饥饿 = 睡前 −（该时段正常消耗 × 系数）；系数与口径 ↑ 需求层（×0.5 即该系数的需求层定值，步名只述语义不另立数值），本链不重抄；**与逐帧等价**（定点累加器） | ↑ `需/13-combat 第 2.3.8 节`（长休与饥饿）· `ADR-S-0009` D-5 |
| **L4** | HP/理智恢复：按 ↑ 需求层量经 `API-CHT-005` 治疗侧 + `MOD-CHR` 写入口 | `MOD-CHT` / `MOD-CHR` | 恢复量 ↑ 需求层（"回大量 HP/理智"）；钳在域内；**HP 零直写**（`INV-02`） | ↑ `需/13-combat 第 2.3.8 节` |
| **L5** | `API-CHR-016 ResetHitDice()` —— 生命骰**全部回满** | `MOD-CHR` | `HitDiceSpent = 0`（长休回满，↑ 需求层）；HD 总数仍派生（= 等级） | ↑ `需/13-combat 第 2.3.8 节`（HD 长休全回） |
| **L6** | `API-CLS-011 ResetFeatureUses(LONG)` | `MOD-CLS` | 清长休类能力次数；发 `EVT-CLS-002` 恰一次；幂等 | ↑ `需/15-class 第 5.4 节` |
| **L7** | `API-MGC-005` **长休批量**：一次性回满**全部环位**、**绕过饥饿/理智阈值** | `MOD-MGC` | 长休特例（清醒态恢复才受阈值与串行约束）；**本链是该批量的唯一 caller**（B11 明写归 B15） | ↑ `需/14-magic 第 4.4 节`（`ADR-0030` D-2）· ✅`OPEN-0242` 已决 |
| **L8** | 发 `EVT-CHR-002 OnRestSettled(LONG, ArrivedSimSeconds)` | `MOD-CHR` | 沿**恰一次** ⇒ `MOD-MGC` 据既有订阅清**增益三槽 + 法术增益列表 + 专注**（`36` `GWT-MGC-10`，**本链不直调**） | ↑ `INT-BUFF-SLOT` · `INT-CONCENTRATION` |
| **L9** | `API-SAV-001 RequestSave(LONG_REST, Key)` | `MOD-SAV` | 存档点一致（`INT-SAVE` 长休时机）；写盘在链尾 flush | ↑ `INT-SAVE` · `ARC-SAVEPIPELINE` D-5 |

**顺序为何不可调换**（每条都是"反了会怎样"）：

- **S1/L1 先于快进**：战斗态或无设施时先快进 = 白扣一夜口粮却休息失败（准入失败必须零副作用，同 `SEQ-ATTACK` A1）。
- **L2 先于 L3~L7**：恢复量依赖"实际睡了多久"（快进返回值）；先回满再快进 = 截断场景下多回（`API-WRL-008` 可能截断到可算时刻）。
- **L3 与 L2 同一段补算**：代谢减半必须在补算内应用，不能"先按正常扣完再补一半"——后者在定点累加器下会差 1 点、破快进等价（`ADR-S-0009` D-5）。
- **L5 先于 L8**：生命骰回满是休息结算的一部分，必须在沿之前完成；否则订阅方读到的 HD 剩余仍是旧值。
- **L6/L7 先于 L8**：能力次数与环位回满同理；且 L8 的沿会触发增益清空，若环位未回满就清增益，玩家会看到"空窗帧"。
- **L8 恰一次**：沿是 `MOD-MGC` 清增益的**唯一触发**；发两次 = 清两次（第二次虽幂等但违"每次休息恰一条"口径）；不发 = 增益跨夜残留。
- **S6/L9 的写盘在链尾**：链内禁止 `Flush`（`ARC-SAVEPIPELINE` D-5／`SEQ-DAILY-TICK` I-7）。

## 3. 失败与回滚路径

| 情形 | 处置 | 是否入档 |
|---|---|---|
| S1/L1 战斗态 | 拒绝 + 零副作用（不快进、不恢复、不发沿） | 不入档 |
| L1 无帐篷/睡袋 | 拒绝 + 零副作用；UI 提示设施缺失（**不静默降级为短休**） | 不入档 |
| S2/L2 快进超上限 | `API-WRL-008` 截断到实际可算时刻并返回该值，UI 提示"还需继续休息"；**不得**部分结算后崩回原时刻 | 已推进部分入档（时钟是事实） |
| S4 生命骰剩余不足 | `API-CHR-016` 拒绝 + 零副作用（不扣颗数、不回 HP） | 不入档 |
| L4/L7 缺表行（恢复量/环位上限） | 断言并报 ⛔`OPEN-0008`，**不猜默认值**（L3） | 不入档 |
| 休息中途受击（短休可被打断） | 短休中断 ⇒ 已快进部分**不回滚**（时钟与代谢是事实）、后续恢复步不执行、发 `EVT-CHR-002` 标记实际到达时刻；打断惩罚归各权威模块 | 已推进部分入档 |
| 链内进程崩溃 | 不回滚、不重放：一致点 = 上一次成功写盘（`SEQ-SAVE-WRITE` W6） | 存档是唯一一致点 |

## 4. 时序不变量（红线）

- **I-R1 · 零新节拍、零自建结算**：本链不建 `JOB-*`／不投新 `EXP-*`；恢复一律经 `API-WRL-008` + `JOB-PRESSURE-TICK` 批量补算（`ADR-S-0009` D-1）。链内 grep `FTimerHandle|SetTimer` 驱动的周期结算 = 0。
- **I-R2 · 快进等价**：长休跨夜与逐帧推进结果逐项相等（三压力/HP/环位/HD/能力次数），`GWT-TICK-04`／`GWT-REST-03`。
- **I-R3 · 零 HP 直写、零随机**：HP 恢复经 `API-CHT-005` 治疗侧（`INV-02`）；生命骰**固定值不掷骰**（↑ `需/15-class:42`）⇒ 本链 grep `API-CHT-DIE|FRand` = 0（与回气治疗骰不同型）。
- **I-R4 · 沿恰一次**：`EVT-CHR-002` 每次休息恰发一条；`API-CLS-011` 的 `EVT-CLS-002` 同理（幂等短路）。
- **I-R5 · 清零分工不越界**：本链**只直调** `API-CLS-011` 与 `API-MGC-005` 长休批量；**增益/专注清空不直调**（沿用 `MOD-MGC` 对 `EVT-CHR-002` LONG 的既有订阅，`36` `GWT-MGC-10`）——直调即第二条路径（同 `GWT-ECO-03` 违例）。
- **I-R6 · 本链零字段**：不建 `RUN-*`；HD 已用数在 `RUN-CHR-ATTRIBUTES.HitDiceSpent`（writer `MOD-CHR`，经 `API-CHR-016`）、能力次数在 `RUN-CLS-PROGRESSION`、环位在 `RUN-SPELL-SLOTS`——**三家按 writer 分家**（`ARC-OWNERSHIP` D-5）。
- **I-R7 · 链内不写盘**：`API-SAV-002` 调用点 = 0（写盘由 `SEQ-SAVE-WRITE` 在链尾执行）。
- **I-R8 · 本链不含游戏规则**：链内出现休息时长/恢复比例/代谢系数/生命骰固定值作为常量或分支 ⇒ 违 L1，应 ↑ 需求层或下沉到 `DT_PressureCfg`/`DT_ClassCfg`/`DT_MgcCfg` 行。
- **I-R9 · 顺序即契约**：调换 S1~S6 或 L1~L9 = 改本文件 + 出 L8 三份回执 + 更新 `98-CHANGELOG-S`。

## 5. 可运行验收（Given/When/Then）

- **GWT-REST-01**（短休产出与生命骰）：Given 一个体力未满、HD 剩余 ≥1 的角色，When 走 S1~S6 并消耗一颗生命骰，Then 体力按 ↑ 比例恢复、HP 增加 = 固定值 + 体质调整值（**不掷骰**）、`HitDiceSpent` 恰 +1、`EVT-CHR-002`/`EVT-CLS-002` 各恰一条；Given HD 剩余 = 0，When 再调 `API-CHR-016`，Then 拒绝 + 零副作用。
- **GWT-REST-02**（长休跨夜与全回）：Given 一个帐篷/睡袋就位、非战斗态的角色，When 走 L1~L9，Then 时钟到达次日拂晓边界、HP/理智按 ↑ 量恢复、`HitDiceSpent = 0`、长休类能力次数清零、**全部环位回满（绕过饥饿/理智阈值）**、增益三槽与专注全清（经既有订阅）、`EVT-CHR-002` 恰一条。
- **GWT-REST-03**（快进等价）：Given 同一起点，When 分别走 ①长休一次跨夜快进 ②逐帧推进同样时长，Then 三压力当前值、HP、环位、`HitDiceSpent`、`FeatureUses`、`EVT-*` 条数逐项相等（I-R2）。
- **GWT-REST-04**（代谢减半不是加满）：Given 睡前饥饿值 X，When 长休跨 1/3 游戏日，Then 醒来饥饿 = X −（该时段正常消耗 × ↑ 系数），**不是满值**（↑ `需/13-combat 第 2.3.8 节`「长休不是解决饥饿的手段」）。
- **GWT-REST-05**（准入零副作用 + 不降级）：Given 战斗态或无帐篷/睡袋，When 请求长休，Then 拒绝且时钟/三压力/HP/环位/HD/沿**逐项零变化**；**不得**静默降级为短休。
- **GWT-REST-06**（清零单路径 + 零新节拍）：Given 全工程，When grep ① 本链内对增益/专注清空入口的直调 ② 本链新增的 `JOB-*`/`EXP-*` ③ 链内 `API-SAV-002` 调用点 ④ `API-CHT-DIE|FRand`，Then 四者命中均 = 0（I-R1/R3/R5/R7）。
- **GWT-REST-07**（休息幂等）：Given 同一休息周期，When 连调两次 `API-CLS-011`，Then 第二次短路、`EVT-CLS-002` 只一条（`GWT-CLS-09` 同口径）。