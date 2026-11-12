# 数据模型：结构体与运行时状态：本地设置 / UI 意图载荷

<!--HEAD id="RUN-SETTINGS" kind="model" status="设计中" max_lines="300"
  upstream="INT-SAVE INT-ACTION-SPEED INT-SLOT INT-COMBAT-STATE 可运行必需"
  req_src="需/10-CORE/11-world.md 第 6.2.1 节 第 6.2.2 节 第 6.2.3 节 需/40-INTERFACE.md INT-SAVE 需/20-SYSTEM/24-equip-item.md 第 5.2 节（需求层无 UI／输入系统稿）"
  provides="RUN-SETTINGS TYP-SETTINGS-KEY-OVERRIDE TYP-UI-ACTION-INTENT TYP-UI-DUNGEON-INTENT TYP-UI-DEATH-INTENT TYP-UI-SAVE-INTENT TYP-UI-SWAP-INTENT TYP-UI-CREATE-INTENT TYP-UI-REST-INTENT TYP-UI-ALLOCATE-INTENT TYP-UI-DUNGEON-KIND TYP-UI-SAVE-KIND TYP-UI-CREATE-KIND"
  consumes="MOD-UI MOD-INP MOD-DUN MOD-SAV MOD-ITEM"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/41-ui-intent.md 20-MODULE/32-ui.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/69-structs-progression-input.md 10-ARCH/15-save-pipeline.md 50-SEQ/51-boot-load.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0021-ui-input-collector.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0248 OPEN-0249 OPEN-0253"
-->

> 状态：`[设计中]`（2026-11-13 · B14）。本文件是 `62`／`65`／`66`／`67`／`68`／`69`／`70`／`71`／`72` 的**同族第十分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物，`68` = 生态，`69` = 成长与输入，`70` = 法术与增益，`71` = 经济与聚落关系，`72` = 地牢与唯一性，`73` = 本地设置与 UI 意图）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与同族各分册同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**。
> ⚠ **本文件只存机器本地偏好与临时意图载荷**（↑ `需/11-world 第 6.2.1 节`「与游戏进度分离，可跨存档共用」）。**`RUN-SETTINGS` 不在进度槽、不在迁移链**（独立文件、独立小版本号，`ADR-S-0003` D-5／`ARC-SAVEPIPELINE` D-4）；**难度不在本文件**（属进度面 `RUN-SAVE-HEADER.Difficulty`，B7 D-8，`ADR-S-0021` D-6）；**键位映射不在 `RUN-INP-ACTION-GATE`**（那是进度事实，本文件是本地偏好，两类不混面）。
> ⚠ **U 组接缝**：设置项清单 ⛔`OPEN-0253`、默认键位表 ⛔`OPEN-0248`、HUD 布局 ⛔`OPEN-0249` 均 `[待系统设计]` ⇒ 本文件**只定字段形状与容器，不填任何具体设置项/键位/布局值**（L3）。

