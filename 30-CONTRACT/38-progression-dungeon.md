# 契约组：成长与地牢契约组

<!--HEAD id="CG-PROG" kind="contract" status="契约已定" max_lines="320"
  upstream="INT-LEVEL-CAP INT-PROFICIENCY INT-HALF-CASTER INT-ZONE-DIFFICULTY INT-SAVE INT-DIE-ROLL INT-RARITY-LADDER INT-GAME-DAY INT-WEIGHT-CAP INT-SANITY FORM-STACK-01 INV-01 INV-02 可运行必需"
  req_src="需/40-INTERFACE.md 第七节 需/10-CORE/15-class.md 第 5.1 节 第 5.2 节 第 5.3 节 第 5.4 节 需/10-CORE/13-combat.md 第 2.3.4 节 第 2.3.8 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.3 节 需/10-CORE/12-character.md 第 3.1.2b 节 需/20-SYSTEM/26-dungeon.md 第 2~8 节 需/20-SYSTEM/24-equip-item.md 第 4.6 节 第 6.4 节"
  provides="API-CLS-001 API-CLS-002 API-CLS-003 API-CLS-004 API-CLS-005 API-CLS-006 API-CLS-007 API-CLS-008 API-CLS-009 API-CLS-010 API-CLS-011 API-CLS-012 API-CLS-013 EVT-CLS-001 EVT-CLS-002 API-DUN-001 API-DUN-002 API-DUN-003 API-DUN-004 API-DUN-005 API-DUN-006 API-DUN-007 API-DUN-008 EVT-DUN-001 EVT-DUN-002 EVT-DUN-003"
  consumes="MOD-CLS MOD-DUN MOD-ITEM MOD-CHR MOD-CHT MOD-WRL MOD-SAV MOD-INP"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 95-DECISION/51-ADR/ADR-S-0020-dungeon-extract.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/72-structs-dungeon.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/65-structs-combat.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/34-container-item.md 30-CONTRACT/40-input-action.md 10-ARCH/15-save-pipeline.md 50-SEQ/56-extract-flow.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0019"
-->

> 本文件的定义体是 `API-*` / `EVT-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。号段 `API-CLS-001~099`／`EVT-CLS-001~099` **由本批（B10）自己声明**（L10）；`02` 第 128 行预引用的占位名 `API-CLS-XP` 就此兑现为 **`API-CLS-002 GrantXp`**（占位名不回收、原行留痕）。
> 状态：整组 `[契约已定]`（2026-11-13 · B13）——**CLS 半边 `[契约已定]`**（`API-CLS-001`~`013` + `EVT-CLS-001`/`002`，B10），**DUN 半边 `[契约已定]`**（`API-DUN-001`~`008` + `EVT-DUN-001`~`003`，B13 写实 ⇒ 整组转正；同 B8 `36` 的 BLD/MGC 半边手法）。CLS 口径依据（成长面只存事实、派生量零落盘、职业/子职/经验来源/等级一律 `FName` 行 ID 不建枚举、先攻零节点、`DistributablePoints` 唯一 writer = `MOD-CHR`）在 `ADR-S-0016`，字段名在 `69-structs-progression-input`，枚举成员在 `61-enums` 第 2.10 节；DUN 口径依据（实例 World 级一份、四路压力只组合、撤离权威与死亡三层容错、保险按实际带出、掉落消费唯一源、两面三件套 6→7）在 `ADR-S-0020`，字段名在 `72-structs-dungeon`，枚举成员在 `61-enums` 第 2.13 节，本文件不重抄。
> ⚠ **准入范围（第三十六批刷新）**：~~本组有两处路径不准入实装——OPEN-0236 使 API-CLS-008 只回选择、OPEN-0225 使升级 HP 回满停 [设计中]~~ **两处均已决**：`OPEN-0236` ✅（需求层 `ADR-0028` 第 14 条立 `INT-WEAPON-DICE` 玩家骰梯，`API-CLS-008` 效果侧按 ↑ 填 `MASTERY-*` 行）；`OPEN-0225` ✅（第 5 条给公式 `floor(力量调整值÷2)` 负记 0，升级 HP 回满调用可交）。~~原留痕口径~~ 作废保留。**先攻零入口**（⛔`OPEN-0235` ✅已决·用户 2026-11-12 裁定取消）：本组**不含**任何先攻加值／排序／遭遇开始掷骰入口。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-LEVEL-CAP` | `[已定]` | `API-CLS-001`（`LevelCap` 派生）+ `RUN-CLS-PROGRESSION.Level` | 12 级封顶；**不建 `TYP-LEVEL` 枚举**（把 `int32` 值域包装成枚举零信息量，`ADR-S-0016` D-8）；`02` 第 127 行占位名 `TYP-LEVEL` 就此处置 |
| `INT-PROFICIENCY` | `[已定]` | `API-CLS-004`（**转调 `API-CHT-002 ProficiencyBonusOf`**）+ `API-CLS-010` | 加值**四阶 +1/+2/+3/+4 锚定 1/5/9/12** ↑ `需/15-class 第 5.3 节`（需求库第三十一批 `ADR-0030` D-4，武器法术统一绑定角色）；本组**不第二次实现**加值公式（L1） |
| `INT-HALF-CASTER` | `[已定]` | `API-CLS-009`（施法者类别 + 最高环位 + 取整规则形状） | 减半后四舍五入、至少 0、12 级内最高 3 环；**入参「全施法者同等级数量」由 B11 提供** ⇒ 本组不反向依赖 `MOD-MGC`；法术位表归 B11 `SEC-MGC` |
| `INT-DIE-ROLL` / `INV-01` | `[已定]` | 本组**零随机数自掷** | 生命骰**不掷骰**、一律取固定值（↑ `需/15-class:42` `[已定]`）⇒ `API-CLS-003` 是纯查表；回气治疗量 `1d10+等级` 的骰由调用方经 `API-CHT-DIE` 掷，本组只出次数与等级 |
| `FORM-STACK-01` | `[已定]` | `API-CLS-007`／`013`（**只出 `TYP-STACK-CONTRIBUTION`**） | 战斗风格与攻击间隔比率都投 `API-CHT-003` 求值，本组**不出最终值**、不自实现"池内取高／池间相加／比率相乘" |
| `INT-SAVE` | `[已定]` | `RUN-CLS-PROGRESSION` → `SEC-CLS`（#16） | 成长面五项待存 ↑ `需/11-world 第 6.2.1 节`；`schema_version` **3→4** 与 `SEC-INP` 同批一次递增（`ADR-S-0016` D-6） |
| `INT-ZONE-DIFFICULTY` → 经验曲线 | `[已定]` | `API-CLS-002`（XP 查 `DT_ClassCfg.XP-*`／`XP-SRC-*` 行） | 数据在 ↑ `需/15-class 第 5.3/5.4 节`；曲线 `[已定]`、**七来源值 `[初值]`** ⛔`OPEN-0019` |
| ✅ **武器专精档位序已决** | 需求层 `ADR-0028` 第 14 条立 `INT-WEAPON-DICE`（唯一玩家骰梯含 1d10/1d12，到顶不再升） | `API-CLS-008` 效果侧按 ↑ 填 `MASTERY-*` 行 | `OPEN-0236` ✅；~~原"只回选择、整组空列"~~ 作废留痕；**仍不得借用 `需/23-ecology:113` 的生物骰梯当玩家武器梯**（两梯分立，`ADR-S-0016` 否决项 F；第三十六批同步） |
| ⛔ **先攻** | 需求层 `15-class:138` 原文 `[已定]`，但**用户裁定取消** | **不在本组**（零入口） | `OPEN-0235` ✅已决；「被偷袭时 AC +2」保留（走 `FEATURE-*` → `API-CHT-004`），「遭遇开始 3s」窗口起点并入 ⛔`OPEN-0018` |
| `SEQ-EXTRACT` / 逐层掉落概率表 / 保险定价 | 需求层 `26-dungeon 第 5 节` 已定 / `OPEN-0139` ✅已决（需求库第三十一批 D-12，565 接缝转骰式）/ `OPEN-0203` ✅已决（D-9，200/300+13%·8%/15% 按实际带出，↑ `需/26-dungeon 第 6 节`） | **DUN 半边，B13 已写实**：`API-DUN-001~008` + `EVT-DUN-001~003`（第 4/5 节） | 掉落/保险锚点**已解除并写实**；掉落唯一数值源 `24-equip-item 第 4.6 节`（经 `TYP-CREATURE-ROW.Drops`），保险按实际带出基准价值；口径在 `ADR-S-0020` |
| `INT-ZONE-DIFFICULTY` / `INT-DIE-ROLL` / `INT-RARITY-LADDER`（地牢侧） | `[已定]` | `API-DUN-001`（种子经 `GENERATION` 域）/`002`（三层难度映射）/`006`（掉落经 `LOOT` 域） | 三层对齐生态（浅 Ⅱ-Ⅲ／中 Ⅲ-Ⅳ／深 Ⅳ-Ⅴ）；稀有度随层上移；**零自掷骰**（`INV-01`） |
| `INT-SAVE`（地牢侧） | `[已定]` | `RUN-DUN-INSTANCE`+`RUN-DUN-INSURANCE` → `SEC-DUN`（#21）；`RUN-UNIQUE-MARKS` → `SEC-UNIQUE`（#20）；`schema_version` **6→7**（两面共用一次递增） | `ADR-S-0020` D-6；`Migrate_v6_to_v7` 补实例空/保险窗口哨兵/唯一性空集；`SEC-ECON` #19 冻结保留不动 |

