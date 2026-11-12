# ADR-S-0003 · UI 与输入的模块边界：输入一分为二（采集在表现层／门控在模拟层）· UI 纯只读 · 门控只判"能不能"不判"打没打中" · 一份门控跨地牢 · 设置面归 B14 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0003" kind="adr" status="已接受" max_lines="200"
  upstream="INT-ACTION-SPEED INT-STAND-STILL INT-SAVE ADR-S-0002 ADR-S-0008 ADR-S-0013 可运行必需"
  req_src="需/10-CORE/13-combat.md 第 2.3.1 节 第 2.3.2 节 第 2.3.4 节 需/40-INTERFACE.md INT-ACTION-SPEED INT-STAND-STILL 需/10-CORE/11-world.md 第 6.2.1 节（需求层无 UI／输入系统稿）"
  provides="ADR-S-0003"
  consumes="MOD-INP MOD-UI MOD-CHT MOD-CHR MOD-SAV"
  load_with="00-ENTRY 01-MODULE-MAP 10-ARCH/11-process-topology.md 10-ARCH/12-runtime-objects.md 10-ARCH/13-tick-scheduling.md 20-MODULE/32-ui.md 20-MODULE/33-input.md 30-CONTRACT/40-input-action.md 40-STATE/43-action-lock.md 95-DECISION/51-ADR/ADR-S-0002-ue-project-topology.md"
  blocks="OPEN-0016 OPEN-0024"
-->

**状态**：已接受（用户 2026-11-12「开 B10」＋「行数预算按你的建议增加／归属问题按你的建议处理／其余的全按你的建议执行清单」＝授权按本层推荐推进；本 ADR 只定"UI 与输入的工程边界"，**不新增也不改动任何需求层数值、不新增任何 `INT-*`**） ｜ **日期**：2026-11-12 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

`MOD-UI` 与 `MOD-INP` 是全库唯一两个**需求层无系统稿**的模块（`01-MODULE-MAP` 第 29/30 行标 `↑可运行必需`，L2 例外档）。`ADR-S-0001` 第 39 行与 `05-HANDOFF` 第 24 行都把本 ADR 定为二者的**开工前提**，`20-MODULE/32` 的 `blocks` 一直挂着它。B10 要交战斗环（动作锁定 + 站定判定 + 命中流程），必须先有输入侧的归属，否则 `33-input`／`40-STATE/43`／`50-SEQ/54` 三份文件会各选一套宿主。

不先定边界就会撞上两条**已被前批锁死**的硬规则：① `ARC-TOPOLOGY` **B-2**（`10-ARCH/11` 第 26 行）——`AnjiaoSim` 的 `PublicDependencyModuleNames` **不含 `EnhancedInput`**，故"读按键"这件事物理上不可能待在模拟层；② **B-1**（同文件第 25 行）——跨模块签名只准声明在 `AnjiaoCore`、实现只准在 `AnjiaoSim`，故"动作能不能开始"这条被 `MOD-CHT`／`MOD-ECO`／`MOD-BLD`／`MOD-FOOD` 四家调用的判定，实现又必须在模拟层。两条规则夹出的唯一解就是**把 `MOD-INP` 一分为二**。

