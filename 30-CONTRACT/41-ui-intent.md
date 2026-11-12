# 契约组：UI 意图契约组（表现层 → 模拟层的唯一意图通路）

<!--HEAD id="CG-UI" kind="contract" status="契约已定" max_lines="200"
  upstream="INT-SAVE INT-ACTION-SPEED INT-SLOT INT-COMBAT-STATE 可运行必需"
  req_src="需/40-INTERFACE.md INT-SAVE INT-ACTION-SPEED 需/10-CORE/11-world.md 第 6.2.2 节 第 6.2.3 节 需/20-SYSTEM/24-equip-item.md 第 5.2 节（需求层无 UI／输入系统稿）"
  provides="EVT-UI-001 EVT-UI-002 EVT-UI-003 EVT-UI-004 EVT-UI-005"
  consumes="MOD-UI MOD-INP MOD-DUN MOD-SAV MOD-ITEM"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 20-MODULE/32-ui.md 20-MODULE/33-input.md 30-CONTRACT/40-input-action.md 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/34-container-item.md 10-ARCH/15-save-pipeline.md 60-DATA-MODEL/73-structs-ui-settings.md 60-DATA-MODEL/61-enums.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0021-ui-input-collector.md"
  blocks="OPEN-0249 OPEN-0253"
-->

> 本文件的定义体是 `EVT-UI-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。号段 `EVT-UI-001~099` **由本批（B14）自己声明**（L10）；**本组零 `API-UI-*`**（`MOD-UI` 纯只读、零写入口，`ADR-S-0003` D-2／`ADR-S-0021` D-2）。
> 状态：`[契约已定]`（2026-11-13 · B14）。本组只定"玩家点了哪个按钮 → 发哪条意图 → 谁订阅转调哪个既有写入口"，**不含任何游戏规则与数值**（规则在各权威契约组）。意图载荷形状在 `73-structs-ui-settings` 第 2 节，枚举复用 `61`（`TYP-DEATH-CHOICE`/`TYP-SLOT`），本文件不重抄。
> ⚠ **意图 ≠ 状态变更**：`EVT-UI-*` 只表达"玩家想做某事"，**不携带判定结论、不携带派生数值、不携带秒数**；能否做成由各权威写入口的准入决定（`API-INP-001`/`API-DUN-001`/`API-SAV-003`/`API-ITEM-007`）。UI 发完意图即结束，**不等待结果、不缓存结论**；结果经各权威 `EVT-*` 回流渲染（`ADR-S-0021` D-1/D-2）。
> ⚠ **本组零反向调用**：模拟层任何模块不得调用 `MOD-UI`（`ARC-TOPOLOGY` B-2，`AnjiaoSim` 不含 UMG/Slate）；意图是表现层 → 模拟层的**单向**通路。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-ACTION-SPEED` | `[已定 · 初值待校准]` | `EVT-UI-001` 动作意图 → 采集侧 `API-INP-001` | 攻击/采集/建造/制作/进食按钮经此通路；时长由门控查表，意图零秒数（`ADR-S-0003` D-1） |
| `INT-SAVE` 硬规则①② | `[已定]` | `EVT-UI-004` 存档意图 → `API-SAV-003`/`004` | 手动存档/读档；战斗中拒绝由 `API-SAV-007` 决定，UI 不自判（`ADR-S-0003` D-2 推论四） |
| `INT-SLOT` | ⛔`[待立项 · 首版不实装]`（结构已交 B5） | `EVT-UI-005` 换装意图 → `API-ITEM-020` 报价 → `API-INP-001` 起锁 → `API-ITEM-007`/`008` | 先报价后起锁（`ADR-S-0021` D-5）；护甲饰品非战斗才可换消费 `API-INP-005` |
| `INT-COMBAT-STATE` | `[已定 · 脱战秒数待校准]` | （消费方，非本组发布）`API-DUN-003` 撤离守卫读 `API-INP-005` | 撤离按钮可用性只读战斗态，UI 不自造脱战计时器 |
| ⛔ **HUD/界面清单** | 需求层 `[待系统设计]`（U 组） | 本组只定意图通路，**界面布局/信息层级不实现** | `OPEN-0249`（HUD）/`OPEN-0253`（设置项）；具体按钮清单待需求层定义体 |