**通用约定**：① 本组只持 `RUN-CLS-PROGRESSION`（writer 唯一 `MOD-CLS`），**对 `RUN-CHR-ATTRIBUTES` 的赋值点 = 0**（`ADR-S-0016` D-4）；② 一切"上限／剩余／加值／环位"都是**派生**，查 `DT_ClassCfg` 行现算，**零落盘**；③ 职业／子职／风格／能力／熟练／经验来源一律 **`FName` 行 ID**，禁 `FString`、禁枚举、禁数组下标；④ 时刻一律**绝对模拟秒**，禁倒计时字段；**秒级**量直接映射 `SimSeconds` 增量（1 模拟秒 = 1 实时秒是 `[技术值]`，`ADR-S-0008` D-1），`API-WRL-007` 只管**天／游戏日**换算（`91-GLOSSARY` 第 109 行 B10 收窄口径）；⑤ 本组**零 `SpawnActor`**、**零 `JOB-*` 新增**（成长无周期节拍，升级是事件驱动）。

## 2. 定义体

### 2.1 等级与经验

#### API-CLS-001 / 002  `GetLevelReadout` ｜ `GrantXp` ｜ `GrantXpOnce`  [契约已定]
- 上游：↑ `INT-LEVEL-CAP` · ↑ `需/15-class 第 5.2 节`／`第 5.3 节`（XP 曲线 `[已定]`、七来源值 `[初值]`，其中**四条一次性**：首次制作新配方／首次建成新设施／首次清理地牢房间与层首通／抵达新群系）
- 签名：`TYP-LEVEL-READOUT GetLevelReadout()`；`TYP-XP-GRANT-OUTCOME GrantXp(FName SourceRowId, int32 Times)`；`TYP-XP-GRANT-OUTCOME GrantXpOnce(FName SourceRowId, FName OnceKey)`
- 前置条件：`ClassRowId` 非空（角色已创建，`SEQ-CHAR-CREATE` 归 **B15**）；`SourceRowId` 必须是 `DT_ClassCfg.XP-SRC-*` 的已登记行；`Times ≥ 1`（**次数是事实计数，不是数值**）；`GrantXpOnce` 只用于该行**是否一次性列为真**的来源（用错入口 = 断言），`OnceKey` 非空
- 后置条件：`XpTotal` 只增不减；跨阈值则 `Level` 进位（可连升多级），`LevelCap` 处**封顶不再涨**（`bCapReached = true`）；升级即发 `EVT-CLS-001` **恰一次／每级**，并**调 `API-CHR-014` 请求加可分配点**（`MOD-CLS` 自己不写 `DistributablePoints`，`ADR-S-0016` D-4）；`GrantXpOnce` 成功授予时把组合键**追加进 `OnceXpKeys`**（与写 `XpTotal` 同一次原子写）；`GetLevelReadout` 的 `XpToNext`／`LevelCap` 均为现算
- 幂等 / 副作用：`001` 幂等无副作用；`GrantXp` **非幂等**（写 `XpTotal`/`Level` + 发沿 + 请求加点），**同一击杀沿只准调一次**（`SEQ-ATTACK` 的击杀步，`ADR-S-0016` D-8 推论一）；`GrantXpOnce` **幂等**——键已在 `OnceXpKeys` 内 ⇒ **零授予、零写入、零沿**，返回 `XpGranted = 0` + `bAlreadyGranted = true`（`ADR-S-0016` D-8 推论五）
- 失败语义：`SourceRowId` 未登记 ⇒ Development 断言 + 返回零授予（**不静默给默认 XP**）；`Times ≤ 0` ⇒ 断言 + 无副作用；一次性来源误用 `GrantXp`（或可重复来源误用 `GrantXpOnce`）⇒ 断言 + 无副作用；`OnceKey` 为空 ⇒ 断言 + 无副作用
- 调用方清单：`GrantXp` = `SEQ-ATTACK`（`50-SEQ/54`，**本批唯一 XP 调用方**）；`GrantXpOnce` = **本批零调用方**，四条一次性来源的调用点在 B8（配方／设施）／B13（地牢房间／层首通／新群系），`25-class` 第 8 节登"待接清单"；`001` 由 `MOD-UI`（B14）、`MOD-CHR`、`API-CLS-004`/`009` 读
- ⛔ 缺口：`XP-*`／`XP-SRC-*` 行值 ⛔`OPEN-0008`；七来源值 `[初值]` ⛔`OPEN-0019`（缺行即 `SEQ-BOOT` 断言报号）；**采集来源的调用点归 B9**（`API-ECO-GATHER`，可重复、走 `GrantXp`），本批不代接

