# 模块卡：骰子与伤害唯一管线（含叠加统一服务） ｜ `MOD-CHT`

<!--HEAD id="MOD-CHT" kind="module" status="契约已定" max_lines="300"
  upstream="INT-DIE-ROLL INT-DAMAGE-PIPELINE FORM-STACK-01 INT-AC INT-PROFICIENCY INT-DAMAGE-TYPE INT-SPELL-DC INT-STAND-STILL INV-01 INV-02 可运行必需"
  req_src="需/10-CORE/13-combat.md 需/40-INTERFACE.md 第三节"
  provides="API-CHT-DIE API-CHT-DAMAGE API-CHT-001 API-CHT-002 API-CHT-003 API-CHT-004 API-CHT-005 API-CHT-006 EVT-CHT-001 EVT-CHT-002 TYP-DAMAGE-TYPE TYP-RNG-DOMAIN RUN-CHT-VITALS RUN-CHT-MITIGATIONS RUN-RNG-STREAMS"
  consumes="API-CHR-001 API-CHR-007 API-CHR-013 API-WRL-001 API-INP-004"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/33-dice-damage.md 30-CONTRACT/40-input-action.md 50-SEQ/54-attack-resolve.md 95-DECISION/51-ADR/ADR-S-0010-dice-damage-pipeline.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 10-ARCH/16-determinism-rng.md 60-DATA-MODEL/65-structs-combat.md"
  blocks="OPEN-0024"
-->

