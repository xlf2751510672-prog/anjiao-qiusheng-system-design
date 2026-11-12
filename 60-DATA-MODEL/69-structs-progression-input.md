# 数据模型：结构体与运行时状态：职业成长 / 动作门控 / 成长配置表 / 动作配置表

<!--HEAD id="RUN-CLS-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-LEVEL-CAP INT-PROFICIENCY INT-HALF-CASTER INT-ACTION-SPEED INT-STAND-STILL INT-SAVE INT-DIE-ROLL FORM-STACK-01 INV-07 可运行必需"
  req_src="需/10-CORE/15-class.md 第 5.1 节 第 5.2 节 第 5.3 节 第 5.4 节 需/10-CORE/13-combat.md 第 2.3.4 节 第 2.3.8 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.2 节 第 6.2.3 节 需/20-SYSTEM/24-equip-item.md 第 5.2 节 需/40-INTERFACE.md"
  provides="TYP-* RUN-*" consumes="MOD-CLS MOD-INP MOD-CHR MOD-CHT MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/40-input-action.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/65-structs-combat.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0018 OPEN-0019 OPEN-0024 OPEN-0205 OPEN-0235"
-->

> 状态：`[设计中]`（2026-11-12 · B10）。本文件是 `62`／`65`／`66`／`67`／`68` 的**同族第六分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物，`68` = 生态，`69` = 成长与输入；`70` 经济势力起逐批立）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与 `62`／`65`／`66`／`67`／`68` 同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**（`ADR-S-0016` D-1/D-2）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。
> ⚠ **两个 `RUN-*` 按 writer 分家**：`RUN-CLS-PROGRESSION` writer = `MOD-CLS`、`RUN-INP-ACTION-GATE` writer = `MOD-INP` 门控侧（`ARC-OWNERSHIP` D-5，同 `67` 的 `SEC-FACILITY` 与 `68` 的 2.1／2.2 手法）；**两者同批交、共用一次 `schema_version` 递增**（`ADR-S-0016` D-6，同 B8 两面一递增先例）。
> ⚠ **可分配属性点不在本文件**：`DistributablePoints` 在 `62` 第 2.8 节 `RUN-CHR-ATTRIBUTES`，**唯一 writer 已由本批改为 `MOD-CHR`**（`ADR-S-0016` D-4；`MOD-CLS` 升级时经 **`API-CHR-014`**（B10 在 `32` 补的一条）请求加余额，不直接写）。**HP 上限不在本文件**（`MaxHp` 现算，`API-CHT-005`；✅已解除〔`ADR-0028`〕`OPEN-0225`）。**法术位不在本文件**（归 B11 `SEC-MGC`）。