另有四处需求层事实必须先摆出来：① ↑ `INT-ACTION-SPEED`（`需/40-INTERFACE.md` 第 123–128 行）`[已定 · 初值待校准]`，定义是"攻击/施法/采集/建造等动作的实时时长与动作锁定规则（**本作无回合**）"，待定项是"建议初值需手感实测 → `OPEN-0016`"；② ↑ `INT-STAND-STILL`（同文件第 130–133 行）`[已定 · 细则待定]`，"攻击全程不可移动；站定不足阈值远程攻击强制劣势，满阈值取消"——**阈值本身 `[已定]`，判定边界 ⛔`OPEN-0024`**；③ ↑ `需/13-combat 第 2.3.4 节`「基础攻击动作执行时间约为 2 秒，冷却时间独立计算」与「加速类效果只缩减冷却、动作执行速度不缩短」两条 `[已定]`，与同节乘法式在"攻击间隔 = 执行 + 冷却"的加式读法下**互斥**（会算出负冷却）⇒ 已按 L4 登记 ✅已解除〔`ADR-0028`〕`OPEN-0237`，本 ADR **不代择读法**；④ 「战斗中／非战斗状态」被 5 份需求层文档六处规则消费（存档闸门／换装门控／重甲持续战斗 90 秒／工具兼武器耐久轴／回气次数／逃逸脱战）却**全库无进入退出判据**、`40-INTERFACE` 无 `INT-COMBAT-STATE`（违需求层 R6）⇒ ✅已解除〔`ADR-0028`〕`OPEN-0238`，本 ADR **不代择锚点、不代填脱战延迟**，且禁止 UI 侧代偿（D-2 推论四）。

## 结论（定案）

### D-1 · `MOD-INP` 一分为二：**采集侧在 `AnjiaoPresentation`（零 `API-*`）／门控侧在 `AnjiaoSim`（全部 `API-INP-*`）**

- **决定**：`MOD-INP` 是**一个逻辑模块、两个物理宿主**。
  - **采集侧**（`AnjiaoPresentation`）：Enhanced Input 的 `UInputAction`／`UInputMappingContext` 绑定、按键与手柄轴值的读取、把玩家意图翻译成 `TYP-ACTION-INTENT`（`69` 分册）后**调一次** `API-INP-001 BeginAction`。它**不持任何 `RUN-*`、不判任何规则、不做任何时长计算**，载荷里**零秒数字段**（意图只带"要做哪件事 + 目标是谁"，时长一律由门控查表）。**采集侧零 `API-*`**——它不是被调方，只是调用方。
  - **门控侧**（`AnjiaoSim`）：`UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`（**要承载 T1 节拍 ⇒ 必须是可 Tick 的 World 级宿主**，`ARC-TICK` D-2 只允许 `UGameInstanceSubsystem` 与 `UTickableWorldSubsystem` 两种；`10-ARCH/12` 第 20 行同口径），持 `SM-ACTION-LOCK`（`40-STATE/43`）与 `RUN-INP-ACTION-GATE`（`69`），`API-INP-001`~`006` 的实现**全部在此**。签名声明在 `AnjiaoCore`（B-1）。
- **推论一 · B-2 原样不动**：本 ADR **不修改** `10-ARCH/11` 第 26 行的判据一个字。`AnjiaoSim` 依旧不含 `EnhancedInput`；采集侧待在不依赖 `AnjiaoSim` 的 `AnjiaoPresentation`，经 `AnjiaoCore` 的签名反向调进来，依赖方向合法。
- **推论二 · 三条 grep 判据**（交实装转自动化测试）：① `AnjiaoSim` 内 grep `EnhancedInput|UInputAction|UInputMappingContext` = **0**；② `AnjiaoPresentation` 内 grep `RUN-INP-ACTION-GATE` 的**写**操作 = **0**（只准经 `API-INP-*`）；③ 全工程 `API-INP-*` 的**实现体**只出现在 `AnjiaoSim`（B-1）。
- **推论三 · 采集/建造/进食/制作共用同一条门控**：`MOD-ECO`（采集与尸体处理）、`MOD-BLD`（建造）、`MOD-FOOD`（制作与进食）都**只发起、不持锁**——B9 交下的第②条规则（"`MOD-ECO` 只发起动作，动作锁定归 B10"）在此兑现为**四家共用一个 `BeginAction`**，任何一家不得自建"是否可行动"布尔（否决项 F）。
- **复判触发 1**：若日后要做手柄键位重映射或分屏多玩家，**只改采集侧**（`AnjiaoPresentation`）与 `RUN-SETTINGS`（D-5），门控侧签名与 `RUN-INP-ACTION-GATE` 字段**一字不动**。

