# 数据模型：结构体与运行时状态：骰池与随机流 / HP 与抗性注入 / 叠加求值载荷 / 战斗配置表

<!--HEAD id="RUN-CHT-*" kind="model" status="契约已定" max_lines="300"
  upstream="INT-DIE-ROLL INT-DAMAGE-PIPELINE FORM-STACK-01 INT-AC INT-PROFICIENCY INT-DAMAGE-TYPE INT-SAVE INV-01 INV-02 INV-07"
  req_src="需/40-INTERFACE.md 第三节 需/10-CORE/13-combat.md 第 3.4 节 第 3.4.2 节 需/10-CORE/12-character.md 第 3.1 节"
  provides="TYP-* RUN-*" consumes="MOD-CHT MOD-SAV MOD-ITEM MOD-MGC MOD-FOOD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/33-dice-damage.md 10-ARCH/16-determinism-rng.md 95-DECISION/51-ADR/ADR-S-0010-dice-damage-pipeline.md 60-DATA-MODEL/61-enums.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B4）。本文件是 `62-structs.md` 的**同族分册**——`62` 已接近行数预算（`L5`），故自 B4 起按"面"分家：`62` = 时钟／到期／属性与压力，`65` = 骰子／伤害／叠加，后续批次依此新增分册（`66` 容器物品、`67` 设施与食物、`68` 经济势力……逐批立）。**分册之间不重复定义同一节点**，跨面引用一律写节点 ID。
> 三条硬纪律与 `62` 同源（`ARC-OWNERSHIP` D-3/D-7、`ADR-S-0006` D-2）：① 存档载荷是 `USTRUCT`，**不含** `AActor`/`TObjectPtr`；② 引用逻辑实体与内容行只用 `FName` 行 ID（`ARC-OWNERSHIP` D-3，`62` 第 2.6 节 `OwnerId` 的同款口径），**不引入任何 `TYP-ENTITY-REF` 式的新引用类型**；③ **派生量不落盘**（`ADR-S-0010` D-7）。
> 命名纪律：字段名在本文件定死，代码与存档不得自造（第四层 B16 的唯一输入面）。

## 1. 清单（B4）

| 节点 | 类型 | 定义 | 持久化 | 唯一 writer | 状态 |
|---|---|---|---|---|---|
| `RUN-RNG-STREAMS` | `USTRUCT`（存档载荷） | 第 2.1 节 | **Y** | `MOD-CHT`（`API-CHT-DIE` 内部进位） | `[契约已定]` |
| `TYP-DICE-EXPR` / `TYP-DICE-RESULT` | `USTRUCT`（入参／查询值） | 第 2.2 节 | **N** | 调用方构造／服务返回 | `[契约已定]` |
| `RUN-CHT-VITALS` | `USTRUCT`（存档载荷，Actor 级） | 第 2.3 节 | **Y** | `MOD-CHT`（`API-CHT-005`） | `[契约已定]`（`MaxHp` 侧 ✅已解除〔`ADR-0028`〕`OPEN-0225`） |
| `RUN-CHT-MITIGATIONS` / `TYP-MITIGATION-ENTRY` | `USTRUCT` + 容器（Actor 级） | 第 2.4 节 | **Y** | `MOD-CHT`（`API-CHT-004`） | `[契约已定]`（减伤条目首版空集，见第 5 节） |
| `TYP-STACK-CONTRIBUTION` / `TYP-STACK-OUTCOME` | `USTRUCT`（求值入参／结果） | 第 2.5 节 | **N** | 各权威模块构造／`API-CHT-003` 返回 | `[契约已定]`（池成员与数值 ⛔ 归 B5/B8/B11） |
| 攻击与伤害的意图／结果／事件载荷（六条） | `USTRUCT`（临时） | 第 2.6 节 | **N** | 管线内部 | `[契约已定]`（`API-CHT-006` 的暴击字段 ✅已解除〔`ADR-0028`〕`OPEN-0224`） |
| `DT_CombatCfg` | DataTable RowStruct | 第 4 节 | N（随包静态） | 内容表管线 B6 + `MOD-CHT` 读 | `[契约已定]`（形状）；`CRIT-*`／`HP-*` 两组 ⛔ 不准填值 |

## 2. 定义体（七列格式：字段 / UE 类型 / 单位取值域 / 谁写 / 谁读 / 持久化 / 上游）

