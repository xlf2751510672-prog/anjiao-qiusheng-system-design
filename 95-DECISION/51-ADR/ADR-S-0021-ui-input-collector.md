# ADR-S-0021 · UI 与输入采集侧口径：MOD-UI 纯只读消费面 / EVT-UI 意图通路 / 采集侧与移动组件 / 战斗态完整判据写实（SEC-INP 7→8）/ 换装先报价后起锁与移速应用点 / RUN-SETTINGS 独立小版本 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0021" kind="adr" status="已接受" max_lines="200"
  upstream="INT-HUNGER INT-VIGOR INT-SANITY INT-WEIGHT-CAP INT-GAME-DAY INT-DAMAGE-PIPELINE INT-COMBAT-STATE INT-SAVE INT-ACTION-SPEED INT-STAND-STILL FORM-STACK-01 INV-07 可运行必需"
  req_src="需/40-INTERFACE.md INT-COMBAT-STATE INT-SAVE 需/10-CORE/13-combat.md 第 2.3.9 节 需/10-CORE/11-world.md 第 6.2.1 节 第 6.2.2 节 需/20-SYSTEM/24-equip-item.md 第 5.2 节（需求层无 UI／输入系统稿）"
  provides="ADR-S-0021"
  consumes="MOD-UI MOD-INP MOD-SAV MOD-CHT MOD-ECO MOD-ITEM MOD-DUN MOD-CHR MOD-WRL"
  load_with="00-ENTRY 01-MODULE-MAP 20-MODULE/32-ui.md 20-MODULE/33-input.md 30-CONTRACT/40-input-action.md 30-CONTRACT/41-ui-intent.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/73-structs-ui-settings.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0248 OPEN-0249 OPEN-0250 OPEN-0251 OPEN-0253"
-->

**状态**：已接受（用户 2026-11-13 批准 B14 施工清单「照单执行」＝授权按本层推荐推进；本 ADR 只定"UI 与输入采集侧怎么长"，**不新增也不改动任何需求层数值**；战斗态判据为需求库第二十七批 `ADR-0028` 第 16 条已决，本层只写实） ｜ **日期**：2026-11-13 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

B13 收口后，`MOD-UI` 是全库唯一 `[未开工]` 模块，`MOD-INP` 只剩采集侧半边（`ADR-S-0003` D-1 已定边界、B10 只交门控）。`05-HANDOFF` 第二节把 B14 定为「UI/HUD 最小反馈 + `MOD-INP` 采集侧」，并交下三条口径（地牢面板只读、保险/三选一经意图、采集侧零 `RUN-*`/零 `API-*`）。开工取证发现四处不裁就会各长一套的问题：

- **UI 怎么"动"**：`ADR-S-0003` D-2 已定 UI 纯只读、provides 收窄为 `EVT-UI-*`，但"玩家点按钮"如何回到模拟层没有定义体。若让 UI 直调写入口（`API-DUN-004`/`API-SAV-003`），与"零写入口"禁止打架；若各按钮各发一套事件，意图载荷会失控。
- **战斗态完整判据落在哪**：`OPEN-0238` 已由需求库第二十七批 `ADR-0028` 第 16 条裁决（`INT-COMBAT-STATE` `[已定]`：三锚点进入 + 最后锚点后 5 秒脱战），注册表已声明 `API-INP-005` 解除阻塞，但 B10 正文仍停下界口径。受击/索敌锚点可能发生在**非持锁期间**（此时可存档），故"最后锚点时刻"必须落盘 ⇒ 触发 `SEC-INP` 字段面变更。
- **换装链与移速应用点**：B10 交下「先报价后起锁」（`TYP-SWAP-QUOTE` 无只读报价面）与「移速比率应用点 + 护甲饰品非战斗才可换」两件，均归 B14，需要定死取值路径与合算单点。
- **设置面字段**：`RUN-SETTINGS` 归 B14（`ADR-S-0003` D-5），独立文件、独立小版本、不进迁移链；但需求层 `OPEN-0253`（设置项清单）仍 `[待系统设计]`，且 `6.2.1` 把"难度"列进设置行、与 B7 D-8「难度属进度面」相冲，需按既有口径处置。

外部约束（不可选）：U 组 `OPEN-0248`（键位）/`0249`（HUD）/`0250`（镜头）/`0251`（引导）/`0253`（设置）均 `[待系统设计]` ⇒ 本批交**工程形状 + 只读消费面 + 意图通路**，具体内容留 ⛔ 接缝（L3）；`ARC-TOPOLOGY` B-1/B-2（签名只在 `AnjiaoCore`、`AnjiaoSim` 不含 UMG/EnhancedInput）；`ADR-S-0013` D-3 新字段三件套；门控零订阅（B10 `GWT-INP-M4`）不放宽。