**通用约定**：① 发布方恒为 `MOD-UI`（`AnjiaoPresentation`，UMG 原生）；② 订阅方是模拟层权威模块，订阅后**转调既有写入口**，本组不新建任何写入口；③ 载荷只带 `FName` 行 ID + `int64` 实例号 + 既有枚举选择，**零秒数、零判定结论、零派生数值**；④ 意图**非幂等**（每次点击都是一次新请求），准入失败由各写入口返回理由、UI 经 `EVT-*` 渲染拒绝提示；⑤ 本组**零 `SpawnActor`、零 `RUN-*` 写、零新 `JOB-*`/`EXP-*`**。

## 2. 定义体（EVT-UI-*）

### EVT-UI-001  `OnActionIntent`  [契约已定]
- 上游：↑ `INT-ACTION-SPEED` · `ADR-S-0021` D-2
- 载荷：`TYP-UI-ACTION-INTENT`（`FName ActionRowId` + `int64 TargetInstanceId` + `TYP-CELL-KEY TargetCell` + `int64 HeldItemInstanceId`；形状同 `TYP-ACTION-INTENT`，`69` 第 2.3 节，**零秒数**）
- 发布方：`MOD-UI`（攻击/采集/建造/制作/进食按钮点击）
- 订阅方与转调：`MOD-INP` 采集侧（`AnjiaoPresentation`）→ 译成 `TYP-ACTION-INTENT` → **调一次** `API-INP-001 BeginAction`（`30-CONTRACT/40`）
- 幂等 / 副作用：非幂等（每次点击一次请求）；副作用 = 采集侧调门控（写锁在门控，不在本组）
- 失败语义：门控准入失败 ⇒ `API-INP-001` 返回 `bAllowed=false` + `BlockReasonRowId`，UI 经 `EVT-INP-001`/读数渲染拒绝；**本组不重试、不排队**
- ⛔ 缺口：按钮清单与键位 ⛔`OPEN-0249`/`OPEN-0248`（本组只定通路，具体按钮待需求层）

### EVT-UI-002  `OnDungeonIntent`  [契约已定]
- 上游：↑ `需/26-dungeon 第 2/5/6 节`（入场/撤离/保险）· `ADR-S-0021` D-1/D-2
- 载荷：`TYP-UI-DUNGEON-INTENT`（`TYP-UI-DUNGEON-KIND Kind`〔`QUOTE`/`ENTER`/`EXTRACT`，本批切三成员〕 + `TArray<int64> InsuredEquipmentIds`〔仅 `ENTER`，≤2 件〕）
- 发布方：`MOD-UI`（地牢面板：报价/入场/撤离按钮）
- 订阅方与转调：`MOD-DUN` → `QUOTE`⇒`API-DUN-008 QuoteInsurance`／`ENTER`⇒`API-DUN-001 EnterDungeon`／`EXTRACT`⇒`API-DUN-003 Extract`（`30-CONTRACT/38`）
- 幂等 / 副作用：非幂等；副作用 = 各写入口（扣金币/写实例/结算在 `MOD-DUN`，不在本组）
- 失败语义：金币不足/远征中再入/无开放撤离点/战斗态 ⇒ 各写入口返回失败 + 无副作用，UI 经 `EVT-DUN-*`/读数渲染；**UI 不自算保费、不判战斗态**（撤离守卫读 `API-INP-005`）
- ⛔ 缺口：地牢面板布局 ⛔`OPEN-0249`；生成规模行值 ⛔`OPEN-0008`（归 `MOD-DUN`）

### EVT-UI-003  `OnDeathChoiceIntent`  [契约已定]
- 上游：↑ `需/11-world 第 6.2.3 节`（简单三选一）· `ADR-S-0021` D-2
- 载荷：`TYP-UI-DEATH-INTENT`（`TYP-DEATH-CHOICE Choice`〔复用 `61` 第 2.13 节三成员 `LOAD_RECENT`/`CONTINUE_IN_PLACE`/`RETURN_MENU`〕）
- 发布方：`MOD-UI`（简单模式死亡三选一界面）
- 订阅方与转调：`MOD-DUN`（`SEQ-EXTRACT` 死亡步）→ `API-DUN-004 ResolveDeath(Choice)`（`30-CONTRACT/38`，**唯一调用方仍是 `SEQ-EXTRACT`**，本意图只是把玩家选择递进去）
- 幂等 / 副作用：非幂等；副作用 = 复活/扣金币/丢物品/终结（在 `API-DUN-004`，不在本组）
- 失败语义：硬核模式忽略 `Choice`（走终结链）；**UI 不判死亡、不判难度**（难度读 `RUN-SAVE-HEADER.Difficulty`，死亡结论由 `SEQ-EXTRACT` 出）
- ⛔ 缺口：三选一界面布局 ⛔`OPEN-0249`