### 2.1 RUN-RNG-STREAMS  `FAnjiaoRngStreams`  [契约已定]
> 随机性的**唯一持久面**：不存点数历史、不存引擎状态对象，只存"能重放出序列"所需的最少信息（`ARC-RNG` 1.5）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `BaseSeed` | `int64` | 会话创建时注入（新档）或读档恢复；**禁止**为空或用引擎默认种子 | `MOD-CHT`（创建期一次）／`MOD-SAV`（恢复） | `UAnjiaoDiceService`（派生各域种子，`ARC-RNG` 1.2） | **Y** | ↑ `INT-DIE-ROLL` 第②条 |
| `DrawsUsed` | `TMap<TYP-RNG-DOMAIN, int64>` | 每域一个非负计数；键集 = `61-enums` 的域枚举成员 | `API-CHT-DIE`（按实际掷出颗数进位，`ARC-RNG` 1.3） | `UAnjiaoDiceService`、`MOD-SAV` | **Y** | ↑ `INT-DIE-ROLL` 第②条 · ↑ `INV-07` |
| `SchemaVersion` | `int32` | **全局版本的冗余校验副本**（不是本结构的独立版本号；写档时由 `MOD-SAV` 从 `RUN-SAVE-HEADER.schema_version` 盖章，读档只做"≠ header 即断言报号"的自检，**不参与迁移分派**） | `MOD-SAV` | `MOD-SAV`（读档自检） | **Y** | ↑ `INV-07` · `ADR-S-0013` D-1 |

- **不存**：各域派生种子（由 `BaseSeed` + 域序数现算）、历史点数、引擎 `FRandom` 内部状态（换引擎版本即不可重放）。
- **迁移**：新增域 → 迁移时补 `DrawsUsed = 0`；**不**做"重放历史抽取"（`ADR-S-0006` 的"迁移只做字段级"纪律）。

### 2.2 TYP-DICE-EXPR / TYP-DICE-RESULT  `FAnjiaoDiceExpr` ｜ `FAnjiaoDiceResult`  [契约已定]
> 入参由**调用方从内容表读出后构造**（服务不查表，`ARC-RNG` 1.1）；出参是临时值，任何一侧都不得存进 `RUN-*`。

| 节点 | 字段 | UE 类型 | 单位/取值域 | 上游 |
|---|---|---|---|---|
| `TYP-DICE-EXPR` | `Count` | `int32` | 骰数 ≥ 1 | ↑ `INT-DIE-ROLL`（`N dM`） |
| | `Faces` | `int32` | 面数 ≥ 2 | 同上（`dN`） |
| | `Modifier` | `int32` | 有符号调整值（本结构只求值，**不解释它从哪来**） | ↑ `INT-PROFICIENCY` `INT-ATTR-MOD`（合计归调用方经 `API-CHT-003`） |
| | `Advantage` | `TYP-ADVANTAGE` | `NONE`／`ADVANTAGE`／`DISADVANTAGE`（三值，双骰取高/取低） | ↑ `INT-DIE-ROLL` 第③条 |
| `TYP-DICE-RESULT` | `NaturalDice` | `TArray<int32>` | 逐颗原始点数，长度 = 实际掷出颗数（优势/劣势为 2） | ↑ `INV-01` |
| | `bHighDieUsed` | `bool` | 优劣势时采用哪一颗的记录位（面板解释与单测断言用） | 同上 |
| | `NaturalValue` | `int32` | **未加调整值**的采用点数——暴击档判定的唯一输入；`OPEN-0224` 关闭前本字段照旧产出，不参与任何结论 | ✅已解除〔`ADR-0028`〕`OPEN-0224` |
| | `Total` | `int32` | `NaturalValue + Modifier` | ↑ `INT-DIE-ROLL` |

- 自然值必须存在：否则将来填暴击档时要回头改签名（`ADR-S-0010` 复判触发 1）。
- **禁止**：把 `TYP-DICE-RESULT` 放进任何 `RUN-*`（一次投掷的历史不是状态）。

### 2.3 RUN-CHT-VITALS  `FAnjiaoVitals`  [契约已定]
> 每实体一份，挂在 `UAnjiaoDamageableComponent` 上，**所属实体由组件宿主表达、不作字段**（第 4 节边界）。**只有当前值是真源**，上限永远现算（`ADR-S-0010` D-3）。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `CurrentHp` | `int32` | `[0, MaxHp]`（`MaxHp` 现算） | `API-CHT-005`（扣减侧仅 `API-CHT-DAMAGE`） | `API-CHT-006`／管线、`MOD-UI`、`MOD-SAV` | **Y** | ↑ `INT-DAMAGE-PIPELINE` 第①条 |