## 备选与否决

| 方案 | 否决/采纳理由 |
|---|---|
| A **UI 直调写入口**（点按钮即调 `API-DUN-004`/`API-SAV-003`） | ❌ 否。违 `ADR-S-0003` D-2「零写入口」；UI 与模拟层耦合后，Shipping 无 UI 的自动化测试跑不了意图链，且按钮态与权威结论可能不一致 |
| B **门控订阅 `EVT-CHT-001`/`EVT-ECO-003` 攒锚点** | ❌ 否。违 B10「门控零订阅」判据（`GWT-INP-M4`）；订阅会让门控被动接收事件、难以保证"锚点恰一次"，且与"调用方直调"的既有手法（`API-INP-006`）不一致 |
| C **战斗态锚点不落盘**（读档后从 idle 起） | ❌ 否。受击/索敌锚点可发生在非持锁期间（此时可存档），不落盘则读档后"两次受击之间"误判脱战、重甲计时清零 ⇒ 违 `INT-SAVE` 硬规则①覆盖面 |
| D **难度放进 `RUN-SETTINGS`**（照需求层 6.2.1 设置行） | ❌ 否。B7 D-8 已定难度属进度面（死亡后果随难度不同）；放设置面会让跨存档共用难度、破坏硬核终结语义。按 B7 口径处置、留痕报告（同 B8 #14 手法） |
| E **本批把 U 组具体内容填实**（键位表/HUD 布局/设置项） | ❌ 否。`OPEN-0248`/`0249`/`0250`/`0251`/`0253` 均 `[待系统设计]`，填值即抢跑（L3）；本批只交形状与消费面 |
| F **冷却段（`OPEN-0237` 已决）顺手在本批写入** | ❌ 否。冷却段属门控规则面、非 B14 交付件；本批只更新 `ACTION-INTERVAL-*` 接缝标注为已决口径，写入实现归后续批次（不扩范围） |
| G **UI 只读消费面 + EVT-UI 意图通路 + 采集/移动组件 + 战斗态完整判据（SEC-INP 7→8）+ 换装先报价后起锁 + RUN-SETTINGS 独立小版本**（本 ADR 采） | ✅ **采**。只读不旁路、意图单通路、锚点直调且落盘、设置与进度分离、U 组留接缝 |

## 结论（定案）

### D-1 · MOD-UI 纯只读消费面：订阅 EVT-* + 调只读读数，四条禁止不放宽

- `MOD-UI`（`20-MODULE/32`）宿主 `AnjiaoPresentation`，UMG 原生（不用 CommonUI，`ADR-S-0005`）。只做两件事：订阅各模块 `EVT-*` 渲染、调各模块 `API-*` 的**只读读数**。**不得**：写任何 `RUN-*`、提供任何写入口、创建模拟对象（`SpawnActor`）、自判战斗态（`ADR-S-0003` D-2 四条禁止原样）。
- **HUD 最小反馈四项可读**（B14 完成判据）：三压力（`API-CHR-006` + `EVT-CHR-001`）、负重（`API-ITEM-005` + `EVT-ITEM-002`）、时间（`API-WRL-001`/`003` + `EVT-WRL-002`/`003`）、伤害数字（`EVT-CHT-001` 飘字）。布局/信息层级 ⛔`OPEN-0249`、镜头 ⛔`OPEN-0250`、引导 ⛔`OPEN-0251`。
- **地牢面板只读** `EVT-DUN-001~003` + `API-DUN-002`（零战斗态自判）；**保险报价/三选一界面经意图回模拟层**（`API-DUN-008` 报价、`API-DUN-004` 入参 `TYP-DEATH-CHOICE`，UI 不自算保费/不判死亡）。服务：`INT-HUNGER`/`INT-VIGOR`/`INT-SANITY`/`INT-WEIGHT-CAP`/`INT-GAME-DAY`/`INT-DAMAGE-PIPELINE`、`ADR-S-0003` D-2。

### D-2 · 意图通路：EVT-UI-001~005，provides 收窄为 EVT-UI-*

- `MOD-UI` 的 provides 由 `API-UI-*` 收窄为 **`EVT-UI-*`**（`ADR-S-0003` D-2 推论二兑现）。玩家操作一律发**意图事件**，由模拟层权威订阅并转调既有写入口；UI 零 `API-*`。
- 本批切五条（定义体 `30-CONTRACT/41`，号段 `EVT-UI-001~099` 本批自声明）：`EVT-UI-001` 动作意图（→ 采集侧 `API-INP-001`）、`002` 地牢意图（报价/入场/撤离 → `API-DUN-008`/`001`/`003`）、`003` 死亡选择（→ `API-DUN-004`）、`004` 存档意图（手动/读档 → `API-SAV-003`/`004`）、`005` 换装意图（→ `API-ITEM-020` 报价 → `API-INP-001` 起锁 → `API-ITEM-007`/`008`）。
- 意图载荷只带"要做哪件事 + 目标是谁"（`FName` 行 ID + `int64` 实例号 + 枚举选择），**零秒数、零判定结论、零派生数值**。服务：`ADR-S-0003` D-2 推论三、`可运行必需`。