#### API-CLS-003  `HpFixedPerLevel(ClassRowId)`  [契约已定]
- 上游：↑ `需/15-class 第 5.1 节`「每级 HP 固定值」列 + `:42` 列说明（`[已定]`：生命骰不掷骰，d6→4／d8→5／d10→6／d12→7）
- 签名：`static int32 HpFixedPerLevel(FName ClassRowId)`
- 前置条件：`ClassRowId` 是 `CLASS-*` 已登记行
- 后置条件：返回该职业每级 HP 固定值（**纯查表、零随机**）；同一行 ID 恒返回同一值（可静态单测）
- 幂等 / 副作用：幂等、无副作用、无状态
- 失败语义：行缺失 ⇒ Development 断言报号（`OPEN-0008`），**不回退默认值**（`ADR-S-0012` D-1）
- 调用方清单：`MOD-CHT` 的 `MaxHp` 现算式（`API-CHT-005`，B4）；**升级 HP 回满**这一条调用 ✅`OPEN-0225` 已决（公式 `floor(力量调整值÷2)` 负记 0），可交实装（~~原"停 [设计中]"~~ 作废留痕，第三十六批同步）
- ⛔ 缺口：`CLASS-*` 行值 ⛔`OPEN-0008`；**HP 上限式的"力量加成"项两读未裁** ✅已解除〔`ADR-0028`〕`OPEN-0225`（本入口只交固定值一项，不合成上限）

### 2.2 熟练与施法者类别

#### API-CLS-004 / 010  `GetProficiencyBonus` ｜ `IsProficient` ｜ `SetProficiencies` ｜ `GetProficiencyRows`  [契约已定]
- 上游：↑ `INT-PROFICIENCY` · ↑ `需/15-class 第 5.3 节`（**四阶 +1/+2/+3/+4 锚定 1/5/9/12** `[已定]`，需求库第三十一批 `ADR-0030` D-4；~~原 +2/+3/+4 三档~~ 作废留痕）
- 签名：`int32 GetProficiencyBonus()`；`bool IsProficient(FName ProficiencyRowId)`；`bool SetProficiencies(TConstArrayView<FName> RowIds)`；`TArray<FName> GetProficiencyRows()`
- 前置条件：`SetProficiencies` 只在**创建时与升级窗口**可调（可选集查 `PROF-*` 行）；`RowIds` 不得含未登记行
- 后置条件：`GetProficiencyBonus` **转调 `API-CHT-002 ProficiencyBonusOf(Level)`**（`33`，B4 已交），本组**零第二处实现**；`ProficiencyRowIds` 落盘的是**选择集**、不是加值
- 幂等 / 副作用：`004` 两条与 `GetProficiencyRows` 幂等无副作用；`SetProficiencies` 非幂等（写选择集），**同一集合重复调用短路**
- 失败语义：含未登记行 ⇒ 断言 + 整批拒绝（**不部分写入**）；非升级窗口调用 ⇒ 断言 + 拒绝
- 调用方清单：检定调用方（B10 命中流程外的技能检定归 B14／B13）、`MOD-UI`（B14 升级界面）、`API-CLS-009`
- ⛔ 缺口：`PROF-*` 行值 ⛔`OPEN-0008`；**技能清单本体**需求层未给整表 ⇒ 只留行 ID 形状，不编技能名（L3）

#### API-CLS-009  `GetCasterReadout` ｜ `HalfCasterRings`  [契约已定]
- 上游：↑ `INT-HALF-CASTER`（`[已定]`）· ↑ `需/15-class 第 5.1 节`「是否施法者」／「12 级内最高环位」两列
- 签名：`TYP-CASTER-READOUT GetCasterReadout()`；`static int32 HalfCasterRings(int32 FullCasterEquivalentLevel)`
- 前置条件：`HalfCasterRings` 的入参 = **全施法者同等级数量**，由 B11 `MOD-MGC` 提供（本组不自行推定兼职合成规则）
- 后置条件：`Kind` 由 `ClassRowId` 查 `CLASS-*` 行得（`TYP-CASTER-KIND` 四成员，**行标签不落盘**）；`HalfCasterRings` 实现 ↑ `INT-HALF-CASTER` 的**取整规则形状**（减半后四舍五入、至少 0、12 级内最高 3 环），**不重列数值**
- 幂等 / 副作用：两条均幂等、无副作用
- 失败语义：`CLASS-*` 行缺失 ⇒ 断言报号；入参为负 ⇒ 断言 + 返回 0
- 调用方清单：B11 `MOD-MGC`（法术位）、`MOD-UI`（B14）；**本批不接法术位实装**
- ⛔ 缺口：`CLASS-*` 行值 ⛔`OPEN-0008`；子职施法（「否（可选子职获得）」三职业）的**具体子职分档 `[待定]`** ⇒ `bSubclassGrantsCasting` 只留列不填

### 2.3 一次性选定（子职 / 战斗风格 / 武器专精）

#### API-CLS-005  `SelectSubclass` ｜ `SelectFightingStyle` ｜ `SelectWeaponMastery`  [契约已定]
- 上游：↑ `需/15-class 第 5.1 节`（子职自行构建）· `第 5.3 节`（3/6/9/12 四档 `[已定]`、**具体分档 `[待定]`**）· `第 5.4 节`（Lv1 战斗风格三选一、Lv3 子职三选一、Lv12 武器专精）
- 签名：`bool SelectSubclass(FName SubclassRowId)`；`bool SelectFightingStyle(FName StyleRowId)`；`bool SelectWeaponMastery(FName MasteryRowId)`
- 前置条件：对应等级已达（Lv3／Lv1／Lv12）；该行属本职业可选集；**当前字段为空**（未选）
- 后置条件：写对应 `*RowId` 字段；**选定后终身不可改**（再次调用一律拒绝，不覆盖）；战斗风格选定即经 `API-CLS-007` 出贡献项 → `API-CHT-004`／`API-CHT-003` 注入
- 幂等 / 副作用：三条均**非幂等但一次性**（第二次调用短路返回 `false`，无副作用）；`SelectWeaponMastery` **只写选择、不产生任何效果**
- 失败语义：等级不足／不属可选集／已选 ⇒ 返回 `false` + Development 断言（**不静默改选**）；`MASTERY-*` 行缺失 ⇒ 断言报号（`OPEN-0236`/`OPEN-0008`）
- 调用方清单：`MOD-UI`（B14 升级界面，经 `EVT-UI-*` 意图回到模拟层，`ADR-S-0003` D-2 推论三）；`SEQ-CHAR-CREATE`（**B15**，创建时选风格）
- ⛔ 缺口：**武器专精档位序与效果** ✅已解除〔`ADR-0028`〕`OPEN-0236`（`MASTERY-*` 整组空列）；子职具体分档 `[待定]`（`SUBCLASS-*` 只留列）；行值 ⛔`OPEN-0008`

