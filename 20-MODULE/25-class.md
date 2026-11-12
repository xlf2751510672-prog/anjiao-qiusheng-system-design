# 模块卡：职业成长与经验曲线（表驱动） ｜ `MOD-CLS`

<!--HEAD id="MOD-CLS" kind="module" status="契约已定" max_lines="300"
  upstream="INT-LEVEL-CAP INT-PROFICIENCY INT-HALF-CASTER INT-ZONE-DIFFICULTY INT-SAVE INT-DIE-ROLL FORM-STACK-01 INV-01 INV-07 ADR-S-0016 可运行必需"
  req_src="需/10-CORE/15-class.md 第 5.1 节 第 5.2 节 第 5.3 节 第 5.4 节 需/10-CORE/12-character.md 第 3.1.2b 节 需/10-CORE/13-combat.md 第 2.3.4 节 第 2.3.8 节 需/10-CORE/11-world.md 第 6.2.1 节 需/40-INTERFACE.md 第七节"
  provides="API-CLS-001 API-CLS-002 API-CLS-003 API-CLS-004 API-CLS-005 API-CLS-006 API-CLS-007 API-CLS-008 API-CLS-009 API-CLS-010 API-CLS-011 API-CLS-012 API-CLS-013 EVT-CLS-001 EVT-CLS-002 RUN-CLS-PROGRESSION TYP-CASTER-KIND"
  consumes="MOD-CHR MOD-CHT MOD-SAV MOD-UI API-CHR-014 API-CHT-002 API-WRL-001 INT-LEVEL-CAP INT-PROFICIENCY INT-HALF-CASTER FORM-STACK-01"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/38-progression-dungeon.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/40-input-action.md 50-SEQ/54-attack-resolve.md 10-ARCH/15-save-pipeline.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0019 OPEN-0235"
-->

