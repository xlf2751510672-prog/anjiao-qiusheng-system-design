# 模块卡：输入采集与动作门控（一个逻辑模块 · 两个物理宿主） ｜ `MOD-INP`

<!--HEAD id="MOD-INP" kind="module" status="契约已定" max_lines="300"
  upstream="INT-ACTION-SPEED INT-STAND-STILL INT-SAVE INT-COMBAT-STATE INT-DIE-ROLL INT-DURA-MODEL FORM-STACK-01 INV-01 INV-02 INV-07 ADR-S-0003 ADR-S-0016 ADR-S-0021 可运行必需"
  req_src="需/40-INTERFACE.md INT-ACTION-SPEED INT-STAND-STILL INT-COMBAT-STATE 需/10-CORE/13-combat.md 第 2.3.1 节 第 2.3.2 节 第 2.3.3 节 第 2.3.4 节 第 2.3.9 节 需/10-CORE/11-world.md 第 6.2.1 节 第 6.2.2 节 第 6.2.3 节 需/20-SYSTEM/24-equip-item.md 第 5.2 节 需/30-DATA/36b-weapons.md 第 5.2 节（需求层无 UI／输入系统稿）"
  provides="API-INP-001 API-INP-002 API-INP-003 API-INP-004 API-INP-005 API-INP-006 API-INP-007 EVT-INP-001 EVT-INP-002 RUN-INP-ACTION-GATE TYP-COMBAT-STATE TYP-ACTION-LOCK-STATE"
  consumes="MOD-CHR MOD-WRL MOD-SAV MOD-UI MOD-ECO MOD-BLD MOD-FOOD MOD-ITEM API-CHR-006 API-ITEM-012 API-WRL-001 JOB-ACTION-TICK INT-ACTION-SPEED INT-STAND-STILL INT-SAVE INT-COMBAT-STATE INT-DURA-MODEL FORM-STACK-01"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/40-input-action.md 30-CONTRACT/41-ui-intent.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 95-DECISION/51-ADR/ADR-S-0021-ui-input-collector.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/73-structs-ui-settings.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 40-STATE/43-action-lock.md 50-SEQ/54-attack-resolve.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/34-container-item.md 10-ARCH/11-process-topology.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0024 OPEN-0205 OPEN-0248"
-->