### D-2 · `MOD-UI` **纯只读**：零 `RUN-*` 写、零写入口、零模拟对象创建、零战斗态自判

- **决定**：`MOD-UI` 只做两件事——订阅各模块 `EVT-*` 渲染、调各模块 `API-*` 的**只读读数**。它**不得**：① 写任何 `RUN-*` 字段；② 提供任何写入口（`API-UI-*` 里不准出现改状态的函数）；③ 创建任何模拟对象（`SpawnActor` 一律不在 UI）；④ **自己判断战斗态**（"能不能存档"必须问 `API-INP-005`，见 `ADR-S-0016` D-2）。
- **推论一 · 本批不写实 `MOD-UI`**：`20-MODULE/32` 保持 `[未开工]`（整卡归 **B14**），本批**只解除它的 `blocks="ADR-S-0003"`**（前提已满足），**不填它任何一节正文**。
- **推论二 · B14 须收窄 provides**：`01-MODULE-MAP` 第 29 行现列 `API-UI-*`，按本 D-2 应在 B14 收窄为 **`EVT-UI-*`**（UI 只发"玩家点了哪个按钮"这类**意图事件**，不发状态变更）。本批**只登记该要求、不预改 B14 的卡**（同 `ADR-S-0015` 影响面手法）。
- **推论三 · 玩家操作一律经意图回到模拟层**：UI 上的"攻击/采集/存档"按钮 → `EVT-UI-*` 或直接调 `API-INP-001`／`API-SAV-001`，**不存在"UI 直接改锁"这条路径**（否决项 D）。
- **推论四 · 判据缺口不得由 UI 代偿**：战斗态的**进入/退出判据** ✅已解除〔`ADR-0028`〕`OPEN-0238`（需求层 R6 违例：5 份文档六处消费却无定义体）⇒ `API-INP-005` **整条**停 `[设计中]`、首版只交下界口径（`ADR-S-0016` D-2 推论四）。**UI 侧同样不得**自造"脱战计时器"、不得按"最近 N 秒没攻击"猜非战斗态来点亮存档按钮——那是把规则缺口搬进表现层（违 L1／L3）；按钮亮不亮**只**取决于 `API-SAV-007 CanSaveNow()` 的返回。
- **复判触发 2**：B14 开工 ⇒ 按推论二收窄 provides，并把 `RUN-SETTINGS` 字段写实（D-5）；本 ADR 的 D-2 四条禁止**不放宽**。

### D-3 · 门控只判"**能不能／够不够**"，命中与伤害归 B4：门控**零随机、零 HP 写**

- **决定**：门控的职责边界是**动作的准入与时序**——现在能不能开始这个动作（锁没锁、冷却到没到、体力够不够、目标在不在射程）、执行窗口什么时候结束、站定够不够阈值。它**不判**命中骰、不判 AC、不算伤害、不扣 HP。命中流程的权威仍是 `API-CHT-006 ResolveAttack` 与 `API-CHT-DAMAGE`（`30-CONTRACT/33`，B4 已交；`INV-02` 伤害唯一管线）。
- **推论一 · 优劣势的"为何成立"归门控、"怎么掷"归骰子**：站定不足阈值 ⇒ 远程攻击强制劣势（↑ `INT-STAND-STILL` `[已定]`），这条**理由的产生**在门控（`API-INP-004` 出 `TYP-ADVANTAGE-SOURCE.STAND_SHORT`，`61-enums` 第 168–172 行 B4 已建该成员）；**双骰取低/取高的实现仍唯一在 `API-CHT-DIE`**（`INV-01`）。门控把理由作为 `TYP-ATTACK-INTENT` 的一个输入位交给 `API-CHT-006`，**自己不掷任何骰**。
- **推论二 · 判定边界 ⛔`OPEN-0024`**：`API-CHT-006` 的优劣势输入位取值域需求层未定 ⇒ 门控**只交"站定不足"这一条已定理由**，其余来源（掩体、法术、体力归零）按 `61` 已有成员**留接缝不新造**；`API-CHT-006` 整条仍停 `[设计中]`（B4 原状，本批不降也不升）。
- **推论三 · 门控零随机零 HP 写**：`AnjiaoSim` 的门控实现内 grep `API-CHT-DIE` = **0**、grep `ApplyHpDelta` = **0**。体力**够不够**是读 `API-CHR-*` 的读数，**扣体力**由动作的权威模块调 `API-CHR-009 SpendVigor`（B9 `API-ECO-GATHER` 已如此），门控不代扣。
- **复判触发 3**：⛔`OPEN-0024` 关闭 ⇒ 只补优劣势来源的取值域与 `API-CHT-006` 的输入位，`API-INP-004` 签名不变。