- **不存**：`MaxHp`（= 需求层上限式经 `API-CHT-003` 现算）、等级／职业快照（那是 `RUN-CHR-*` 与 `RUN-CLS-*` 的面）、倒下／死亡标记（派生沿）、**`SchemaVersion` 副本**（本面**无副本**——`65` 唯一副本在 `RUN-RNG-STREAMS`，`74` 第 3.1 节明细同口径；~~原"`SchemaVersion` 之外的…"措辞易误读本面有副本~~ 第三十六批校正留痕）。
- ⛔ **`OPEN-0225`**：上限式里的"力量加成"项在需求层无定义体 → 该只求值项走 `DT_CombatCfg` 的 `HP-*` 行，缺值即启动断言；**`CurrentHp` 面不受影响**。
- **上限下调使当前值越界**：本层不自动截断，只在结算入口与读档校验处断言并报号 —— ⛔**`OPEN-0227`**（需求层对 HP／三压力／负重五量同型地没有条文；`ADR-S-0010` D-3 观察项）。

### 2.4 RUN-CHT-MITIGATIONS / TYP-MITIGATION-ENTRY  `FAnjiaoMitigations` ｜ `FAnjiaoMitigationEntry`  [契约已定]
> 管线"类型判定 + 固定减伤"两步的事实源 = **这个集合**；合成后的倍率是派生值，不落盘。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Entries` | `TArray<TYP-MITIGATION-ENTRY>` | 同 `(Type, Category)` 至多一条有效（注入即取代） | `API-CHT-004` | `API-CHT-DAMAGE`、`MOD-UI`（抗性明细） | **Y** | ↑ `INT-DAMAGE-PIPELINE` 第②条 |
| `NextInjectionSeq` | `int64` | 单调递增决胜序号；组件级 | `API-CHT-004` | 同 API（比较"较新"） | **Y** | `ADR-S-0010` D-5 |

#### TYP-MITIGATION-ENTRY `FAnjiaoMitigationEntry`（载荷成员）
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Type` | `TYP-DAMAGE-TYPE` | 13 类之一（成员名见 `61-enums`） | 注入方 | 管线 | **Y** | ↑ `INT-DAMAGE-TYPE` |
| `Category` | `TYP-MITIGATION-KIND` | `RESIST`（四档）／`IMMUNE`／`VULNER`（易伤）／`FLAT_REDUCE`（固定减伤，首版空集） | 注入方 | 管线（互斥与顺序） | **Y** | ↑ `INT-DAMAGE-PIPELINE` 第②条 |
| `Value` | `int32` | **千分比定点**（`RESIST`/`VULNER`/`FLAT_REDUCE` 的域由需求层档位表界定，本层不重列取值） | 注入方 | 管线 | **Y** | ↑ `INT-DAMAGE-TYPE`（四档与 ×2 口径） |
| `Channel` | `TYP-MITIGATION-CHANNEL` | `EQUIP`／`SPELL`／`CLASS_FEATURE`（职业能力 = 需求层"非装备非法术"的唯一例外）三值；**食物与种族不给** | 注入方 | 注入校验 | **Y** | ↑ `需/13-combat 第 3.4.3 节`「伤害抗性来源」（`OPEN-0115` 作废口径） |
| `SourceId` | `FName` | 全局唯一身份（装备行／法术行 ID）；撤销按它 | 注入方 | 幂等与审计 | **Y** | ↑ `可运行必需` |
| `InjectedAtSimSeconds` | `int64` | 绝对模拟秒（一级决胜键） | `API-CHT-004` | 同 API、管线 | **Y** | ↑ `INT-GAME-DAY` · `ADR-S-0008` D-5 |
| `InjectionSeq` | `int64` | 同刻二级决胜键（取 `NextInjectionSeq` 分配） | `API-CHT-004` | 同 API | **Y** | `ADR-S-0010` D-5 |

