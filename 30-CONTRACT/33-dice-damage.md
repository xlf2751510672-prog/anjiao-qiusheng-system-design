# 契约组：骰子与伤害唯一管线（含叠加统一服务）

<!--HEAD id="CG-DICE" kind="contract" status="契约已定" max_lines="200"
  upstream="INT-DIE-ROLL INT-DAMAGE-PIPELINE FORM-STACK-01 INT-AC INT-PROFICIENCY INT-DAMAGE-TYPE INT-SPELL-DC INT-STAND-STILL INV-01 INV-02 可运行必需"
  req_src="需/40-INTERFACE.md 第三节 需/10-CORE/13-combat.md 第 2.3.5 节 第 3.3.3 节 第 3.4.2 节"
  provides="API-CHT-DIE API-CHT-DAMAGE API-CHT-001 API-CHT-002 API-CHT-003 API-CHT-004 API-CHT-005 API-CHT-006 EVT-CHT-001 EVT-CHT-002"
  consumes="MOD-CHT"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0010-dice-damage-pipeline.md 10-ARCH/16-determinism-rng.md 40-STATE/41-primary-pressures.md"
  blocks="OPEN-0024"
-->

> 本文件的定义体是 `API-CHT-*` / `EVT-CHT-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。
> 状态：`[契约已定]`（2026-11-10 · B4）。口径依据（分域随机流、同步纯链、求值服务单点、注入决胜键、暴击不猜值）在 `ADR-S-0010`，随机性的架构决定在 `ARC-RNG`（`10-ARCH/16`），本文件不重抄。
> ⚠ **准入范围（B15 更新）**：`API-CHT-006`（攻击骰解析）**已转 `[契约已定]`**——`OPEN-0224` 由需求库第二十七批 `ADR-0028` 第 4 条裁决（五条合成：nat20 自动命中／暴击范围是能力参数／伤害骰数 ×2 且固定加值不翻／必定暴击仍过命中／nat1 仅失手，**「大失误」已作废**），本批按已决口径写实、暴击参数从 `DT_CombatCfg.CRIT-*` 行读入（**行值仍 ⛔`OPEN-0008`**，缺行断言报号）⇒ **八条 `API-*` 与 2 条 `EVT-CHT-*` 全数可交实装**（`ADR-S-0022` D-6，原"该条不准入"留痕不删，R10）。**四处只到接缝为止**：`API-CHT-005` 的上限项 ✅已解除〔`ADR-0028`〕`OPEN-0225`、上限下调时的截断口径 ✅已解除〔`ADR-0028`〕`OPEN-0227`、`API-CHT-DAMAGE` 的固定减伤一步 ✅已解除〔`ADR-0028`〕`OPEN-0226`（首版空集）、`MOD-CHR` 归零扣血调用路径的类型实参 ✅已解除〔`ADR-0028`〕`OPEN-0228`（类型「内部衰竭」待加第 14 成员，留 B4/B10 执行）。缺口关闭后**只填表**、签名与调用方一字不动。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-DIE-ROLL` | `[已定]`（定义体由 `ADR-0017` 转正） | `API-CHT-DIE` | **全库唯一随机入口**，`INV-01` 的实现落点；分域流水与种子注入见 `ARC-RNG` |
| `INT-DAMAGE-PIPELINE` | `[已定]` | `API-CHT-DAMAGE` + `API-CHT-004` + `API-CHT-005` | `INV-02` 落点：六步顺序、免疫终止、倍率先于固定减伤、禁自建伤害分支 |
| `FORM-STACK-01` | `[已定]` | `API-CHT-003`（**全库唯一实现**） | 共享给 CHR/MGC/ITEM/FOOD/BLD；B3 的 `API-CHR-004` 与 `API-CHR-013` 等的就是它 |
| `INT-AC` | `[已定]`（定义体 `需/13-combat 第 3.3.3 节`，`ADR-0020`/`OPEN-0201` ✅） | `API-CHT-001` | 合计与状态合成在此一处；来源仍由 `API-CHR-013` 出 |
| `INT-PROFICIENCY` | `[已定]` ★补立项 | `API-CHT-002` | 玩家与怪物同一实现；档位数值 ↑ 需求层，本组不重抄 |
| `INT-DAMAGE-TYPE` | `[已定]` ★补立项 | `API-CHT-004` 的类型域 + `61-enums` 的 `TYP-DAMAGE-TYPE` | 抗性四档与易伤 ×2；**食物渠道不给抗性也不给易伤**（↑ `OPEN-0115` 作废口径） |
| `INT-STAND-STILL` / `INT-ACTION-SPEED` | `[已定 · 细则待定]` / `[已定 · 初值待校准]` | **不在本组**：站定／动作锁定归 B10（`SM-ACTION-LOCK`），本组只把优劣势做成 `API-CHT-006` 的**输入位** | ⛔`OPEN-0024` 只卡"是否站定不足"的判定，不卡骰子实现 |
| **暴击与大失误如何合成** | ✅**已定**（需求库第二十七批 `ADR-0028` 第 4 条，五条合成、「大失误」作废） | `API-CHT-006` **转 `[契约已定]`** + `DT_CombatCfg.CRIT-*`（按 ↑ 填行） | `OPEN-0224` ✅已关闭；**B15 按已决写实**（`ADR-S-0022` D-6），行值仍 ⛔`OPEN-0008`、缺行断言报号 |
| ⛔ **接口写了这一步、内容层没给来源** | `INT-DAMAGE-PIPELINE` 第③步"固定减伤"无数值 owner | `API-CHT-DAMAGE` + `API-CHT-004` | `OPEN-0226`；减伤条目首版空集，B8 装备注入路径等它（`GWT-CHT-09`） |
| ⛔ **接口只写公式与日增封顶、没写越界处置** | 上限下调时当前值是否截断，五量同型无条文 | `API-CHT-005` 失败语义 + `API-CHR-008` | `OPEN-0227`；本层固定"断言 + 报号、不静默截断" |
| ⛔ **接口说"所有伤害"走入口，而饥饿那行只说"扣 HP"** | 周期性状态扣血的管线归属与类型实参未表 | `MOD-CHR` → `API-CHT-DAMAGE` 的一条调用路径 | `OPEN-0228`；**该路径标 `[设计中]`**，管线本体与其余调用方不受影响 |