#### API-CLS-008  `GetWeaponMasterySelection()`  [契约已定]（**效果侧 `[设计中]`** ✅已解除〔`ADR-0028`〕`OPEN-0236`）
- 上游：↑ `需/15-class 第 5.4 节` Lv12「武器专精 +1 档」
- 签名：`FName GetWeaponMasterySelection()`
- 前置条件：无（未选返回空 `FName`）
- 后置条件：**只回"选了哪一行"**，不回档位序、不回伤害加成、不回任何效果读数
- 幂等 / 副作用：幂等、无副作用
- 失败语义：无（空选择是合法状态）
- 调用方清单：`MOD-UI`（B14，只显示选择）；**效果侧无调用方**（裁决后才接）
- ⛔ 缺口：**整条效果路径** ✅已解除〔`ADR-0028`〕`OPEN-0236`——档位序未裁 ⇒ 本批**不实现升档判定、不填 `MASTERY-*` 任何一行**；裁决后只填表 + 补一条升档判定，**本签名不变**（`ADR-S-0016` 复判触发 4）

### 2.4 职业能力与次数

#### API-CLS-006 / 012  `GetFeatureReadout` ｜ `GetUnlockedFeatures` ｜ `SpendFeatureUse`  [契约已定]
- 上游：↑ `需/15-class 第 5.4 节`（战士 1–12 级能力表 `[已定]`；回气「每次长休恢复使用次数 1｜战斗中仅 1 次」）
- 签名：`TYP-FEATURE-READOUT GetFeatureReadout(FName FeatureRowId)`；`TArray<TYP-FEATURE-READOUT> GetUnlockedFeatures()`；`bool SpendFeatureUse(FName FeatureRowId)`
- 前置条件：`FeatureRowId` 是 `FEATURE-*` 已登记行且解锁等级 ≤ `Level`；`SpendFeatureUse` 还须剩余次数 > 0
- 后置条件：`FeatureUses[RowId]` **++**（已用次数是事实）；`UsesCap`／`UsesRemaining` 现算；**「战斗中仅 1 次」这类约束由调用方消费 `API-INP-005` 读数判定**，本组不自持战斗态（✅已解除〔`ADR-0028`〕`OPEN-0238`，`ADR-S-0016` D-2）
- 幂等 / 副作用：`006` 两条幂等无副作用；`012` 非幂等（写次数）；**能力效果本体不在本组**（回气治疗量由调用方经 `API-CHT-DIE` 掷 + `API-CHT-005` 投递，`INV-01`/`INV-02`）
- 失败语义：未解锁／次数耗尽 ⇒ 返回 `false` + 无副作用；行缺失 ⇒ 断言报号
- 调用方清单：`SEQ-ATTACK`（`50-SEQ/54`）、`MOD-UI`（B14）；B11 法术侧的能力次数走同一入口
- ⛔ 缺口：`FEATURE-*` 行值 ⛔`OPEN-0008`；**先攻行不存在**（⛔`OPEN-0235` ✅已决）；Lv7「战斗直觉」的窗口起点 ⛔`OPEN-0018`

#### API-CLS-011  `ResetFeatureUses(TYP-REST-KIND)`  [契约已定]（**触发点归 B15**）
- 上游：↑ `需/13-combat 第 2.3.8 节`（短休／长休）· ↑ `需/15-class 第 5.4 节`（「每次长休恢复使用次数」）
- 签名：`void ResetFeatureUses(TYP-REST-KIND RestKind)`
- 前置条件：`RestKind` 是 `TYP-REST-KIND` 既有成员（**B3 已建**，`61` 第 2.2 节，本批只引用不新建）
- 后置条件：按 `FEATURE-*` 行的恢复节拍列清零对应条目（长休清长休类、短休清短休类）；发 `EVT-CLS-002` **恰一次**
- 幂等 / 副作用：**幂等**（同一休息周期内重复调用短路，不重复发沿）；副作用 = 写 `FeatureUses` + 发沿
- 失败语义：无（空集清零是合法操作）
- 调用方清单：**`SEQ-REST`（`50-SEQ/57`，B15 已写实）**——短休段 S5 调 `SHORT`、长休段 L6 调 `LONG`（**唯一调用方**）；原"本批零调用方、触发点归 B15"留痕不删（R10）
- ⛔ 缺口：`FEATURE-*` 恢复节拍列值 ⛔`OPEN-0008`；长休口径 ↑ `需/13-combat 第 2.3.8 节`（需求库第三十一批 `ADR-0030` D-2：**帐篷/睡袋可长休、直接跨夜快进、回大量 HP/理智/全部法术环位**；~~原长休 18 min~~ 作废留痕），本组不复述；长休触发点归 B15

### 2.5 贡献项出口（**只出贡献项，不出最终值**）

#### API-CLS-007 / 013  `GetStyleContributions` ｜ `GetAttackIntervalContribution`  [契约已定]
- 上游：↑ `FORM-STACK-01` · ↑ `需/15-class 第 5.4 节` Lv1 战斗风格 · ↑ `需/13-combat 第 2.3.4 节`（战士 5 级 −30%／11 级 −50% 替换，**比率值 `[已定]`**）
- 签名：`TArray<TYP-STACK-CONTRIBUTION> GetStyleContributions()`；`TYP-STACK-CONTRIBUTION GetAttackIntervalContribution()`
- 前置条件：风格已选（`007`）；`013` 的 `Level` 已达替换档
- 后置条件：`007` 出防御（AC）／攻击（攻击骰）／双武器（副手不扣调整值）三类贡献项，交 `API-CHT-004`／`API-CHT-003`；`013` 出 **`RATIO` 型**一项（`TYP-STACK-KIND.RATIO`，`61` 第 2.4 节），交 `API-CHT-003` 求值
- 幂等 / 副作用：两条均幂等、无副作用（**纯构造，不注入**；注入由调用方做）
- 失败语义：未选风格 ⇒ `007` 返回空集（合法）；行缺失 ⇒ 断言报号
- 调用方清单：`MOD-CHT`（`API-CHT-003`/`004`）、`SEQ-ATTACK`；**`013` 的最终间隔由 `API-INP-001` 消费**（✅已解除〔`ADR-0028`〕`OPEN-0237`，本批不合成）
- ⛔ 缺口：**攻击间隔基准值与合成式** ✅已解除〔`ADR-0028`〕`OPEN-0237` ⇒ `013` **只出比率贡献项**，`ACTION-INTERVAL-*` 整组空列；`STYLE-*` 行值 ⛔`OPEN-0008`

## 3. 本组事件（EVT-*）

