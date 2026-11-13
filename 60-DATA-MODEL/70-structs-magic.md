# 数据模型：结构体与运行时状态：法术位 / 增益位 / 法术配置表

<!--HEAD id="RUN-MGC-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-SPELL-SLOT INT-SPELL-DC INT-CONCENTRATION INT-SPELL-COOLDOWN INT-HALF-CASTER INT-BUFF-SLOT INT-RING-TIER INT-SAVE FORM-STACK-01 INV-07 可运行必需"
  req_src="需/10-CORE/14-magic.md 第 4.1~4.6 节 需/10-CORE/12-character.md 第 3.5.1 节 第 3.5.4 节 需/20-SYSTEM/22-food.md 第 4.1 节 需/20-SYSTEM/24-equip-item.md 第 7.2 节 需/40-INTERFACE.md INT-SPELL-SLOT INT-BUFF-SLOT"
  provides="TYP-* RUN-*" consumes="MOD-MGC MOD-FOOD MOD-ITEM MOD-CLS MOD-CHR MOD-CHT MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 20-MODULE/24-magic.md 40-STATE/46-concentration.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/69-structs-progression-input.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0017-magic-buff-slots.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0021 OPEN-0030 OPEN-0241 OPEN-0242 OPEN-0243"
-->

> 状态：`[设计中]`（2026-11-12 · B11）。本文件是 `62`／`65`／`66`／`67`／`68`／`69` 的**同族第七分册**（`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，`66` = 容器物品，`67` = 设施与食物，`68` = 生态，`69` = 成长与输入，`70` = 法术与增益）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与 `62`／`65`／`66`／`67`／`68`／`69` 同源：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`（`ARC-OWNERSHIP` D-3）；② 引用逻辑实体与内容行只用 `FName` 行 ID + `int64` 实例号；③ **派生量不落盘**（`ADR-S-0017` D-1/D-4）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。
> ⚠ **两个 `RUN-*` 同 writer（`MOD-MGC`）⇒ 一面两节点**（`SEC-MGC` #18，同 `SEC-WORLD` 手法）；**冷却/恢复/增益的到期项不在本文件**（在 `62` 第 2.6 节 `RUN-EXPIRY-QUEUE`，随 `SEC-EXPIRY` #2 落盘）。**法术内容行不在本文件**（七类业务表 `SPELLS` 归 `63` 第 2.5 节 `TYP-SPELL-ROW`，不新建业务表）。