**通用约定**（本组共守，逐条不再重复）：
- 本组所有数值为整型；倍率与比率型加值用千分比定点（`ADR-S-0010` D-4）。**骰子与结算一律同步**：调用返回即终态，本模块零 `JOB-*`（D-2）。
- **阈值、骰池、档位数值一律 `↑` 需求层或走 `DT_CombatCfg`**：本组正文不出现任何武器/法术/怪物的具体点数与倍率；grep 到裸数字 = 违 L1（`GWT-CHT-08`）。
- 消费方**禁止**自算 AC、自算伤害、自调随机函数、自己实现"池内取最高"（↑ `INV-01`/`INV-02`/`FORM-STACK-01`，判据 `GWT-CHT-01`/`02`/`06`）。

## 2. 定义体

### API-CHT-DIE  `Roll(Expr, Domain)`  [契约已定]
- 上游：↑ `INT-DIE-ROLL` 四条 · ↑ `INV-01`
- 签名：`TYP-DICE-RESULT Roll(const TYP-DICE-EXPR& Expr, EAnjiaoRngDomain Domain)`
- 前置条件：骰池表达式由调用方从内容表读出（武器／法术／怪物行），**本服务不查表**；`Domain` ∈ `TYP-RNG-DOMAIN`；渲染/UI/输入路径禁止调用（本条不幂等，`ADR-S-0010` D-1）
- 后置条件：支持 `dN`、`N dM`、带调整值、优势/劣势=双骰取高/取低（↑ 第③条，**全工程仅此一处**）；载荷必须回传**自然值**与逐骰明细，否则 `OPEN-0224` 关闭后无法判暴击档
- 幂等 / 副作用：**非幂等**（消耗该域流水一步）；副作用 = 写 `RUN-RNG-STREAMS.DrawsUsed[Domain]`，其余只读
- 失败语义：面数或骰数 ≤ 0、`Domain` 非成员 → Development 断言，禁止回退默认骰池；`BaseSeed` 未注入 → `SEQ-BOOT` 断言（**不得**用引擎默认随机种子，否则测试不可重放）
- 调用方清单：`API-CHT-006`（命中骰）、`API-CHT-DAMAGE`（伤害骰）、`MOD-DUN`（掉落与生成，B12/B13）、`MOD-ECO`（刷怪判定，B9/B13；~~袭击判定~~ 🧊 冻结）、`MOD-WRL`（每日刷新；~~↑ `INT-FACTION-DIPLOMACY` 的袭击概率判定~~ 🧊 第三十一批阵营袭击冻结停跑，`ADR-S-0019`）
- ⛔ 缺口：优劣势**为何成立**的判定不在本条（⛔`OPEN-0024`，归 B10）；暴击档不在本条（归 `API-CHT-006` ✅已解除〔`ADR-0028`〕`OPEN-0224`）