> 一句话身份：**全工程唯一的"现在能不能开始这个动作、执行窗口什么时候结束、站定够不够、是不是在战斗中"四问的权威**——别的模块决定"这一采/这一建/这一刀该扣多少料多少体力、命中怎么掷、伤害怎么算"，只有本模块决定"准入与时序"。
> 状态：`[契约已定]`（2026-11-13 · B14 整卡转正）。**门控半边 B10 已交、采集侧半边本批写实**（Enhanced Input 绑定、键位与轴值读取、IMC 上下文切换，`ADR-S-0003` D-1／`ADR-S-0021` D-3）⇒ 整卡转正（原"采集侧归 B14、整卡 `[设计中]`"留痕不删，R10）。⚠ **准入范围（三种接缝粒度并存）**：① **条目级**——`API-INP-001` 的「**冷却截止时刻**」**一项** ✅已解除〔`ADR-0028`〕`OPEN-0237`（需求库第二十七批已裁：间隔=冷却、执行独立、乘法式成立），**写入实现归后续批次**，本批 `CooldownEndByAction` 仍不写入；② **战斗态完整判据本批写实**——`API-INP-005 GetCombatStateReadout()` 按 ✅已解除〔`ADR-0028`〕`OPEN-0238`（`INT-COMBAT-STATE` `[已定]`）交**三锚点进入 + 最后锚点后 5 秒脱战**（值走 `COMBAT-*` 行），新增 `API-INP-007 ReportCombatAnchor` 直调入口（门控零订阅不放宽）；③ **输入位取值域**——`API-INP-004` 只交「站定不足」这一条已定理由，其余优劣势来源 ⛔`OPEN-0024` 留接缝。其余 `API-INP-*` + 两条 `EVT-INP-*` 可交 Windows 实装。
> 契约正文一律在 `30-CONTRACT/40`（**号段 `API-INP-001~099`／`EVT-INP-001~099` 由 B10 自己声明**，L10），本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0003`（D-1 一分为二／D-2 UI 纯只读／D-3 门控只判"能不能"／D-4 装配与生命周期／D-5 设置面归 B14）、`ADR-S-0016`（D-1 两个互不合成的绝对时刻／D-2 战斗态单点／D-5 T1 `JOB-ACTION-TICK`／D-6 `SEC-INP` 面）与 `ADR-S-0021`（D-3 采集/移动组件／D-4 战斗态完整判据与 `SEC-INP` 7→8／D-5 换装链），字段名在 `69-structs-progression-input` 第 2.2 节，枚举成员在 `61-enums` 第 2.10 节，态与守卫在 `40-STATE/43`，步序在 `50-SEQ/54`。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **动作准入与执行窗口的唯一 writer**（`API-INP-001`/`002`）：写 `ActiveActionRowId` + `ExecEndSimSeconds`（= 起锁时刻 + `ACTION-EXEC-*` 行时长，**一次写死、中途不改写**）；**执行时长恒定、不接受任何比率项**（加速只缩冷却，↑ `需/13-combat:89`/`:90` `[已定]`）—— ↑ `INT-ACTION-SPEED`。
2. **四家共用的同一条门控**：采集侧（本模块自己）／`MOD-ECO`（采集与尸体处理）／`MOD-BLD`（建造）／`MOD-FOOD`（制作与进食）**只发起、不持锁**；B9 交下的第②条规则（"`MOD-ECO` 只发起动作，动作锁定归 B10"）在此兑现 —— ↑ `ADR-S-0003` D-1 推论三。
3. **站定起点的事实与"够不够"的派生**（`API-INP-004`/`006`）：任何移动即把 `StandStillSinceSimSeconds` 重写为哨兵；「够不够阈值」现算；不足且属远程攻击 ⇒ 输出 **`TYP-ADVANTAGE-SOURCE.STAND_SHORT`** 一条理由（**只出理由、不掷骰**）—— ↑ `INT-STAND-STILL`、↑ `需/13-combat 第 2.3.2 节`。
4. **战斗态的唯一出口**（`API-INP-005`）：`TYP-COMBAT-STATE` 由门控**派生、零落盘**，是 **`API-SAV-007 CanSaveNow()` 的唯一来源**（↑ `INT-SAVE` 硬规则①「战斗中禁止存档」自此有唯一实现方）；**判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`** ⇒ 首版只交下界口径 —— ↑ `需/11-world 第 6.2.2 节`。
5. **执行窗口到点解锁的 T1 节拍**（`JOB-ACTION-TICK`）：兑现 `10-ARCH/13` 第 106 行的 **T1／World 级**预登记；到点解锁 + 发 `EVT-INP-001` **恰一次**；**不投 `RUN-EXPIRY-QUEUE`、零新 `EXP-*`** —— ↑ `ADR-S-0016` D-5。
6. **两条沿的唯一发布点**（`EVT-INP-001`/`002`）：载荷只带**身份 + 态 + 绝对模拟秒 + 理由行 ID**，不带判定过程、不带派生剩余量 —— ↑ `INT-ACTION-SPEED`、↑ `INT-SAVE`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| **读按键／手柄轴值、键位绑定、IMC 上下文** | **采集侧**（`AnjiaoPresentation`，**B14**） | `AnjiaoSim` 内出现 `EnhancedInput`/`UInputAction`/`UInputMappingContext`（`ARC-TOPOLOGY` **B-2**） |
| **键位重映射与音量／UI 偏好**（`RUN-SETTINGS`） | **B14**（独立文件、自带小版本号、**不进迁移链**，`ADR-S-0003` D-5） | 把键位映射塞进 `RUN-INP-ACTION-GATE` 或 `SEC-INP` |
| 命中骰、AC、优劣势的**双骰取低/取高**、伤害、HP 加减 | `MOD-CHT`（B4，`API-CHT-006`/`API-CHT-DIE`/`API-CHT-DAMAGE`/`API-CHT-005`） | 门控内 grep `API-CHT-DIE`/`ApplyHpDelta`/`FMath::Rand` 命中 ≠ 0（`INV-01`/`INV-02`） |
| **扣体力／扣饥饿** | 动作的**权威模块**调 `API-CHR-009`/`008`（B9 `API-ECO-GATHER` 已如此） | 门控代扣（它只读"够不够"） |
| **叠加求值**（池内取高／池间相加／比率相乘） | `MOD-CHT`（`API-CHT-003`，`FORM-STACK-01`） | 门控自实现一套比率合成 |
| **最终攻击间隔**（执行 + 冷却的合成式） | ✅已解除〔`ADR-0028`〕`OPEN-0237`（需求层两条 `[已定]` 互斥，未裁） | 门控填 `ACTION-INTERVAL-*` 任一行、写 `CooldownEndByAction`、给出一个合成式 |
| **战斗态进入/退出判据**（脱战延迟 N 秒、受击锚点、索敌锚点） | ✅已解除〔`ADR-0028`〕`OPEN-0238`（需求层 R6 违例，L4 已回流） | 门控自定 N 秒、建脱战计时字段、把「单次战斗窗口约 10 min」（↑ `需/21-building:1648` 的**弹药测算口径**）当判据 |
| **执行窗口三段拆分**（前摇/判定/后摇） | ⛔`OPEN-0205`（需求层 `[待系统设计]`，以手感实装为前提） | 门控建三段字段（加字段须递增 `schema_version`） |
| **移动本体与角色位置** | `MOD-WRL`／B14 角色移动组件 | 门控执行移动、写位置（它只接 `ReportMovement` 的事实通知） |
| **UI 控件、进度条、按钮置灰、存档按钮亮不亮** | `MOD-UI`（**B14**，纯只读，`ADR-S-0003` D-2） | 门控持控件；或 UI 自造脱战计时器／直接改锁 |
| **撤离后的门控复位** | **B13** `SEQ-EXTRACT`（`50-SEQ/56`） | 本批写撤离清理时序（本批只交 `API-INP-002 CancelAction` 这个入口） |
| **投射物消耗沿／声响沿** | `MOD-ITEM`（`API-ITEM-017` → `EVT-ITEM-005`，B5；`MOD-ECO` 已订阅，B9） | 门控或命中流程新造第二条消耗/声响事件 |
| `SpawnActor`／`DestroyActor`、行值落地、写盘与迁移 | 表现层各类型权威（`ADR-S-0016` D-3）／内容批次（⛔`OPEN-0008`）／`MOD-SAV`（B7） | `AnjiaoSim` 内 grep `SpawnActor` ≠ 0；正文或实现里出现裸秒数 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-INP-001` | `BeginAction(Intent)`：准入 + 写执行窗口（**冷却截止一项 ✅已解除〔`ADR-0028`〕`OPEN-0237`**） | ↑ `INT-ACTION-SPEED` | `30-CONTRACT/40` 第 2.1 节 |
| `API-INP-002` | `EndAction`（只由 T1 到点调）｜`CancelAction(ReasonRowId)`：清锁 + 发沿，**幂等** | ↑ `需/13-combat 第 2.3.1 节` | 同上 |
| `API-INP-003` | `GetActionLockReadout`：态与剩余比例**现算**（千分比定点），零写入 | ↑ `INT-ACTION-SPEED` | 同上（第 2.2 节） |
| `API-INP-004` | `GetStandStillReadout`｜`CollectAdvantageSources`：站定读数 + **只出"站定不足"一条理由** | ↑ `INT-STAND-STILL` | 同上（边界 ⛔`OPEN-0024`） |
| `API-INP-006` | `ReportMovement(bMoving, TargetCell)`：移动沿 → 重写站定起点，**不执行移动** | ↑ `INT-STAND-STILL` | 同上 |
| `API-INP-005` | `GetCombatStateReadout`：战斗态**唯一出口**（**完整判据本批写实**：三锚点进入 + 最后锚点后 5 秒脱战） | ↑ `INT-SAVE` 硬规则① · `INT-COMBAT-STATE` | 同上（第 2.3 节，✅已解除〔`ADR-0028`〕`OPEN-0238`） |
| `API-INP-007` | `ReportCombatAnchor(AnchorKind, SourceInstanceId, AtSimSeconds)`：受击/索敌锚点**直调入口**（门控零订阅，B14 新增） | ↑ `INT-COMBAT-STATE` | 同上（第 2.3 节） |
| `EVT-INP-001` | `OnActionLockChanged`：每次态变**恰一条**（身份 + 新旧态 + 绝对秒 + 理由行 ID） | ↑ `INT-ACTION-SPEED` | `30-CONTRACT/40` 第 3 节 |
| `EVT-INP-002` | `OnCombatStateChanged`：战斗态跨沿恰一条（**本批只由下界口径产生**） | ↑ `INT-SAVE` | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`API-CHR-006 GetPressureReadout(PressureId)`（B3）**：准入时读"体力够不够／饥饿达标没有"。**只读不扣**——扣体力由动作的权威模块调 `API-CHR-009`（`ADR-S-0003` D-3 推论三）。
- **`API-ITEM-012 GetDuraReadout(InstanceId)`（B5）**：准入时读手持武器的耐久档，`BROKEN` ⇒ 拒绝起锁（↑ `需/24-equip-item:557`「损毁：武器不能攻击」`[已定]`）。**只读不写**——耐久唯一 writer 仍是 `API-ITEM-011`。**判定落点由本批从 `MOD-CHT` 改派到门控准入**（`34` 第 98 行同批同步）：`API-CHT-006` 整条 ✅已解除〔`ADR-0028`〕`OPEN-0224` 不准入实装，判定放那里会连带被卡。
- **`API-WRL-001`（`SimSeconds`）**：一切时刻的唯一来源（`ADR-S-0008` D-1）。**1 模拟秒 = 1 实时秒**（`[技术值]`）⇒ 需求层的"约 2 秒"直接映射为 `SimSeconds` 增量，**不经 `API-WRL-007`**（那是天／游戏日换算）。`AnjiaoSim` 内禁读实时秒不变。
- **只读内容表**：`DT_ActionCfg`（行组 `ACTION-EXEC-*`/`ACTION-RELOAD-*`/`STAND-*`/`SWAP-LOCK-*`，⛔`ACTION-INTERVAL-*` 与 ⛔`COMBAT-*` **整组空列**；形状见 `69` 第 3.2 节）。**换装耗时与"战斗内是否允许"的唯一真源在 `MOD-ITEM` 的 `DT_ItemCfg.SWAP-*` 行**（`ADR-S-0011` 第 81 行），`SWAP-LOCK-*` 只存"槽位 → 动作行 ID + 指向 `SWAP-*` 行的引用列"，**不复制秒数**。
- **消费的 `EVT-*`：零条**——门控**不订阅任何事件**。移动沿由调用方**直调** `API-INP-006`（不是订阅 `EVT-WRL-*`），解锁由自持的 T1 节拍驱动（不是订阅时钟沿）。**不订阅 `EVT-CHT-002`（HP 跨零沿）**：受击是否算"进入战斗"属 ✅已解除〔`ADR-0028`〕`OPEN-0238` 的待裁锚点，本批不预判；**不订阅 `EVT-ITEM-005`**：那是 `MOD-ECO` 的声响索敌入口（B9），门控与它无关。
- **本批零调用 `API-CHT-003`**：执行时长恒定不接受比率项、冷却段 ✅已解除〔`ADR-0028`〕`OPEN-0237` 不写入 ⇒ 门控暂无任何比率合算需求。裁决后冷却段的比率合算**唯一经 `API-CHT-003`**，本模块永不自实现叠加。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

**一个逻辑模块、两个物理宿主**（`ADR-S-0003` D-1；这是 `ARC-TOPOLOGY` B-1 与 B-2 夹出的唯一解）：

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| **门控侧** `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem` | **World 级**（单实例，随 World 生死；**全工程只有一份**） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | `RUN-INP-ACTION-GATE` + 自持 next-due（不落盘） | 001~006 **全部六条** + 两条 `EVT-INP-*` 的唯一发布点 + `JOB-ACTION-TICK` 的执行体 |
| `UAnjiaoActionGateRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 003、004 的求值半边 + 005 的下界口径判定（皆可静态单测） |
| **采集侧** `UAnjiaoInputCollectorComponent : UActorComponent`（挂玩家 Pawn） | **Actor 级**（表现层，**B14 已实现**） | **`AnjiaoPresentation`**（装配由 `AnjiaoGame` 挂） | **零 `RUN-*`**（只持 Enhanced Input 的绑定句柄） | **零 `API-*`**——它不是被调方，只是调用方：读键 → 译成 `TYP-ACTION-INTENT` → **调一次** `API-INP-001`；IMC 上下文切换只读 `API-INP-003`/`EVT-INP-001`/`002`（零规则）；键位读 `RUN-SETTINGS.KeyOverrides`（⛔`OPEN-0248`） |
| **移动组件** `UAnjiaoCharacterMoveComponent : UActorComponent`（B14 角色移动权威） | **Actor 级**（表现层） | **`AnjiaoPresentation`** | 零 `RUN-*`（位置权威归 `MOD-WRL`） | 执行移动 + 经 `API-INP-006 ReportMovement` 回报移动沿；**移速比率应用点**：读 `API-CHT-003` 合算结果（含 `IMMOBILE` 千分比 0 贡献项）应用到移速，**不自实现叠加**；「持锁即禁移」读 `API-INP-003`（`ADR-S-0021` D-3） |
| （**不设** GameInstance 级对象、**不设**第二个门控） | — | — | — | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。采集侧待在不依赖 `AnjiaoSim` 的 `AnjiaoPresentation`，经 `AnjiaoCore` 的签名**反向调进来**，依赖方向合法。
- **为什么门控是 World 级而不是 GameInstance 级**：↑ `ARC-TOPOLOGY` D-4（`10-ARCH/11` 第 41 行）——主世界 `M_Principal` 持久关卡 + 地牢 `ULevelStreamingDynamic` ⇒ **进地牢不换 World**，门控只有一份、不重建、不清零。跨 World 才需要 GameInstance 层，本模块不需要 ⇒ **`ARC-OWNERSHIP` D-2 白名单零新增项**。
- **为什么必须是 `UTickableWorldSubsystem` 而不是 `UWorldSubsystem`**：`ARC-TICK` D-2 只允许两种节拍宿主（`UGameInstanceSubsystem` / `UTickableWorldSubsystem`），并明禁 `UActorComponent::TickComponent()` 承载规则节拍；`10-ARCH/12` 第 20 行同口径（"需要节拍的用 `UTickableWorldSubsystem`"）。门控要跑 T1 ⇒ 取后者。
- **为什么采集侧零 `API-*`、载荷零秒数**：它只把"玩家按了什么"翻译成"要做哪件事 + 目标是谁"，**时长一律由门控查表**。让采集侧带秒数就等于把规则搬进可被裁剪的表现层（Shipping 无 UI 的自动化测试跑不了规则）。
- **判定（可 grep，`ADR-S-0003` D-1 推论二 + D-3 推论三）**：① `AnjiaoSim` 内 `EnhancedInput|UInputAction|UInputMappingContext` = **0**；② `AnjiaoPresentation` 内对 `RUN-INP-ACTION-GATE` 的**写** = **0**（只准经 `API-INP-*`）；③ 全工程 `API-INP-*` 的**实现体**只出现在 `AnjiaoSim`；④ 门控实现内 `API-CHT-DIE|ApplyHpDelta|API-CHT-DAMAGE|FMath::Rand|FRandomStream` = **0**；⑤ 门控内 `SpawnActor|DestroyActor` = **0**；⑥ 四家发起方内自建"是否可行动"布尔 = **0**。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-INP-ACTION-GATE`（`ActiveActionRowId`／`ExecEndSimSeconds`／`StandStillSinceSimSeconds`／`CooldownEndByAction`／`ReactionCooldownEndSimSeconds` 五个事实字段 + **`LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds` 两个战斗态锚点字段（B14 新增）** + `SchemaVersion` 校验副本） | `MOD-INP` **门控侧**（唯一：001／002／006／007） | `API-INP-003`/`004`/`005`、`JOB-ACTION-TICK`、`MOD-UI`、`MOD-SAV`、`API-SAV-007`（经 005） | **Y** | `[契约已定]`（执行窗口可交；**`CooldownEndByAction` 本批仍不写入**，冷却段实现归后续批次 ✅已解除〔`ADR-0028`〕`OPEN-0237`；**两锚点字段 B14 新增**，`SEC-INP` 7→8，`ADR-S-0021` D-4） |
| 动作锁定态、战斗态、站定是否达标、执行剩余比例、冷却剩余时长、next-due | **无人写**（每次现算：事实字段 + `DT_ActionCfg` 行 + `now`） | 经 `API-INP-003`/`004`/`005` 查询 | **N**（`ADR-S-0013` D-9；`GWT-INP-03` 的 grep 项） | `[契约已定]` |
| `RUN-SETTINGS`（音量／按键／UI 偏好） | **`MOD-UI`**（B14 已定字段形状，`73` 第 2.1 节） | `MOD-UI`、采集侧（键位） | **Y，但在独立文件**、自带小版本号、**不参与迁移链** | `[契约已定]`（形状；具体项 ⛔`OPEN-0253`/`OPEN-0248`，`ADR-S-0003` D-5／`ADR-S-0021` D-6） |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：`RUN-INP-ACTION-GATE` 只有门控侧；采集侧、`MOD-UI`、四家发起方**零写**。`SM-ACTION-LOCK` 的两态由 `ActiveActionRowId` + `now` vs `ExecEndSimSeconds` **派生**，**不另存状态位**（`40-STATE/43` 零持久化字段）。
**无发号器**：门控是 World 级单例、动作以**行 ID** 寻址，不是可增删的实例集合 ⇒ **零 `Next*Id` 字段**。
**两类数据不得混面**：`RUN-INP-ACTION-GATE` 存的是**这一局的进度事实**（随进度槽走迁移链）；键位映射是**机器本地偏好**（随 `RUN-SETTINGS` 走，↑ `需/11-world 第 6.2.1 节`「与游戏进度分离，可跨存档共用」）。把键位塞进进度槽会让"换机器/重建设置"污染进度（`50-SEQ/51` 第 84 行"设置不是进度，可重建"）。
**存档面**：`SEC-INP`（`10-ARCH/15` 第 2 节清单第 **17** 面，B10 新增、**B14 加两锚点字段**，writer `MOD-INP`，**只承载 `RUN-INP-ACTION-GATE`**）；B10 与 `SEC-CLS`（#16）同批共用一次递增 `schema_version` **3 → 4**；**B14 因新增 `LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds` 两字段，单独递增 7 → 8**（`Migrate_v7_to_v8` 补两哨兵 −1，`ADR-S-0021` D-4）。**为什么锚点要落盘**：受击/索敌锚点可发生在**非持锁期间**（此时可存档），不落盘则读档后"两次受击之间"误判脱战、重甲计时清零。**为什么需要这一面**：战斗中禁止存档 ⇒ 存档时**无进行中执行窗口**，但**冷却跨战斗存活**（打完一只怪、冷却还剩若干秒，此时可存档）⇒ 冷却截止时刻必须落盘（同 `SEC-MGC` 的"单法术冷却绝对截止"先例）。**读档后无进行中动作**：`ExecEndSimSeconds` 存档时必为哨兵，`SM-ACTION-LOCK` 一律从**空闲态**起；战斗态由锚点字段 + `now` 现算（不另存状态位）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **`JOB-ACTION-TICK`**（本批新增，宿主 = `UAnjiaoActionGateSubsystem`，World 级） | 门控自持的 next-due 绝对模拟秒 `<= SimSeconds` | **T1 10Hz**（100 ms，`ADR-S-0004` D-1） | 单次 ≤ **1.5 ms**（`ADR-S-0004` D-1 的 T1 档预算，本卡不另立值）；无进行中动作时**空转零成本**（只查一个 `int64` 比较） |

- **为什么新增而不是复用 `JOB-EXPIRY-TICK`**：后者是 **T2 1Hz**（`10-ARCH/13` 第 81 行），用它兑现第 106 行的 **T1** 预登记会让"执行窗口到点"最坏**晚 1 秒**解锁，手感不可接受。这是**档位不同**，不是"为同一件事开第二个节拍"（`ADR-S-0016` D-5 推论一，对 B9「零新 `JOB-*`」的显式偏离；B9 结论在其自身范围内仍成立）。
- **为什么不投 `RUN-EXPIRY-QUEUE`、零新 `EXP-*`**：`10-ARCH/13` 第 95 行的分界判据是"到点有没有副作用"。冷却"可用"是**无副作用的派生读数**（`now >= CooldownEnd`）⇒ 不需要驱动方；**只有执行窗口到点有副作用**（解锁 + 发沿）⇒ 由本 JOB 兑现，且它只需一个 next-due、不需要队列扫描。七类 `EXP-*` 保持原样，`EXP-COOLDOWN`（B11／`MOD-MGC` 单法术冷却，到点有清专注/回法术位等副作用）**一行不动**——与动作冷却不同族。
- **next-due 自持手法**：同 `JOB-PRESSURE-TICK` 的 `RegenAccumulators`（`ADR-S-0009` D-1）；**不落盘**（读档后由 `ExecEndSimSeconds` 现算重建）。
- **快进等价**：快进时按绝对截止时刻批量补算（`ADR-S-0004` D-5／`GWT-TICK-04`），**禁止异步、禁止跨帧**；一帧内至多一次解锁沿。
- **`10-ARCH/13` 同批两处改**：第 3 节任务表加一行 `JOB-ACTION-TICK`；第 3.2 节第 106 行由"他批预登记"改为"**B10 已兑现**"留痕（原行不删，L10）。
- 频率与档位定义在 `ADR-S-0004`、登记在 `ARC-TICK` 第 3 节，本卡不重抄。

## 7. 接缝与状态机 / 时序落点

- **状态机**：`SM-ACTION-LOCK`（`40-STATE/43`，本批转正）——**派生态机、零状态位、零持久化字段**，两态 `IDLE`／`LOCKED` 由事实字段现算；"迁移"的唯一意义是 `EVT-INP-001` 的发布点。**战斗态不建 `SM-*`**（`TYP-COMBAT-STATE` 是派生读数，判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`，建机就要落状态位）。
- **时序**：`SEQ-ATTACK`（`50-SEQ/54`，本批转正）是本组契约的头号消费方——起锁 → 站定理由 → 命中 → 伤害 → 击杀沿；`SEQ-CRAFT`（`50-SEQ/55`，B8）的 **C6** 与 `SEQ-EXTRACT`（`50-SEQ/56`，B13）的复位步都只**声明位置**，实现归本模块与 B13。
- **架构**：`ARC-TOPOLOGY` **B-1**（跨模块签名只在 `AnjiaoCore`、实现只在 `AnjiaoSim`）／**B-2**（`AnjiaoSim` 不含 `EnhancedInput`）／D-4（地牢是同一 World 的流送关卡）；`ARC-OWNERSHIP` D-1／D-2（白名单零新增）／D-3／D-5；`ARC-TICK` D-2／D-5；`ARC-SAVEPIPELINE`（B7 汇总 + B10 的 `SEC-INP` 面）。
- **口径决策**：`ADR-S-0003`（本批新建，UI 与输入边界）＋ `ADR-S-0016`（本批新建，战斗环与成长口径）；与 `ADR-S-0008`（模拟秒唯一真源、禁倒计时）／`0010`（骰子与伤害唯一管线）／`0013`（派生量零入档）同构。
- **下游指针**：**采集侧与键位重映射** → B14（只改采集侧与 `RUN-SETTINGS`，门控签名与字段**一字不动**，`ADR-S-0003` D-1 复判触发 1）；**撤离复位** → B13；**存档按钮** → B14 `MOD-UI`（只读 `API-SAV-007`）；**冷却段** → ✅已解除〔`ADR-0028`〕`OPEN-0237`；**战斗态判据** → ✅已解除〔`ADR-0028`〕`OPEN-0238`（裁决后只填 `COMBAT-*` 行 + 在 `API-INP-005` **内部**补判据，`API-SAV-007` 签名与调用方不动）；**三段窗口** → ⛔`OPEN-0205`（加字段须递增 `schema_version`）；**优劣势来源取值域** → ⛔`OPEN-0024`（`API-INP-004` 签名不变）。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B10 |
|---|---|---|---|
| **攻击间隔基准值缺失 + 合成式两读互斥**（「执行约 2 秒、冷却独立」与「间隔 = 原 ×(1−X%)×(1−Y%)」在加式读法下会算出**负冷却**） | **`OPEN-0237`**（本批 L4 新立） | `ACTION-INTERVAL-*` **整组空列** + 缺行断言报号；`CooldownEndByAction` **本批永不写入**；`API-INP-001` 的**冷却截止时刻一项**停 `[设计中]` | **条目级**：执行窗口一侧与 002/003/004/006 照常可交 |
| **战斗态进入/退出判据无定义体**（5 份需求层文档六处消费，`40-INTERFACE` 无 `INT-COMBAT-STATE`，R6 违例） | **`OPEN-0238`**（本批 L4 新立） | `COMBAT-*` **整组空列**；`API-INP-005` **整条**停 `[设计中]`、首版只交下界口径；**不建脱战计时字段** | **整条级**：`INT-SAVE` 硬规则① 的首版验收只覆盖攻击动作执行期间（**首版验收报告项**） |
| **动作时长初值需手感实测**（0.5–2.4 s 建议区间） | **`OPEN-0016`**（需求层既有 ⏳） | `ACTION-EXEC-*`／`STAND-*`／`SWAP-LOCK-*` 只定列与行 ID 形状，值留空 | 不阻塞契约，阻塞**手感** |
| **优劣势成立边界**（移动多少算破站定、转身算不算） | **`OPEN-0024`**（B4 立） | `API-INP-004` 只出「站定不足」一条已定理由；006 按"任何移动即破"的**保守口径**；其余来源按 `61` 已有成员留接缝不新造 | 不阻塞本组；`API-CHT-006` 整条仍 ✅已解除〔`ADR-0028`〕`OPEN-0224` 停 `[设计中]`（B4 原状） |
| **执行窗口三段拆分**（前摇/判定/后摇） | **`OPEN-0205`**（需求层既有 ⏳，`[待系统设计]`） | 本批**单段执行窗口**，不建三段字段、不新立号 | 不阻塞；将来加字段须递增 `schema_version` |
| 一切**行值**（时长/阈值/装填/豁免位） | **`OPEN-0008`**（✅已决·**执行已完成**〔需求库第二十八批 `ADR-0029`〕；但本表是**本层技术配置表**，其行值不属需求层七类业务表，仍留空待内容导入批次） | `DT_ActionCfg` 各行组只定形状；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值 | 不阻塞契约，阻塞**可玩** |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0237`/`0238` 的镜像登记在 `95-DECISION/97-OPEN-S.md`；`OPEN-0008`/`0016`/`0024`/`0205` 是既有号。**脱战延迟 N 秒是游戏规则、不是工程常量**，不得以 `[技术值]`+ADR 代填（L1/L3）。
>
> **B10 复核后"不登记"的两项**（取证发现属**本层分工/工程形状**，登记即造假缺口）：
> ① **采集侧的键位绑定与 IMC 上下文切换** —— 需求层无 UI／输入系统稿是**已知的 L2 例外档**（`01-MODULE-MAP` 标 `↑可运行必需`），缺的是"谁在什么时候绑哪个键"，属本层分工 ⇒ 不立号，归 **B14**（下面的待接清单）。
> ② **换装动作"先报价后起锁"的顺序** —— 规则（换装耗时表、护甲饰品非战斗才可换）需求层已给，`MOD-ITEM` 的 `SWAP-*` 行与 `TYP-SWAP-QUOTE` 也已交（B5）；缺的只是**取值路径**：`TYP-SWAP-QUOTE` 只由**写入口** `API-ITEM-007`/`008` 产出，**无只读报价面** ⇒ 属工程形状问题，不立号，归 **B14 换装链**（是否补一条只读报价届时与 `MOD-ITEM` 同批定）。

### 8.1 待接清单（**本批只接门控半边**）

| # | 待接件 | 入口 | 归属 | 本批状态 |
|---|---|---|---|---|
| 1 | Enhanced Input 绑定、键位与轴值读取、IMC 上下文切换 | 采集侧 → `API-INP-001` | **B14**（`AnjiaoPresentation`） | **✅ B14 已接**（采集侧组件写实，键位 ⛔`OPEN-0248`） |
| 2 | 键位重映射／音量／UI 偏好字段 | `RUN-SETTINGS` | **B14**（独立文件、不进迁移链） | **✅ B14 已接**（字段形状 `73` 第 2.1 节，具体项 ⛔`OPEN-0253`/`OPEN-0248`） |
| 3 | 角色移动组件 → 移动沿回报 | `API-INP-006` | **B14** | **✅ B14 已接**（移动组件写实，`ADR-S-0021` D-3） |
| 4 | 换装链："先报价后起锁"的顺序与是否补只读报价面 | `SWAP-LOCK-*` + `API-ITEM-007`/`008` | **B14** ＋ `MOD-ITEM` | **✅ B14 已接**（补 `API-ITEM-020 QuoteSwap` 只读报价面，顺序经 `EVT-UI-005`，`ADR-S-0021` D-5） |
| 5 | 进度条、按钮置灰、存档按钮 | `API-INP-003` / `API-SAV-007` | **B14** `MOD-UI`（纯只读） | **✅ B14 已接**（`MOD-UI` 整卡转正，存档按钮只读 `API-SAV-007`，不自造脱战计时器） |
| 6 | 撤离后把门控复位（取消进行中动作、清战斗态） | `API-INP-002 CancelAction` | **B13** `SEQ-EXTRACT` | 待接（入口已交，时序本批不写） |
| 7 | 采集／尸体处理动作的起锁 | `API-INP-001` | **B9** `MOD-ECO`（已交发起侧） | 待接（B9 只发起、未接门控） |
| 8 | 建造／制作／进食动作的起锁（`SEQ-CRAFT` 的 C6） | `API-INP-001` | **B8** `MOD-BLD`／`MOD-FOOD` | 待接（C6 在 B8 只声明位置） |
| 9 | **「持锁即禁移」的执行** + **移速比率的应用点**（含 `IMMOBILE` 那条千分比 0 的贡献项） | `API-INP-003` 读数 ＋ `API-CHT-003` 合算结果 | **B14** 角色移动组件（移动权威） | **✅ B14 已接**（移动组件读 `API-CHT-003` 合算结果应用移速，不自实现叠加）。门控**只出读数、不执行移动**（`ADR-S-0003` D-3）；`IMMOBILE` 贡献项的**产出方是 `MOD-ITEM`／`SM-ENCUMBRANCE`**（`40-STATE/42` 第 37 行），本模块既不产出也不合算 |

> 待接方**一律不得自建"是否可行动"布尔**（`GWT-INP-01`）：准入唯一在 `API-INP-001`。`MOD-UI` 的 provides 应在 B14 收窄为 **`EVT-UI-*`**（只发意图事件、不发状态变更，`ADR-S-0003` D-2 推论二）——本批**只登记该要求、不预改 B14 的卡**。

## 9. 可运行验收

**本卡不重抄 `GWT-INP-01`~`09`**（唯一落点在 `30-CONTRACT/40` 第 8 节，两处并存即第二事实源，L1 层内版）。本卡只补**模块卡层**的四条装配与归属判据：

- **GWT-INP-M1**（一分为二的物理边界）：Given 全工程，When grep ① `AnjiaoSim` 的 `.Build.cs` 依赖列表 ② `AnjiaoSim` 内 `EnhancedInput|UInputAction|UInputMappingContext` ③ `AnjiaoPresentation` 内对 `RUN-INP-ACTION-GATE` 的赋值点 ④ `API-INP-*` 的实现体位置，Then ① 不含 `EnhancedInput` ② 命中 = 0 ③ 命中 = 0 ④ 全部命中 `AnjiaoSim`（`ARC-TOPOLOGY` B-1／B-2）。
- **GWT-INP-M2**（门控只有一份、白名单零新增）：Given 主世界与地牢各一次进入，When 查 `UAnjiaoActionGateSubsystem` 的实例数与 `ARC-OWNERSHIP` D-2 白名单，Then 实例数恒 = **1**（进地牢不重建、不清零）、白名单**零新增项**；Given 门控类声明，Then 基类是 `UTickableWorldSubsystem`（`ARC-TICK` D-2），且 `TickComponent` 内无规则节拍。
- **GWT-INP-M3**（设置面与进度面不混）：Given 全工程，When grep ① `RUN-INP-ACTION-GATE`／`SEC-INP` 内的键位映射字段 ② `RUN-SETTINGS` 的字段数 ③ `RUN-SETTINGS` 在迁移链里的出现点，Then ① 命中 = 0 ② = **0**（本批零字段）③ 命中 = 0（独立文件、不参与迁移）。
- **GWT-INP-M4**（零订阅 / 零队列 / 零 Actor）：Given 全工程，When grep ① 门控内的事件订阅点 ② 门控向 `RUN-EXPIRY-QUEUE` 的投递点与新 `EXP-*` 类别 ③ 门控内 `SpawnActor|DestroyActor` ④ 门控内 `GetRealTimeSeconds|GetTimeSeconds`，Then 四者命中均 = **0**；`JOB-ACTION-TICK` 在 `10-ARCH/13` 第 3 节任务表恰有一行、档位 = T1。