### EVT-UI-004  `OnSaveIntent`  [契约已定]
- 上游：↑ `INT-SAVE` · ↑ `需/11-world 第 6.2.2 节`（手动/读档）· `ADR-S-0021` D-2
- 载荷：`TYP-UI-SAVE-INTENT`（`TYP-UI-SAVE-KIND Kind`〔`SAVE_MANUAL`/`LOAD_SLOT`，本批切两成员〕 + `FString DisplayName`〔仅 `SAVE_MANUAL`〕 + `int32 SlotId`〔仅 `LOAD_SLOT`〕）
- 发布方：`MOD-UI`（存档菜单/读档列表）
- 订阅方与转调：`MOD-SAV` → `SAVE_MANUAL`⇒`API-SAV-003 SaveManual`／`LOAD_SLOT`⇒`API-SAV-004 LoadSlot`（`10-ARCH/15`）
- 幂等 / 副作用：非幂等；副作用 = 写槽/读档（在 `MOD-SAV`，不在本组）
- 失败语义：战斗中手动档拒绝（`API-SAV-007`）／终结档拒载（`API-SAV-004`）⇒ 返回失败，UI 经 `EVT-SAV-001`/`002` 渲染；**存档按钮亮不亮只取决于 `API-SAV-007`，UI 不自造脱战计时器**（`ADR-S-0003` D-2 推论四）
- ⛔ 缺口：存档菜单布局 ⛔`OPEN-0249`

### EVT-UI-005  `OnSwapIntent`  [契约已定]
- 上游：↑ `INT-SLOT` · ↑ `需/24-equip-item 第 5.2 节`（换装耗时）· `ADR-S-0021` D-5
- 载荷：`TYP-UI-SWAP-INTENT`（`TYP-SLOT Slot`〔复用 `61` 第 2.5 节〕 + `int64 InstanceId` + `bool bUnequip`）
- 发布方：`MOD-UI`（装备栏穿脱按钮）
- 订阅方与转调：`MOD-ITEM` → **先** `API-ITEM-020 QuoteSwap` 报价（只读）→ 经 `API-INP-001` 起锁（`SWAP-LOCK-*` 行）→ 锁内调 `API-ITEM-007 Equip`/`008 Unequip`（`30-CONTRACT/34`/`40`）
- 幂等 / 副作用：非幂等；副作用 = 写装备表 + 注入/撤销贡献项（在 `API-ITEM-007`/`008`，不在本组）
- 失败语义：结构性校验不过/`bAllowedInCombat=false` 且战斗态 ⇒ 拒绝 + 理由行 ID，**零写表**；战斗态读 `API-INP-005`（完整判据已交，`ADR-S-0021` D-4）
- ⛔ 缺口：装备栏布局 ⛔`OPEN-0249`；换装耗时行值 ⛔`OPEN-0008`

## 3. 本组事件汇总（发布纪律）

| EVT-* | 载荷 | 发布方 | 订阅方（转调） |
|---|---|---|---|
| `EVT-UI-001` | `TYP-UI-ACTION-INTENT` | `MOD-UI` | `MOD-INP` 采集侧 → `API-INP-001` |
| `EVT-UI-002` | `TYP-UI-DUNGEON-INTENT` | `MOD-UI` | `MOD-DUN` → `API-DUN-008`/`001`/`003` |
| `EVT-UI-003` | `TYP-UI-DEATH-INTENT` | `MOD-UI` | `MOD-DUN`（`SEQ-EXTRACT`）→ `API-DUN-004` |
| `EVT-UI-004` | `TYP-UI-SAVE-INTENT` | `MOD-UI` | `MOD-SAV` → `API-SAV-003`/`004` |
| `EVT-UI-005` | `TYP-UI-SWAP-INTENT` | `MOD-UI` | `MOD-ITEM` → `API-ITEM-020` → `API-INP-001` → `API-ITEM-007`/`008` |

> **发布纪律**：① 载荷只带"要做哪件事 + 目标是谁"，**不带判定结论与派生数值**（保费/惩罚金额/剩余比例一律由各权威 `EVT-*` 回流）。② 意图**不落盘**（`73` 第 2 节，临时载荷）。③ 快进期间 UI 不产生意图（快进是模拟层时钟推进，无玩家点击）⇒ 本组与快进等价无交互。④ **不新造第二条状态变更通路**：UI 改状态的唯一路径就是这五条意图 → 既有写入口，grep `MOD-UI` 内对 `RUN-*` 的写 = 0（`GWT-UI-01`）。

## 8. 可验收断言（GWT-UI-*，交实装转自动化测试）