### D-3 · 采集侧与移动组件：门控签名一字不动，零 RUN-*/零 API-*

- **采集侧** `UAnjiaoInputCollectorComponent : UActorComponent`（挂玩家 Pawn，`AnjiaoPresentation`，装配由 `AnjiaoGame`）：Enhanced Input 的 `UInputAction`/`UInputMappingContext` 绑定、按键与手柄轴值读取、把意图译成 `TYP-ACTION-INTENT` 后**调一次** `API-INP-001`。**零 `RUN-*`、零 `API-*`、载荷零秒数**；IMC 上下文切换只读 `API-INP-003`/`EVT-INP-001`/`002`（零规则）。键位表 ⛔`OPEN-0248`。
- **移动组件**（B14 角色移动权威，`AnjiaoPresentation`）：执行移动 + 经 `API-INP-006 ReportMovement` 回报移动沿；**移速比率应用点**在此——读 `API-CHT-003` 合算结果（含 `IMMOBILE` 千分比 0 贡献项，产出方 `MOD-ITEM`/`SM-ENCUMBRANCE`）应用到移速，**不自实现叠加**（`FORM-STACK-01`）；「持锁即禁移」读 `API-INP-003`。门控只出读数、不执行移动（`ADR-S-0003` D-3）。
- **门控签名与 `RUN-INP-ACTION-GATE` 既有字段一字不动**（`ADR-S-0003` D-1 复判触发 1）；本批只新增锚点字段（D-4）。服务：`INT-ACTION-SPEED`/`INT-STAND-STILL`/`FORM-STACK-01`。

### D-4 · 战斗态完整判据写实：三锚点直调 API-INP-007，SEC-INP 7→8

- `API-INP-005 GetCombatStateReadout()` 由 B10 下界口径**写实为完整判据**（↑ `INT-COMBAT-STATE` `[已定]`，需求库第二十七批 `ADR-0028` 第 16 条）：**进入（任一）**① 玩家发起攻击动作（门控自察 `API-INP-001`）② 玩家受敌对生物伤害 ③ 敌对生物对玩家进入索敌；**退出** = 最后锚点后 5 秒 `[初值]` 无新锚点（值走 `DT_ActionCfg.COMBAT-*` 行）。重甲持续战斗时长 = 进入锚点起算的绝对秒差（派生不落盘）。
- **锚点②③经新入口 `API-INP-007 ReportCombatAnchor(AnchorKind, SourceInstanceId, AtSimSeconds)` 直调**（保持门控零订阅）：②由 `SEQ-ATTACK`/伤害管线在结算后调、③由 `MOD-ECO` 索敌在 `EVT-ECO-003` 发布同刻调。「敌对」筛选沿用 B9 `FName Hostility` 占位 + ⛔`INT-HOSTILITY`（取值域未立项，不猜）。
- **`SEC-INP` 加锚点字段三件套**（`ADR-S-0013` D-3）：`RUN-INP-ACTION-GATE` 加 `LastCombatAnchorSimSeconds`（int64 绝对秒，−1 哨兵）+ `CombatEntryAnchorSimSeconds`（int64，重甲计时起点）；`schema_version` **7→8** + `Migrate_v7_to_v8` 补两哨兵 −1。**为什么落盘**：受击/索敌锚点可在非持锁期间发生（此时可存档），不落盘则读档后误判脱战（否决 C）。`API-SAV-007` 签名与调用方一字不动；B10「首版只覆盖下界」验收报告项**同批关闭**。服务：`INT-COMBAT-STATE`/`INT-SAVE` 硬规则①、`INV-07`。

### D-5 · 换装链先报价后起锁 + 移速应用点

- **补只读报价面 `API-ITEM-020 QuoteSwap(Slot, InstanceId)`**（`30-CONTRACT/34`，复用 `TYP-SWAP-QUOTE`，兑现 B10「是否补只读报价届时定」）：只读、零写入，出 `SecondsCost`/`bAllowedInCombat`/`UnmetPrereqIds`。
- **换装顺序**（`EVT-UI-005` → `MOD-ITEM`）：先 `API-ITEM-020` 报价 → 经 `API-INP-001` 起锁（`SWAP-LOCK-*` 行）→ 锁内调 `API-ITEM-007`/`008` 执行。**护甲饰品「非战斗才可换」分支**消费 `API-INP-005`（D-4 完整判据已交，可消费）；`bAllowedInCombat=false` 且战斗态 ⇒ 拒绝。服务：`INT-SLOT`、↑ `需/24-equip-item 第 5.2 节`。