- **不存**：合成后的总倍率、免疫判定的缓存、"上一次结算用了哪条"——全部每次现算（`GWT-CHT-08`）。
- `FLAT_REDUCE` 保留在枚举里但**首版无人注入**：管线已有这一步（↑ 第①条），无来源表时不填值即是"空集"，比删掉这一步或自造来源都忠实。⛔**`OPEN-0226`** —— 需求层全库只有 `36a-armor` 的玛瑙戒一行像"定减"，而那行同时能读成"抗性减半"，且没有任何一处把该步的数值 owner 指派给某个模块；B8 装备注入路径等这一号关闭。

### 2.5 TYP-STACK-CONTRIBUTION / TYP-STACK-OUTCOME  `FAnjiaoStackContribution` ｜ `FAnjiaoStackOutcome`  [契约已定]
> `API-CHT-003` 的入参与出参；**求值服务无状态**，故这两者都不是运行时状态。

| 节点 | 字段 | UE 类型 | 单位/取值域 | 上游 |
|---|---|---|---|---|
| `TYP-STACK-CONTRIBUTION` | `Pool` | `FName` | 池名（**本层不建池枚举**：池的分类散在多处需求节，造枚举等于另立一套口径——见 `61` 第 2.4 节 `TYP-STACK-KIND` 的禁止条） | ↑ `FORM-STACK-01` 第①条 |
| | `Kind` | `TYP-STACK-KIND` | `ADDITIVE`（取最高）／`RATIO`（走乘法，千分比定点） | ↑ 第③条 |
| | `Value` | `int32` | 加值型 = 有符号整数；比率型 = 千分比 | 同上 |
| | `SourceId` | `FName` | 唯一身份；也是乘法链的枚举序依据（`ADR-S-0010` D-4） | 同上 |
| | `RegisteredAtSimSeconds` | `int64` | 绝对时刻；池内同值时的次级排序 | ↑ `INT-GAME-DAY` |
| `TYP-STACK-OUTCOME` | `Total` | `int32` | 池间相加后的合算值（调用方自己决定怎么用） | ↑ `FORM-STACK-01` 第①条 |
| | `PerPool` | `TArray<TYP-STACK-DETAIL>` | 逐池明细（`FAnjiaoStackDetail` = `Pool`（`FName`）+ `WinnerId` + `SuppressedIds`（`TArray<FName>`）+ `PoolTotal`（`int32`）） | 同上（面板可解释，`GWT-CHT-03`） |
| | `RatioProductPermille` | `int32` | 比率型连乘结果（千分比定点） | ↑ 第③条 |

- ⛔ 池的成员清单与逐条数值一律 ↑ 各需求节，本层**只定形状**：装备词条（B8）、法术（B11）、料理（B5）、理智四池（`INT-SANITY-POOL` `[待立项]`）。
- 纪律：`TYP-STACK-OUTCOME` 不得进任何 `RUN-*`；同一输入集合必须算出同一输出（纯函数，可静态单测）。

### 2.6 攻击与伤害的意图／结果／事件载荷（全部临时，不落盘）

| 节点 | UE 名 | 字段 | 出口 |
|---|---|---|---|
| `TYP-ATTACK-INTENT` | `FAnjiaoAttackIntent` | `AttackerRowId`、`TargetRowId`（均 `FName` 生物／角色行 ID）、**`AttackerInstanceId`／`TargetInstanceId`（`int64`，B15 加两列，兑现本节原"将来只加一列"预留）**、`SourceRowId`（`FName` 武器或法术行）、`AdvantageSources`（`TArray<TYP-ADVANTAGE-SOURCE>`，判定归调用方）、`bForcedCritSource`（"必定暴击"类来源标记，**仍须过命中判定**，↑ `ADR-0028` 第 4 条） | `API-CHT-006` |
| `TYP-ATTACK-RESOLUTION` | `FAnjiaoAttackResolution` | `bHit`、`Roll`（`TYP-DICE-RESULT`）、`TargetAC`、`bCrit`（**按 `DT_CombatCfg.CRIT-*` 行判定，判据已决、行值 ⛔`OPEN-0008`**）、`Damage`（`TYP-DAMAGE-RESOLVED`） | `API-CHT-006`（**B15 转正**，`OPEN-0224` ✅已关闭） |
| `TYP-DAMAGE-REQUEST` | `FAnjiaoDamageRequest` | `Expr`（`TYP-DICE-EXPR`）、`Type`（`TYP-DAMAGE-TYPE`）、`AttackerRowId`、`SourceRowId`、`SourceKind`（`TYP-DAMAGE-SOURCE-KIND`：武器／法术／环境／压力连锁）、`FlatBonus`（经 `API-CHT-003` 求值后传入） | `API-CHT-DAMAGE` |
| `TYP-DAMAGE-RESOLVED` | `FAnjiaoDamageResolved` | `Request` 的身份字段（`FName` 行 ID + `SourceKind`）、`RolledRaw`、`AppliedMultiplierPermille`（派生，即时）、`FlatReduced`、`HpBefore`/`HpAfter`、`Result`（`TYP-DAMAGE-RESULT-KIND`：命中／免疫／被完全减免）、`AtSimSeconds` | `API-CHT-DAMAGE` → `EVT-CHT-001` |
| `TYP-HP-ZERO-CROSS` | `FAnjiaoHpZeroCrossEvent` | `TargetRowId`（`FName`，同第 2.6 节口径）、`Direction`（跨零／自零恢复，`TYP-HP-CROSS-DIRECTION`）、`AtSimSeconds` | `EVT-CHT-002` |