### API-CHT-DAMAGE  `ApplyDamage(Request)`  [契约已定]
- 上游：↑ `INT-DAMAGE-PIPELINE` 第①②③④条 · ↑ `INT-DAMAGE-TYPE` · ↑ `INV-02`
- 签名：`TYP-DAMAGE-RESOLVED ApplyDamage(const TYP-DAMAGE-REQUEST& Request)`（`SourceKind` 只供解释与面板，不参与减免判定）
- 前置条件：命中判定已由 `API-CHT-006` 为真（**本入口不重掷、不复判**）；`Request` 带 伤害骰表达式、伤害类型、来源行 ID、`SourceKind`
- 后置条件：六步顺序 = ↑ 第①条（伤害骰 → 类型判定 → 固定减伤 → 扣 HP → 广播）；免疫即终止并回明确"免疫"结果；抗性与易伤**互斥**、取较新注入的一条（决胜键见 `ADR-S-0010` D-5），**不做乘除互抵**；同向倍率相乘；倍率先于固定减伤；单次结算最多一层"取最高"加算（↑ 第③条，经 `API-CHT-003`）
- 幂等 / 副作用：非幂等（一次调用一次结算）；副作用 = 经 `API-CHT-005` 写 `RUN-CHT-VITALS` + 发 `EVT-CHT-001`（必要时 `EVT-CHT-002`）；多目标由发起方**逐个调用**，本入口内不做扇出（D-2）
- 失败语义：类型非 `TYP-DAMAGE-TYPE` 成员 → 断言；骰池为空却带非零伤害 → 断言（禁止"来源不明的固定伤害"绕过骰池，↑ 第④条）；对已归零目标结算 → 记警告并返回零结果，不崩溃、不在本层判死亡
- 调用方清单：`API-CHT-006`（命中后）、`MOD-CHR`（↑ `API-CHR-007` 的归零扣 HP 位，B3 约定"只降效不扣血"之外的扣血一律转此，↑ `INV-02`；**该调用路径的状态 = `[设计中]`，✅已解除〔`ADR-0028`〕`OPEN-0228`**——需求层未写明周期性状态扣血是否必须走本入口、也未给伤害类型）、`MOD-MGC`（法术伤害）、`MOD-BLD`/`MOD-ECO`/`MOD-DUN`（陷阱、环境、怪物攻击）
- ⛔ 缺口：**两处** —
  ① **`OPEN-0226`**：第③步"固定减伤"的**数值 owner 需求层未指派**（全库只有 `36a-armor` 玛瑙戒一行"伤害 −1"像定减，且它的写法与"抗性减半"两读）→ `RUN-CHT-MITIGATIONS` 的减伤条目首版为**空集**，本组不猜任何减免值（`ADR-S-0010` 复判触发 5）；
  ② **`OPEN-0228`**：`需/12-character 第 3.5.1 节` 饥饿 `= 0` 档的"每 2 秒扣 2 HP"只说"扣 HP"，而 `INT-DAMAGE-PIPELINE` 第④条管的是"所有**伤害**" → 这条扣血算不算伤害、类型实参填什么（13 种里没有它），需求层未表态。**后果面**：管线的签名、六步顺序、其余调用方全部不动；只有 `MOD-CHR` 这一条调用路径的类型实参待补，缺值时按**断言 + 报号**处理，不在本层择一（L3）。