## 1. 清单（B11）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-SPELL-SLOTS` | `USTRUCT`（逐角色一份） | 第 2.1 节 | **Y** | `MOD-MGC` | `[契约已定]`（值 ⛔`OPEN-0008`/`OPEN-0021`；恢复调度 ⛔`OPEN-0242`、记忆窗口 ⛔`OPEN-0243`） |
| `RUN-BUFF-SLOTS` | `USTRUCT`（逐角色一份） | 第 2.2 节 | **Y** | `MOD-MGC` | `[契约已定]`（增益数值 ⛔`OPEN-0008`） |
| `TYP-BUFF-ENTRY` | `USTRUCT`（载荷成员） | 第 2.2 节 | **Y**（随 `RUN-BUFF-SLOTS`） | `MOD-MGC`（经 `API-MGC-012`） | `[契约已定]`（形状） |
| 查询值与事件载荷（读数列于第 2.3 节） | `USTRUCT`（临时） | 第 2.3 节 | **N** | `MOD-MGC` 派生 | `[契约已定]` |
| `DT_MgcCfg` | DataTable RowStruct | 第 3 节 | N（随包静态） | 内容表管线 B6 + `MOD-MGC` 读 | `[契约已定]`（形状）；`CONCENTRATION-*` 窗口组 ⛔`OPEN-0241`、全部行值 ⛔`OPEN-0008` |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-SPELL-SLOTS  `FAnjiaoSpellSlots`  [契约已定]
> **法术资源面的唯一事实源。** 需求层「法术位／单法术冷却的绝对截止／增益位内容」三项待存（↑ `需/11-world 第 6.2.1 节`，`10-ARCH/15` 第 2.2 节 `SEC-MGC` 行）。**存"已用"不存"剩余"**（`ADR-S-0017` D-1）：每环上限派生、剩余 = 上限 − 已用，迁移补空集即满法术位、零反推配置表。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SpentSlots` | `TMap<int32, int32>` | 键 = 环位（1–6，**`int32` 不建枚举**）、值 = 该环**已用数**（事实，≥0）；**剩余 = 上限 − 已用**（上限查 `SLOT-CAP-*` 行按等级 + 施法者类别现算，半施法者逐环减半四舍五入、最高 3 环）；空 `TMap` = 零消耗 = 满 | `MOD-MGC`（唯一：`API-MGC-004` 消耗 ++／`API-MGC-005` 恢复完成 --） | `API-MGC-003`（读数）、`MOD-UI`、`MOD-SAV` | **Y** | ↑ `INT-SPELL-SLOT` · `INT-HALF-CASTER` · `需/14-magic 第 4.4 节` 法术位数量表 |
| `MemorizedSpellRowIds` | `TArray<FName>` | 记忆法术行 ID 集（→ `DT_Spells` 行）；**只存选择**，容量 = 等级 + 施法属性调整值 + 4（取整下限，派生查 `MEMORIZE-*` 行）；**选取/更换窗口 ⛔`OPEN-0243`**（本批零调用方） | `MOD-MGC`（`API-MGC-007`） | `API-MGC-003`、`QuoteCast`（须已记忆）、`MOD-UI` | **Y** | ↑ `需/14-magic 第 4.1 节` 记忆法术位公式 · ⛔`OPEN-0243` |
| `ConcentrationSpellRowId` | `FName` | 当前专注法术行 ID；空 = 无专注。**专注态由它派生**（空 ⇒ `NONE`、非空 ⇒ `CONCENTRATING`，`TYP-CONCENTRATION-STATE`），**零落盘状态位**；同时仅一个（施放新专注替换旧的） | `MOD-MGC`（`SM-CONCENTRATION`：施放替换／到期清空／死亡清空） | `API-MGC-008`（专注读数）、`API-MGC-011`（解除）、`MOD-UI`、休息链（B15 判能否长休） | **Y** | ↑ `INT-CONCENTRATION` · `需/14-magic 第 4.3 节` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（≠ header 即断言报号，不参与迁移分派） | `MOD-SAV`（写入盖章） | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

> **不落盘的法术侧派生量**：每环法术位上限、每环剩余、记忆容量、施法者类别与最高环位（读 `API-CLS-009`）、专注态、各法术冷却剩余、恢复剩余时长。**无发号器**——法术位逐角色一份以身份寻址、增益以 `SourceId` 寻址、记忆是行 ID 集。
> **冷却/恢复不在本结构持字段**：单法术冷却截止 = `RUN-EXPIRY-QUEUE` 的 `EXP-COOLDOWN` 项、恢复完成 = `EXP-RECOVERY` 项（`62` 第 2.6 节），均随 `SEC-EXPIRY` 落盘；"冷却好/恢复完"是 `now` vs 队列截止的派生读数（`ADR-S-0017` D-2）。**本结构零倒计时字段**。
> **建造侧不占法术位**（`OPEN-0075` ✅已决）：`SPELL_SLOT` 驱动设施的激活走施法入口消耗，`MOD-BLD` 对 `SpentSlots` 的赋值点 = 0（`GWT-MGC-02`）。

### 2.2 RUN-BUFF-SLOTS  `FAnjiaoBuffSlots`  [契约已定]（writer = `MOD-MGC`）
> **增益位面的唯一事实源**，法术与料理/消耗品**共用**（`ADR-S-0017` D-4）。**三独立来源槽**（料理/药剂/灵药，各 0 或 1，↑ `需/24-equip-item 第 7.2 节`）+ **法术增益列表**（无固定槽数，共存由 `FORM-STACK-01` 约束）。`MOD-FOOD`/`MOD-ITEM` **零槽字段**，只经 `API-MGC-012` 转交增益请求。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `SourceSlots` | `TMap<TYP-BUFF-SLOT-KIND, TYP-BUFF-ENTRY>` | 键 = 三独立槽（`MEAL`/`POTION`/`ELIXIR`）、值 = 该槽当前增益（0 或 1）；**同槽顶替、三槽互不顶替**；空槽无条目 | `MOD-MGC`（唯一：`API-MGC-012` 注入／`013` 撤销／到期回调） | `API-MGC-014`（读数）、`API-MGC-015`（贡献项）、`MOD-UI` | **Y** | ↑ `INT-BUFF-SLOT` · `需/24-equip-item 第 7.2 节` |
| `SpellBuffs` | `TArray<TYP-BUFF-ENTRY>` | 法术增益列表（**无固定槽数**）；专注法术另受"同时仅一个"约束（D-3）；同维度跨来源由 `API-CHT-003` 取最高/连乘 | `MOD-MGC`（唯一） | 同上 | **Y** | ↑ `INT-BUFF-SLOT`（与法术 buff 可共存）· `FORM-STACK-01` |
| `SchemaVersion` | `int32` | 同 2.1 | `MOD-SAV` | `MOD-SAV` | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

#### TYP-BUFF-ENTRY  `FAnjiaoBuffEntry`  [契约已定]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `BuffRowId` | `FName` | 增益定义行 ID（→ `DT_MgcCfg.BUFF-*`）；贡献项与数值由该行派生、**不落盘** | 投递方经 `API-MGC-012` | 贡献项收集、`MOD-UI` | **Y** | ↑ `INT-BUFF-SLOT` |
| `SourceKind` | `TYP-BUFF-SOURCE` | 来源四类（`MEAL`/`POTION`/`ELIXIR`/`SPELL`）；决定落哪个槽（前三）或列表（法术） | 同上 | 槽分派、抗性渠道校验 | **Y** | ↑ `需/24-equip-item 第 7.2 节` |
| `SourceId` | `FName` | 全局唯一身份（料理实例/消耗品实例/法术施放身份）；`API-MGC-013` 按它撤销、幂等 | 同上 | 撤销与审计 | **Y** | ↑ `可运行必需`（`ARC-OWNERSHIP` D-3） |
| `ExpireSimSeconds` | `int64` | 绝对到期模拟秒；**−1 = 至长休/死亡/显式撤销**（灵药"至下次长休"用 −1，不用 0）；到期投 `EXP-BUFF` 项 | 同上（经 `API-WRL-007` 换算） | `JOB-EXPIRY-TICK`（到期清除）、`API-MGC-014`（剩余派生） | **Y** | ↑ `INT-GAME-DAY` · `需/22-food 第 4.1 节`（到期空置无惩罚） |

> **不落盘的增益侧派生量**：贡献项数值（查 `BUFF-*` 行）、各槽剩余时长、合算结果（`API-CHT-003`）、"是否被同维度压制"（逐池明细）。**吃无增益料理不清 buff**：`API-MGC-012` 对空请求短路（`ADR-S-0017` D-4 推论二），不由 `MOD-FOOD` 实现。**食物不给抗性**：`SourceKind=MEAL` 的抗性/免疫/易伤贡献项拒绝注入（↑ `需/22-food FB7`）。
> **清空三路径**：到期（`EXP-BUFF` 回调）／死亡（`EVT-CHT-002`）／长休（`EVT-CHR-002` LONG）——三者都经 `MOD-MGC` 统一清，专注法术一并清（`ADR-S-0017` D-3 推论三）。

### 2.3 查询值与事件载荷（**一律不落盘**）

| 节点 | 用途 | 关键成员（类型） | 生产者 | 消费者 |
|---|---|---|---|---|
| `TYP-SPELL-SLOT-READOUT` | 法术位读数 | `TMap<int32,int32> CapByRing`（派生上限）、`TMap<int32,int32> RemainingByRing`（派生剩余）、`TYP-CASTER-KIND Kind`、`int32 MaxRing`、`int32 MemorizeCap`（派生）、`TArray<FName> Memorized` | `API-MGC-003` | `MOD-UI`、`QuoteCast` |
| `TYP-CAST-QUOTE` | 施法准入报价 | `bool bAllowed`、`FName BlockReasonRowId`、`int32 SlotCost`（环位，戏法=0）、`int32 VigorCost`、`int64 ExecEndSimSeconds`（动作速度）、`int64 CooldownEndSimSeconds`（派生） | `API-MGC-009` | `MOD-UI`、施法编排 |
| `TYP-CONCENTRATION-READOUT` | 专注读数 | `TYP-CONCENTRATION-STATE State`（派生）、`FName ConcentrationSpellRowId`、`int64 ExpireSimSeconds`（该法术增益到期） | `API-MGC-008` | `MOD-UI`、休息链（B15）、`API-MGC-011` |
| `TYP-BUFF-READOUT` | 增益位读数 | `TMap<TYP-BUFF-SLOT-KIND,TYP-BUFF-ENTRY> SourceSlots`、`TArray<TYP-BUFF-ENTRY> SpellBuffs`、逐条剩余时长（派生） | `API-MGC-014` | `MOD-UI`（图标+剩余） |
| `TYP-SPELL-CAST` / `TYP-CONCENTRATION-CHANGED` / `TYP-BUFF-CHANGED` / `TYP-SLOT-RECOVERED` | 四条法术侧事件载荷 | 见 `30-CONTRACT/36` 第 3 节（**只带身份 + 绝对时刻，不带派生上限/结算结果**） | `MOD-MGC` | 订阅方见 `36` 第 3 节 |

> **不改 `65` 的战斗载荷**：法术攻击骰经 `API-CHT-006 ResolveAttack`（B4，`TYP-ATTACK-INTENT` 带法术行 ID），DC 经 `API-MGC-001`；本批**不新建第二条命中/伤害路径**（`INV-01`/`INV-02`）。

### 2.4 枚举（定义在 `61` 第 2.11 节，本文件只引用）

- 本批切**三条**：`TYP-BUFF-SLOT-KIND`（三成员 `MEAL`/`POTION`/`ELIXIR`，↑ `需/24-equip-item 第 7.2 节` 三独立槽）· `TYP-BUFF-SOURCE`（四成员 `MEAL`/`POTION`/`ELIXIR`/`SPELL`）· `TYP-CONCENTRATION-STATE`（两成员 `NONE`/`CONCENTRATING`，派生）。
- **`TYP-EXPIRY-CATEGORY` 补第八成员 `RECOVERY`**（`61` 第 2.1 节，`EXP-RECOVERY` 法术位恢复完成，`ADR-S-0017` D-2）；`TYP-CASTER-KIND`（B10 第 2.10 节）／`TYP-SPELL-RESOLUTION`（B6 第 2.6 节）／`TYP-RING-BLOCK-TIER`（B3 第 2.3 节）**只引用不新建**。
- **不建** `TYP-SPELL-LEVEL`／`TYP-BUFF-ID`（环位 = `int32`、增益 = `FName` 行 ID，值域包装零信息量，`ADR-S-0017` D-8）；**先攻零枚举**（⛔`OPEN-0235` ✅已决）。

## 3. `DT_MgcCfg`（RowStruct 形状本批定，**值一律留空**）

- 本表是**本层技术配置表**（第十张，`63:30` 九→十），不是需求层八类表 ⇒ 不参与 `30-SCHEMA` 列名口径、不参与 `TAB-ASSETS` 绑定口径（同 `DT_ClassCfg`／`DT_ActionCfg` 手法）。**七类业务表的 `SPELLS` 归 `63` 第 2.5 节派生、不新建业务表**；本表只承载"法术位数量/恢复/冷却/专注/增益/记忆"等**规则参数**，与 `TYP-SPELL-ROW`（逐法术内容）分家。
- 审计列 `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）；比率类一律 `int32` **千分比定点**（`ADR-S-0012` D-3）。
- **全部行组只定"列与行 ID 形状"**，值由内容批次落表（⛔`OPEN-0008`/`OPEN-0021`）；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1）。