- 纪律同 `62` 第 2.10 节：查询值与事件载荷**一律不落盘**；载荷只带**身份 + 数值 + 绝对时刻**，不带"该怎么反应"。
- **同一内容行的多实例区分**（例：三只同狼行 ID 的怪各自血量）：**逐实例**这一事实需求层已定 —— ↑ `需/11-world 第 6.2.1 节`（装备按 `equip_id` + 实例属性、品质与耐久逐件存）＋ ↑ `需/23-ecology 第 1.3.1 节`（1 个实体 = 1 只）。**工程形状已于 B5 定形**（`ADR-S-0011` D-7 · `66-structs-container` 第 2.1 节）：实例号 = `int64` 单调递增、World 级发号、发号器随存档落盘，**不用数组下标、不用指针**。**B15 已兑现加列**（`ADR-S-0022` D-6）：`TYP-ATTACK-INTENT` 加 `AttackerInstanceId`／`TargetInstanceId` 两列，与 `OPEN-0224` 裁决同批做（原"将来只加一列、签名与调用方不动"的预留就此落地；既有成员与调用方一字未动）。
- ⛔ **`OPEN-0228`**：`TYP-DAMAGE-REQUEST.Type` 对"周期性状态扣血"（饥饿归零那类）该填什么，需求层未表态。注意 `TYP-DAMAGE-SOURCE-KIND` 里的"压力连锁"是**来源分类**、不参与减免判定，不能拿它当伤害类型代偿；`INT-DAMAGE-TYPE` 的现有成员里也没有对应档。本层**不新增枚举成员、不猜口径**，`MOD-CHR` → `API-CHT-DAMAGE` 的这条调用路径停在 `[设计中]`，缺值即断言报号（`30-CONTRACT/33` 的 `GWT-CHT-09`）。
- `EVT-CHT-001` 带 `HpBefore`/`HpAfter` 是**呈现需要**（飘字与战报），不构成第二事实源——它不进存档。

## 3. 与需求层 `INT-SAVE` 的时间面对账

| 需求层存档字段（↑ `需/11-world 第 6.2.1 节`） | 本层如何满足 | 是否落盘 |
|---|---|---|
| "战斗相关状态"（需求层此格未细分） | `RUN-CHT-VITALS`（HP）+ `RUN-CHT-MITIGATIONS`（注入集合）+ `RUN-RNG-STREAMS`（随机流水） | Y（三件＝面 `SEC-VITALS`/`SEC-MITIGATION`/`SEC-RNG`，**B7 已登记进 `10-ARCH/15` 第 2.1 节面清单**，writer 仍是本文件指定的三个模块，`MOD-SAV` 只搬运载荷） |
| 与"存档时机"相关 | `EVT-CHT-002`（跨零沿）作为候选时机之一上报 `MOD-SAV`，**本层不决定**存档策略 | N（事件载荷） |
| 迁移（↑ `INV-07`） | 三件各带版本位；新增域/新增抗性类别 = 字段级迁移，**不做历史重放** | Y |

## 4. `DT_CombatCfg` RowStruct（形状本批定；数值由内容批次落表，`CRIT-*`／`HP-*` 两组 ⛔ 零值 —— `ARC-DATAPIPELINE` D-2）