### API-CHT-001  `GetArmorClass(Inputs)`  [契约已定]
- 上游：↑ `INT-AC`（定义体 `需/13-combat 第 3.3.3 节`）· ↑ `FORM-STACK-01`
- 签名：`static int32 GetArmorClass(const TYP-AC-INPUTS& Inputs)`（载荷由 `API-CHR-013` 出，本函数**不读角色**）
- 前置条件：来源项齐备；某来源缺失 = "未登记"，与"该来源值为 0" **区分对待**（B3 语义）
- 后置条件：合计与"状态期额外加值"一类合成**在此一处**完成，合算走 `API-CHT-003`（同类不叠加取最高）；玩家与怪物同一实现
- 幂等 / 副作用：幂等，纯静态，无副作用（结果不落盘，`ADR-S-0010` D-7）
- 失败语义：输入含非法来源 ID 或重复 ID → Development 断言；**不**回退"无护甲默认值"
- 调用方清单：`API-CHT-006`（命中比较）、`MOD-UI`（AC 明细面板）、`MOD-DUN`/`MOD-ECO`（怪物 AC 现算）
- ⛔ 缺口：-

### API-CHT-002  `ProficiencyBonusOf(Level)`  [契约已定]
- 上游：↑ `INT-PROFICIENCY`（**四阶 +1/+2/+3/+4，锚定 1/5/9/12 级**；需求库第三十一批 `ADR-0030` D-4，武器与法术统一绑定角色。~~原三档 +2/+3/+4 跃迁 1/5/9~~ 作废留痕）
- 签名：`static int32 ProficiencyBonusOf(int32 Level)`
- 前置条件：`Level ≥ 1`；等级上界 ↑ `INT-LEVEL-CAP`
- 后置条件：档位与跃迁点一律 ↑ 需求层，本组不重抄（`15-class` 侧的复述属需求层自身 R1 清理项）
- 幂等 / 副作用：幂等，纯静态，无副作用
- 失败语义：`Level` 越界 → 断言，禁止钳到最高档继续算
- 调用方清单：`API-CHT-006`（攻击骰加值）、`MOD-MGC`（↑ `INT-SPELL-DC` 的 DC 与法术攻击骰）、`MOD-CHR`（豁免与属性检定）、`MOD-ECO`/`MOD-DUN`（怪物侧加值）
- ⛔ 缺口：-

### API-CHT-003  `EvaluateStacks(Items)`  [契约已定]
- 上游：↑ `FORM-STACK-01` 三条 · ↑ `INT-DAMAGE-PIPELINE` 第③条
- 签名：`static TYP-STACK-OUTCOME EvaluateStacks(TConstArrayView<TYP-STACK-CONTRIBUTION> Items)`
- 前置条件：每项带 `Pool` / `Kind`（加值型／比率型）/ `Value` / `SourceId` / 登记键；**收集哪些项由调用方负责**，本服务只合算
- 后置条件：池内取最高、池间相加（↑ 第①条）；同类效果跨系统不叠加（↑ 第②条）；比率型走乘法（↑ 第③条）且乘法链按 `SourceId` 字典序枚举（整型除法有舍入，`ADR-S-0010` D-4）；池名以 `FName` 承载、本层不建池枚举；输出含**逐池明细**——玩家可解释是哪条被压制
- 幂等 / 副作用：**无状态纯函数**，幂等，无副作用，不持任何 `RUN-*`、不缓存结果
- 失败语义：同 `SourceId` 出现两项、池名非成员、比率型越出千分比域 → Development 断言
- 调用方清单：`API-CHT-001`（AC）、`API-CHT-006`（命中加值）、`API-CHR-001`（B3 属性修改器，入口已在 `30-CONTRACT/32`）、`MOD-MGC`/`MOD-ITEM`/`MOD-FOOD`/`MOD-BLD`（buff 与词条面）
- ⛔ 缺口：各池的**成员清单与逐条数值** ↑ 各 owner 批次（B8 装备、B11 法术、B5 料理）；理智四池语义另见 `INT-SANITY-POOL` ⛔`[待立项]`