- **GWT-UI-01**（纯只读、零反向调用）：Given 全工程，When grep ① `MOD-UI` 内对任一 `RUN-*` 的赋值点 ② `MOD-UI` 内 `SpawnActor|DestroyActor` ③ `AnjiaoSim` 内对 `MOD-UI`/UMG 的调用 ④ `MOD-UI` 内"是否战斗中"的判据，Then 四者命中均 = **0**；UI 改状态只经 `EVT-UI-001~005` → 既有写入口（`ADR-S-0003` D-2）。
- **GWT-UI-02**（意图载荷零数值）：Given 五条意图载荷，When 检查字段类型图，Then 不含秒数/保费/惩罚金额/剩余比例/判定结论类字段；只含 `FName` 行 ID + `int64` 实例号 + 既有枚举 + 槽名/槽 ID（`ADR-S-0021` D-2）。
- **GWT-UI-03**（HUD 四项可读）：Given 一次游戏运行，When 读 HUD，Then 三压力（`API-CHR-006`）/负重（`API-ITEM-005`）/时间（`API-WRL-001`/`003`）/伤害数字（`EVT-CHT-001`）四项均有只读来源且与权威读数一致；UI 不自算任一项（`ADR-S-0021` D-1）。
- **GWT-UI-04**（地牢面板只读 + 意图回模拟层）：Given 地牢面板，When grep 其数据来源，Then 只读 `EVT-DUN-001~003`/`API-DUN-002`；保险报价经 `EVT-UI-002`→`API-DUN-008`、三选一经 `EVT-UI-003`→`API-DUN-004`，UI 不自算保费/不判死亡（B13 交下口径）。
- **GWT-UI-05**（存档按钮单来源）：Given 存档按钮，When grep 其亮灭判据，Then 只取决于 `API-SAV-007 CanSaveNow()`；`MOD-UI` 内脱战计时器/"最近 N 秒没攻击"判定命中 = 0（`ADR-S-0003` D-2 推论四）。
- **GWT-UI-06**（换装先报价后起锁）：Given 一次换装意图，When 追调用栈，Then `API-ITEM-020` 报价 **先于** `API-INP-001` 起锁、起锁 **先于** `API-ITEM-007`/`008` 执行；护甲饰品在战斗态（`API-INP-005`）⇒ 拒绝 + 零写表（`ADR-S-0021` D-5）。
- **GWT-UI-07**（设置与进度分离）：Given 全工程，When grep ① `RUN-SETTINGS` 在迁移链的出现点 ② `RUN-SETTINGS` 内的 `Difficulty` 字段 ③ 进度槽内的键位/音量字段，Then 三者命中均 = 0；设置独立文件、独立小版本、难度属进度面（`ADR-S-0021` D-6）。
- **GWT-UI-08**（冻结面板零渲染）：Given 全工程，When grep `MOD-UI` 内对 `EVT-ECON-001~003` 的订阅与好感/账单/威胁/任务面板渲染，Then 命中 = 0（阵营冻结，`ADR-S-0019`）；定价/交易/金币显示保留（`API-ECON-001`/`002`、`API-CHR-015`）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本组红线：**不得给 `OPEN-0249` 填 HUD 布局/界面清单**、**不得给 `OPEN-0253` 填设置项**、**不得给 `OPEN-0248` 填键位表**。
- 让 `MOD-UI` 写任一 `RUN-*`、提供任何写入口（`API-UI-*`）、创建模拟对象（`SpawnActor`）、自判战斗态/自造脱战计时器（`ADR-S-0003` D-2 四条禁止）。
- 在意图载荷里塞秒数/保费/惩罚金额/剩余比例/判定结论；让 UI 发完意图后等待结果或缓存结论（结果经各权威 `EVT-*` 回流）。
- 让模拟层反向调用 `MOD-UI`（`ARC-TOPOLOGY` B-2）；新建第二条"UI 改状态"通路（唯一 = 五条意图 → 既有写入口）。
- 把难度放进 `RUN-SETTINGS`（属进度面，B7 D-8）；把键位/音量塞进进度槽（`ADR-S-0003` D-5）；渲染已冻结的好感/账单/威胁/任务面板（`ADR-S-0019`）。
- 用 `FString` 传动作行 ID/槽位/死亡选择（只准 `FName` + 既有枚举）；把意图载荷塞进任何 `RUN-*`；用数组下标或 `TObjectPtr<AActor>` 当身份。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/32` 第 4 节）；写规则与数值（归各权威契约组）；写步序（归 `50-SEQ/56`）；在本批写冷却段实现（归后续批次，`ADR-S-0021` 否决 F）。