> 一句话身份：**全工程唯一的"随机数从哪来、伤害怎么算、加值怎么合"三家合一的服务**——别的模块可以决定"该掷什么骰、该注入什么修正、该扣多少血"，只有本模块决定"点数的结果、倍率的合成、HP 的终值"。
> 状态：`[契约已定]`（2026-11-10 · B4）。⚠ 准入范围见第 8 节：`API-CHT-006`（暴击与大失误语义）**整条不准入实装**（`OPEN-0224`），`API-CHT-005` 只卡 `MaxHp` 一侧（`OPEN-0225`），`MOD-CHR` 归零扣血 → 本模块的**一条调用路径**停在 `[设计中]`（`OPEN-0228`）；其余 7 条 `API-*` 与 2 条 `EVT-*` 可交 Windows 实现。
> **B10 补记（2026-11-12 · 战斗环消费侧已接，本卡状态与 B4 的准入范围一字不变）**：`SEQ-ATTACK`（`50-SEQ/54`）已转正为本组契约的头号消费方——起锁与站定理由由 `MOD-INP` 门控侧出（`API-INP-001`／`004`），本模块**只接受调用方置的劣势位**（第 4 节末条判定不变）；击杀沿由该链**恰调一次** `API-ECO-003` + `API-CLS-002`，**不经 `EVT-CHT-002` 订阅**；熟练加值仍唯一在本模块（`MOD-CLS` 的 `API-CLS-004` 是**转调**）；职业能力「回气」的治疗走 `API-CHT-005` 的**治疗侧**（调用方清单已在 `33` 同批增补）。
> 契约正文一律在 `30-CONTRACT/33`，本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0010`，随机流水实现在 `ARC-RNG`（`10-ARCH/16`）。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. 全工程唯一的随机入口与**按域分流水**的确定性实现 —— ↑ `INT-DIE-ROLL`、↑ `INV-01`（落点 `ARC-RNG`）。
2. 唯一伤害管线：免疫 → 抗性与易伤互斥取较新 → 同向倍率相乘 → 固定减伤 → 扣 HP → 广播 —— ↑ `INT-DAMAGE-PIPELINE`、↑ `INV-02`。
3. **叠加求值服务的唯一实现**（池内取最高／池间相加／同类跨系统不叠加／比率走乘法）—— ↑ `FORM-STACK-01`；共享给 CHR／MGC／ITEM／FOOD／BLD。
4. AC 合计与熟练加值查表两处**只读派生** —— ↑ `INT-AC`、↑ `INT-PROFICIENCY`。
5. 抗性／易伤注入集合与 HP 当前值的**唯一 writer**，以及注入的新旧决胜键 —— ↑ `INT-DAMAGE-TYPE`、`ADR-S-0010` D-5。
6. 攻击骰解析（命中判定 + 伤害骰转交管线）—— ↑ `INT-DIE-ROLL` 第③条；⚠ 本条不准入实装（第 8 节）。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 武器／法术／怪物的伤害骰面数、加值、倍率具体数值 | 需求层各内容稿（`36b-weapons`／`31-spells-*`／`23-ecology`），运行时经各自 owner 模块读出 | 本模块出现某个武器的伤害常量或某个法术的倍率 |
| 命中之后"打中了会怎样"（仇恨、惊动、专注中断、理智扣项） | `MOD-ECO`／`MOD-MGC`／`MOD-CHR`，它们订阅 `EVT-CHT-001` | 本模块发事件后替别人改状态 |
| 站定不足／动作锁定／攻击期不可移动的判定 | **B10 已交**：`MOD-INP` 门控侧（`API-INP-001`／`004`／`006`，`30-CONTRACT/40`、`SM-ACTION-LOCK`）；成立边界仍 ⛔`OPEN-0024` | 本模块读玩家移动状态自己决定"是否劣势" |
| **"损毁件不可攻击"的判定** | **B10 改派**：门控**准入**侧 `API-INP-001`（读 `API-ITEM-012`）——`API-CHT-006` 整条 ✅已解除〔`ADR-0028`〕`OPEN-0224` 不准入实装，判定放本模块会连带被卡（`34` 第 98 行同批同步） | 本模块在命中解析里查耐久档 |
| HP 上限公式的**语义**（含"力量加成"项） | 需求层 `需/12-character 第 3.1 节` + `需/15-class 第 2 节`（本模块只求值，✅已解除〔`ADR-0028`〕`OPEN-0225`） | 本模块给力量加成拍一个式子 |
| 环位、冷却、法术位消耗、施法距离 | `MOD-MGC`（B11，↑ `INT-SPELL-DC` 只借本模块的骰子与求值） | 本模块持法术状态 |
| 掉落概率、刷怪数量、地牢生成 | `MOD-DUN`／`MOD-ECO`（↑ `INT-DIE-ROLL` 第④条把概率粒度明确排除在接口外） | 本模块解释"该掉什么" |
| 死亡／重伤的后果与流程 | ↑ `需/11-world 第 6.1 节`（归零即直接死亡、无濒死机制）＋该节三层容错已定；**流程**归 **B13** 消费方（`SEQ-EXTRACT`；B10 复核改派，`ADR-S-0016` D-3 推论二） | 本模块发"角色死亡"结论（只发跨零沿） |
| 存档落盘与迁移、UI 呈现 | `MOD-SAV`（B7）／`MOD-UI`（B14） | 本模块写盘或直接操作控件 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-CHT-DIE` | 唯一随机入口：`dN`／`N dM`／调整值／优劣势，按域取流水 | ↑ `INT-DIE-ROLL`、`INV-01` | `30-CONTRACT/33` 第 2 节（实现细则 `ARC-RNG`） |
| `API-CHT-DAMAGE` | 唯一伤害管线（六步，同步返回终态） | ↑ `INT-DAMAGE-PIPELINE`、`INV-02` | 同上 |
| `API-CHT-001` | AC 合计（承 `API-CHR-013` 的来源，不求和即无第二处 AC） | ↑ `INT-AC` | 同上 |
| `API-CHT-002` | 熟练加值三档查表（玩家与怪物同一实现） | ↑ `INT-PROFICIENCY` | 同上 |
| `API-CHT-003` | **叠加求值服务**（无状态纯函数，全库唯一实现） | ↑ `FORM-STACK-01` | 同上 |
| `API-CHT-004` | 抗性／易伤注入与撤销（含两级决胜键；食物渠道拒绝） | ↑ `INT-DAMAGE-TYPE` | 同上 |
| `API-CHT-005` | HP 有符号 apply（扣减侧唯一调用方是管线） | ↑ `INT-DAMAGE-PIPELINE` 第①条 | 同上（上限侧 ✅已解除〔`ADR-0028`〕`OPEN-0225`） |
| `API-CHT-006` | 攻击骰解析（命中 + 伤害骰 + 暴击档） | ✅已解除〔`ADR-0028`〕`OPEN-0224` | 同上（**不准入实装**） |
| `EVT-CHT-001` | 伤害结算完成（载荷带逐份解释，不落盘） | ↑ `INT-DAMAGE-PIPELINE` 第①条末步 | `30-CONTRACT/33` 第 3 节 |
| `EVT-CHT-002` | HP 跨零沿（**只发沿，不发死亡结论**） | — | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`API-CHR-013`**（B3）：AC 的**加值来源**（护甲／盾／敏捷是否适用／其他加值明细）→ 本模块 `API-CHT-001` 合计。两侧都不求第二份和（`GWT-CHT-08`）。
- **`API-CHR-007`**（B3 压力闸门）：本模块**读**"体力归零强制劣势位""理智低施法禁止位"等，绝不自比阈值（↑ `SEQ-DAILY-TICK` I-10）；归零的"每 N 秒扣 X HP"后果按 B3 约定转 `API-CHT-DAMAGE`，数值 owner 在 `需/12-character 第 3.5 节`。⚠ **这条转交的类型实参 ✅已解除〔`ADR-0028`〕`OPEN-0228`**——需求层未声明周期性状态扣血是否属于"伤害"，故本路径停在 `[设计中]`；缺值时 `API-CHT-DAMAGE` 断言并报号，不在本层填。
- **`API-CHR-001`/`002`**（B3）：属性实时值与调整值——本模块只用，不算；修改器合算回流到本模块的 `API-CHT-003`（B3 的 D-4 外包约定自此闭合）。
- **`API-INP-004 CollectAdvantageSources`（B10）**：优劣势的**来源位**由门控出（站定不足 ⇒ `TYP-ADVANTAGE-SOURCE.STAND_SHORT`），经 `TYP-ATTACK-INTENT.AdvantageSources` 传入 `API-CHT-006`。**本模块不判站定、不读移动状态**；抵消规则（同时有优势与劣势 ⇒ 正常掷一个 d20）唯一在 `API-CHT-DIE`（↑ `需/13-combat 第 2.3.6 节`）。
- **`API-CLS-004 GetProficiencyBonus`（B10）是转调方，不是第二处实现**：熟练加值的唯一实现仍是本模块 `API-CHT-002`（`ADR-S-0016` D-8 推论三）；`MOD-CLS` 内 grep 加值公式 = 0（`GWT-CLS-M3`）。
- **`API-WRL-001`（`SimSeconds`）**：注入决胜键与事件载荷的绝对时刻唯一来源（`ADR-S-0008` D-1）。**禁止**读实时秒或帧计数。
- **只读内容表**：`DT_CombatCfg`（本层自有技术配置：暴击档、倍率式、固定加值是否翻倍、HP 上限项——形状见 `65-structs-combat` 第 4 节，`CritRule` 列组**首版为空**）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoDiceService`（无 UObject 的纯函数集 + 流水状态） | **World 级**（单实例，随 World 生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | `RUN-RNG-STREAMS` | `API-CHT-DIE` |
| `UAnjiaoStackRules`（叠加与查表规则） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 001、002、003（三条皆可静态单测 = B4 判据①） |
| `UAnjiaoDamageableComponent : UActorComponent` | **Actor 级**（玩家／随从／怪物／可破坏设施各一份） | `AnjiaoSim` | `RUN-CHT-VITALS`、`RUN-CHT-MITIGATIONS` | 004、005、`API-CHT-DAMAGE`、006 的执行侧 |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1/D-7）。
- **随机流是 World 级、HP 是 Actor 级**：把 `CurrentHp` 提到 World 服务里会让"每只怪一份血"变成一张全局表（读档迁移与实体生死都难办）；把流水提到 Actor 上则同一存档的序列依赖实体顺序（`ARC-RNG` 备选"每实体一条流水"的否决理由）。
- 判定：本模块 `SpawnActor` 调用点 = 0（Actor 由表现层装配根生成：**角色 Pawn 归 B15** `SEQ-CHAR-CREATE`、**怪物与地牢归 B13**；本模块只挂组件）。
- 判定：本模块是 `AnjiaoSim` 内**唯一**允许出现随机函数调用的编译单元（↑ `INV-01`，`GWT-CHT-01`）。
- 判定：本模块**不实现**任何站定、动作时长、专注中断规则；它只接受调用方置的劣势位（↑ `INT-STAND-STILL` 细则 ⛔`OPEN-0024`）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-CHT-VITALS`（每实体 `CurrentHp`） | `MOD-CHT`（唯一：`API-CHT-005`，扣减侧只经 `API-CHT-DAMAGE`） | `API-CHT-006`／管线、`MOD-UI`、`MOD-SAV` | **Y**（B7 汇总，B16 落表） | `[契约已定]`（`MaxHp` 侧 ✅已解除〔`ADR-0028`〕`OPEN-0225`） |
| `RUN-CHT-MITIGATIONS`（抗性／易伤／固定减伤注入集合 + 两级决胜键） | `MOD-CHT`（唯一：`API-CHT-004`） | `API-CHT-DAMAGE`；他模块只能经注入入口 | **Y** | `[契约已定]`（减伤条目首版空集，见第 8 节） |
| `RUN-RNG-STREAMS`（`BaseSeed` + 每域 `DrawsUsed`） | `MOD-CHT`（`API-CHT-DIE` 内部进位） | 服务自身、`MOD-SAV` | **Y**（不落则读档重放旧序列，`ARC-RNG` 1.5） | `[契约已定]` |
| `MaxHp`、AC 总量、命中结果、倍率合成值、倒下标记 | **无人写**（每次现算：注入集合 + 内容表 + `API-CHT-003`） | 经 `API-*` 查询 | **N**（`ADR-S-0010` D-7；`GWT-CHT-08` 的 grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：上表前三行"谁写"各只有一个模块，第四行无 writer（派生量）。所有写入口要求 `SourceId`/`CauseId`，以便面板解释与审计。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`，`ADR-S-0010` D-2） | — | — | — |

- 管线为**同步纯链**：调用返回即终态，不存在"待决伤害队列"。
- 需要周期的项（HP 回复、冷却、专注中断计时）分别归 B5／B11／`INT-CONCENTRATION` 的 owner 模块，且**不得**为此新开 `JOB-*`；投递 `MOD-WRL` 的统一到期队列（`ARC-TICK` D-4）。
- 频率与档位定义在 `ADR-S-0004`，登记在 `ARC-TICK` 第 3 节，本卡不重抄。

## 7. 接缝与状态机 / 时序落点

- **状态机**：本批**不立 `SM-*`**——↑ `需/11-world 第 6.1 节`「HP 归零即直接死亡，无濒死机制」已定，HP 面因此只有"跨零沿"（`EVT-CHT-002`），没有档位机。若将来需求层增设 HP 档位，形态照 `40-STATE/41` 的派生档位机（态不落盘）。
- **时序**：`SEQ-ATTACK`（`50-SEQ/54`，**B10 已转正**）是本组契约的头号消费方——本模块在该链里只被调到两处：A4 的 `API-CHT-006`（**整条仍 ✅已解除〔`ADR-0028`〕`OPEN-0224` 不准入实装**）与它内部转交的 `API-CHT-DAMAGE`；**该链不第二次调用管线**（↑ `91-GLOSSARY` 第二章）。职业能力「回气」另经 F4／F5 调 `API-CHT-DIE` 与 `API-CHT-005` 的**治疗侧**。`SEQ-DAILY-TICK` 不含本批步骤。
- **架构**：`ARC-RNG`（随机流水四条）；`ARC-TOPOLOGY` D-2/D-4；`ARC-OWNERSHIP` D-1/D-5；`ARC-TICK` D-4（不许自行起节拍）。
- **口径决策**：`ADR-S-0010`（D-1 分域／D-2 同步链／D-3 HP 面／D-4 求值单点／D-5 决胜键／D-6 暴击接缝／D-7 存储面）；与 `ADR-S-0008`/`ADR-S-0009` 同构。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7）；`DT_CombatCfg` 数据落地 → B6；飘字／面板／明细 → `MOD-UI`（B14）；怪物与地牢内容 → B9/B12/B13。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B4 |
|---|---|---|---|
| 暴击与大失误三处各写一半，未合成一条可实装规则 | **`OPEN-0224`**（`[待系统设计 · 需求层补定义体]`，本批按 L4 新立；需求库 `52-OPEN` Q 组 第十八批） | `API-CHT-006` 把六问全做成 `DT_CombatCfg.CritRule` 的输入参数，**默认值一个不填**；缺值 → `SEQ-BOOT` 断言报号（`GWT-CHT-07`） | **卡 `API-CHT-006` 整条不准入实装**（L7）；其余 7 条不受影响 |
| HP 上限式里"力量加成"项无定义体（同句双名词，R7） | **`OPEN-0225`**（同上，本批按 L4 新立） | 该项进 `DT_CombatCfg` 空列，缺值即断言；`MaxHp` 只求值不发明公式 | 卡 `API-CHT-005` 的**上限侧**实装；`CurrentHp`／扣减／治疗／沿事件不阻塞 |
| "固定减伤"是管线里已定的一步，但需求层未指派数值 owner | **`OPEN-0226`**（`[待系统设计 · 需求层补定义体]`，第十九批按 L4 新立） | `RUN-CHT-MITIGATIONS` 的减伤条目首版**空集**，管线保留该步；不猜任何减免值 | 不阻塞：空集是"无来源"的忠实表达，不是实现值；B8 装备注入路径等它 |
| 上限**下调**时当前值是否自动截断（HP／三压力／负重五量同型）需求层无条文 | **`OPEN-0227`**（同上，第十九批新立） | `API-CHT-005` 固定为"断言 + 报号、**不静默截断**"；`DT_CombatCfg` 截断开关组留空 | 不阻塞：不截断 = 保持未定，`API-CHR-008` 与本模块两侧同口径；B7 读档校验、B11 buff 到期回落等它 |
| 周期性状态扣血（饥饿 `= 0` 那类）是否必须走伤害入口、`DamageType` 实参填什么 | **`OPEN-0228`**（同上，第十九批新立） | `MOD-CHR` → `API-CHT-DAMAGE` 的**这条调用路径**标 `[设计中]`，类型实参缺值即断言 | **卡该一条调用路径**（不卡管线本体、不卡其余调用方）；B13 的饿死判定与 `11-world 第 6.1 节` 三层容错覆盖范围等它 |
| 站定不足与动作锁定的判定细则 | `OPEN-0024`（需求层既有 ⏳，非本层新立） | 优劣势做成 `API-CHT-006` 的**输入位**；判定归 B10 | 不阻塞：本批不实现该判定 |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0224`~`OPEN-0228` 五号的镜像登记在 `95-DECISION/97-OPEN-S.md`；`OPEN-0079` 经查已由需求层 `ADR-0017`（第五批）结案，本批解除本卡与 `30-CONTRACT/33`、`02-CONTRACT-REGISTRY` 三处的陈旧 `blocks`。
>
> **第十九批复核后"不登记"的两项**（原列观察项，取证发现需求层**已定**，登记即造假缺口）：
> ① **HP 归零后的后果** —— ↑ `需/11-world 第 6.1 节`「HP 归零即直接死亡，无濒死机制」＋该节三层容错已给出结论。本模块仍只发跨零沿、不播死亡结论，但那是**层间分工**（后果判定归 **B13** 的消费方与世界层；B10 复核改派，`ADR-S-0016` D-3 推论二），不是缺口。
> ② **同内容行多实例的身份** —— ↑ `需/11-world 第 6.2.1 节`（按 `equip_id` + 实例属性、品质与耐久逐件存）＋ ↑ `需/23-ecology 第 1.3.1 节`（1 个实体 = 1 只）已定"逐实例"这一事实；"运行时实例 id 用什么形状"是本层的工程形状问题，**已由 `ADR-S-0011` D-7（B5）接管定形**（`int64` 单调、World 级发号、发号器落盘），不再等 B10/B13；战斗侧载荷将来只加一列 `InstanceId`，签名与调用方不动（`65-structs-combat` 第 2.6 节）。