### API-CHT-004  `InjectMitigation(Entry)` ｜ `RevokeMitigation(SourceId)`  [契约已定]
- 上游：↑ `INT-DAMAGE-PIPELINE` 第②条 · ↑ `INT-DAMAGE-TYPE`（四档、易伤 ×2）· ↑ `需/13-combat 第 3.4.3 节`（注入渠道表）
- 签名：两条互逆——004 注入（载荷 `TYP-MITIGATION-ENTRY`：类型、档位、渠道、`SourceId`），撤销按 `SourceId` 返回移除条数
- 前置条件：渠道 ∈ {装备, 法术, 职业能力}——**职业能力是需求层"非装备非法术"的唯一例外**，不得漏；**食物与种族渠道注入 = 拒绝**（↑ `需/13-combat 第 3.4.3 节`，`OPEN-0115` 作废口径）；类型 ∈ 13 种
- 后置条件：**同目标同类型不共存**，注入即取代，结算取较新一条；决胜键 = `InjectedAtSimSeconds` → `InjectionSeq`（D-5）；不做 0.5×2 乘除互抵；本条**只写注入集合，不改 HP、不判定倍率**
- 幂等 / 副作用：注入幂等（同 `SourceId` 覆盖并**换新决胜键**），撤销幂等（不存在返回 0 不报错——装备卸下前可能已被清）；副作用 = 写 `RUN-CHT-MITIGATIONS`
- 失败语义：档位非四档成员、渠道非法、`SourceId` 为空 → 断言
- 调用方清单：`MOD-ITEM`（护甲与装备行，B8）、`MOD-MGC`（抗性法术，B11）、`MOD-CLS`（职业能力抗性——需求层的唯一例外渠道）、`MOD-CHT` 内部（怪物行标注，数据来自 ↑ 生态/地牢内容表）、`SEQ-EXTRACT`（离场清理）
- ⛔ 缺口：逐件／逐法术的**具体档位** ↑ `36a-armor` / `31-spells-*`（B8/B11），本组不填