### D-4 · 装配与生命周期：采集组件挂 `AnjiaoGame` 装配根、门控**全工程只有一份**、地牢不另起一份

- **决定**：采集侧组件由 **`AnjiaoGame`**（装配根，`01-MODULE-MAP` 第 33 行"只做装配，不写业务规则"）挂到玩家 Pawn 上；门控侧 `UAnjiaoActionGateSubsystem` 是 **World 级** Subsystem，**不新增 GameInstance 级白名单项**（`ARC-OWNERSHIP` D-2 白名单保持原样）。
- **推论一 · 地牢是同一 World 的流送关卡**：↑ `ARC-TOPOLOGY` D-4（`10-ARCH/11` 第 41 行，主世界 `M_Principal` 持久关卡 + 地牢 `ULevelStreamingDynamic`）⇒ 进地牢**不换 World**，门控**只有一份、不重建、不清零**。跨 World 才需要 GameInstance 层，本模块不需要。
- **推论二 · 撤离时的清理归 B13**：`SEQ-EXTRACT`（`50-SEQ/56`，B13）负责撤离后把门控复位（取消进行中动作、清战斗态）。本批**只交 `API-INP-002 CancelAction` 这个入口**，不写撤离时序（否决项：本批顺手做 B13）。
- **推论三 · 读档后无进行中动作**：`RUN-INP-ACTION-GATE` 的执行窗口字段在存档时必为空（战斗中禁止存档，`ADR-S-0016` D-2/D-6），冷却截止时刻则**跨战斗存活**、必须落盘。读档后 `SM-ACTION-LOCK` 一律从**空闲态**起（`40-STATE/43` 第 1 节）。
- **复判触发 4**：若 `ARC-TOPOLOGY` D-4 翻案（地牢改成独立 World）⇒ 门控须升到 GameInstance 层并进白名单，**另立 `ADR-S-*`**，本 D-4 作废留痕。

### D-5 · 设置面 `RUN-SETTINGS` 归 **B14**、独立文件不进迁移链、本批**零字段**；按键重映射**不进** `RUN-INP-ACTION-GATE`

- **决定**：沿用 `ARC-SAVEPIPELINE` D-4（`10-ARCH/15` 第 45 行）与 `ADR-S-0013` 第 63 行——音量／按键／UI 偏好在**独立文件** `RUN-SETTINGS`，自带独立小版本号，**不参与迁移链**（↑ `需/11-world 第 6.2.1 节`「与游戏进度分离，可跨存档共用」）。字段由 **B14**（`MOD-UI`）定，本批**一个字段都不加**。
- **推论一 · 两类数据不得混面**：`RUN-INP-ACTION-GATE` 存的是**这一局的进度事实**（执行窗口截止、站定起点、逐动作冷却截止、反应冷却截止），随进度槽走迁移链；键位映射是**机器本地偏好**，随 `RUN-SETTINGS` 走。把键位塞进进度槽会让"换机器/重建设置"污染进度（`50-SEQ/51` 第 84 行"设置不是进度，可重建"）。
- **推论二 · 本批与 `SEC-INP` 的关系**：`ADR-S-0016` D-6 新增的存档面 `SEC-INP` **只承载 `RUN-INP-ACTION-GATE`**，与 `RUN-SETTINGS` 无关；后者在 `10-ARCH/15` 第 156 行的待交行**保持不动**（仍归 B14）。
- **复判触发 5**：B14 开工 ⇒ 只填 `RUN-SETTINGS` 字段与其独立小版本号，`SEC-INP` 与迁移链**零改动**。