### D-6 · RUN-SETTINGS 独立文件、独立小版本、不进迁移链；难度属进度面

- `RUN-SETTINGS`（`60-DATA-MODEL/73`）字段三组：音量（`MasterVolume` 等）、键位覆盖（`KeyOverrides` 映射）、UI 偏好（`UiPrefs`）+ 独立小版本号 `SettingsVersion`。**具体项与值 ⛔`OPEN-0253`/`OPEN-0248`**，本批只定形状。writer `MOD-UI`，独立文件、**不参与迁移链**（`ADR-S-0003` D-5、`ARC-SAVEPIPELINE` D-4）；损坏重建为出厂值（`50-SEQ/51`）。
- **难度不进设置面**（否决 D）：`Difficulty` 属进度面 `RUN-SAVE-HEADER`（B7 D-8）；需求层 `6.2.1` 设置行含"难度"按 B7 口径处置、留痕报告（同 B8 #14 手法，不因此立号）。服务：`INT-SAVE`、↑ `需/11-world 第 6.2.1 节`。

### D-7 · 冻结面板零渲染、行 ID + 不冻结枚举

- 阵营机制已冻结（`ADR-S-0019`）⇒ UI **零渲染**好感/账单/威胁/任务面板（`EVT-ECON-001~003` 不发布）；保留定价/交易/金币显示（`API-ECON-001`/`002`、`API-CHR-015`）。
- 意图/动作/键位/设置项一律 `FName` 行 ID + `int32`，**不冻结枚举**（同 B10/B13 手法）；本批不新建任何 `TYP-*` 枚举（战斗态 `TYP-COMBAT-STATE` 两成员 B10 已建、本批转正）。**先攻零节点**（⛔`OPEN-0235` ✅）。服务：`ARC-OWNERSHIP` D-3、`ADR-S-0012` D-3。

## 复判触发

1. U 组 `OPEN-0248`/`0249`/`0250`/`0251`/`0253` 关闭 ⇒ 填键位表/HUD 布局/镜头/引导/设置项，签名与消费面不动。
2. `OPEN-0016`/`OPEN-0008` 关闭 ⇒ 填 `DT_ActionCfg` 行值（含 `COMBAT-*` 脱战秒数校准），`API-INP-005`/`007` 签名不动。
3. `INT-HOSTILITY` 立项 ⇒ 锚点②③的「敌对」筛选由 `FName` 占位改读枚举，`API-INP-007` 签名不动。
4. 冷却段（`OPEN-0237` 已决）实现批次 ⇒ 写 `CooldownEndByAction` + `ACTION-INTERVAL-*` 行，本批不预写。
5. 阵营机制恢复（需求层另走 ADR）⇒ UI 关系面板是否回归重新裁，本批不预设。

## 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `20-MODULE/32`（`MOD-UI`） | `[未开工]` → `[契约已定]` 整卡转正；provides 收窄 `EVT-UI-*` | 本批已同步 |
| `20-MODULE/33`（`MOD-INP`） | 采集侧半边写实 ⇒ 整卡转正；待接清单 1/2/3/4/5/9 收口 | 本批已同步 |
| `30-CONTRACT/41`（新建） | `EVT-UI-001~005` 意图定义体（号段本批自声明） | 本批新建 |
| `60-DATA-MODEL/73`（新建） | `RUN-SETTINGS` 形状 + 意图载荷（同族第十分册） | 本批新建 |
| `30-CONTRACT/40` | `API-INP-005` 完整判据 + 新增 `API-INP-007`；`COMBAT-*`/`ACTION-INTERVAL-*` 标注更新 | 本批已同步 |
| `30-CONTRACT/34`/`37` | 补 `API-ITEM-020 QuoteSwap` / `EVT-ECO-003` 索敌沿 | 本批已同步 |
| `10-ARCH/15` | `SEC-INP` 加锚点字段三件套（7→8 + `Migrate_v7_to_v8`）；`RUN-SETTINGS` 行写实；D-7 报告项关闭 | 本批已同步 |
| `60-DATA-MODEL/69`/`61` | 门控加两锚点字段 + `COMBAT-*` 行写实；`TYP-COMBAT-STATE` 转正 | 本批已同步 |
| `50-SEQ/56`/`54` | 意图触发步写实 / 伤害锚点直调步 | 本批已同步 |
| `02`/`01`/`97`/`04`/`00`/`05`/`98`/`03` | 治理面同步（41 组补行、14 模块全转正、U 组镜像、指针、回执、脚本重生成） | 本批已同步 |
| 需求层 | **零改动**（战斗态已决、U 组留接缝）；未发现新缺口 ⇒ 零 L4 回流 | 无 |