### API-CHT-005  `ApplyHpDelta(Delta, CauseId)`  [契约已定]（扣减侧唯一合法调用方是 `API-CHT-DAMAGE`）
- 上游：↑ `INT-DAMAGE-PIPELINE` 第①条"扣 HP"一步 · ↑ `需/12-character 第 3.1 节` + `需/15-class 第 5.1 节`（HP 上限式与"生命骰不掷骰取固定值"；第三十六批更正：原引"第 2 节"不存在，15-class 只有第 5/90 节）
- 签名：`int32 ApplyHpDelta(int32 Delta, FName CauseId)` → 应用后的当前值
- 前置条件：`Delta` 有符号；**扣减只能来自 `API-CHT-DAMAGE`**（↑ `INV-02`，别的扣减路径 = 违例）；治疗侧允许 B5 绷带／B11 治疗法术／休息结算
- 后置条件：`MaxHp` **每次现算**（经需求层公式 + `API-CHT-003`），不落盘；结果钳在 `[0, MaxHp]`（↑ 值域本身定死，与 B3 `API-CHR-008` 同口径）；跨零时发 `EVT-CHT-002`
- 幂等 / 副作用：非幂等；副作用 = 写 `RUN-CHT-VITALS.CurrentHp` + 必要时发沿事件
- 失败语义：`CauseId` 为空 → 断言（无法解释的血量变化＝玩家看不懂的掉血）；上限下调使当前值越界 → **断言并报号，不自动截断**（截断＝替需求层拍规则 ✅已解除〔`ADR-0028`〕`OPEN-0227`；`ADR-S-0010` D-3 观察项）
- 调用方清单：`API-CHT-DAMAGE`（唯一扣减）、`MOD-FOOD`（**B8** 治疗）、`MOD-MGC`（B11 治疗术）、`SEQ-ATTACK`（**B10 增补**：职业能力「回气」的治疗骰结果投递，`50-SEQ/54` 的 F5；**治疗侧**，不经管线）、`SEQ-EXTRACT`（**B13 增补**：地牢死亡复活/简单三选一「原地继续」的 HP 回满，`50-SEQ/56` 的 E9；**治疗侧**，不经管线，`ADR-S-0020` D-3）、`MOD-BLD`（手术台／殿堂的**上限**临时变化 → 触发重算，不得直写当前值）、`MOD-SAV`（读档不变式校验）
- ⛔ 缺口：**两处** —
  ① **`OPEN-0225`**：HP 上限式里的"力量加成"项在需求层无定义体（`12-character 第 3.1 节` 同句双名词）。处置：该项进 `DT_CombatCfg` 的空列，缺值即启动断言并报号；**只卡上限侧**，`CurrentHp`／扣减／治疗／沿事件不受影响。
  ② **`OPEN-0227`**：上限**下调**时当前值是否自动截断，需求层对 HP／三压力／负重五量**同型地都没有条文**（本函数是五量里唯一同时有"上限现算 + 当前值落盘"的）。处置：本层固定为"断言 + 报号、不静默截断"，把裁决权留在需求层；该号关闭后**只填表**（若裁为自动截断，则本条失败语义改一句、`API-CHR-008` 同口径），其余调用方不动。

### API-CHT-006  `ResolveAttack(AttackIntent)`  [契约已定]（**B15 按 `OPEN-0224` 已决转正**，`ADR-S-0022` D-6；另有 `MOD-CHR` 归零扣血的一条**调用路径**类型实参待补，✅已解除〔`ADR-0028`〕`OPEN-0228`，见 `API-CHT-DAMAGE` 的调用方清单）
- 上游：↑ `INT-DIE-ROLL` · ↑ `INT-DAMAGE-PIPELINE` 第①条 · ↑ `INT-AC` · ↑ `INT-PROFICIENCY` · ↑ `FORM-STACK-01` · ↑ `需/13-combat 第 2.3.7 节`（暴击与大失误定案）
- 签名：`TYP-ATTACK-RESOLUTION ResolveAttack(const TYP-ATTACK-INTENT& Intent)`
- 前置条件：`Intent` 带 攻击者／目标（**行 ID + 实例号**，B15 加两列）／武器或法术行 ID／**优劣势来源位**（站定不足由 `API-INP-004` 出，其余 ⛔`OPEN-0024`）／`bForcedCritSource`
- 后置条件（**按需求层已决五条**，↑ `需/13-combat 第 2.3.7 节`／`ADR-0028` 第 4 条）：命中 = d20 + 调整值（经 `API-CHT-002` + `API-CHT-001` + `API-CHT-003`）≥ 目标 AC；**① nat20 自动命中且判暴击 ② 暴击范围是能力参数（查 `CRIT-*` 行，非硬编码 20）③ 暴击 = 伤害骰数量 ×2、固定加值不翻倍 ④ `bForcedCritSource` 仍须过命中判定（不跳过）⑤ nat1 仅失手**（「大失误」后果**已作废**，不实现额外惩罚）。命中后掷伤害骰并**转交** `API-CHT-DAMAGE`（本函数不写 HP）；参数一律从 `DT_CombatCfg.CRIT-*` 读入，**本层不填任何默认值**
- 幂等 / 副作用：非幂等（掷骰）；副作用 = 消耗 `COMBAT` 域流水 + 经管线改 `RUN-CHT-VITALS`
- 失败语义：`CRIT-*` 任一子项缺值 → `SEQ-BOOT` 断言失败并报出 `OPEN-0008`（行值待内容批次），**禁止**按任一种口径继续跑（L3）
- 调用方清单：`SEQ-ATTACK`（`50-SEQ/54` A4，B10/B15）、`MOD-MGC`（法术攻击骰，↑ `INT-SPELL-DC`）、`MOD-ECO`/`MOD-DUN`（怪物攻击）
- ⛔ 缺口：`CRIT-*` **行值** ⛔`OPEN-0008`（判据已决、值待内容批次）；优劣势成立边界 ⛔`OPEN-0024`（其余来源留接缝）。**`OPEN-0224` 已关闭**（需求库第二十七批 `ADR-0028` 第 4 条）⇒ 本条不再有整条级接缝