## 备选与否决

| 备选 | 否决理由 |
|---|---|
| **A** · 把 `EnhancedInput` 加进 `AnjiaoSim` 的依赖，输入与门控同层 | 直接违 `ARC-TOPOLOGY` **B-2**（`10-ARCH/11` 第 26 行判据），且让模拟层知道"玩家按了哪个键"⇒ 快进等价（`GWT-TICK-04`）与确定性回放全部失效，返工面 = 全部模块 |
| **B** · 动作锁定与站定判定放在表现层（`AnjiaoPresentation`） | 锁是**规则**不是表现：`MOD-ECO`／`MOD-BLD`／`MOD-FOOD` 三家在模拟层发起动作时要问"能不能"，跨层反向调用违 B-1；且表现层可被裁剪（Shipping 无 UI 的自动化测试跑不了规则），`40-STATE/43` 会变成不可测节点 |
| **C** · 让 `MOD-UI` 自己判"是否在战斗中"来决定存档按钮亮不亮 | 造第二真源（L1）：战斗态的唯一来源是 `API-INP-005`（`ADR-S-0016` D-2），UI 自判会与 `API-SAV-007 CanSaveNow()` 的闸门结论不一致，出现"按钮亮着但存不了"或反之 |
| **D** · UI 直接改 `RUN-INP-ACTION-GATE`（点按钮即解锁） | 违 writer 唯一（`ARC-OWNERSHIP` D-5）：该节点唯一 writer = `MOD-INP` 门控侧；UI 直改等于绕过 `SM-ACTION-LOCK` 的迁移表，`40-STATE/43` 第 3 节禁区形同虚设 |
| **E** · 本批一并写实 `MOD-UI` 整卡（顺手把 B14 做掉） | 超出用户指派的 B10 范围（`04-BACKLOG` 第 34 行），且 UI 的具体控件与布局需求层无稿、需 B14 自己的 `↑可运行必需` 论证；本批只解除 `blocks`、不填正文（D-2 推论一） |
| **F** · 各模块自持一个"是否可行动"布尔（`MOD-ECO` 一个、`MOD-BLD` 一个） | 同一次采集与同一次建造会各判一套，出现"生态说能采、建造说不能建"的互斥态；且布尔是**派生量落盘**，违 `ADR-S-0008` D-5。正解 = 四家共用 `API-INP-001`／`API-INP-003`（D-1 推论三） |