## 9. 可运行验收

- **GWT-CHT-01**（B4 判据①，纯函数全覆盖）：`API-CHT-001`/`002`/`003` 与 `API-CHT-DIE` 的每条分支可在**不构造 Actor** 的前提下被单测覆盖（`ARC-RNG` GWT-RNG-01~06 同批可跑）。
- **GWT-CHT-02**（无第二处伤害自算）：Given 全工程，When grep 随机函数调用点与 `CurrentHp` 赋值点，Then 前者全部在 `UAnjiaoDiceService` 内、后者全部经 `API-CHT-005`（↑ `INV-01`/`INV-02`）。
- **GWT-CHT-03**（同型压制用例，B4 判据②）：Given 装备＋法术＋料理三条同类加值各一，When 求值一次命中加值，Then 只计最高一条且明细标出另两条"被压制"（↑ `FORM-STACK-01` 第②条；玩家面板可解释）。
- **GWT-CHT-04**（确定性三路径等价）：Given 同一初始存档与同一 `BaseSeed`，When 分别以「逐帧推进」「`API-WRL-008` 快进」「存读档后继续」跑同一段战斗序列，Then `CurrentHp`、注入集合、`DrawsUsed`、`EVT-CHT-001` 序列逐项相等（`ARC-TICK` GWT-TICK-04 在本组的实例）。
- **GWT-CHT-05**（唯一 writer 与零队列）：Given 一次 `ApplyDamage` 返回，When 立刻查询 HP 与 AC，Then 已是终态、无待决项；`RUN-CHT-*` 与 `RUN-RNG-STREAMS` 的写入点各只有一个模块（第 5 节自检表）。