## 1. 清单（B10）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-CLS-PROGRESSION` | `USTRUCT`（逐角色一份） | 第 2.1 节 | **Y** | `MOD-CLS` | `[契约已定]`（值 ⛔`OPEN-0008`/`OPEN-0019`；武器专精效果侧 ✅已解除〔`ADR-0028`〕`OPEN-0236`） |
| `RUN-INP-ACTION-GATE` | `USTRUCT`（World 级一份） | 第 2.2 节 | **Y** | `MOD-INP`（门控侧，`AnjiaoSim`） | `[契约已定]`（执行窗口可交；**冷却截止一项 ✅已解除〔`ADR-0028`〕`OPEN-0237` 写入归后续批次**；**B14 加两战斗态锚点字段**，`SEC-INP` 7→8，`ADR-S-0021` D-4） |
| 查询值与事件载荷（读数列于第 2.3 节，**两条事件载荷**） | `USTRUCT`（临时） | 第 2.3 节 | **N** | `MOD-CLS` / `MOD-INP` 派生 | `[契约已定]`（`TYP-COMBAT-STATE-READOUT` **完整判据 B14 已交** ✅已解除〔`ADR-0028`〕`OPEN-0238`） |
| `DT_ClassCfg` | DataTable RowStruct | 第 3.1 节 | N（随包静态） | 内容表管线 B6 + `MOD-CLS` 读 | `[契约已定]`（形状）；`XP-*`／`MASTERY-*` ⛔ 不准填值 |
| `DT_ActionCfg` | DataTable RowStruct | 第 3.2 节 | N（随包静态） | 内容表管线 B6 + `MOD-INP` 读 | `[契约已定]`（形状）；`ACTION-INTERVAL-*` 写入归后续批次、`COMBAT-*` 脱战秒数 `[初值]` ⛔`OPEN-0008` |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-CLS-PROGRESSION  `FAnjiaoClsProgression`  [契约已定]
> **角色成长面的唯一事实源。** 需求层「等级与经验／技能熟练／职业与子职／战斗风格／已用能力次数」五项待存（↑ `需/11-world 第 6.2.1 节`，`62` 第 3 节对账表已把指针交给本批）。**七类业务表里没有职业表** ⇒ 职业／子职／风格／能力／经验曲线一律以 `FName` 行 ID 指向 `DT_ClassCfg`（第 3.1 节），**不建 `TYP-CLASS`／`TYP-SUBCLASS`／`TYP-XP-SOURCE`／`TYP-LEVEL` 枚举**（`ADR-S-0016` D-8）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ClassRowId` | `FName` | 职业行 ID（`DT_ClassCfg` 的 `CLASS-*` 行）；空 = 尚未创建（`SEQ-CHAR-CREATE` 归 **B15**） | `MOD-CLS`（创建时选定，**终身不可改**） | `API-CLS-001`/`009`、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.1 节`（十二职业表 `[已定]`） |
| `Level` | `int32` | 当前职业等级（**事实**）；上限派生（查 `CLASS-CAP-*` 行），**不落盘** | `MOD-CLS`（`API-CLS-002` 升级） | `API-CLS-001`/`003`/`004`/`009`、`MOD-CHT`（HP 上限式的等级项）、`MOD-UI` | **Y** | ↑ `INT-LEVEL-CAP` · `需/15-class 第 5.2 节` |
| `XpTotal` | `int32` | 累计经验（**事实，只增不减**）；「距下一级还需多少」= 阈值 − 本值（派生，查 `XP-*` 行） | `MOD-CLS`（`API-CLS-002`） | `API-CLS-001`、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.3 节`（XP 曲线 `[已定]`，来源值 `[初值]` ⛔`OPEN-0019`） |
| `SubclassRowId` | `FName` | 子职行 ID（`SUBCLASS-*` 行）；空 = 未选（Lv3 起可选，**选定不可改**） | `MOD-CLS`（`API-CLS-005`） | `API-CLS-006`/`009`、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.1 节`（子职自行构建）· `第 5.3 节`（3/6/9/12 四档 `[已定]`，**具体分档 `[待定]`**） |
| `FightingStyleRowId` | `FName` | 战斗风格行 ID（`STYLE-*` 行）；空 = 未选（Lv1 三选一，**角色创建时选定不可更改**） | `MOD-CLS`（`API-CLS-005`） | `API-CLS-007`、`MOD-CHT`（经 `API-CHT-004` 注入 AC/攻击骰贡献项）、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.4 节`（Lv1 战斗风格 `[已定]`） |
| `WeaponMasteryRowId` | `FName` | 武器专精档位行 ID（`MASTERY-*` 行）；空 = 未选（Lv12）。**本批只存"选了哪一档"，效果侧一律不实现**（档位序未裁 ✅已解除〔`ADR-0028`〕`OPEN-0236`） | `MOD-CLS`（`API-CLS-005`） | `API-CLS-008`（**只回选择，不回效果**）、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.4 节` Lv12 · ✅已解除〔`ADR-0028`〕`OPEN-0236` |
| `ProficiencyRowIds` | `TArray<FName>` | 技能熟练行 ID 集（`PROF-*` 行，**只存选择**）；熟练加值派生（转调 `API-CHT-002 ProficiencyBonusOf(Level)`，本层不二次实现） | `MOD-CLS`（`API-CLS-010`） | `API-CLS-004`/`010`、`MOD-UI`、检定调用方 | **Y** | ↑ `INT-PROFICIENCY` · `需/15-class 第 5.3 节`（+2/+3/+4 三档 `[已定]`） |
| `FeatureUses` | `TMap<FName, int32>` | 键 = 职业能力行 ID（`FEATURE-*` 行）、值 = **本休息周期内已用次数**（事实）；上限与「每次长休恢复几次」派生（查 `FEATURE-*` 行）；清零经 `API-CLS-011 ResetFeatureUses(TYP-REST-KIND)`（`TYP-REST-KIND` **B3 已建**，`61` 第 2.2 节，本批只引用） | `MOD-CLS`（`API-CLS-012`/`011`） | `API-CLS-006`/`012`、`MOD-UI` | **Y** | ↑ `需/15-class 第 5.4 节`（回气「每次长休恢复使用次数」）· `需/13-combat 第 2.3.8 节` |
| `OnceXpKeys` | `TArray<FName>` | **一次性经验来源的已授予键集**（键 = `XP-SRC-*` 行 ID 与对象行 ID 的组合，如"某配方""某设施""某地牢房间""某群系"）；**只增不减**。七来源里四条是一次性（↑ `需/15-class 第 5.3 节`「同一配方只计一次」等），"给没给过"是事实、必须落盘；**集中在本字段而不是四家调用方各存一份**（`ADR-S-0016` D-8 推论五） | `MOD-CLS`（`API-CLS-002 GrantXpOnce`） | `API-CLS-002`（幂等短路判定）、`MOD-SAV` | **Y** | ↑ `需/15-class 第 5.3 节` 经验来源表 · `ADR-S-0016` D-8 推论五 |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