> 一句话身份：**全工程唯一的"这个角色几级、还差多少经验、熟练加值多少、选了哪个子职/风格/专精、这项能力还剩几次"五问的权威**——别的模块决定"该给多少 XP、加值怎么合、HP 上限怎么算、法术位怎么排"，只有本模块决定"成长事实的写入与成长读数的现算"。
> 状态：`[契约已定]`（2026-11-12 · B10，用户 2026-11-11 指派整卡归本批）。⚠ **准入范围**：① **一条效果路径不准入实装**——✅已解除〔`ADR-0028`〕`OPEN-0236`（战士 Lv12 武器专精**档位序全库无定义体**）使 `API-CLS-008` **只回"选了哪一档"、不回任何效果**，`DT_ClassCfg.MASTERY-*` 整组空列；② **一条调用停在 `[设计中]`**——✅已解除〔`ADR-0028`〕`OPEN-0225`（HP 上限式"力量加成"项两读）使**升级 HP 回满**不实现（`API-CLS-003` 的每级固定值读数照常可交，`API-CHT-005` 签名不动）；③ **先攻零实装**——用户 2026-11-12 裁定「本作没有先攻概念」（⛔`OPEN-0235` ✅已决）⇒ 本模块**零先攻入口／字段／枚举／排序对象**，「被偷袭时 AC +2」保留（走 `FEATURE-*` → `API-CHT-004`）。其余 13 条 `API-CLS-*` + 2 条 `EVT-CLS-*` 可交 Windows 实装。
> 契约正文一律在 `30-CONTRACT/38` 的 **CLS 半边**（**号段 `API-CLS-001~099`／`EVT-CLS-001~099` 由 B10 自己声明**，L10；`API-DUN-*` 骨架零改动归 B13），本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0016`（D-4 可分配点唯一 writer／D-6 两面一次递增／D-7 先攻取消与专精留缝／D-8 行 ID 不冻结枚举 + 一次性 XP 键集），字段名在 `69-structs-progression-input` 第 2.1 节，枚举成员在 `61-enums` 第 2.10 节。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **等级与经验事实的唯一 writer**（`API-CLS-001`/`002`）：`Level`／`XpTotal`／`OnceXpKeys` **落盘**（事实），等级上限／距下一级还需 XP **不落盘**（查 `CLASS-CAP-*`／`XP-*` 行现算）；12 级封顶、可连升多级、每升一级发一条沿 —— ↑ `INT-LEVEL-CAP`、↑ `需/15-class 第 5.2/5.3 节`。
2. **一次性经验来源的幂等闸门**（`API-CLS-002 GrantXpOnce`）：七来源里四条是"首次…只计一次"，**"给没给过"这份事实集中在 `OnceXpKeys` 一个字段**，不让四家调用方各存一份"已做过"集合（`ADR-S-0016` D-8 推论五）—— ↑ `需/15-class 第 5.3 节` 经验来源表。
3. **每级 HP 固定值的查表出口**（`API-CLS-003`）：生命骰**不掷骰**、一律取固定值（↑ `需/15-class:42` `[已定]`）⇒ 纯查表零随机；**上限合成不在本模块**（`API-CHT-005`，✅已解除〔`ADR-0028`〕`OPEN-0225`）—— ↑ `需/15-class 第 5.1 节`「每级 HP 固定值」列。
4. **熟练选择集与施法者类别的读数**（`API-CLS-004`/`009`/`010`）：加值**转调 `API-CHT-002 ProficiencyBonusOf`**、本模块零第二处实现；施法者类别是 `CLASS-*` 行标签（`TYP-CASTER-KIND` 四成员），半施法者取整**只出规则形状**、入参由 B11 提供 —— ↑ `INT-PROFICIENCY`、↑ `INT-HALF-CASTER`。
5. **三项一次性选定与职业能力次数**（`API-CLS-005`/`006`/`008`/`011`/`012`）：风格 Lv1／子职 Lv3／专精 Lv12 **选定终身不可改**；`FeatureUses` 存**已用次数**（事实），上限与剩余现算；长休/短休清零入口本批交、**触发点归 B15** —— ↑ `需/15-class 第 5.4 节`、↑ `需/13-combat 第 2.3.8 节`。
6. **成长侧贡献项的出口**（`API-CLS-007`/`013`）：战斗风格三类贡献项 + 攻击间隔 **`RATIO` 型一项**，**只出 `TYP-STACK-CONTRIBUTION`、不出最终值**（求值唯一在 `API-CHT-003`）—— ↑ `FORM-STACK-01`、↑ `需/13-combat 第 2.3.4 节`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| **可分配属性点余额**（`DistributablePoints`） | `MOD-CHR`（唯一 writer，经 **`API-CHR-014`** 请求加点；`ADR-S-0016` D-4） | 本模块写 `RUN-CHR-ATTRIBUTES` 任一字段 |
| 熟练加值公式、叠加求值、AC 合计、伤害与 HP | `MOD-CHT`（B4，`API-CHT-002`/`003`/`001`/`DAMAGE`/`005`） | 本模块自算加值、自实现"池内取高／池间相加／比率相乘"、出现 HP 加减 |
| 随机数（含回气治疗量 `1d10+等级` 的骰） | `MOD-CHT`（`API-CHT-DIE`，`INV-01`） | 本模块出现 `FMath::Rand`/`FRandomStream` |
| **HP 上限式的语义**（含"力量加成"项）与升级 HP 回满 | 需求层 `需/12-character 第 3.1 节` + `MOD-CHT`（✅已解除〔`ADR-0028`〕`OPEN-0225`） | 本模块给力量加成拍一个式子、或在升级沿里直接写 HP |
| **法术位表、施法距离、法术冷却、专注** | `MOD-MGC`（B11，`SEC-MGC`） | 本模块持法术位字段，或反向依赖 `MOD-MGC` 推定兼职合成等级 |
| **武器专精档位序与效果** | ✅已解除〔`ADR-0028`〕`OPEN-0236`（需求层未裁） | 本模块填 `MASTERY-*` 任一行、实现升档判定、借用 `需/23-ecology:113` 的生物骰梯 |
| **先攻**（加值／排序／遭遇开始掷骰） | **已取消**（⛔`OPEN-0235`，用户裁定） | 本模块任何 `Initiative`/`TurnOrder` 节点，或把「遭遇开始 3s」实现成先攻窗口（并入 ⛔`OPEN-0018`） |
| 战斗态判定、动作锁定、站定判定、攻击间隔合成 | `MOD-INP` 门控侧（B10，`30-CONTRACT/40`；✅已解除〔`ADR-0028`〕`OPEN-0237`/`OPEN-0238`） | 本模块持战斗态或锁、自定脱战延迟、出最终攻击间隔 |
| 能力**效果本体**（回气治疗、动作如潮的额外攻击、子职效果） | 调用方经 `API-CHT-DIE` + `API-CHT-005`/`API-CHT-004` 结算 | 本模块在 `SpendFeatureUse` 里直接扣次数又直接治疗 |
| 休息时序（长休/短休完成的触发点）、角色创建（选风格） | **B15**（`SEQ-CHAR-CREATE` 与休息链） | 本模块自建休息节拍或创建流程 |
| 击杀判定、尸体生成、种群 −−、掉落 | `MOD-CHT`／`MOD-ECO`（B9，`API-ECO-003`）／`MOD-DUN`（B13） | 本模块在 XP 入口里顺手生成尸体或改种群 |
| 存档落盘与迁移、UI 呈现、经验曲线**行值** | `MOD-SAV`（B7）／`MOD-UI`（B14）／内容导入批次（⛔`OPEN-0008`/`OPEN-0019`） | 本模块写盘、操作控件、正文或实现里出现裸数值 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-CLS-001` | `GetLevelReadout`：`(职业行 ID, 等级, 上限派生, 累计 XP, 距下一级派生)` | ↑ `INT-LEVEL-CAP` | `30-CONTRACT/38` 第 2.1 节 |
| `API-CLS-002` | `GrantXp`（可重复来源）｜`GrantXpOnce`（**一次性来源，幂等**）：写 XP/等级 + 发沿 + 请求加点 | ↑ `需/15-class 第 5.3 节` | 同上 |
| `API-CLS-003` | `HpFixedPerLevel`：每级 HP 固定值**纯查表**（生命骰不掷骰） | ↑ `需/15-class 第 5.1 节` + `:42` | 同上 |
| `API-CLS-004` | `GetProficiencyBonus`（**转调 `API-CHT-002`**）｜`IsProficient` | ↑ `INT-PROFICIENCY` | 同上（第 2.2 节） |
| `API-CLS-009` | `GetCasterReadout`｜`HalfCasterRings`：施法者类别 + 最高环位 + 取整**规则形状** | ↑ `INT-HALF-CASTER` | 同上 |
| `API-CLS-005` | `SelectSubclass`｜`SelectFightingStyle`｜`SelectWeaponMastery`：**一次性选定不可改** | ↑ `需/15-class 第 5.3/5.4 节` | 同上（第 2.3 节） |
| `API-CLS-008` | `GetWeaponMasterySelection`：**只回选择、不回效果** | ✅已解除〔`ADR-0028`〕`OPEN-0236` | 同上（效果侧 `[设计中]`） |
| `API-CLS-006` | `GetFeatureReadout`｜`GetUnlockedFeatures`：能力解锁与次数读数（上限/剩余现算） | ↑ `需/15-class 第 5.4 节` | 同上（第 2.4 节） |
| `API-CLS-012` | `SpendFeatureUse`：已用次数 ++（**效果本体不在本模块**） | 同上 | 同上 |
| `API-CLS-011` | `ResetFeatureUses(TYP-REST-KIND)`：按恢复节拍列清零（**本批零调用方**，触发点归 B15） | ↑ `需/13-combat 第 2.3.8 节` | 同上 |
| `API-CLS-010` | `SetProficiencies`｜`GetProficiencyRows`：熟练**选择集**的写与读 | ↑ `INT-PROFICIENCY` | 同上（第 2.2 节） |
| `API-CLS-007` | `GetStyleContributions`：战斗风格三类贡献项（**只出贡献项**） | ↑ `FORM-STACK-01` | 同上（第 2.5 节） |
| `API-CLS-013` | `GetAttackIntervalContribution`：攻击间隔 **`RATIO` 型一项**（不出最终间隔） | ↑ `需/13-combat 第 2.3.4 节` | 同上（✅已解除〔`ADR-0028`〕`OPEN-0237` 只卡合成侧） |
| `EVT-CLS-001` | `OnLevelChanged`：**每升一级恰一条**（载荷只带事实 + 绝对秒） | ↑ `INT-LEVEL-CAP` | `30-CONTRACT/38` 第 3 节 |
| `EVT-CLS-002` | `OnFeatureUsesReset`：每次休息恰一条（载荷带休息种类与被清零行 ID 集） | ↑ `需/13-combat 第 2.3.8 节` | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`API-CHT-002 ProficiencyBonusOf(Level)`（B4）**：熟练加值的**唯一实现**，`API-CLS-004` 转调它（`ADR-S-0016` D-8 推论三）。本模块**零第二处加值公式**。
- **`API-CHR-014 GrantDistributablePoints(Delta, CauseId)`（B10 在 `32` 补的一条）**：升级时**请求**加可分配点，本模块自己不写该字段（`ADR-S-0016` D-4）。**同一升级沿只准调一次**，幂等键 = `EVT-CLS-001` 的新等级。
- **`API-WRL-001`（`SimSeconds`）**：两条事件载荷的绝对时刻唯一来源（`ADR-S-0008` D-1）。**禁止**读实时秒或帧计数。成长面**无周期节拍**，故不消费 `API-WRL-007`（天／游戏日换算）与 `API-WRL-008`（快进）——快进等价由"事实 + 现算"天然成立。
- **只读内容表**：`DT_ClassCfg`（行组 `CLASS-*`/`CLASS-CAP-*`/`XP-*`/`XP-SRC-*`/`FEATURE-*`/`STYLE-*`/`SUBCLASS-*`/`PROF-*`，⛔`MASTERY-*` 空列；形状见 `69` 第 3.1 节）。**七类业务表里没有职业表**，这是本表存在的唯一理由。
- **消费的 `EVT-*`：零条**——本模块**不订阅任何事件**。成长是"被调用即结算"：XP 由调用方（本批 `SEQ-ATTACK`）直接调 `002`，休息清零由 B15 直接调 `011`，选定由 B14/B15 直接调 `005`。**不订阅 `EVT-CHT-002`（HP 跨零沿）**：死亡后果归 B13／世界层，本模块不持死亡结论；**不订阅 `EVT-CHR-002`（休息结算完成）**：清零走直接调用，避免"事件 + 直调"双路径（同 `GWT-ECO-03` 手法）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoProgressionComponent : UActorComponent`（挂在玩家／可操作角色 Actor 上，与 `UAnjiaoCharacterComponent` 并列） | **Actor 级**（随角色生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | `RUN-CLS-PROGRESSION` | 002（含 `GrantXpOnce`）、005、010、011、012 + 两条 `EVT-CLS-*` 的唯一发布点 |
| `UAnjiaoClsRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 001、003、004、006、007、008、009、013（八条皆可静态单测） |
| （**不设** World 级 Subsystem、**不设**独立节拍服务） | — | — | — | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。
- **为什么是 Actor 级而不是 World 级**：`RUN-CLS-PROGRESSION` 是**逐角色一份**（`69` 第 2.1 节），与 `RUN-CHR-ATTRIBUTES`／`RUN-CHR-PRESSURES` 同宿主形态。提成 WorldSubsystem 字段会让多角色（队伍／随从，归后续批次）立刻出现**第二份成长账本**——这正是 `22-character` 第 4 节对 `RUN-CHR-*` 的同一条否决理由，本模块照抄该形态，不另发明。
- **为什么不设 World 级 Subsystem、不设节拍服务**：成长**无周期量**（没有"每秒回多少经验"这类东西），升级是事件驱动、休息清零是调用驱动 ⇒ 零 `JOB-*`（第 6 节）。对照 `MOD-INP` 门控侧必须有 T1 `JOB-ACTION-TICK`（执行窗口到点有副作用），本模块没有任何"到点要做的事"。
- **为什么"求值"与"写入"分两个对象**：等级读数、每级 HP 固定值、熟练加值、施法者类别、能力读数、两类贡献项全是"事实字段 + 表行 → 现算"的纯函数（以入参接事实，不持 World/Actor 引用），分开才能不构造 Actor 就单测（同 B3 `UAnjiaoAttributeRules`、B4 `UAnjiaoStackRules`、B9 `UAnjiaoEcoRules`）；写入侧集中在组件才能守住 `RUN-CLS-PROGRESSION` 的 writer 唯一。
- **判定（可 grep）**：① 本模块 `SpawnActor|DestroyActor` 命中 = 0（角色 Actor 由表现层装配根经 `SEQ-CHAR-CREATE` 生成，**B15**，`ADR-S-0016` D-3）；② 随机函数调用点 = 0（`INV-01`）；③ HP 加减点 = 0（`INV-02`）；④ 对 `RUN-CHR-ATTRIBUTES`／`RUN-CHT-*`／`RUN-INP-ACTION-GATE` 的赋值点 = 0；⑤ `Initiative|TurnOrder|先攻` 命中 = 0（⛔`OPEN-0235`，`91-GLOSSARY` 词条与本卡留痕除外）；⑥ `TYP-CLASS`/`TYP-SUBCLASS`/`TYP-XP-SOURCE`/`TYP-LEVEL` 命中 = 0。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-CLS-PROGRESSION`（`ClassRowId`／`Level`／`XpTotal`／`SubclassRowId`／`FightingStyleRowId`／`WeaponMasteryRowId`／`ProficiencyRowIds`／`FeatureUses`／`OnceXpKeys` 九个事实字段 + `SchemaVersion` 校验副本） | `MOD-CLS`（唯一：002／005／010／011／012） | `API-CLS-*`、`MOD-CHT`（HP 上限式的等级项）、`MOD-CHR`、B11 `MOD-MGC`、`MOD-UI`、`MOD-SAV` | **Y** | `[契约已定]`（行值 ⛔`OPEN-0008`/`OPEN-0019`；专精效果侧 ✅已解除〔`ADR-0028`〕`OPEN-0236`） |
| 等级上限、距下一级还需 XP、熟练加值、施法者类别、12 级内最高环位、各能力剩余次数、贡献项 | **无人写**（每次现算：事实字段 + `DT_ClassCfg` 行 + `API-CHT-002`） | 经 `API-CLS-*` 查询 | **N**（`ADR-S-0016` D-1；`GWT-CLS-01` 的 grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：`RUN-CLS-PROGRESSION` 只有 `MOD-CLS`；`RUN-CHR-ATTRIBUTES`（含 `DistributablePoints`）只有 `MOD-CHR`，**本模块零写**（只经 `API-CHR-014` 请求）；`RUN-INP-ACTION-GATE` 只有 `MOD-INP` 门控侧，**本模块零写**。三者按 writer 分家（同 `67`／`68` 手法）。
**无发号器**：成长面逐角色一份、以角色身份寻址，不是可增删的实例集合；能力次数是 `int32` 计数、熟练与三项选定是行 ID、一次性键是组合行 ID ⇒ `RUN-CLS-PROGRESSION` **零 `Next*Id` 字段**（`ADR-S-0016` D-8）。
**存档面**：`SEC-CLS`（`10-ARCH/15` 第 2 节清单第 **16** 面，本批新增，writer `MOD-CLS`）；与 `SEC-INP`（#17）**同批共用一次递增** `schema_version` **3 → 4**，v3 槽经 `Migrate_v3_to_v4` **补空集**（等级 1／经验 0／次数全零／三选定空／`OnceXpKeys` 空集）读回**一个刚创建、什么都没给过 XP 的角色**（**不得**从 `DT_*` 或"已制作过的配方"反推）。**法术位不在本面**（归 B11 `SEC-MGC`）；**可分配点不在本面**（在 `SEC-CHR`，writer `MOD-CHR`）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`、零 `EXP-*` 投递，`ADR-S-0016` D-8） | — | — | — |