## 3. 本组事件（`EVT-CHT-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-CHT-001` `OnDamageResolved` | `TYP-DAMAGE-RESOLVED`（目标 + 来源实体 + 来源行 ID + 类型 + 结算后实际值 + 结果档 + 绝对时刻） | `MOD-CHT`（管线走完的最后一步，唯一发布点） | `MOD-UI`（飘字与音效）、`MOD-MGC`（受击中断专注 ↑ `INT-CONCENTRATION`）、`MOD-CHR`（受击理智扣项经 `API-CHR-010`）、`MOD-ECO`（惊动与仇恨）、`MOD-SAV`（不存载荷，只作诊断导出） |
| `EVT-CHT-002` `OnHpZeroCrossed` | `TYP-HP-ZERO-CROSS`（目标 + 方向（跨零／自零恢复）+ 发生时绝对时刻） | `MOD-CHT`（`API-CHT-005` 的沿，唯一发布点） | `MOD-UI`、`SEQ-EXTRACT`（**B13**，后果）、`MOD-SAV`（存档时机 ↑ `INT-SAVE`）。⚠ **`MOD-CLS` 不是订阅方**（B10 复核：成长面**零订阅**，XP 由 `SEQ-ATTACK` 击杀步直调 `API-CLS-002`，`20-MODULE/25` 第 3 节） |

**发布纪律**：① **只发沿不发每帧**；订阅方禁止轮询 HP 或 AC 自己做沿检测。② 载荷只带**身份 + 结果数值 + 绝对时刻**，不带"该怎么反应"——归零之后的后果**需求层已定**（↑ `需/11-world 第 6.1 节`「HP 归零即直接死亡，无濒死机制」＋该节三层容错），但它是**世界层规则、不是伤害管线的输出**，本组因此仍**只发跨零沿**，死亡结论由消费方按该节判定（**流程归 B13** `SEQ-EXTRACT`；B10 复核改派——`ADR-S-0016` D-3 推论二已把角色 Pawn 生成与死亡后果流程判给 B15/B13，B10 只在 `SEQ-ATTACK` 里调一次击杀沿）。③ 快进期间同一目标多次结算 → 每次结算仍恰发一条 `EVT-CHT-001`（伤害结算是玩家动作的直接结果，与 `EVT-CHR-001` 的"只发最终沿"口径不同，理由见 `ADR-S-0010` D-2）。

## 8. 可验收断言（GWT-CHT-*，交实装转自动化测试）