| EVT-* | 载荷（`TYP-*`/`RUN-*`，禁止塞裸数值） | 发布方 | 订阅方 |
|---|---|---|---|
| `EVT-CLS-001` `OnLevelChanged` | `TYP-LEVEL-CHANGED`（旧等级 + 新等级 + `XpTotal` + 绝对模拟秒；**只带事实，不带派生上限**） | `MOD-CLS`（`API-CLS-002`，**每升一级恰一次**） | `MOD-CHT`（升级 HP 回满 ✅已解除〔`ADR-0028`〕`OPEN-0225`）· B11 `MOD-MGC`（法术位重算）· `MOD-UI`（B14）。⚠ **可分配点不走本沿**：`API-CLS-002` 升级时**直接调 `API-CHR-014`** 请求加点（writer 唯一 = `MOD-CHR`，`ADR-S-0016` D-4） |
| `EVT-CLS-002` `OnFeatureUsesReset` | `TYP-FEATURE-RESET`（`TYP-REST-KIND` + 被清零的能力行 ID 集 + 绝对模拟秒） | `MOD-CLS`（`API-CLS-011`，**每次休息恰一次**） | `MOD-UI`（B14 能力图标刷新）· B15 休息时序（对账） |

## 4. DUN 半边定义体（B13 写实 · `MOD-DUN`）

**通用约定**（DUN 侧共守，逐条不再重复）：① 本侧只持 `RUN-DUN-INSTANCE`/`RUN-DUN-INSURANCE`（writer 唯一 `MOD-DUN`）与 `RUN-UNIQUE-MARKS` 的首通/鲸尸字段（唯一清单 writer `MOD-ITEM`，`ADR-S-0020` D-6）；② 一切"保费/收益基数/压力当前值/撤离窗口/稀有度梯度"都是**派生**，查 `DT_DunCfg` 行 + 各单路读数现算，**零落盘**；③ 层序 = `int32` 1–3、房间/撤离点/唯一装备 = `FName` 行 ID，禁 `FString`、禁枚举（层序）、禁数组下标；④ 时刻一律**绝对模拟秒**，禁倒计时字段；⑤ 本侧**零 `SpawnActor`**（袭击队已移除，`ADR-S-0019` D-4）、**零新 `JOB-*`/`EXP-*`**、**零自掷骰**（`INV-01`）、**零金币字段**（经 `API-CHR-015`）、**零 HP 直写**（扣减 `API-CHT-DAMAGE`/治疗 `API-CHT-005`，`INV-02`）；⑥ 掉落**唯一数值源** `24-equip-item 第 4.6 节`（经 `TYP-CREATURE-ROW.Drops`），不建第二份概率/件数（R1）。

### 4.1 进入与实例

#### API-DUN-001 / 002  `EnterDungeon` ｜ `GetDungeonReadout`  [契约已定]
- 上游：↑ `INT-DIE-ROLL` `INT-ZONE-DIFFICULTY` · ↑ `需/26-dungeon 第 2/3 节`（进入前置=买生命险入场券、三层结构）· `ADR-S-0020` D-1/D-2
- 签名：`TYP-DUN-ENTER-OUTCOME EnterDungeon(TConstArrayView<int64> InsuredEquipmentIds)`；`TYP-DUN-READOUT GetDungeonReadout()`
- 前置条件：当前 `bActive=false`（不在远征中）；金币足额支付生命险固定部分（读 `API-CHR-015` 余额）；`InsuredEquipmentIds` ≤ 2 件且均为实存装备实例号（装备险可选）；入口已发现（入口刷新归 `11-world`/实装期，本入口只消费"已进入"事实）
- 后置条件：经 `API-CHT-DIE`（`GENERATION` 域）掷 `InstanceSeed` → 写 `RUN-DUN-INSTANCE`（`bActive=true`/`CurrentLayer=1`/房间装配按 `DT_DunCfg.GEN-*`/`ROOM-*` 生成/撤离点按 `EXIT-*`/`ExpeditionStartSimSeconds=now`）→ 经 `API-CHR-015` 扣生命险固定部分（200，涨价窗口内 300，↑ `需/26-dungeon 第 6 节`，查 `API-DUN-008`）→ 写 `RUN-DUN-INSURANCE`（登记件/件数）→ 发 `EVT-DUN-001` → 经 `API-SAV-001 RequestSave`（进出地牢自动存档②）；`GetDungeonReadout` 的层序/四路压力/可否撤离均现算
- 幂等 / 副作用：`001` **非幂等**（写实例/保险 + 扣金币 + 发沿 + 存档请求），远征中重复调用 ⇒ 拒绝；`002` 幂等无副作用
- 失败语义：远征中再入 ⇒ 断言 + 无副作用；金币不足 ⇒ 返回失败 + 无副作用（**不静默免票**）；登记件 > 2 或实例号不存在 ⇒ 断言 + 整批拒绝；`GEN-*`/`ROOM-*`/`EXIT-*` 缺行 ⇒ `SEQ-BOOT` 断言报号（`OPEN-0008`）
- 调用方清单：`SEQ-EXTRACT`（`50-SEQ/56`，入场步）；`002` 由 `MOD-UI`（B14）、`SEQ-EXTRACT` 读
- ⛔ 缺口：生成规模/房间/撤离点行值 ⛔`OPEN-0008`（`[初值]`）；生成算法 `[待实装期]`（只存种子）

### 4.2 撤离与死亡

#### API-DUN-003  `Extract()`  [契约已定]
- 上游：↑ `需/26-dungeon 第 5 节`（主动撤离保留全部已带出、无额外损失）· `ADR-S-0020` D-3
- 签名：`TYP-DUN-EXTRACT-OUTCOME Extract()`
- 前置条件：`bActive=true`；存在开放撤离点（`ExitPoints` 中 `bOpen=true`）；**非战斗态**（读 `API-INP-005`，战斗中不可撤离，同 `INT-SAVE` 硬规则①精神）
- 后置条件：保留全部已带出战利品（已在 `RUN-INVENTORY`，无需移动）→ 调 `API-DUN-005` 结算保险比例部分（按实际带出基准价值）→ 写 `bActive=false`/清实例 → 发 `EVT-DUN-002` → 经 `API-SAV-001 RequestSave`
- 幂等 / 副作用：非幂等（结算 + 清实例 + 发沿）；非远征态调用 ⇒ 拒绝
- 失败语义：无开放撤离点 ⇒ 返回失败 + 无副作用；战斗态 ⇒ 返回失败（读 `API-INP-005`）；保险结算失败 ⇒ 链不回滚、报 `EVT-SAV-002`（存档点唯一一致点）
- 调用方清单：`SEQ-EXTRACT`（撤离步）；`MOD-UI`（B14 撤离按钮经意图回到模拟层）
- ⛔ 缺口：撤离点数量/开闭规则 ⛔`OPEN-0008`（`[初值]`）