## 影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `20-MODULE/33-input.md`（`MOD-INP`） | 本批**门控半边**写实：第 4 节两个宿主、第 5 节 `RUN-INP-ACTION-GATE`、第 6 节 `JOB-ACTION-TICK`；整卡 `[设计中]`（采集侧归 B14） | `01-MODULE-MAP` 第 30 行宿主列、`02-CONTRACT-REGISTRY` |
| `20-MODULE/32-ui.md`（`MOD-UI`） | **只解除 `blocks="ADR-S-0003"`**，状态保持 `[未开工]`、正文一节不填 | `01-MODULE-MAP` 第 29 行状态列、`04-BACKLOG` B14 行 |
| `01-MODULE-MAP.md` | 第 30 行 `MOD-INP` 宿主由"`AnjiaoPresentation` · Enhanced Input"改为"**采集 `AnjiaoPresentation`／门控 `AnjiaoSim`**"；第 29/30 行状态列去掉"需 `ADR-S-0003`"；第 12 行标题计数 **13 → 14**（表内实为 14 行，第 14 行"前 11 + 后 3"亦为 14） | `00-ENTRY`、`03-TRACEABILITY`（脚本重生成） |
| `10-ARCH/11-process-topology.md` | **B-1／B-2 一字不改**（D-1 推论一）；只在 D-2 表下补一句"输入采集侧属 `AnjiaoPresentation`、门控侧属 `AnjiaoSim`"的落点说明 | `GWT-TOPO-02` 判据不变 |
| `30-CONTRACT/40-input-action.md` | **本批新建**：`API-INP-001`~`006` + `EVT-INP-001`/`002` 的唯一落点 | 号段 `API-INP-001~099`／`EVT-INP-001~099` 由 B10 自己声明（L10） |
| `40-STATE/43-action-lock.md` | 本批转正：`SM-ACTION-LOCK` 的迁移表与禁区；**零持久化字段**（状态是派生读数） | `61-enums` 第 2.10 节 `TYP-ACTION-LOCK-STATE` |
| `10-ARCH/15-save-pipeline.md` | `RUN-SETTINGS` 待交行（第 156 行）**保持不动**（仍 B14）；新增面 `SEC-INP` 只承载 `RUN-INP-ACTION-GATE`（`ADR-S-0016` D-6） | `50-SEQ/51` 第 34/84 行口径不变 |
| `95-DECISION/97-OPEN-S.md` | 第 63 行 `ADR-S-0003` 由 `未立` → **`已接受`**、批次列 B14 → **B10（B14 前提已解除）** | `05-HANDOFF` 第 24 行"尚未写"表述同批改 |
| 需求层 | **正文零改动**。⛔`OPEN-0016`（动作时长初值）／⛔`OPEN-0024`（优劣势判定边界）／✅已解除〔`ADR-0028`〕`OPEN-0237`（攻击间隔基准值与合成式）／✅已解除〔`ADR-0028`〕`OPEN-0238`（战斗态进入退出判据）四项按 L4 已在 `52-OPEN` 登记，本 ADR **不代填任何值、不代择任何读法或锚点** | 回执第三份 |

## 复判触发

1. B14 开工 ⇒ 收窄 `MOD-UI` 的 provides 为 `EVT-UI-*`、写实 `RUN-SETTINGS`；D-2 四条禁止不放宽（D-2／D-5）。
2. 要做手柄键位重映射或分屏多玩家 ⇒ 只改采集侧与 `RUN-SETTINGS`，门控签名与字段不动（D-1 复判触发 1）。
3. 需求层补出 UI／输入系统稿 ⇒ 本 ADR 的 `↑可运行必需` 例外档撤销、改为 `↑ INT-*`，**另立 `ADR-S-*` 留痕**，D-1~D-3 的工程边界不因此改变。
4. ⛔`OPEN-0024` 关闭 ⇒ 只补优劣势来源取值域，`API-INP-004` 签名不变（D-3）。
5. ⛔`OPEN-0016`／✅已解除〔`ADR-0028`〕`OPEN-0237` 关闭 ⇒ 只填 `DT_ActionCfg` 的 `ACTION-EXEC-*`／`ACTION-INTERVAL-*` 行值，`API-INP-001` 签名与调用方一字不动（`ADR-S-0016` D-1）；✅已解除〔`ADR-0028`〕`OPEN-0238` 关闭 ⇒ 只填 `COMBAT-*` 行值 + `API-INP-005` 内部判据，D-2 四条禁止与推论四**不放宽**（`ADR-S-0016` D-2）。
6. `ARC-TOPOLOGY` D-4 翻案（地牢改独立 World）⇒ 门控升 GameInstance 层并进白名单，另立 `ADR-S-*`，本 D-4 作废留痕。