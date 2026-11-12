# 状态机：动作锁定状态机（派生态 · 站定与战斗态不是本机的态轴）｜ `SM-ACTION-LOCK`

<!--HEAD id="SM-ACTION-LOCK" kind="state" status="契约已定" max_lines="150"
  upstream="INT-ACTION-SPEED INT-STAND-STILL INT-SAVE INV-07 ADR-S-0003 ADR-S-0016"
  req_src="需/10-CORE/13-combat.md 第 2.3.1 节 第 2.3.2 节 第 2.3.4 节 需/40-INTERFACE.md INT-ACTION-SPEED INT-STAND-STILL"
  provides="SM-ACTION-LOCK" consumes="MOD-INP MOD-CHT MOD-UI MOD-ECO MOD-BLD MOD-FOOD MOD-SAV"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/40-input-action.md 20-MODULE/33-input.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/69-structs-progression-input.md 10-ARCH/13-tick-scheduling.md 50-SEQ/54-attack-resolve.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0024 OPEN-0205"
-->

> 状态：`[契约已定]`（2026-11-12 · B10）。`ADR-S-0003` D-1 把 `MOD-INP` 一分为二后，本机的宿主唯一 = **门控侧**（`AnjiaoSim` 的 `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`）；写入口在 `30-CONTRACT/40` 的 `API-INP-001`/`002`/`006`，字段名在 `69-structs-progression-input` 第 2.2 节，本文件只定**态与守卫**，不重抄。
> **本机是派生态机**（手法同 `44-facility-equip-dura` 与 `47-equip-dura`）：两态一律由 `(ActiveActionRowId, now vs ExecEndSimSeconds)` **现算**；"迁移"的唯一意义是**沿** = `EVT-INP-001` 的发布点。**本机零状态位、零持久化字段**。
> **本机是 World 级一份，不是逐件的**（对照 `44` 的逐设施一台）：地牢与地表同一 World（↑ `ARC-TOPOLOGY` D-4）⇒ 进地牢**不重建、不清零**；动作以**行 ID** 寻址，不带实例号。
> 表内**不写任何数字**（L1）：执行时长、站定阈值、装填时长一律以 `ACTION-EXEC-*`／`STAND-*`／`ACTION-RELOAD-*` 行 ID 表达；语义 ↑ `INT-ACTION-SPEED`／`INT-STAND-STILL`。
> 态名在 `61-enums` 第 2.10 节的 `TYP-ACTION-LOCK-STATE` 定死（**只两成员** `IDLE`／`LOCKED`）。
> ⚠ **站定与战斗态都不是本机的态轴**：站定是"起点事实 + 阈值行 → 现算"的读数（`API-INP-004`），战斗态是**另一条派生读数**（`API-INP-005`，判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`）。把二者建成本机的态就要给它们落状态位，违 `ADR-S-0013` D-9。

## 1. 状态集与初态

| SM | 态数 | 态集（`TYP-ACTION-LOCK-STATE` 成员） | 初态 | 初态依据 |
|---|---|---|---|---|
| `SM-ACTION-LOCK` | 2 | `IDLE` / `LOCKED` | `IDLE`（`ActiveActionRowId` 为空 ⇒ 空闲） | ↑ `INT-ACTION-SPEED`（动作锁定规则）· `ADR-S-0003` D-4 推论三（**读档后无进行中动作**，一律从空闲态起） |

- **完备且互斥**：两态覆盖门控的整个生命期，任一时刻恰属一态。**判定式写死在本机**：`ActiveActionRowId` 为空 ⇒ `IDLE`；非空 ⇒ `LOCKED`（`now` 与 `ExecEndSimSeconds` 的比较只决定**何时迁移**，不决定"当前属哪一态"——到点即由 T1 解锁，不存在"已过期但仍持锁"的第三态）。
- **无 `UNKNOWN`**：`ACTION-EXEC-*` 缺行 = 配置未就绪 → `SEQ-BOOT` 断言失败并报号（⛔`OPEN-0008`/`OPEN-0016`），**不得**默认"时长为零"或"永远可行动"（同 `44` 第 1 节手法，`ADR-S-0012` D-1）。
- **无「排队中」「冷却中」两态**：已持锁时重复 `BeginAction` **一律拒绝**（不排队、不覆盖、不延长）；冷却"可用"是 `now >= CooldownEnd` 的**无副作用派生读数**，不需要态（`10-ARCH/13` 第 95 行分界）。✅已解除〔`ADR-0028`〕`OPEN-0237` 期间**首版根本没有冷却段**。
- **无「前摇」「判定」「后摇」三态**：三段拆分 ⛔`OPEN-0205`（需求层 `[待系统设计]`、以手感实装为前提）⇒ 本批**单段执行窗口**；将来拆段须加字段并**递增 `schema_version`**。
- **无「战斗中」态**：`TYP-COMBAT-STATE`（`61` 第 2.10 节，两成员）是 `API-INP-005` 的派生读数、**零落盘**，其进入/退出判据 ✅已解除〔`ADR-0028`〕`OPEN-0238` ⇒ 本机**不建第三态、不建 `SM-COMBAT-STATE`**。首版下界口径（持锁且属攻击类动作 ⇒ `IN_COMBAT`）只是**读数的一条充分条件**，不是本机的迁移。
- **站定不是态**：`StandStillSinceSimSeconds` 是**事实字段**（移动沿重写），"够不够阈值"每次现算；`API-INP-006` 的调用**不引起本机迁移**（第 2 节第 6 行）。

## 2. 迁移表

**通用列口径**：`触发` 只允许三类源——① `API-INP-001`/`002`/`006` 三个写入口 ② **T1 `JOB-ACTION-TICK`** 的到点回调（`10-ARCH/13` 第 3 节，本批新增） ③ 读档完成（`SEQ-SAVE-LOAD`）与 B13 `SEQ-EXTRACT` 的复位调用。`守卫` 必须是**可判定谓词**：写成"某字段等于哨兵值"或"某读数落入某行"，禁止"快打完了"这类不可判定条件（L3）。

| 现态 | 触发（`API-*`/回调/链步） | 守卫（必须可判定） | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| `IDLE` | `API-INP-001 BeginAction(Intent)` | `ActiveActionRowId` 为空 ∧ `Intent.ActionRowId` 是 `ACTION-EXEC-*` 已登记行 ∧ `API-CHR-006` 报体力非零且饥饿达标 ∧ 目标在射程（由动作的权威模块判定后传入意图） | 写 `ActiveActionRowId` + `ExecEndSimSeconds`（= now + 行时长，**一次写死、中途不改写、不接受任何比率项**）＋发 `EVT-INP-001` **恰一次**＋重建 next-due（不落盘） | `LOCKED` | ↑ `INT-ACTION-SPEED` · `需/13-combat 第 2.3.4 节`（攻击动作一律锁移动 `[已定]`） |
| `LOCKED` | `API-INP-001`（**重复调用**） | `ActiveActionRowId` 非空 | **零写入、零沿**；返回 `bAllowed = false` + `BlockReasonRowId`。**不排队、不覆盖、不延长** | `LOCKED`（**本态不变**） | ↑ `INT-ACTION-SPEED` · `ADR-S-0003` D-1 推论三（四家共用一个入口） |
| `LOCKED` | **T1 `JOB-ACTION-TICK`** → `API-INP-002 EndAction()` | `now ≥ ExecEndSimSeconds`（节拍本身即证；**只准由 T1 调**，不得由 T2 `JOB-EXPIRY-TICK` 调） | 清 `ActiveActionRowId`（置空）+ `ExecEndSimSeconds`（置哨兵）＋发 `EVT-INP-001` **恰一次**＋next-due 置哨兵 | `IDLE` | ↑ `ADR-S-0016` D-5 · `10-ARCH/13` 第 106 行 **T1** 预登记（本批兑现） |
| `LOCKED` | `API-INP-002 CancelAction(ReasonRowId)` | `ActiveActionRowId` 非空 ∧ `ReasonRowId` 是已登记行 | 同上清锁＋发沿，载荷额外带 `ReasonRowId`；**打断惩罚由动作的权威模块结算，门控不代扣**（不扣体力、不扣料、不退工时） | `IDLE` | ↑ `需/13-combat 第 2.3.1 节`（动作打断） |
| `IDLE` | `API-INP-002 EndAction`／`CancelAction` | `ActiveActionRowId` 为空 | **幂等短路**：零写入、零沿（空闲态是合法输入，不是错误） | `IDLE`（**本态不变**） | `30-CONTRACT/40` 第 2.1 节（幂等语义） |
| 任一态 | `API-INP-006 ReportMovement(bMoving, TargetCell)` | `bMoving` 与上次回报**不同**（相同则短路，不重写起点） | 移动 ⇒ `StandStillSinceSimSeconds` 置哨兵（重新起算）；停止 ⇒ 写当前绝对秒。**不执行移动、不写角色位置** | **本态不变**（站定不是本机的态轴） | ↑ `INT-STAND-STILL` · `需/13-combat 第 2.3.2 节`（边界 ⛔`OPEN-0024`，本批按"任何移动即破"的保守口径） |
| 任一态 | 读档完成（`SEQ-SAVE-LOAD`） | `ExecEndSimSeconds` 必为哨兵（存档时必为非战斗态，↑ `INT-SAVE` 硬规则①） | 从 `IDLE` 起；next-due 由事实字段**现算重建**；`CooldownEndByAction` 逐字恢复（✅已解除〔`ADR-0028`〕`OPEN-0237` 期间恒为空表） | `IDLE` | ↑ `ADR-S-0003` D-4 推论三 · `ADR-S-0013` D-9 |
| `LOCKED` | B13 `SEQ-EXTRACT` 的撤离复位（**本批只交入口、不写时序**） | 撤离完成 | **复用第 4 行**的 `CancelAction`，不另建一条迁移 | `IDLE` | ↑ `ADR-S-0003` D-4 推论二（清理归 B13） |
| ⛔ `LOCKED`／`IDLE` | `API-INP-001` 的**冷却准入项** | ✅已解除〔`ADR-0028`〕`OPEN-0237`：`ACTION-INTERVAL-*` **整组空列** ⇒ **本行守卫可写不可判** | 缺行即断言并报出 `OPEN-0237`、**不猜**；`CooldownEndByAction` **本批永不写入**，`TYP-ACTION-QUOTE.CooldownEndSimSeconds` 恒哨兵 + Development 断言 | —（本批无冷却段，不构成迁移） | ↑ `需/13-combat 第 2.3.4 节` 两条 `[已定]` 互斥 · `ADR-S-0016` D-1 |

## 3. 禁区（不允许的迁移及理由）

1. **禁止把态落盘**：`RUN-INP-ACTION-GATE` 出现 `ActionLockState`／`IsLocked`／`CombatState`／`bStandStillSatisfied`／`RemainingRatio`／`CooldownRemaining` 任一字段即违 `ADR-S-0013` D-9（判据 `GWT-INP-03`）。落盘的只有 `69` 第 2.2 节的五个事实字段 + `SchemaVersion`。
2. **禁止第二个写入口**：`RUN-INP-ACTION-GATE` 的赋值点必须只有 `API-INP-001`/`002`/`006`（`GWT-INP-01`）。**采集侧（`AnjiaoPresentation`）、`MOD-UI`、四家发起方（采集侧/ECO/BLD/FOOD）零写**；任何一家自建"是否可行动"布尔即违 `ARC-OWNERSHIP` D-5 与 `ADR-S-0003` D-1 推论三。
3. **禁止让执行窗口接受比率项或中途改写**：`ExecEndSimSeconds` 起锁时一次写死；加速类效果**只缩冷却、不缩执行**（↑ `需/13-combat:89`/`:90` `[已定]`）。注入任意 `RATIO` 贡献项后该字段一字不变（`GWT-INP-02`）。**打断时也不改写**——打断走 `CancelAction` 清锁，不是"缩短窗口"（对照 `44` 的建造降速路径：那是工时，不是动作窗口）。
4. **禁止用 T2 或 `EXP-*` 兑现解锁**：`JOB-EXPIRY-TICK` 是 1Hz，最坏**晚 1 秒**解锁，且违 `10-ARCH/13` 第 106 行的 **T1** 预登记；本批**零新 `EXP-*` 类别**、门控**零队列投递**（`GWT-INP-04`／`GWT-INP-M4`）。
5. **禁止用帧或 Actor Tick 驱动迁移**：`AActor::Tick()`／`UActorComponent::TickComponent()` 内不得承载本机节拍（`ARC-TICK` D-2）；只有第 2 节的三类源能触发。`AnjiaoSim` 内 grep `GetRealTimeSeconds|GetTimeSeconds` = 0（`ADR-S-0008` D-5）；**零倒计时字段**，一切时长是绝对模拟秒。
6. **禁止把站定或战斗态建成本机的态**：站定建态 ⇒ 要落"是否站定"位；战斗态建态 ⇒ 要落"是否在战斗"位，而 `SEC-INP` **不存战斗态标志**（存档时必为非战斗态）。二者一律是读数（`API-INP-004`/`005`）。
7. **禁止在本机掷骰、算 AC、算伤害、扣 HP、代扣体力**：门控只判"能不能／够不够"（`ADR-S-0003` D-3）。优劣势**只出理由**（`TYP-ADVANTAGE-SOURCE.STAND_SHORT`），双骰取低/取高唯一在 `API-CHT-DIE`（`INV-01`）；伤害唯一在 `API-CHT-DAMAGE`（`INV-02`）；扣体力归动作的权威模块调 `API-CHR-009`。
8. **禁止给 ⛔ 项猜值**：`OPEN-0237`（攻击间隔基准值与合成式）／`OPEN-0238`（战斗态进入退出判据、脱战延迟 N 秒）／`OPEN-0024`（站定成立边界）／`OPEN-0205`（三段拆分）／`OPEN-0016`/`OPEN-0008`（行值）——缺行即断言报号，**不得**按任何默认值继续跑（L3）。**特别禁止**把「单次战斗窗口约 10 min」（↑ `需/21-building:1648` 的**弹药消耗测算口径**）当战斗态判据。
9. **禁止排队、覆盖、延长**：已持锁时的第二次 `BeginAction` 一律拒绝（第 2 节第 2 行）。排队会让"玩家连点"变成不可预测的动作序列，覆盖会让四家发起方互相踩锁。
10. **禁止 UI 直接改锁或自判战斗态**：`MOD-UI` 纯只读（`ADR-S-0003` D-2 四条禁止）；存档按钮亮不亮**只**取决于 `API-SAV-007 CanSaveNow()` 的返回，**不得**自造脱战计时器或按"最近 N 秒没攻击"猜非战斗态。
11. **禁止逐帧发沿**：只发**跨态沿**（`IDLE`↔`LOCKED`），态未变则不发；快进批量补算时**一帧内至多一次解锁沿**（`ADR-S-0016` D-5 推论三）。订阅方禁止轮询 `API-INP-003` 做沿检测（同 `ARC-TICK` GWT-TICK-03 同类违例）。
12. **禁止把键位映射塞进本机支撑的存储面**：`RUN-SETTINGS` 是独立文件、不进迁移链（`ADR-S-0003` D-5）；`SEC-INP` **只承载 `RUN-INP-ACTION-GATE`**。

## 4. 存档面

- 本机**零持久化字段**（态、剩余比例、站定是否达标、战斗态都不落盘）。读档后首次查 `API-INP-003 GetActionLockReadout` 即得正确态——这是派生态机换来的"读档即自洽"，也是"改行值不迁存档"的直接收益。
- 支撑本机迁移的存储全在 `60-DATA-MODEL/69-structs-progression-input.md` 第 2.2 节：`ActiveActionRowId`、`ExecEndSimSeconds`、`StandStillSinceSimSeconds`、`CooldownEndByAction`（✅已解除〔`ADR-0028`〕`OPEN-0237` 期间恒空表）、`ReactionCooldownEndSimSeconds`。**无发号器**（World 级单例、动作以行 ID 寻址）。
- 面归属：`SEC-INP` #17（**一面一节点**，writer `MOD-INP` 门控侧），自 `schema_version = 4` 起存在（B10，与 `SEC-CLS` #16 **共用一次递增**）；v3 槽经 `Migrate_v3_to_v4` **补空集** ⇒ 读回一个**空闲、无冷却、站定起点为哨兵**的门控，这是正确结果，**不得**从 `DT_ActionCfg` 反推任何进行中动作（`ADR-S-0013` D-4）。
- 时刻一律是**绝对模拟秒**（↑ `INT-SAVE`、`INV-07`）：读档后按 `SimSeconds` 自然补算，**不需要**"重算剩余"字段。`ExecEndSimSeconds` 存档时**必为哨兵**（战斗中禁止存档，↑ `需/11-world 第 6.2.2 节` 硬规则①）；冷却截止时刻则**跨战斗存活**、必须落盘（✅已解除〔`ADR-0028`〕`OPEN-0237` 裁决后才写入）。
- ⛔ 未定：`ACTION-EXEC-*`／`STAND-*`／`ACTION-RELOAD-*` 行值（`OPEN-0008`/`OPEN-0016`，缺行即断言）；攻击间隔基准值与合成式（`OPEN-0237`，**冷却段整段不实现**）；战斗态进入/退出判据（`OPEN-0238`，**不影响本机任何守卫**——本机只两态）；站定成立边界（`OPEN-0024`，本机按保守口径）；三段拆分（`OPEN-0205`，加字段须递增版本）；换装动作的起锁顺序（归 **B14** 换装链，`20-MODULE/33` 第 8.1 节，**无号**）。