## 1. 清单（B14）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-SETTINGS` | `USTRUCT`（进程级一份，独立文件） | 第 2.1 节 | **Y（独立文件、独立小版本、不进迁移链）** | `MOD-UI` | `[契约已定]`（形状）；具体项 ⛔`OPEN-0253`/`OPEN-0248` |
| `TYP-SETTINGS-KEY-OVERRIDE` | `USTRUCT`（键位覆盖条目） | 第 2.1 节 | Y（随 `RUN-SETTINGS`） | `MOD-UI` | `[契约已定]`（形状） |
| UI 意图载荷（五条，临时） | `USTRUCT`（临时） | 第 2.2 节 | **N** | `MOD-UI` 发布 | `[契约已定]` |
| `TYP-UI-DUNGEON-KIND` / `TYP-UI-SAVE-KIND` | `UENUM`（意图分类） | 第 2.3 节 | N | — | `[契约已定]` |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-SETTINGS  `FAnjiaoSettings`  [契约已定]（writer = `MOD-UI`，独立文件）
> **机器本地偏好的唯一事实源。** 需求层「设置：音量、按键，与游戏进度分离、可跨存档共用」（↑ `需/11-world 第 6.2.1 节`）。**独立文件、自带独立小版本号 `SettingsVersion`，不参与进度槽迁移链**（`ADR-S-0003` D-5／`ARC-SAVEPIPELINE` D-4）；损坏 ⇒ 重建为出厂值 + 记一条日志（`50-SEQ/51` 第 84 行「设置不是进度，可重建」）。**具体设置项与默认值 ⛔`OPEN-0253`/`OPEN-0248`**，本批只定三组容器形状。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SettingsVersion` | `int32` | **独立小版本号**（≠ 进度槽 `schema_version`，不参与迁移链）；字段面变更时递增、由 `MOD-UI` 自管 | `MOD-UI` | `MOD-UI`（启动自检） | **Y** | ↑ `需/11-world 第 6.2.1 节` · `ADR-S-0003` D-5 |
| `MasterVolume` | `int32` | 主音量千分比定点（0–1000，`ADR-S-0012` D-3）；**具体音量项清单 ⛔`OPEN-0253`**（本批只定主音量一项形状，分项待需求层） | `MOD-UI`（设置界面） | `MOD-UI`（音频呈现） | **Y** | ↑ `需/11-world 第 6.2.1 节`（音量）· ⛔`OPEN-0253` |
| `KeyOverrides` | `TArray<TYP-SETTINGS-KEY-OVERRIDE>` | 键位覆盖集（玩家改键事实；**默认键位表 ⛔`OPEN-0248`**，空集 = 全用默认）；迁移/重建补**空集** | `MOD-UI`（改键界面） | `MOD-INP` 采集侧（IMC 绑定） | **Y** | ↑ `需/11-world 第 6.2.1 节`（按键）· ⛔`OPEN-0248` |
| `UiPrefs` | `TMap<FName, int32>` | UI 偏好键值集（键 = 偏好行 ID、值 = int32；**具体偏好项 ⛔`OPEN-0249`/`OPEN-0253`**，空集 = 全用默认）；重建补**空集** | `MOD-UI` | `MOD-UI` | **Y** | ↑ `需/11-world 第 6.2.1 节` · ⛔`OPEN-0249`/`OPEN-0253` |

#### TYP-SETTINGS-KEY-OVERRIDE  `FAnjiaoSettingsKeyOverride`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ActionRowId` | `FName` | 动作行 ID（`DT_ActionCfg.ACTION-EXEC-*` 行，与采集侧意图同一寻址）；**不建枚举**（`ADR-S-0021` D-7） | `MOD-UI` | `MOD-INP` 采集侧 | **Y**（随 `KeyOverrides`） | ↑ `INT-ACTION-SPEED` · ⛔`OPEN-0248` |
| `KeyBinding` | `FName` | 键位标识（Enhanced Input 的键名行 ID；**默认键位表 ⛔`OPEN-0248`**，本批不填具体键） | `MOD-UI` | `MOD-INP` 采集侧 | **Y** | ⛔`OPEN-0248` |

> **不落盘的设置侧派生量**：当前生效键位（= 默认表 + `KeyOverrides` 合成，采集侧现算）、当前音量档（呈现侧）。**无发号器**（设置以行 ID/键寻址）。**难度不在此**（`RUN-SAVE-HEADER.Difficulty`，B7 D-8）；**键位映射不进 `RUN-INP-ACTION-GATE`/`SEC-INP`**（进度面与本地偏好不混面，`ADR-S-0003` D-5 推论一）。