- **成长无周期节拍**：XP 授予、选定、次数消耗、休息清零全是**调用驱动**；升级沿在 `002` 的同一次调用内发出，不存在"待决升级队列"。
- **不投 `RUN-EXPIRY-QUEUE`**：本模块没有任何"到点有副作用"的事（对照 `MOD-ECO` 的腐坏/补刷、`MOD-INP` 的执行窗口解锁）。休息的**时长推进**归 B15 休息链与 `MOD-WRL` 的快进入口，本模块只在被调到时清零。
- **`SEQ-DAILY-TICK` 不含本模块步骤**：成长不做日结算（无"每日经验上限"这类需求层条文）；`API-CLS-011` 也**不是**日链的一步。
- 频率与档位定义在 `ADR-S-0004`、登记在 `ARC-TICK` 第 3 节，本卡不重抄。

## 7. 接缝与状态机 / 时序落点

- **状态机**：**本模块不持任何状态机**。等级是 `int32` 事实、不是态；三项选定是"空/非空"的一次性字段、**不建 `SM-*`**（建了就要给"已选"落一个状态位，而它已由行 ID 是否为空完全决定）；能力次数是计数、不是档位机。
- **时序**：`SEQ-ATTACK`（`50-SEQ/54`，本批转正）的**击杀步**是本批唯一 XP 调用方（`GrantXp` **恰调一次**）；其**职业能力分支**消费 `006`/`012`（回气的「战斗中仅 1 次」守卫由该链消费 `API-INP-005`，✅已解除〔`ADR-0028`〕`OPEN-0238`）。`SEQ-CHAR-CREATE`（`50-SEQ/52`）与休息链归 **B15**，本批只交入口。
- **架构**：`ARC-OWNERSHIP` D-1（宿主级别）／D-3（禁 Actor 引用 ⇒ 行 ID + 角色身份寻址）／D-5（唯一写入方）／D-7（持久化归属）；`ARC-TOPOLOGY` D-2／D-7；`ARC-SAVEPIPELINE`（B7 汇总 + B10 的 `SEC-CLS` 面）；`ARC-DATAPIPELINE` D-2（本层只定列与类型，行值归内容批次）。
- **口径决策**：`ADR-S-0016`（D-4／D-6／D-7／D-8，本批新建）；与 `ADR-S-0009`／`0010`／`0013`／`0014`／`0015` 同构（真源最少、派生全算、比率一律千分比定点、缺行即断言）。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7，`schema_version = 4`）；`DT_ClassCfg` 行值落地 → 内容导入批次（⛔`OPEN-0008`/`OPEN-0019`）；**武器专精档位序与效果** → ✅已解除〔`ADR-0028`〕`OPEN-0236`（裁决后只填 `MASTERY-*` 行 + 补一条升档判定，签名不变）；**升级 HP 回满** → ✅已解除〔`ADR-0028`〕`OPEN-0225`；法术位与兼职合成等级 → B11；休息触发点与角色创建 → B15；地牢半边 `API-DUN-*` → B13；升级界面与能力图标 → B14。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B10 |
|---|---|---|---|
| 战士 Lv12「武器专精 +1 档」的**档位序与效果**全库无定义体 | **`OPEN-0236`**（本批 L4 新立） | `API-CLS-008` **只回选择**；`MASTERY-*` 整组空列 + 缺行断言报号；**不借用生物骰梯** | **局部阻塞**：效果侧不可交；选定入口与落盘字段照常可交 |
| HP 上限式里"力量加成"项两读（同句双名词，R7） | **`OPEN-0225`**（B4 立） | `API-CLS-003` 只交**每级固定值一项**，不合成上限；升级 HP 回满那条调用停 `[设计中]` | 只卡**升级回满**一条调用；`API-CHT-005` 签名不动 |
| 经验曲线**七来源值**为 `[初值]`（用户授权补值、未校准） | **`OPEN-0019`**（需求层既有 ⏳） | `XP-SRC-*` 只定列与行 ID 形状，值留空 | 不阻塞契约，阻塞**通关节奏**（需求层目标 20–30 游戏日） |
| 战士 Lv7「战斗直觉」的**「遭遇开始 3s」窗口起点**无定义体 | **`OPEN-0018`**（需求层既有 ⏳，按 R3 并入不另立号） | `FEATURE-*` 该行只留「被偷袭时 AC +2」；窗口起点列空 | 不阻塞：AC +2 那条照常经 `API-CHT-004` 注入 |
| **先攻**（需求层 `15-class:138` 原文 `[已定]`，但用户裁定取消） | **`OPEN-0235`** ✅已决（本批 L4 回流） | **零实装**：无先攻入口/字段/枚举/排序对象；`FEATURE-*` 无先攻行 | 不阻塞（已取消即不实装；需求库两处正文作废留痕**待授权**） |
| 一切**行值**（曲线阈值/来源值/能力次数/风格加值/子职分档） | **`OPEN-0008`**（✅已决·**执行已完成**〔需求库第二十八批 `ADR-0029`〕；但本表是**本层技术配置表**，其行值不属需求层七类业务表，仍留空待内容导入批次） | `DT_ClassCfg` 各行组**只定列与行 ID 形状**；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值 | 不阻塞契约，阻塞**可玩** |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0235`/`0236` 的镜像登记在 `95-DECISION/97-OPEN-S.md`；`OPEN-0008`/`0018`/`0019`/`0225` 是既有号。
>
> **B10 复核后"不登记"的三项**（取证发现属**本层分工/工程形状**或**已定**，登记即造假缺口）：
> ① **其余六条 XP 来源的调用点** —— 规则（七来源与"只计一次"）需求层已给，缺的只是"谁在什么时候调"，属**本层分工问题**（`10-ARCH/15` 第 230 行先例）⇒ 不立号，登下面的**待接清单**。
> ② **一次性来源的"已授予"存储形状** —— 同上属工程形状，本批自决为 `OnceXpKeys` 一个字段（`ADR-S-0016` D-8 推论五），**不立号**；若交给四家各存一份则会在四个存档面各加一个节点。
> ③ **子职具体分档** —— ↑ `需/15-class 第 5.3 节` 明写 3/6/9/12 四档 `[已定]`、**具体分档 `[待定]`** 且首发只实装勇士 ⇒ `SUBCLASS-*` 只留列不填档，属需求层**已标注的待补内容**、不是新缺口。
>
> **另需报告一项（不立号，本层陈旧表述）**：`22-character` 第 79 行把"多角色（队伍/随从）"写作 **B10**，而 B10 施工包无队伍/随从 ⇒ 本批改为"归后续批次"（`ADR-S-0016` D-3 已把角色 Pawn 生成判给 B15）。

### 8.1 待接清单：七条 XP 来源的调用点（**本批只接第 1 条**）

| # | 来源（↑ `需/15-class 第 5.3 节`） | 入口 | 调用点归属 | 本批状态 |
|---|---|---|---|---|
| 1 | 击杀生物（按危险等级） | `GrantXp` | **B10** `SEQ-ATTACK` 击杀步（`50-SEQ/54`） | **已接**（恰调一次） |
| 2 | 采集节点（含稀有矿点） | `GrantXp` | **B9** `MOD-ECO`（`API-ECO-GATHER` 成功后） | 待接（B9 已交采集链，未接 XP） |
| 3 | 首次制作新配方 | `GrantXpOnce` | **B8** `MOD-FOOD`（出锅那一次，键含配方行 ID） | 待接 |
| 4 | 首次建成新设施 | `GrantXpOnce` | **B8** `MOD-BLD`（`API-BLD-005 FinishBuild`，键含设施行 ID） | 待接 |
| 5 | 完成阵营任务 | `GrantXp` | **B12** `MOD-ECON`（任务结算） | 待接 |
| 6 | 首次清理地牢房间／层首通 | `GrantXpOnce` | **B13** `MOD-DUN`（键含房间/层 ID） | 待接 |
| 7 | 抵达新群系 | `GrantXpOnce` | **B13**（键含群系行 ID；**不是** `RUN-WORLD-STATE` 的已探索区块集） | 待接 |

> 待接方**一律不得自建"已授予过 XP"集合**（`GWT-CLS-10`）：一次性判定唯一在 `OnceXpKeys`。各来源的**授予值** ⛔`OPEN-0019`/`OPEN-0008`，本批一个数不填。

## 9. 可运行验收

**本卡不重抄 `GWT-CLS-01`~`10`**（唯一落点在 `30-CONTRACT/38` 第 8 节，两处并存即第二事实源，L1 层内版）。本卡只补**模块卡层**的四条装配与归属判据：

- **GWT-CLS-M1**（装配边界）：Given 全工程，When grep ① `AnjiaoSim` 的 `.Build.cs` 依赖列表 ② `MOD-CLS` 内的 `SpawnActor|DestroyActor` ③ `UAnjiaoProgressionComponent` 的注入点，Then ① 不含 UMG／Slate ② 命中 = 0 ③ 唯一命中装配根 `AnjiaoGame`。
- **GWT-CLS-M2**（writer 唯一 / 加点只请求）：Given 全工程，When grep ① `RUN-CLS-PROGRESSION` 的赋值点 ② `MOD-CLS` 内对 `RUN-CHR-ATTRIBUTES`（含 `DistributablePoints`）／`RUN-CHT-*`／`RUN-INP-ACTION-GATE` 的赋值点，Then ① 全部命中 `MOD-CLS` ② 命中 = 0；升级加点的调用栈里只有 `API-CHR-014`。
- **GWT-CLS-M3**（零订阅 / 零节拍 / 零随机）：Given 全工程，When grep ① `MOD-CLS` 内的事件订阅点 ② `JOB-*` 注册点与 `RUN-EXPIRY-QUEUE` 投递点 ③ `FMath::Rand|FRandomStream|API-CHT-DIE`，Then 三者命中均 = 0（成长是调用驱动，回气的骰由调用方掷）。
- **GWT-CLS-M4**（先攻与枚举零实装）：Given 全工程，When grep ① `MOD-CLS` 内 `Initiative|TurnOrder|先攻` ② `TYP-CLASS|TYP-SUBCLASS|TYP-XP-SOURCE|TYP-LEVEL` ③ `MASTERY-*` 行的非空值，Then 三者命中均 = 0（`91-GLOSSARY` 的「先攻（已作废）」词条与本卡留痕除外）；`API-CLS-008` 返回值恒等于 `WeaponMasteryRowId` 字段本身。