### 3.1 `DT_MgcCfg`（RowStruct `FAnjiaoMgcCfgRow`；行 ID `MGC-<Kind>-<域>-<档>`）

| 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|
| `SLOT-CAP-*` | `API-MGC-003`/`004`/`005` | 1–12 级 × 1–6 环法术位数量（**全施法者表**）；半施法者逐环减半四舍五入、最高 3 环由 `API-MGC` 现算（↑ `INT-HALF-CASTER`） | `[契约已定]` 形状（表 ↑ `需/14-magic 第 4.4 节` `[已定]`，值 ⛔`OPEN-0008`/`OPEN-0021` 校准） |
| `SLOT-RECOVERY-*` | `API-MGC-005`/`006` | 逐环恢复饥饿成本（2×N）与恢复时长（5×N 秒）；阈值（饥饿<50 不恢复／理智<80 阻偏高阶／<20 全阻）**读 `API-CHR-007` 闸门位，不在本表** | `[契约已定]` 形状（↑ `需/12-character 第 3.5.1 节`；值 ⛔`OPEN-0008`）；**调度 ✅`OPEN-0242` 已决**（串行低→高＋长休全环位绕阈值，第三十六批同步） |
| `CONCENTRATION-*` | `SM-CONCENTRATION` | 受击豁免阈值（**20% MaxHp**，✅`OPEN-0241` 已决 30%→20%）+ DC 参数（10 或伤害一半取高）；**单次不累计、无窗口**（窗口组不再需要） | 阈值与 DC `[已定]`（↑ `需/14-magic 第 4.3 节`，需求库第三十一批 D-1）；~~原"窗口组 ⛔OPEN-0241 空列、首版只交单次下界"~~ 作废留痕（第三十六批同步） |
| `BUFF-*` | `API-MGC-012`/`015` | 逐增益定义行：贡献项（`TYP-STACK-CONTRIBUTION` 形状：池/类型/值/来源）+ 时长；料理 12 类（↑ `需/22-food 第 4.3 节`）/药剂/灵药/法术增益 | `[契约已定]` 形状（值 ⛔`OPEN-0008`；料理数值 `[初值]`） |
| `MEMORIZE-*` | `API-MGC-007` | 记忆容量公式参数（+4 常数、取整下限）；**选取/更换窗口 ✅`OPEN-0243` 已决**（随时可换：非战斗 ∧ 未专注，守卫读 `API-INP-005`/`008`） | `[契约已定]` 形状（公式 ↑ `需/14-magic 第 4.1 节`；窗口 ✅已决，第三十六批同步） |
| `CD-*` | `API-MGC-009`/`010` | 戏法全局冷却（2s）/单法术冷却（20s）/反应类冷却（20s）；加速比率经 `API-CHT-003` 合算、**本表只存基础值** | `[契约已定]` 形状（↑ `需/14-magic 第 4.5 节` `[已定]`；值 ⛔`OPEN-0008`） |
| `SPELL-FLAG-*` | `API-MGC-009`/`010` | 逐法术分类标记：是否反应类（无动作速度）/是否仪式类（长时施法）；**业务表无此列 ⇒ 落本技术配置行**（`ADR-S-0017` D-7） | `[契约已定]` 形状（分类语义 ↑ `需/14-magic 第 4.5 节`；值 ⛔`OPEN-0008`；反应触发窗口 ⛔`OPEN-0018`） |