| 字段 | UE 类型 | 语义 | 状态 |
|---|---|---|---|
| `Id` | `FName` | 行 ID，命名规则 `CMB-<Kind 简名>-<域>-<档>`（例：`CMB-BAND-DAMAGE-RESIST`、`CMB-CRIT-RANGE-BASE`、`CMB-HP-TERM-STR`、`CMB-FLAG-CRIT-DOUBLES-DICE`）——`API-CHT-006`/`005` 的接缝与启动断言都用它，**改名即断链** | `[契约已定]` |
| `Kind` | `TYP-CFG-KIND`（复用 `62` 第 2.11 节的枚举） | `BAND_EDGE`／`PERIOD`／`RATE`／`MULT`／`FLAG`／`CAP` | `[契约已定]` |
| `Subject` | `FName` | 该行属于哪个骰池／抗性类别／上限项（值为内容行 ID 或本表类别名） | `[契约已定]` |
| `Numer` / `Denum` | `int32` | 定点分子与分母（倍率、千分比、上限项系数） | ⛔ 见下两组 |
| `Flag` | `bool` | 仅 `FLAG` 用（例："固定加值是否随暴击翻倍"） | ✅已解除〔`ADR-0028`〕`OPEN-0224` |
| `RangeFrom` / `RangeTo` | `int32` | 仅暴击档用（自然值区间，例基础档 `20`–`20`、勇士 `19`–`20`） | ✅已解除〔`ADR-0028`〕`OPEN-0224` |
| `RoundingMode` | `TYP-ROUNDING-MODE`（复用 `62`） | 求值舍入口径 | `[契约已定]`（形状）；战斗侧首版无 `RATE` 行 |
| `SourceRef` | `FString` | 逐行写需求层出处（`需/13-combat 第 3.4.2 节` / `↑ INT-DAMAGE-TYPE` / `↑ OPEN-0224`），使"表里为什么是这个数"可机械审计 | `[契约已定]` |

- **四组空列 = 四个接缝**：`CRIT-*` 行（`OPEN-0224` 六问）、`HP-TERM-STR` 行（`OPEN-0225` 力量加成）、`MITIG-*` 行（`OPEN-0226` 固定减伤的来源与档位）、`TRUNC-*` 行（`OPEN-0227` 上限下调是否截断）。本批**一行都不填**；`SEQ-BOOT` 读到 `API-CHT-006`/`005`/`DAMAGE` 所需的行缺失 → 断言失败并报号（`GWT-CHT-07`/`09`），**禁止**回退默认值。`OPEN-0228` 不落本表（它缺的是**类型成员**，不是数值），走 `61-enums` 的 `TYP-DAMAGE-TYPE` 断言。
- 与 `DT_PressureCfg`／`DT_GameCalendar` 同理：本表是**本层自有技术配置**，不是需求层 `30-SCHEMA` 的业务表，不参与 `TAB-ASSETS` 绑定口径。
- 为什么集中一张表：暴击档、抗性档位、上限项这三处若各自硬编码，`API-CHT-006` 与 `API-CHT-005` 与 `API-CHT-004` 就要各写一遍阈值（`L1`），且需求层关闭 `OPEN-0224` 后改动面从"填表"变成"改代码 + 迁用例"。

## 5. 本批不定义（防越界清单）

- 武器／法术／怪物伤害骰与倍率的**具体数值**：↑ `需/36b-weapons`、`需/31-spells-*`、`需/23-ecology`（呈现与数据落地归内容批次，派生管线见 `ARC-DATAPIPELINE` D-2，绑定归 `64`）。
- HP 归零后的后果与任何"死亡"枚举：需求层的结论是**归零即直接死亡、无濒死机制**（↑ `需/11-world 第 6.1 节`），那是**世界层规则、不是数据面**，且需求层没有"倒下／重伤"档 ⇒ 本层**不建** `TYP-DEATH-*` 之类节点；`EVT-CHT-002` 只给跨零沿，死亡判定由消费方按该节做（`20-MODULE/23` 第 8 节）。
- 法术 DC、环位、专注、动作时长与站定细则：↑ `INT-SPELL-DC` `INT-CONCENTRATION` `INT-ACTION-SPEED` `INT-STAND-STILL`（B10/B11）。
- buff 槽位与增益呈现载荷（↑ `INT-BUFF-SLOT`，需求层字段面在 B11）：本批**不预留节点**。
- 体积轨、掉落表、价格：与本面无关，`63`/`66`/`68` 各自的面。