> **不落盘的成长侧派生量**：等级上限、距下一级还需 XP、熟练加值、施法者类别、12 级内最高环位、各能力剩余次数、可分配属性点余额（在 `62`，writer `MOD-CHR`）。**无发号器**——成长面逐角色一份、以角色身份寻址，不是可增删的实例集合；能力次数是计数、熟练与选择是行 ID 集、一次性键是组合行 ID，均不需要实例号。
> **先攻零字段**：用户 2026-11-12 裁定「本作没有先攻概念」（⛔`OPEN-0235` ✅已决）⇒ 本结构**不含**任何先攻加值／排序字段，`DT_ClassCfg` 也**不含**先攻行（`ADR-S-0016` D-7）。战士 Lv7「战斗直觉」的**「被偷袭时 AC +2」保留**（走 `FEATURE-*` 行 → `API-CHT-004`），其「遭遇开始 3s」窗口起点并入 ⛔`OPEN-0018`。

### 2.2 RUN-INP-ACTION-GATE  `FAnjiaoInpActionGate`  [契约已定]（writer = `MOD-INP` 门控侧）
> **动作锁定与站定的唯一事实源**，World 级一份（地牢与地表同一 World ⇒ 门控只有一份，`ADR-S-0003` D-4）。宿主 = `AnjiaoSim` 的 `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`（T1 节拍宿主，`ARC-TICK` D-2）；`SM-ACTION-LOCK` 的两态**由 `ActiveActionRowId` 派生**，**不另存状态位**（`40-STATE/43` 零持久化字段）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `ActiveActionRowId` | `FName` | 当前持锁动作行 ID（`DT_ActionCfg` 的 `ACTION-EXEC-*` 行）；空 = 空闲。**态由它派生**（空 ⇒ `IDLE`、非空且 `now < ExecEnd` ⇒ `LOCKED`） | `MOD-INP`（`API-INP-001 BeginAction`／`002 EndAction`） | `API-INP-003`/`004`/`005`、`MOD-UI`、`EVT-INP-001` 载荷 | **Y** | ↑ `INT-ACTION-SPEED` · `需/13-combat 第 2.3.4 节`（攻击动作一律锁移动 `[已定]`） |
| `ExecEndSimSeconds` | `int64` | 执行窗口截止**绝对模拟秒**；= 起锁时刻 + `ACTION-EXEC-*` 行时长。**恒定、不接受任何比率项**（加速只缩冷却、不缩执行，↑ `需/13-combat:89`/`:90` `[已定]`）；1 模拟秒 = 1 实时秒（`ADR-S-0008` D-1 `[技术值]`）⇒ **不经 `API-WRL-007`**（那是天／游戏日换算） | `MOD-INP`（起锁时一次写死，中途**不改写**） | `JOB-ACTION-TICK`（T1 到点解锁）、`API-INP-003`、`MOD-UI`（进度条） | **Y** | ↑ `INT-ACTION-SPEED` · `ADR-S-0016` D-1/D-5 · ⛔`OPEN-0016` |
| `StandStillSinceSimSeconds` | `int64` | 站定起点**绝对秒**；**任何移动即重写为哨兵**（重新起算）。「够不够 0.5 秒」是派生（`now − 本值 ≥ STAND-*` 行阈值） | `MOD-INP`（移动沿） | `API-INP-004`（出 `TYP-ADVANTAGE-SOURCE.STAND_SHORT`）、`API-CHT-006` 调用方 | **Y** | ↑ `INT-STAND-STILL` · `需/13-combat 第 2.3.2 节`（站定 `[已定]`，边界 ⛔`OPEN-0024`） |
| `CooldownEndByAction` | `TMap<FName, int64>` | 键 = 动作行 ID、值 = 冷却截止**绝对秒**；哨兵 = 该动作无冷却限制。✅已解除〔`ADR-0028`〕`OPEN-0237`：**本批永不写入本表**（基准值与合成式两读互斥、未裁）⇒ 首版**只有执行窗口、无冷却段**，缺行即 `SEQ-BOOT` 断言报号 | `MOD-INP`（裁决后才写） | `API-INP-001`（准入）、`API-INP-003` | **Y**（形状先交） | ↑ `需/13-combat 第 2.3.4 节`（执行 + 冷却 `[已定]`）· ✅已解除〔`ADR-0028`〕`OPEN-0237` · `ADR-S-0016` D-1 |
| `ReactionCooldownEndSimSeconds` | `int64` | 反应类动作冷却截止**绝对秒**（哨兵 = 无限制）；周期走 `ACTION-EXEC-*` 的反应行（↑ `需/13-combat 第 2.3.3 节` 每 6 秒 `[初值]`）。**与 `CooldownEndByAction` 分开存**：反应类是全角色一份、不按动作行分键 | `MOD-INP` | `API-INP-001`/`003` | **Y** | ↑ `需/13-combat 第 2.3.3 节` · ⛔`OPEN-0016` |
| `LastCombatAnchorSimSeconds` | `int64` | **最后战斗态锚点绝对秒**（B14 新增）；三锚点（攻击/受击/索敌）任一刷新它；**−1 = 无锚点**（哨兵，读档后态派生 `OUT_OF_COMBAT`）；战斗态 = `now − 本值 < COMBAT-*` 脱战秒数 ⇒ `IN_COMBAT` | `MOD-INP`（`API-INP-001` 攻击锚点／`007` 受击/索敌锚点） | `API-INP-005` | **Y** | ↑ `INT-COMBAT-STATE` · `ADR-S-0021` D-4 |
| `CombatEntryAnchorSimSeconds` | `int64` | **本次战斗进入锚点绝对秒**（B14 新增）；由 `OUT_OF_COMBAT` 转 `IN_COMBAT` 时写入，重甲持续战斗时长 = `now − 本值`（派生）；**−1 = 无进入锚点**（哨兵） | `MOD-INP`（`API-INP-001`/`007`） | `API-INP-005`（`SinceSimSeconds`） | **Y** | ↑ `INT-COMBAT-STATE`（重甲计时起点）· `ADR-S-0021` D-4 |
| `SchemaVersion` | `int32` | 同 2.1 | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