#### API-DUN-004  `ResolveDeath(Choice)`  [契约已定]
- 上游：↑ `需/11-world 第 6.1 节`（三层容错）`第 6.2.3 节`（简单三选一）· `INV-02` `INT-SAVE` 硬规则② · `ADR-S-0020` D-3
- 签名：`TYP-DEATH-OUTCOME ResolveDeath(TYP-DEATH-CHOICE Choice)`
- 前置条件：由 `SEQ-EXTRACT` 消费 `EVT-CHT-002` 跨零沿后调用（**第一层防死结界已由法术侧在归零瞬间拦截**，本入口只处理"已确认死亡"）；`Choice` 仅简单模式有效（硬核忽略 `Choice`、走终结链）
- 后置条件（数值 ↑ `需/11-world 第 6.1/6.2.3 节`、`需/26-dungeon 第 6 节`，`ADR-S-0020` D-3/D-4）：**硬核**：生命险已买 ⇒ 安全区魔法矩阵复活（经 `API-CHT-005` 治疗侧回满）+ 调 `API-DUN-005`（死亡未带出=0、比例部分 0、固定不退）+ 写涨价窗口（`DeathSurchargeDeadlineSimSeconds=now+2 游戏日`，经 `API-WRL-007`；窗口内再死刷新）+ 未带出/未参保战利品经 `API-ITEM-002` 丢失；生命险耗尽/未买 ⇒ 经 `API-SAV-009 MarkTerminated`（第三层硬核禁用）。**简单**：`LOAD_RECENT` ⇒ 经 `API-SAV-004` 读最近自动档；`CONTINUE_IN_PLACE` ⇒ 经 `API-CHT-005` 回满 + 经 `API-CHR-015` 扣 20% 金币（每次死亡递增 10%，递增计数事实）+ 经 `API-ITEM-002` 随机丢 1 件背包物品（骰经 `API-CHT-DIE` `SAMPLING` 域）；`RETURN_MENU` ⇒ 回主菜单（存档点一致）。发 `EVT-DUN-003`
- 幂等 / 副作用：非幂等（复活/扣金币/丢物品/终结 + 发沿）；**同一死亡沿只调一次**（`SEQ-EXTRACT` 守卫）
- 失败语义：硬核误传 `Choice` ⇒ 忽略（走终结链，不报错）；简单模式对硬核槽调 `MarkTerminated` 由 `API-SAV-009` 断言（本入口不重复判）；金币/物品扣除失败 ⇒ 链不回滚、报号
- 调用方清单：`SEQ-EXTRACT`（死亡步，**唯一调用方**）；`MOD-UI`（B14 三选一界面经意图回模拟层）
- ⛔ 缺口：无（三层容错与三选一数值需求层已定）；**内部衰竭同等待遇**（`OPEN-0228` ✅，死亡只看 HP 归零）

### 4.3 保险与掉落

#### API-DUN-005 / 008  `SettleInsurance` ｜ `QuoteInsurance`  [契约已定]
- 上游：↑ `需/26-dungeon 第 6 节`（`OPEN-0203` ✅，200/300+13%·8%/15% 按实际带出）· `ADR-S-0020` D-4
- 签名：`TYP-INSURANCE-SETTLE-OUTCOME SettleInsurance()`；`TYP-INSURANCE-QUOTE QuoteInsurance(int32 InsuredCount)`
- 前置条件：`005` 在撤离或死亡复活时调用（`bActive=true`）；`008` 任意时刻可报价（入场前/入场中）
- 后置条件（比例/固定值 ↑ `需/26-dungeon 第 6 节`，`OPEN-0203` ✅，`ADR-S-0020` D-4）：`005` 现算**收益基数** = 实际带出战利品基准价值之和（查 `63` 第 2.1 节 `BaseValueGold`，非卖价；含金币直接计入；死亡未带出=0）→ 生命险比例 = round(基数 × 13%)、装备险比例 = round(基数 × 8%/15% 按件数) → 经 `API-CHR-015` 扣比例部分 → 参保装备保留（`InsuredEquipment` 不丢失）、清登记 → 返回结算回报；`008` 现算固定部分（窗口内 300 否则 200，查 `DeathSurchargeDeadlineSimSeconds`）+ 比例部分（按预估基数，入场前基数=0 则只报固定）
- 幂等 / 副作用：`005` 非幂等（扣金币 + 清登记），同一远征只结算一次（`SEQ-EXTRACT` 守卫）；`008` 幂等无副作用
- 失败语义：金币不足扣比例 ⇒ 返回失败 + 报号（**不静默欠费**，固定部分入场已收）；非远征态调 `005` ⇒ 断言
- 调用方清单：`005` = `API-DUN-003`（撤离）/`API-DUN-004`（死亡复活）；`008` = `API-DUN-001`（入场收固定）/`MOD-UI`（B14）
- ⛔ 缺口：无（定价已决写实 `DT_DunCfg.INS-*`，`OPEN-0203` ✅）；**比例 13%/8%/15% `[初值]` 交玩测、固定 200/300 用户拍板**（改须用户同意，`ADR-S-0020` D-4）

#### API-DUN-006  `ConsumeLoot(CreatureRowId, NodeKey)`  [契约已定]（兑现占位名 `API-DUN-LOOT`，`63:105`）
- 上游：↑ `INT-DIE-ROLL` `INT-RARITY-LADDER` · ↑ `需/24-equip-item 第 4.6 节`（唯一数值源 `OPEN-0176` ✅）`第 6.4 节`（8 件饰品分层）· `OPEN-0139` ✅（骰式）· `ADR-S-0020` D-5
- 签名：`TYP-LOOT-OUTCOME ConsumeLoot(FName CreatureRowId, FName NodeKey)`
- 前置条件：`bActive=true`；`NodeKey` 未在 `ExhaustedNodes`（不补刷守卫）；`CreatureRowId` 是 `TYP-CREATURE-ROW` 已登记行
- 后置条件（骰式 ↑ `OPEN-0139` ✅，`ADR-S-0020` D-5）：读 `TYP-CREATURE-ROW.Drops`（`{行 ID, 数量, 概率}`，概率段是骰子表达式）→ 逐条经 `API-CHT-DIE`（`LOOT` 域）掷骰（d100≤N，100% 必掉）→ 命中经 `API-ITEM-001 AcquireItem` 入包（唯一装备经 `AcquiredUniqueRowIds` 去重，`MOD-ITEM` writer）→ 推进 `ExhaustedNodes`（`NodeKey` 入集，只增不减）→ 返回入包件清单
- 幂等 / 副作用：非幂等（掷骰 + 入包 + 推进耗尽集）；同一 `NodeKey` 重复调用 ⇒ 短路返回空（已耗尽，不补刷）
- 失败语义：`NodeKey` 已耗尽 ⇒ 返回空集（合法，不报错）；`Drops` 缺行 ⇒ 断言报号（`OPEN-0008`）；**不建第二份概率/件数**（R1）
- 调用方清单：`SEQ-EXTRACT`（搜刮步）/`SEQ-ATTACK`（击杀后搜刮，**击杀沿 `API-ECO-003` 已由 B10 调一次，本入口不重复**）
- ⛔ 缺口：逐层概率表行值已转骰式（`OPEN-0139` ✅，数据在 `37-creatures-*`）；掉落位结构映射 ⛔`OPEN-0008`（`ROOM-*` 行 `[初值]`）