> **法术位表不在 `69`**（B10 已声明归 B11 `SEC-MGC`）；`API-CLS-009` 只出施法者类别 + 最高环位 + 半施法者取整规则形状，**逐环数量表在本表**（`ADR-S-0017` D-5）⇒ `MOD-CLS` 不反向依赖 `MOD-MGC`。

## 4. 不许出现的写法

- 复述需求层数值（应写 `↑`）；给未定项拍值（L3）——本文件红线：**不得给 ⛔`OPEN-0241` 自定专注窗口 N 秒**、**不得给 ⛔`OPEN-0242` 自定恢复并行/顺序或长休恢复数量**、**不得给 ⛔`OPEN-0243` 自定记忆选取窗口**、**不得给 ⛔`OPEN-0008`/`OPEN-0021` 提前落任何行值**。
- 把派生量塞进任一 `RUN-*`：`CapByRing`／`RemainingByRing`／`MemorizeCap`／`ConcentrationState`／`CooldownRemaining`／`BuffRemaining`／贡献项数值（grep 到即违例）。
- 存"剩余法术位"而非"已用"（迁移须反推配置表，违 `ADR-S-0013` D-4）；给法术位/增益另立发号器；把冷却/恢复/增益到期时刻存进本文件（在 `RUN-EXPIRY-QUEUE`）；把法术内容行写进本文件（在 `63` `TYP-SPELL-ROW`）。
- 用 `TObjectPtr<AActor>`／`AActor*`／数组下标当身份；用 `FString` 传法术/增益/环位/施法者类别；建 `TYP-SPELL-LEVEL`／`TYP-BUFF-ID` 枚举；建任何**先攻**节点（⛔`OPEN-0235` ✅已决）。
- 让 `MOD-FOOD`／`MOD-ITEM`／`MOD-BLD` 写 `RUN-BUFF-SLOTS`／`RUN-SPELL-SLOTS`（writer 唯一 `MOD-MGC`）；让 `MOD-MGC` 自实现"池内取最高/池间相加/比率连乘"（唯一 `API-CHT-003`）；让 `MOD-MGC` 自掷骰/自算伤害（`INV-01`/`INV-02`）；让 `MOD-CLS` 反向依赖 `MOD-MGC`。
- 在本文件写规则与数值（归 `30-CONTRACT/36`）、写 `UCLASS` 名与宿主细节（归 `20-MODULE/24` 第 4 节）、写状态迁移守卫（归 `40-STATE/46`）。