> **不落盘的门控侧派生量**：动作锁定态、战斗态、站定是否达标、执行剩余比例、冷却剩余时长。**零倒计时字段**（一律绝对 `SimSeconds`，`ADR-S-0008` D-3）。**无发号器**——门控是 World 级单例、动作以行 ID 寻址。
> **窗口不拆三段**：执行／冷却／收招三段拆分 ⛔`OPEN-0205`（需求层未裁）⇒ 本批**只交单段执行窗口**；将来加字段须**递增 `schema_version`**（`ADR-S-0016` D-1 推论四／`ADR-S-0013` D-3）。
> **战斗态不落盘状态位、锚点事实落盘**：`TYP-COMBAT-STATE` 由门控派生（`API-INP-005`），**完整判据 B14 已写实**（✅已解除〔`ADR-0028`〕`OPEN-0238`，`INT-COMBAT-STATE` `[已定]`：三锚点进入 + 最后锚点后脱战）⇒ `DT_ActionCfg.COMBAT-*` 行承载脱战秒数（`[初值]` 待校准）；**两锚点事实字段 `LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds` 落盘**（受击/索敌锚点可在非持锁期间发生、此时可存档 ⇒ 必须落盘，`ADR-S-0021` D-4），但**战斗态本身仍是派生读数、不另存状态位**。