#### API-DUN-007  `RegisterFirstClear(LayerKey)`  [契约已定]
- 上游：↑ `需/15-class 第 5.3 节`（层首通一次性 XP）· `ADR-S-0016` D-8 推论五 · `ADR-S-0020` D-5
- 签名：`bool RegisterFirstClear(FName LayerKey)`
- 前置条件：`bActive=true`；该层房间全部 `bCleared=true`（含层底守门人）
- 后置条件：经 `API-CLS-002 GrantXpOnce(SourceRowId, LayerKey)` 授予一次性 XP（幂等）→ 把 `LayerKey` 追加进 `DungeonFirstClearKeys`（与 `OnceXpKeys` 同源对账）→ 返回是否首次
- 幂等 / 副作用：**幂等**（键已在集内 ⇒ 零授予、零写入、返回 false）；副作用 = 调 `GrantXpOnce` + 写键集
- 失败语义：该层未全清 ⇒ 返回 false + 无副作用；`LayerKey` 空 ⇒ 断言
- 调用方清单：`SEQ-EXTRACT`（层清理完成步）
- ⛔ 缺口：层首通 XP 来源值 ⛔`OPEN-0019`（`[初值]`，七来源之一）；行值 ⛔`OPEN-0008`

## 5. DUN 侧事件（EVT-DUN-*）

| EVT-* | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 订阅方 |
|---|---|---|---|
| `EVT-DUN-001` `OnDungeonEntered` | `TYP-DUN-ENTERED`（`InstanceSeed` + 入场绝对模拟秒 + 登记件数；**只带事实，不带派生保费/压力阈值**） | `MOD-DUN`（`API-DUN-001`，每次入场恰一次） | `MOD-UI`（B14 地牢面板）· `MOD-SAV`（存档时机）· `MOD-ECO`（地牢生态刷新） |
| `EVT-DUN-002` `OnDungeonExtracted` | `TYP-DUN-EXTRACTED`（撤离点行 ID + 撤离绝对模拟秒 + 保留件数事实） | `MOD-DUN`（`API-DUN-003`，每次撤离恰一次） | `MOD-UI`（B14）· `MOD-SAV` |
| `EVT-DUN-003` `OnDungeonDeath` | `TYP-DUN-DEATH`（`TYP-DEATH-CHOICE` + 是否复活 + 是否终结 + 死亡绝对模拟秒；**不带派生保费/惩罚金额**） | `MOD-DUN`（`API-DUN-004`，每次死亡恰一次） | `MOD-UI`（B14）· `MOD-SAV`（终结标记时机） |

## 8. 可验收断言（GWT-CLS-*）

- **GWT-CLS-01**（派生量不落盘）：Given 全工程，When grep `RUN-*` 中名为 `LevelCap|XpToNext|ProficiencyBonus|CasterKind|MaxRing|FeatureUsesRemaining|Initiative` 的字段，Then 命中 = 0；成长面持久化只有 `69` 第 2.1 节的九个事实字段。
- **GWT-CLS-02**（writer 唯一）：Given 全工程，When grep `MOD-CLS` 内对 `RUN-CHR-ATTRIBUTES`（含 `DistributablePoints`）的赋值点，Then 命中 = 0；加点只经 `API-CHR-014`，`RUN-CLS-PROGRESSION` 的 writer 只有 `MOD-CLS`。
- **GWT-CLS-03**（加值单点）：Given 全工程，When grep `MOD-CLS` 内的熟练加值公式实现，Then 命中 = 0；`API-CLS-004` 的返回值恒等于 `API-CHT-002 ProficiencyBonusOf(Level)`。
- **GWT-CLS-04**（XP 单调用方 + 封顶）：Given 一次击杀沿，When 跑 `SEQ-ATTACK`，Then `API-CLS-002` 恰被调一次、`EVT-CLS-001` 每级恰一条；Given `Level = LevelCap`，When 再授予 XP，Then `Level` 不变、`bCapReached = true`、无沿。
- **GWT-CLS-05**（一次性选定不可改）：Given 已选战斗风格，When 再调 `SelectFightingStyle`（任一行的），Then 返回 `false`、字段不变、无副作用；子职与武器专精同型。
- **GWT-CLS-06**（接缝不猜值）：Given `DT_ClassCfg` 的 `MASTERY-*` 为空列、`XP-*`/`FEATURE-*` 缺行，When 启动 `SEQ-BOOT` 并分别触发 ①一次武器专精效果求值 ②一次 XP 授予 ③一次能力次数查询，Then 三处断言失败并分别报出 `OPEN-0236`、`OPEN-0008`/`OPEN-0019`、`OPEN-0008`；**`API-CLS-008` 只回选择、不报错**（空选择合法）。
- **GWT-CLS-07**（先攻零实装，`OPEN-0235`）：Given 全工程，When grep `Initiative|先攻|RollInitiative|TurnOrder`，Then 命中 = 0（`91-GLOSSARY` 的「先攻（已作废）」词条与本组红线留痕除外）；`FEATURE-*` 无先攻行；「被偷袭时 AC +2」照常经 `API-CHT-004` 注入。
- **GWT-CLS-08**（只出贡献项）：Given 全工程，When grep `MOD-CLS` 内的"池内取高／池间相加／比率相乘"实现或最终攻击间隔合成式，Then 命中 = 0；`007`/`013` 的返回值一律是 `TYP-STACK-CONTRIBUTION`，求值唯一在 `API-CHT-003`。
- **GWT-CLS-09**（三轨等价 + 休息幂等）：Given 同一起点，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的 `Level`/`XpTotal`/`FeatureUses`/`EVT-CLS-*` 条数逐项相等；Given 同一休息周期，When 连调两次 `API-CLS-011`，Then 第二次短路、`EVT-CLS-002` 只一条。
- **GWT-CLS-10**（一次性来源幂等 + 已授予集单点）：Given 同一 `OnceKey`，When 连调两次 `GrantXpOnce`，Then 第二次 `XpGranted = 0`、`bAlreadyGranted = true`、`XpTotal`/`Level`/`OnceXpKeys` 零变化、无沿；Given 全工程，When grep `MOD-FOOD`／`MOD-BLD`／`MOD-DUN`／`MOD-WRL` 内自建的"已授予过 XP"集合，Then 命中 = 0（该事实唯一在 `RUN-CLS-PROGRESSION.OnceXpKeys`）；Given 一次性来源行，When 误用 `GrantXp`，Then 断言 + 零副作用。

## 8b. 可验收断言（GWT-DUN-*，B13）