### 2.2 UI 意图载荷（**一律不落盘**，定义体在 `30-CONTRACT/41`）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-UI-ACTION-INTENT` | 动作意图（`EVT-UI-001`） | `FName ActionRowId`、`int64 TargetInstanceId`、`TYP-CELL-KEY TargetCell`（`62` 第 2.4 节）、`int64 HeldItemInstanceId`；**零秒数、零判定结论**（形状同 `TYP-ACTION-INTENT`，`69` 第 2.3 节） | `MOD-UI` | `MOD-INP` 采集侧 → `API-INP-001` |
| `TYP-UI-DUNGEON-INTENT` | 地牢意图（`EVT-UI-002`） | `TYP-UI-DUNGEON-KIND Kind`、`TArray<int64> InsuredEquipmentIds`（仅 `ENTER`，≤2 件）；**零保费** | `MOD-UI` | `MOD-DUN` → `API-DUN-008`/`001`/`003` |
| `TYP-UI-DEATH-INTENT` | 死亡选择意图（`EVT-UI-003`） | `TYP-DEATH-CHOICE Choice`（复用 `61` 第 2.13 节三成员）；**零惩罚金额** | `MOD-UI` | `MOD-DUN`（`SEQ-EXTRACT`）→ `API-DUN-004` |
| `TYP-UI-SAVE-INTENT` | 存档意图（`EVT-UI-004`） | `TYP-UI-SAVE-KIND Kind`、`FString DisplayName`（仅 `SAVE_MANUAL`）、`int32 SlotId`（仅 `LOAD_SLOT`） | `MOD-UI` | `MOD-SAV` → `API-SAV-003`/`004` |
| `TYP-UI-SWAP-INTENT` | 换装意图（`EVT-UI-005`） | `TYP-SLOT Slot`（复用 `61` 第 2.5 节）、`int64 InstanceId`、`bool bUnequip` | `MOD-UI` | `MOD-ITEM` → `API-ITEM-020` → `API-INP-001` → `API-ITEM-007`/`008` |
| `TYP-UI-CREATE-INTENT` | 创建意图（`EVT-UI-006`，**B15**） | `TYP-UI-CREATE-KIND Kind`、`TMap<TYP-ABILITY, int32> BaseScores`（点购结果）、`FName ClassRowId`、`TArray<FName> ProficiencyRowIds`、`FName FightingStyleRowId`、`TYP-DIFFICULTY Difficulty`；**零点购消耗值、零 HP/AC 预览** | `MOD-UI` | `AnjiaoGame` → `SEQ-CHAR-CREATE`（各面经既有写入口） |
| `TYP-UI-REST-INTENT` | 休息意图（`EVT-UI-007`，**B15**） | `TYP-REST-KIND RestKind`（复用 `61` 第 2.2 节）、`bool bSpendHitDie`（仅短休）；**零时长、零恢复量** | `MOD-UI` | `MOD-CHR` → `SEQ-REST`（快进 + `API-CHR-016`/`API-CLS-011`/`API-MGC-005`） |
| `TYP-UI-ALLOCATE-INTENT` | 加点意图（`EVT-UI-008`，**B15**） | `TYP-ABILITY Attr`、`int32 NewScore`；**零调整值、零剩余点预算** | `MOD-UI` | `MOD-CHR` → `API-CHR-003` |

> **意图载荷纪律**（`ADR-S-0021` D-2）：只带"要做哪件事 + 目标是谁"，**零秒数、零判定结论、零派生数值**（保费/惩罚金额/剩余比例由各权威 `EVT-*` 回流）；`FString` 只用于玩家自定义槽名（`DisplayName`），其余身份一律 `FName` 行 ID + `int64` 实例号 + 既有枚举。

### 2.3 枚举（本批切两条意图分类，定义在本节）

#### TYP-UI-DUNGEON-KIND  `EAnjiaoUiDungeonKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**三类**）：`QUOTE`（报价）、`ENTER`（入场）、`EXTRACT`（撤离）
- 取值域语义：地牢面板三类按钮意图（↑ `需/26-dungeon 第 2/5/6 节`）；转调 `API-DUN-008`/`001`/`003`（`30-CONTRACT/38`）
- 谁写：`MOD-UI`（发布意图）；谁读：`MOD-DUN`（订阅转调）；持久化：**N**（临时载荷）
- 禁止：加 `UNKNOWN`；把保险种类/层序塞进本枚举（那是 `MOD-DUN` 的规则轴）