- **GWT-CHT-01**（唯一随机入口，↑ `INV-01`）：Given 全工程 `AnjiaoSim`/`AnjiaoGame`，When grep `FMath::RandRange|FRand|FThreadSafeRand|rand(|std::mt19937`，Then 命中点全部位于 `UAnjiaoDiceService` 之内；其余模块命中 = 0。
- **GWT-CHT-02**（无第二处伤害自算，↑ `INV-02`）：Given 全工程，When grep 对 `RUN-CHT-VITALS.CurrentHp` 的赋值点，Then 全部命中 `API-CHT-005`（含 `API-CHT-DAMAGE` 经它的调用），且不存在任何"自己算减免再写 HP"的路径。
- **GWT-CHT-03**（分域互不干扰）：Given 同一 `BaseSeed`，When `LOOT` 域多抽若干次后再跑 `COMBAT` 域同一串攻击骰，Then 战斗序列与未抽取时逐项相等（`ADR-S-0010` D-1 备选 B 的反面用例）。
- **GWT-CHT-04**（同步终态）：Given 一次 `ApplyDamage` 返回，When 立刻读 `API-CHT-005` 侧的当前值，Then 已是终态、无待决队列项；`EVT-CHT-001` 在返回前已发布完毕。
- **GWT-CHT-05**（互斥取较新）：Given 同目标同类型两条注入（时刻不等 → 取时刻新者；时刻相等 → 取 `InjectionSeq` 大者），When 结算一次伤害，Then 只按其中一条倍率生效，且结果与注入顺序的数组排列无关（打乱数组不改变结算 = 决胜键可重放）。
- **GWT-CHT-06**（叠加单点）：Given 装备／法术／料理三条同类加值，When 调 `API-CHT-003`，Then 只取最高一条计入、其余在逐池明细中标"被压制"；全工程实现"池内取最高"的代码位置 = 1 处。
- **GWT-CHT-07**（暴击五条 + 行值不猜）：Given `CRIT-*` 行值齐备，When 分别掷出 nat20／nat1／范围内暴击／`bForcedCritSource` 但未命中，Then ① nat20 自动命中且判暴击 ② nat1 仅失手（**无额外「大失误」惩罚**）③ 暴击伤害骰数 ×2 且固定加值不翻 ④ 必定暴击来源仍过命中判定（未命中则不暴击）；Given `CRIT-*` 缺行，When 启动 `SEQ-BOOT`，Then 断言失败并报出 `OPEN-0008`，**不得**按任何默认暴击口径继续跑（L3；`OPEN-0224` 判据已决，`ADR-S-0022` D-6）。
- **GWT-CHT-08**（无第二事实源）：Given 全工程，When grep ①`RUN-CHT-*` 中名为 `MaxHp|AcTotal|LastDamage|bDead|Resistance` 的合成字段 ②本组正文里的伤害/减免裸字面量，Then 两处命中均 = 0（派生量不落盘，数值一律 ↑ 或走表）。
- **GWT-CHT-09**（三处新接缝同样不猜值）：Given `DT_CombatCfg` 的减免来源组、截断开关组均为空列，且 `TYP-DAMAGE-TYPE` 里没有一个档能覆盖饥饿那类周期性扣血，When 启动 `SEQ-BOOT` 并跑一次"归零后继续扣血"，Then 三处分别断言失败并报出 `OPEN-0226`／`OPEN-0227`／`OPEN-0228`；Then `RUN-CHT-MITIGATIONS` 的减伤条目仍为空集、`API-CHT-005` 未对当前值做任何静默截断。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*`）；给未定项拍值（L3）——本组红线六条：**不得给 `CRIT-*` 提前落行值（判据已决、值 ⛔`OPEN-0008`）**、**不得给 `OPEN-0225` 猜力量加成公式**、**不得给 `OPEN-0226` 编一个减免来源表**、**不得给 `OPEN-0227` 择"截断"或"不截断"**、**不得给 `OPEN-0228` 填伤害类型实参**、**不得把"固定减伤"从六步里删掉**（那是需求层未定"由谁给值"，不是未定"有没有这一步"）。**暴击判据已由需求层裁决**（五条，`ADR-0028` 第 4 条）⇒ 本组只写实、不自创口径，**「大失误」已作废不得复活**。
- 在 `API-CHT-*` 之外掷骰、求 AC 和、算倍率或写 HP（↑ `INV-01`/`INV-02`/`FORM-STACK-01`）。
- 在本模块新增 `JOB-*` 或把结算推迟到下一帧（`ADR-S-0010` D-2）；定时类需求一律投递 `MOD-WRL` 的统一到期队列（`ARC-TICK` D-4）。
- 把"倒下／死亡／重伤"当成本层结论发布（↑ `需/11-world 第 6.1 节` 已定归零即死，但那是世界层规则、不由伤害管线播报，见第 3 节纪律②）；把 `EVT-CHT-*` 载荷当状态存进存档（D-7）。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/23` 第 4 节）；在本文件写站定／动作锁定的判定细则（归 B10）。