### 2.3 查询值与事件载荷（**一律不落盘**）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-ACTION-INTENT` | 玩家意图（采集侧 → 门控侧的唯一入参） | `FName ActionRowId`、`int64 TargetInstanceId`、`TYP-CELL-KEY TargetCell`（`62` 第 2.4 节）、`int64 HeldItemInstanceId`；**零秒数、零判定结论**（`ADR-S-0003` D-1） | `MOD-INP` 采集侧（`AnjiaoPresentation`，B14） | `API-INP-001` |
| `TYP-ACTION-QUOTE` | 动作准入报价 | `bool bAllowed`、`FName BlockReasonRowId`、`int64 ExecEndSimSeconds`、`int64 CooldownEndSimSeconds`（✅已解除〔`ADR-0028`〕`OPEN-0237` 恒哨兵 + Development 断言）、`bool bStandStillRequired` | `API-INP-001` | `MOD-UI`、`SEQ-*`、四家发起方（采集侧/ECO/BLD/FOOD） |
| `TYP-ACTION-LOCK-READOUT` | 动作锁定读数 | `TYP-ACTION-LOCK-STATE State`（派生）、`FName ActiveActionRowId`、`int64 ExecEndSimSeconds`、`int32 RemainingRatioPermille`（千分比定点） | `API-INP-003` | `MOD-UI`（进度条与按钮禁用）、`MOD-INP` 采集侧 |
| `TYP-STAND-STILL-READOUT` | 站定读数 | `bool bStandingStill`、`int64 StandStillSinceSimSeconds`、`int32 RequiredDurationSimSeconds`（查 `STAND-*` 行）、`bool bSatisfied`（派生；**边界 ⛔`OPEN-0024`**） | `API-INP-004` | `API-CHT-006` 调用方（出 `TYP-ADVANTAGE-SOURCE.STAND_SHORT`）、`MOD-UI` |
| `TYP-COMBAT-STATE-READOUT` | 战斗态读数（**完整判据 B14 已交**） | `TYP-COMBAT-STATE State`、`int64 SinceSimSeconds`（= `CombatEntryAnchorSimSeconds`）、`bool bBlocksSave`（派生）；**判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`（`INT-COMBAT-STATE` `[已定]`）：三锚点进入（攻击/受击/索敌）+ 最后锚点后 `COMBAT-*` 脱战秒数**；重甲持续战斗时长 = `now − SinceSimSeconds`（派生） | `API-INP-005` | **`API-SAV-007 CanSaveNow()` 唯一闸门消费方**、`MOD-UI`（存档按钮）、`API-DUN-003`（撤离守卫）、换装链/回气/记忆窗口 |
| `TYP-LEVEL-READOUT` | 等级读数 | `FName ClassRowId`、`int32 Level`、`int32 LevelCap`（派生）、`int32 XpTotal`、`int32 XpToNext`（派生） | `API-CLS-001` | `MOD-UI`、`MOD-CHR`（升级 HP 回满 ✅已解除〔`ADR-0028`〕`OPEN-0225`） |
| `TYP-CASTER-READOUT` | 施法者类别读数 | `TYP-CASTER-KIND Kind`、`int32 MaxRing`（派生）、`TYP-ABILITY CastingAbility`、`bool bSubclassGrantsCasting`；**半施法者取整只出规则形状**（入参 = 全施法者同等级数量，由 B11 提供），本批不算最终环位 | `API-CLS-009` | B11 `MOD-MGC`（法术位）、`MOD-UI` |
| `TYP-FEATURE-READOUT` | 职业能力读数 | `FName FeatureRowId`、`int32 UsesSpent`、`int32 UsesCap`（派生）、`int32 UsesRemaining`（派生）、`TYP-REST-KIND ResetOn` | `API-CLS-006` | `MOD-UI`、`SEQ-ATTACK` |
| `TYP-XP-GRANT-OUTCOME` | 经验授予回报 | `int32 XpGranted`、`FName SourceRowId`（`XP-SRC-*` 行）、`int32 LevelsGained`、`bool bCapReached`（派生）、`bool bAlreadyGranted`（**一次性来源已授予过 ⇒ 短路**，`GrantXpOnce` 专用） | `API-CLS-002` | `SEQ-ATTACK`（击杀沿）、`MOD-UI`、`EVT-CLS-001` |
| `TYP-LEVEL-CHANGED` / `TYP-FEATURE-RESET` | 两条成长侧事件载荷 | 见 `30-CONTRACT/38` 第 3 节（**只带事实 + 绝对时刻，不带派生上限**） | `MOD-CLS` | 订阅方见 `38` 第 3 节（**可分配点不走事件**：`API-CLS-002` 直接调 `API-CHR-014` 请求加点） |
| `TYP-ACTION-LOCK-CHANGED` / `TYP-COMBAT-STATE-CHANGED` | 两条输入侧事件载荷 | 见 `30-CONTRACT/40` 第 3 节（**只带身份 + 态 + 绝对时刻，不带判定过程**） | `MOD-INP` | 订阅方见 `40` 第 3 节 |

> **不改 `65` 的战斗载荷**：命中流程需要 `TYP-ATTACK-INTENT` 带 `InstanceId`（`65` 第 2.6 节 `:119` 已预留「将来只加一列、签名与调用方不动」的手法），但 `API-CHT-006` **整条** ✅已解除〔`ADR-0028`〕`OPEN-0224` 停 `[设计中]`、本批无消费方 ⇒ **加列与该号裁决同批做**，本批只在 `TYP-ACTION-INTENT` 侧持 `TargetInstanceId`。
> **不新造投射物／声响沿**：`API-ITEM-017 SpendProjectile` 已由 `MOD-ITEM` 发 `EVT-ITEM-005`（`34` 第 3 节，`MOD-ECO` 已订阅做声响与惊动）⇒ B10 命中流程**只调一次** `API-ITEM-017`，**不建第二条消耗或声响事件**（`ADR-S-0016` D-3）。

### 2.4 枚举（定义在 `61` 第 2.10 节，本文件只引用）

- 本批切**四条**：`TYP-DIFFICULTY`（两成员 `HARDCORE`／`SIMPLE`，↑ `需/11-world 第 6.1 节` 难度分级表 `[已定]`；**落盘**，作 `RUN-SAVE-HEADER` 的难度字段，`10-ARCH/15` 第 2.3 节的 `FName` 占位就此兑现）· `TYP-CASTER-KIND`（四成员，↑ `需/15-class 第 5.1 节`「是否施法者」列）· `TYP-COMBAT-STATE`（**只两成员** `OUT_OF_COMBAT`／`IN_COMBAT`，**判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`**）· `TYP-ACTION-LOCK-STATE`（`IDLE`／`LOCKED`，派生）。
- **`TYP-REST-KIND` B3 已建**（`61` 第 2.2 节），本批**只引用不新建**。
- **不建** `TYP-CLASS`／`TYP-SUBCLASS`／`TYP-XP-SOURCE`／`TYP-LEVEL`（需求层未立项取值域，`ADR-S-0016` D-8；`TYP-LEVEL` 更是把 `int32` 值域包装成枚举、零信息量）。
- ⚠ **`TYP-DIFFICULTY` ≠ `TYP-REGION-DIFFICULTY`**（B2，`61` 第 2.1 节，↑ `INT-ZONE-DIFFICULTY` 区域危险档）：前者是**玩家选的游戏模式**（硬核／简单，落盘）、后者是**位置查得的区域档**（不落盘），**禁止互填**（R7）。