- **GWT-DUN-01**（实例种子复现 + 派生不落盘）：Given 同一 `InstanceSeed`，When 实装期算法分别在建实例与读档后复现，Then 层序/房间装配/撤离点逐项相等；Given 全工程，When grep `RUN-DUN-*` 中名为 `RarityGradient|PressureValue|ExtractWindow|PremiumAmount|CarriedBaseValue|bCanExtract` 的字段，Then 命中 = 0（地牢侧持久化只有 `72` 第 2.1/2.2 节的事实字段）。
- **GWT-DUN-02**（writer 唯一 + 唯一清单分家）：Given 全工程，When grep `RUN-DUN-INSTANCE`/`RUN-DUN-INSURANCE` 赋值点，Then 全部命中 `MOD-DUN`；When grep `AcquiredUniqueRowIds` 赋值点，Then 全部命中 `MOD-ITEM`（`MOD-DUN` = 0）；`DungeonFirstClearKeys`/`WhaleEventCount` 赋值点全部命中 `MOD-DUN`。
- **GWT-DUN-03**（四路压力只组合）：Given 全工程，When grep `MOD-DUN` 内的时间/理智/负重/口粮单路数值实现，Then 命中 = 0；四路读数只出现在 `API-WRL-001`/`API-CHR-006`/`API-ITEM-005`/`MOD-FOOD` 调用记录，本模块只组合成撤离窗口。
- **GWT-DUN-04**（撤离权威 + 死亡单调用方）：Given 一次主动撤离，When 跑 `API-DUN-003`，Then 已带出战利品全保留、无额外损失；Given 一次死亡沿，When 跑 `SEQ-EXTRACT`，Then `API-DUN-004` 恰被调一次、`EVT-DUN-003` 恰一条；硬核生命险耗尽 ⇒ `API-SAV-009` 恰一次。
- **GWT-DUN-05**（保险单一基数 + 死亡不退固定，比例 ↑ `需/26-dungeon 第 6 节` `OPEN-0203` ✅）：Given 同一次远征实际带出基准价值 V，When 撤离结算，Then 生命险比例 = round(V×13%)、装备险 = round(V×8%/15%)；Given 死亡未带出（V=0），When 结算，Then 比例部分 = 0、固定部分已收不退；Given 全工程，When grep `MOD-DUN` 内 `GoldBalance` 赋值点，Then 命中 = 0（金币只经 `API-CHR-015`）。
- **GWT-DUN-06**（掉落唯一源 + 不补刷 + 零自掷）：Given 全工程，When grep `MOD-DUN` 内自建的掉落概率/件数表，Then 命中 = 0（唯一源 `TYP-CREATURE-ROW.Drops`）；When grep `FRand|FMath::RandRange`，Then 命中 = 0（掷骰只经 `API-CHT-DIE` `LOOT`/`GENERATION` 域）；Given 同一 `NodeKey`，When 连调两次 `API-DUN-006`，Then 第二次返回空集（已耗尽，不补刷）。
- **GWT-DUN-07**（零旁路 + 袭击移除）：Given 本模块实现体，When grep `SpawnActor|EVT-ECON-003 订阅|CurrentHp 直写|RUN-ITEM-* 赋值`，Then 四处命中均 = 0（袭击队已移除、HP 经 `API-CHT-005`、物品经 `API-ITEM-001`/`002`）。
- **GWT-DUN-08**（三轨等价 + 迁移纯字段）：Given 同一存档，When 分别走 ①逐帧推进一次远征 ②快进 ③存→读档，Then 实例层序/保险窗口/唯一性键集/`EVT-DUN-*` 条数逐项相等；Given `Migrate_v6_to_v7`，When 静态扫描其体，Then 不含随机入口/结算入口/写盘，且不从 `DT_DunCfg`/`Drops` 反推任何实例/保险/唯一性条目（`ADR-S-0013` D-5）。
- **GWT-DUN-09**（层首通幂等）：Given 同一 `LayerKey`，When 连调两次 `API-DUN-007`，Then 第二次返回 false、`DungeonFirstClearKeys` 零变化、`API-CLS-002 GrantXpOnce` 零授予（键已在 `OnceXpKeys`）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*` 或指到 `DT_ClassCfg` 的一行）；给未定项拍值（L3）——本组红线：**不得给 `OPEN-0236` 填武器专精档位序或效果**、**不得给 `OPEN-0019` 填七来源 XP 值**、**不得给 `OPEN-0008` 提前落任何行值**、**不得给 `OPEN-0225` 合成 HP 上限式**。
- 建 `TYP-CLASS`／`TYP-SUBCLASS`／`TYP-XP-SOURCE`／`TYP-LEVEL` 枚举；用 `FString` 或数组下标传职业／子职／风格／能力／熟练／经验来源；把 `Readout`／贡献项／事件载荷塞进任何 `RUN-*`。
- 建任何**先攻**入口／字段／枚举／排序对象（⛔`OPEN-0235` ✅已决）；把「遭遇开始 3s」实现成先攻窗口（并入 ⛔`OPEN-0018`）；借用 `需/23-ecology:113` 的生物骰梯当玩家武器梯（`ADR-S-0016` 否决项 F）。
- 写 `RUN-CHR-ATTRIBUTES` 的任何字段（writer 唯一 `MOD-CHR`）；自算熟练加值（唯一 `API-CHT-002`）；自实现叠加求值（唯一 `API-CHT-003`）；自掷随机数（`INV-01`）；自建扣血或治疗通道（`INV-02`，唯一 `API-CHT-DAMAGE`／`API-CHT-005`）。
- 在本组持战斗态或动作锁定（归 `MOD-INP` 门控侧，`30-CONTRACT/40`）；自定脱战延迟或战斗态判据（✅已解除〔`ADR-0028`〕`OPEN-0238`）；出最终攻击间隔（✅已解除〔`ADR-0028`〕`OPEN-0237`，只出 `RATIO` 贡献项）。
- 新开 `JOB-*` 或 `EXP-*`（成长无周期节拍）；`SpawnActor`（`AnjiaoSim` grep = 0）；把休息触发点写在本批（归 **B15**）；把法术位表写在本组（归 **B11** `SEC-MGC`）；反向依赖 `MOD-MGC` 推定兼职合成等级。
- **CLS 半边**写 `API-DUN-*` 定义体（DUN 半边定义体在第 4/5 节，归 `MOD-DUN`，`ADR-S-0020`）；写 `UCLASS` 名与宿主细节（CLS 归 `20-MODULE/25` 第 4 节、DUN 归 `20-MODULE/31` 第 4 节）；写状态迁移守卫（归 `40-STATE`）；写步序（CLS 归 `50-SEQ/54`、DUN 归 `50-SEQ/56`）。
- **DUN 半边红线**（`ADR-S-0020`）：自掷骰（唯一 `API-CHT-DIE`）／自持金币（经 `API-CHR-015`）／直写 HP（扣减 `API-CHT-DAMAGE`、治疗 `API-CHT-005`）／自建防死结界（法术侧）／建第二份掉落概率/件数（唯一源 `24-equip-item 第 4.6 节`）／自算四路压力单路数值／`SpawnActor` 或消费 `EVT-ECON-003`（袭击队已移除，`ADR-S-0019` D-4）／写 `AcquiredUniqueRowIds`（writer `MOD-ITEM`）／给 ⛔`OPEN-0008` 填生成规模行值／改保险固定部分 200/300（须用户同意）／把派生量（保费/基数/压力/撤离窗口）塞进 `RUN-DUN-*`／建 `TYP-DUN-LAYER` 枚举／建任何先攻节点（⛔`OPEN-0235` ✅）。