#### TYP-UI-SAVE-KIND  `EAnjiaoUiSaveKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**两类**）：`SAVE_MANUAL`（手动存档）、`LOAD_SLOT`（读档）
- 取值域语义：存档菜单两类意图（↑ `需/11-world 第 6.2.2 节`）；转调 `API-SAV-003`/`004`（`10-ARCH/15`）
- 谁写：`MOD-UI`；谁读：`MOD-SAV`；持久化：**N**
- 禁止：加 `AUTO`（自动存档由 `MOD-SAV` 触发点驱动，不经 UI 意图，`ARC-SAVEPIPELINE` D-5）；把 `TYP-SAVE-TRIGGER` 混入本枚举（那是存档触发种类，轴不同，R7）

> **复用既有枚举**：`TYP-DEATH-CHOICE`（`61` 第 2.13 节，B13）／`TYP-SLOT`（`61` 第 2.5 节，B5）／**`TYP-REST-KIND`（`61` 第 2.2 节，B3）／`TYP-ABILITY`（`61` 第 2.2 节，B3）／`TYP-DIFFICULTY`（`61` 第 2.10 节，B10）**——本批**只引用不新建**。

#### TYP-UI-CREATE-KIND  `EAnjiaoUiCreateKind`  [契约已定]（**B15 新增**）
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**两类**）：`NEW_GAME`（主菜单开新档，进创建界面）、`SUBMIT_CREATE`（五步选定提交，启动 `SEQ-CHAR-CREATE`）
- 取值域语义：创建界面两类意图（↑ `需/12-character 第 3.1.2d 节`）；转调 `AnjiaoGame` → `SEQ-CHAR-CREATE`（`50-SEQ/52`）
- 谁写：`MOD-UI`；谁读：`AnjiaoGame` 装配根；持久化：**N**（临时载荷）
- 禁止：加 `REROLL`／`RANDOM`（创建期**零随机**，`SEQ-CHAR-CREATE` I-C2）；把种族切成成员（仅人类纯白板、**零字段**，I-C6）

> **不建** `TYP-UI-PANEL`／`TYP-SETTING-ITEM`（界面清单与设置项 ⛔`OPEN-0249`/`OPEN-0253` 未立项，冻结即抢跑，L3）。**先攻零枚举**（⛔`OPEN-0235` ✅）。

## 3. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线：**不得给 ⛔`OPEN-0253` 填设置项清单/默认值**、**不得给 ⛔`OPEN-0248` 填默认键位表**、**不得给 ⛔`OPEN-0249` 填 HUD 布局/偏好项**。
- 把 `RUN-SETTINGS` 放进进度槽或迁移链（独立文件、独立小版本，`ADR-S-0003` D-5）；把难度放进本文件（属进度面 `RUN-SAVE-HEADER.Difficulty`，B7 D-8）；把键位映射塞进 `RUN-INP-ACTION-GATE`/`SEC-INP`（两类不混面）。
- 把派生量塞进 `RUN-SETTINGS`：当前生效键位／当前音量档／任何判定结论（grep 到即违例）；给设置面另立发号器。
- 在意图载荷里塞秒数/保费/惩罚金额/剩余比例/判定结论；把意图载荷落盘进任何 `RUN-*`；用 `FString` 传动作行 ID/槽位/死亡选择（槽名 `DisplayName` 除外）。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标当身份；建 `TYP-UI-PANEL`／`TYP-SETTING-ITEM` 枚举；建任何**先攻**节点（⛔`OPEN-0235` ✅已决）。
- 让 `MOD-UI` 写任一进度 `RUN-*`（设置面 writer 仅 `MOD-UI` 自己的 `RUN-SETTINGS`）；让模拟层反向调用 `MOD-UI`（`ARC-TOPOLOGY` B-2）。
- 在本文件写规则与数值（归 `30-CONTRACT/41` 与各权威契约组）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/32` 第 4 节）、写步序（归 `50-SEQ/56`）。