## 3. `DT_ClassCfg` / `DT_ActionCfg`（RowStruct 形状本批定，**值一律留空**）

- 两张都是**本层技术配置表**，不是需求层八类表（七类业务表 + `TAB-ASSETS`）⇒ 不参与 `30-SCHEMA` 列名口径、不参与 `TAB-ASSETS` 绑定口径（同 `DT_GameCalendar`／`DT_CombatCfg` 手法）。**七类业务表里没有职业表**，这是本表存在的唯一理由。
- 审计列 `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）；比率类一律 `int32` **千分比定点**（`ADR-S-0012` D-3，同 `DT_CombatCfg`）。
- **全部行组只定"列与行 ID 形状"**，值由内容批次落表（⛔`OPEN-0008`）；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1）。

### 3.1 `DT_ClassCfg`（RowStruct `FAnjiaoClsCfgRow`；行 ID `CLS-<Kind>-<域>-<档>`）

| 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|
| `CLASS-*` / `CLASS-CAP-*` | `API-CLS-001`/`009` | 十二职业逐行：生命骰、每级 HP 固定值、施法属性、熟练豁免、施法者类别（`TYP-CASTER-KIND`）、12 级内最高环位、等级上限 | `[契约已定]` 形状（值 ⛔`OPEN-0008`；表内容 ↑ `需/15-class 第 5.1 节` `[已定]`） |
| `XP-*` | `API-CLS-001`/`002` | 1→12 级经验阈值曲线 | `[契约已定]` 形状（曲线 ↑ `需/15-class 第 5.3 节` `[已定]`，值 ⛔`OPEN-0008`） |
| `XP-SRC-*` | `API-CLS-002` | 七条经验来源逐行：来源行 ID + 授予值 + **是否一次性**列（四条一次性来源走 `GrantXpOnce` + `OnceXpKeys`，第 2.1 节）。**本批只接击杀一个调用方**（`SEQ-ATTACK`），其余六来源调用点在 B8/B9/B12/B13（`ADR-S-0016` D-8 推论一，属分工问题、不立号；待接清单在 `25-class` 第 8 节） | `[契约已定]` 形状（来源值 `[初值]` ⛔`OPEN-0019`、行值 ⛔`OPEN-0008`） |
| `FEATURE-*` | `API-CLS-006`/`011`/`012` | 职业能力逐行：解锁等级、使用次数上限、恢复节拍（`TYP-REST-KIND`）、效果贡献项类型。**不含任何先攻行**（⛔`OPEN-0235` ✅已决）；Lv7「战斗直觉」只留「被偷袭时 AC +2」，窗口起点 ⛔`OPEN-0018` | `[契约已定]` 形状（值 ⛔`OPEN-0008`） |
| `STYLE-*` | `API-CLS-005`/`007` | 战斗风格三选一逐行：防御／攻击／双武器 + 贡献项（走 `API-CHT-004`／`API-CHT-003`，本表不写合成式） | `[契约已定]` 形状（值 ⛔`OPEN-0008`） |
| `SUBCLASS-*` | `API-CLS-005`/`006` | 子职逐行：所属职业、四档解锁位（3/6/9/12）、能力行 ID 集 | `[契约已定]` 形状（**具体分档 `[待定]`** ⇒ 只留列、不填档；值 ⛔`OPEN-0008`） |
| `PROF-*` | `API-CLS-004`/`010` | 技能熟练行清单 + 各职业可选集 | `[契约已定]` 形状（值 ⛔`OPEN-0008`） |
| ⛔ `MASTERY-*` | `API-CLS-008` | 武器专精档位序与效果 | ✅已解除〔`ADR-0028`〕`OPEN-0236`（档位序未裁）/`OPEN-0008`，**整组空列**；本批只交**选定入口**与 `WeaponMasteryRowId` 字段 |

### 3.2 `DT_ActionCfg`（RowStruct `FAnjiaoActionCfgRow`；行 ID `ACT-<Kind>-<域>-<档>`）

| 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|
| `ACTION-EXEC-*` | `API-INP-001`/`002`/`003` | 逐动作**执行时长**（秒）+ 是否攻击类（`bIsAttack`，供 `API-INP-005` 的下界口径用）+ 是否锁移动 | `[契约已定]` 形状（↑ `需/13-combat:78`「约 2 秒」；值 ⛔`OPEN-0008`/`OPEN-0016`） |
| `ACTION-INTERVAL-*` | `API-INP-001` | 攻击间隔基准值（= 该动作冷却时长，↑ `需/13-combat 第 3.2.6 节` 逐武器间隔初值表）+ 乘法式合成（`×(1−X%)×(1−Y%)`） | ✅已解除〔`ADR-0028`〕`OPEN-0237`（需求库第二十七批已裁：间隔=冷却、执行独立、乘法式成立）；**写入实现归后续批次**，本批 `CooldownEndByAction` 仍不写入；行值 `[初值]` ⛔`OPEN-0008`/`OPEN-0016` |
| `ACTION-RELOAD-*` | `API-INP-001`/`003` | 远程装填时长（**装填是攻击间隔的一部分**，↑ `需/36b-weapons:220`） | `[契约已定]` 形状（重弩 2.5 秒 ↑ `需/36b-weapons:217`〔`OPEN-0191` ✅〕；值 ⛔`OPEN-0008`） |
| `STAND-*` | `API-INP-004` | 站定时长阈值 + 豁免位（弩免站定 ↑ `OPEN-0191` ✅） | `[契约已定]` 形状（阈值 ↑ `需/13-combat 第 2.3.2 节` `[已定]`；**成立边界 ⛔`OPEN-0024`** ⇒ 只留列、判定归调用方） |
| `SWAP-LOCK-*` | `API-INP-001`（换装准入） | 槽位 → 换装动作行 ID 的映射 + **指向 `DT_ItemCfg.SWAP-*` 行的引用列**（`SwapRowId`）；**耗时与"战斗内是否允许"的唯一真源在 `MOD-ITEM` 的 `SWAP-*` 行**（`ADR-S-0011` 第 81 行、`TYP-SWAP-QUOTE` 见 `66` 第 2.7 节），本表**不复制秒数、不复制准入位** | `[契约已定]` 形状（↑ `需/24-equip-item 第 5.2 节` 换装耗时表；值 ⛔`OPEN-0008`）。⚠ **本批零调用方**：`TYP-SWAP-QUOTE` 只由写入口 `API-ITEM-007`/`008` 产出、**无只读报价面** ⇒ "先报价后起锁"的顺序归 **B14 换装链**（`20-MODULE/33` 第 8.1 节）；护甲饰品的「**非战斗**才可换」分支**本批不消费战斗态读数**（✅已解除〔`ADR-0028`〕`OPEN-0238`） |
| `COMBAT-*` | `API-INP-005` | 战斗态**脱战秒数**（最后锚点后 N 秒无新锚点即脱战，↑ `INT-COMBAT-STATE` 5 秒 `[初值]`）；进入锚点（攻击/受击/索敌）是规则、已在 `API-INP-005`/`007` 写实，本行只承载脱战秒数 | `[契约已定]` 形状（✅已解除〔`ADR-0028`〕`OPEN-0238`，`INT-COMBAT-STATE` `[已定]`；脱战秒数值 `[初值]` ⛔`OPEN-0008` 待校准）；`API-INP-005` **完整判据 B14 已交** |

> **法术位表不在本文件**（归 B11 `SEC-MGC`）；`API-CLS-009` 只出施法者类别 + 最高环位 + 半施法者取整的**规则形状**（↑ `INT-HALF-CASTER` `[已定]`：减半后四舍五入、至少 0、12 级内最高 3 环），入参「全施法者同等级数量」由 B11 提供 ⇒ **避免依赖倒置**（`MOD-CLS` 不反向依赖 `MOD-MGC`）。

## 4. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线：**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0237` 提前写冷却段实现（归后续批次）**、**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0236` 填武器专精档位序**、**不得给 ⛔`OPEN-0016`/`OPEN-0019`/`OPEN-0008` 提前落任何行值**（含 `COMBAT-*` 脱战秒数）。战斗态判据已由需求层裁决（`INT-COMBAT-STATE`），本文件只存锚点事实字段、不自创判据。
- 把派生量塞进任一 `RUN-*`：`LevelCap`／`XpToNext`／`ProficiencyBonus`／`CasterKind`／`MaxRing`／`FeatureUsesRemaining`／`ActionLockState`／`CombatState`／`bStandStillSatisfied`／`CooldownRemaining`／`RemainingRatio`（grep 到即违例）。
- 重定义 `RUN-CHR-ATTRIBUTES`／`DistributablePoints`（在 `62`，writer **`MOD-CHR`**）· `TYP-ATTACK-INTENT`／`TYP-STACK-CONTRIBUTION`（在 `65`）· `TYP-CELL-KEY`（在 `62`）· `RUN-SPOILAGE`（在 `66`）；给成长面或门控另立发号器；把 HP 上限或法术位塞进本文件。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标当身份；用 `FString` 传职业／子职／风格／能力／动作／熟练／难度／施法者类别。
- 让 `MOD-CLS` 写 `DistributablePoints`（writer 唯一 `MOD-CHR`，`ADR-S-0016` D-4）；让 `MOD-INP` 采集侧（`AnjiaoPresentation`）持锁或写 `RUN-INP-ACTION-GATE`（门控侧在 `AnjiaoSim`，`ADR-S-0003` D-1）；让 `MOD-UI` 写任一字段或自造脱战计时器（`ADR-S-0003` D-2 推论四）。
- 建任何**先攻**节点／字段／枚举／入口／接缝（⛔`OPEN-0235` ✅已决，用户裁定取消）；建 `TYP-CLASS`／`TYP-SUBCLASS`／`TYP-XP-SOURCE`／`TYP-LEVEL` 枚举；把 `TYP-DIFFICULTY` 与 `TYP-REGION-DIFFICULTY` 混用；把执行窗口拆三段（⛔`OPEN-0205`）。
- 新造第二条投射物消耗沿或声响沿（唯一在 `API-ITEM-017` → `EVT-ITEM-005`）；让 `ExecEndSimSeconds` 接受比率项（加速只缩冷却，↑ `需/13-combat:89`/`:90`）。
- 在本文件写规则与数值（归 `30-CONTRACT/38`／`40`）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/25`／`33`）、写状态迁移守卫（归 `40-STATE/43`）、写步序（归 `50-SEQ/54`）。