# 契约组：属性与三大压力契约组

<!--HEAD id="CG-ATTR" kind="contract" status="契约已定" max_lines="220"
  upstream="INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-HUNGER-RATE INT-AC INT-RING-TIER INT-SANITY-POOL INV-02 INV-05 FORM-STACK-01 可运行必需"
  req_src="需/40-INTERFACE.md 第二节 需/10-CORE/12-character.md 第 3.1 节 第 3.5 节"
  provides="API-CHR-001 API-CHR-002 API-CHR-003 API-CHR-004 API-CHR-005 API-CHR-006 API-CHR-007 API-CHR-008 API-CHR-009 API-CHR-010 API-CHR-011 API-CHR-012 API-CHR-013 API-CHR-014 API-CHR-015 API-CHR-016 API-CHR-DAILY EVT-CHR-001 EVT-CHR-002"
  consumes="MOD-CHR"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md 40-STATE/41-primary-pressures.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 30-CONTRACT/38-progression-dungeon.md"
  blocks="OPEN-0008"
-->

> 本文件的定义体是 `API-CHR-*` / `EVT-CHR-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。
> 状态：`[契约已定]`（2026-11-10 · B3）。口径依据（next-due 批量补算、档位不落盘、取整走表列）在 `ADR-S-0009`，节拍档与幂等在 `ARC-TICK`，本文件不重抄。`blocks` 三项**都不卡整条**：`OPEN-0223` 只卡 `API-CHR-009` 的恢复侧取整、`OPEN-0227` 只卡"上限下调越界时的处置"（第十九批二次回流）、`OPEN-0228` 只卡 `API-CHR-007` 归零扣血位转交 `API-CHT-DAMAGE` 时的**类型实参**（同批；本组仍照常出位，卡的是 `CG-DICE` 侧那一条调用路径）；其余 14 条可交实装。两处需求层未定（`INT-SANITY-POOL`、体积轨）以接缝形态出现在各条 `⛔` 行。**B10 补一条（2026-11-12）**：`API-CHR-014 GrantDistributablePoints` —— `ADR-S-0016` D-4 把 `DistributablePoints` 的唯一 writer 收窄为 `MOD-CHR`、`MOD-CLS` 升级时只**请求**加点，故本组补该入口（号段 `API-CHR-001~099` 内顺延，B3 原 13 条一字未动）。**B15 补一条（2026-11-13）**：`API-CHR-016 SpendHitDie`／`ResetHitDice` —— 生命骰已用数的唯一写入口（↑ `需/13-combat 第 2.3.8 节`「HD 数量 = 等级、短休消耗、长休全部回满」`[已定]`，但全库原无落盘位）；`HitDiceSpent` 随 #3 `SEC-CHR-ATTR` 落盘、`schema_version` **8→9**（`ADR-S-0022` D-5）。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-ATTR-MOD` | `[已定]` | `API-CHR-001`~`004` | 六属性 ↔ 调整值唯一实现；**不钳上界**（↑ 需求层"不设硬顶"） |
| `INT-WEIGHT-CAP` | `[已定 · 派生数值待定]` | `API-CHR-005` | 首版只重量轨；体积轨 `⛔OPEN-0133`（`INT-SLOT` `[待立项]`） |
| `INT-HUNGER` / `INT-VIGOR` / `INT-SANITY` / `INT-HUNGER-RATE` | `[已定]` | `API-CHR-006`~`010` + `API-CHR-DAILY` | 三压力 = `40-STATE/41` 三条 `SM-*`；日代谢定义体在 `需/22-food 第 3.1 节`（owner `MOD-FOOD`），本组只按口径应用 |
| `INT-SANITY-POOL` | ⛔`[待立项]` | `API-CHR-010`/`011` 贡献值入口 | 池结构 ↑ `需/12-character 第 3.5.3 节`；**恢复量与封顶不猜值** |
| `INT-RING-TIER` | `[已定]` | `API-CHR-012` | 划分归 CHR 定义，`MOD-MGC` 只引用 |
| `INT-AC` | `[已定]` | `API-CHR-013` | 只出**加值来源**；合计与定义体归 `MOD-CHT`（↑ `13-combat 第 3.3.3 节`，`OPEN-0201` ✅） |
| `FORM-STACK-01` / `INV-02` / `INV-05` | `[已定]` | `004`（求值外包）/ `006`（归零后果走 `API-CHT-DAMAGE`）/ `010`+`DAILY`（封顶计量） | 本组零叠加规则、零自算伤害 |

**通用约定**（本组共守，逐条不再重复）：
- 压力与属性的当前值一律整型，余数走定点累加器（`ADR-S-0009` D-5）；本组不出现 `float` 状态。标注"写"的契约之外全是**只读纯函数**；写入口的副作用只有一项——改本模块 `RUN-CHR-*`（`ARC-OWNERSHIP` D-5）。
- **阈值与周期数值不在本组出现**：判定读 `DT_PressureCfg`（`ADR-S-0009` D-6），语义一律 `↑` 上表；grep 到裸数字 = 违 L1（`GWT-ATTR-09`）。
- 消费方**禁止自行比较阈值**决定"能不能施法／环位能不能回／能不能开工"——一律读 `API-CHR-007` 的效果位，否则同一规则两地实现（违 `SEQ-DAILY-TICK` I-10）。

## 2. 定义体

### API-CHR-001  `GetAbilityScore(Attr)`  [契约已定]
- 上游：↑ `INT-ATTR-MOD`（值域）
- 签名：`int32 GetAbilityScore(EAnjiaoAbility Attr) const`
- 前置条件：角色已完成创建时序（`SEQ-CHAR-CREATE`，**B15**；原写 B14 属批次指针错写，B15 纠正——B10 已把创建链改派 B15，`ADR-S-0016` D-3 推论二）
- 后置条件：**实时值** = 基础值经 ↑ `FORM-STACK-01` 求值后的结果（`ADR-S-0009` D-4）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：`Attr` 非六属性成员 → 调用方编码错误，Development 断言失败
- 调用方清单：`MOD-CHT`（攻击/伤害骰）、`MOD-MGC`（法术 DC）、`MOD-FOOD`（魅力折扣 ↑ `INT-PRICE-BUY`）、`MOD-BLD`/`MOD-ECO`（检定）、`API-CHR-005`
- ⛔ 缺口：-

### API-CHR-002  `AbilityModifierOf(Score)`  [契约已定]
- 上游：↑ `INT-ATTR-MOD`（`floor((值−10)/2)` 的定义体）
- 签名：`static int32 AbilityModifierOf(int32 Score)`
- 前置条件：无（**纯静态函数，不读角色**——便于单测全覆盖 = B3 判据①）
- 后置条件：与需求层调整值表逐档相等（`GWT-ATTR-01`）；**禁止钳上界**（↑ 需求层"mod/作弊推到 30 以上照常计算"）
- 幂等 / 副作用：幂等，无状态，无副作用
- 失败语义：低于需求层值域下界 → 数据错误（Development 断言）；**不**回退 0、**不**自定钳制
- 调用方清单：`API-CHR-001` 内部、`MOD-CHT`（骰值）、`MOD-MGC`（DC）、`MOD-CHR`（三压力上限式）
- ⛔ 缺口：-

### API-CHR-003 / 004  `SetBaseAbilityScore(Attr, Score, Reason)` ｜ `ApplyAbilityModifier(Attr, Delta, SourceId, bRemove)`  [契约已定]
- 上游：↑ `需/12-character 第 3.1.2d 节`（点购）· 第 3.1.2b 节（成长节点）· `FORM-STACK-01`（合算语义）
- 签名：两条互逆写入口——003 改**基础值**（全工程唯一），004 注入/撤销**修改器**（`bRemove` 撤销同 `SourceId`）
- 前置条件：003 仅 `SEQ-CHAR-CREATE`（创建期）与 `MOD-CLS` 成长节点分配可调；004 的 `SourceId` 须全局唯一且可审计（装备行 ID／法术行 ID／作弊命令）
- 后置条件：成长点先进"可分配余额"字段再由玩家落到基础值（↑ 需求层"+2 点自由分配、不自动成长"）；004 **只入列表，不判定叠加方式**——求值一律交 `MOD-CHT` 的叠加服务（`30-CONTRACT/33`，B4）
- 幂等 / 副作用：004 幂等（同 `SourceId` 不产生第二条）；副作用 = 写 `RUN-CHR-ATTRIBUTES` + 必要时发 `EVT-CHR-001`
- 失败语义：非法调用方 → 断言失败（防任意系统随手改属性）；`bRemove` 且 `SourceId` 不存在 → 记警告不报错（撤销须可重放）
- 调用方清单：`SEQ-CHAR-CREATE`（**B15**，原写 B14 属批次指针错写、B15 纠正）、`MOD-CLS`（成长）、`MOD-ITEM`（装备）、`MOD-MGC`（法术/buff）、`MOD-FOOD`（料理）——**004 首版无人调用，接口先行**：需求层已定"公式一律读实时值"，缺入口则 B8/B11 只能各自发明
- ⛔ 缺口：多来源属性加值的**逐条数值** ↑ 各 owner 批次（B8/B11），本组不填

### API-CHR-005  `GetCarryCapacityKg()`  [契约已定]
- 上游：↑ `INT-WEIGHT-CAP`（重量轨定义体）
- 签名：`TYP-CARRY-CAPACITY GetCarryCapacityKg() const`（载荷：重量轨上限、绝对上限标记位、`VolumeTrack` 枚举）
- 前置条件：力量已初始化（经 `API-CHR-001`）
- 后置条件：只回重量轨；`VolumeTrack` 恒为 `NOT_IMPLEMENTED`（**不是 0**——0 会被读成"能装 0 件"；↑ 需求层"首版只实装重量轨"）
- 幂等 / 副作用：幂等，无副作用（三途径并存的上限合成 ↑ `INT-WEIGHT-CAP`，其修改器走 `API-CHR-004` 同一列表）
- 失败语义：力量为 0 或属性未初始化 → 断言失败，禁止回退默认上限
- 调用方清单：`MOD-ITEM`（取物判定）、`MOD-CHR`（超载压力，见 `API-CHR-009`）、`MOD-UI`
- ⛔ 缺口：**体积轨**（`INT-SLOT`/`INT-STACK` `[待立项]`，`OPEN-0133`）——本条**不准**补第二轨字段，立项后另批改签名

### API-CHR-006  `GetPressureReadout(PressureId)`  [契约已定]
- 上游：↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY`（上限式与阈值档）
- 签名：`TYP-PRESSURE-READOUT GetPressureReadout(EAnjiaoPressureId PressureId) const`（载荷：当前值、上限、当前档 `TYP-PRESSURE-BAND`）
- 前置条件：无（新档初值 ↑ `需/12-character 第 3.1.2d 节` 起始状态）
- 后置条件：上限按 `↑` 对应式求出（理智取**智力**调整值）；**档是派生量，不落存储**（`ADR-S-0009` D-2）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：值越出 `[0, 上限]` → 数据错误，Development 断言，**不自动钳制**（钳制会藏住上游的写入 bug）
- 调用方清单：`MOD-UI`（三条压力条）、`MOD-SAV`（存档概要）、`MOD-FOOD`（是否吃得下）、`40-STATE/41` 的沿检测
- ⛔ 缺口：-

### API-CHR-007  `GetPressureEffects()`  [契约已定]
- 上游：↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY`（三张阈值效果表 + 第 3.5.6 节交互总览）
- 签名：`TYP-PRESSURE-EFFECTS GetPressureEffects() const`
- 前置条件：无
- 后置条件：**全工程唯一的"压力闸门"出口**（`ADR-S-0009` D-2）。位含义逐条 `↑`，本处只列名不列数：环位恢复阻断档（不阻断／只阻偏高阶／全阻）、体力恢复倍率档、理智随饥饿连锁位、归零扣 HP 位、施法允许位、体力归零的建造阻断位与动作强制劣势位、移速不受影响位。**偏高/偏低阶的划分不在此**，由 `API-CHR-012` 出
- 幂等 / 副作用：幂等，无副作用
- 失败语义：阈值表缺行 → 启动期 `SEQ-BOOT` 断言失败并报行 ID（**不得**回退"全不阻断"）
- 调用方清单：`MOD-MGC`（环位与施法闸门）、`MOD-BLD`（开工闸门）、`MOD-CHT`（劣势与归零扣血）、`MOD-ECO`（低理智刷怪条件位）、`MOD-UI`（图标与提示）
- ⛔ 缺口：① 低理智刷怪的**概率/种类/数量**需求层 `[待定]`，归 B9/B13，本组只出"该不该触发"的位；② **`OPEN-0228`** —— "归零扣 HP 位"转交 `API-CHT-DAMAGE` 时该填哪个伤害类型，需求层未表态（它只在该行写了"扣 HP"，未声明是否算伤害）。本组**不出具体调用**：该位仍照常输出，`MOD-CHT` 侧的这条调用路径停在 `[设计中]`，缺值即断言报号（`GWT-CHT-09`）

### API-CHR-008  `ApplyHungerDelta(Delta, CauseId)`  [契约已定]
- 上游：↑ `INT-HUNGER`（上限/阈值）· `INT-HUNGER-RATE`（日代谢）· `需/21-building 第 3.3 节`（建造额外消耗，数值 owner 在该稿）
- 签名：`int32 ApplyHungerDelta(int32 Delta, FName CauseId)` → 应用后的值
- 前置条件：`Delta` 必须由**权威数值 owner** 算出（日代谢＝本模块 `API-CHR-DAILY`；进食＝`MOD-FOOD`；建造＝`MOD-BLD`）；`CauseId` 必填以便面板解释
- 后置条件：结果钳在 `[0, 上限]`（唯一允许的钳制，因需求层把值域本身定死；**上限下调导致的越界不在此自动截断** ✅已解除〔`ADR-0028`〕`OPEN-0227`，见本条 `⛔` 行与 `API-CHT-005`）；单日总消耗封顶与长休倍率由 `API-CHR-DAILY` 计账，**本函数不重复计**（同一规则算两遍 = 违 `SEQ-DAILY-TICK` I-9）
- 幂等 / 副作用：非幂等；副作用 = 写 `RUN-CHR-PRESSURES` + 跨档时发 `EVT-CHR-001`
- 失败语义：`CauseId` 为空 → Development 断言（无法解释的掉值 = 玩家看不懂的扣减）
- 调用方清单：`API-CHR-DAILY`、`MOD-FOOD`（**B8** 口粮）、`MOD-BLD`（B8 施工消耗）
- ⛔ 缺口：① 缺粮惩罚档与食物回复量 ↑ `需/22-food`（B5），本组不填；② **`OPEN-0227`** —— 上限**下调**时（装备卸下、buff 到期、读档）当前值是否自动截断，需求层对饥饿／体力／理智／负重／HP 五量同型地没有条文。本组沿用 B3 已定的"钳在值域"口径但**不把它当成对越界的裁决**：越界处置一律在 `API-CHT-005` 侧断言并报号，`OPEN-0227` 关闭后若裁"自动截断"，本条与 `API-CHT-005` 同批改一句

### API-CHR-009  `SpendVigor(Delta, CauseId)`  [契约已定]（恢复不经函数，由 `JOB-PRESSURE-TICK` 驱动）
- 上游：↑ `INT-VIGOR`（恢复式与归零效果）· `ADR-S-0009` D-1/D-5
- 签名：`int32 SpendVigor(int32 Delta, FName CauseId)` → 应用后的值
- 前置条件：调用方为动作发起方（攻击／施法／戏法／挖矿／伐木，逐条数值 `↑`）；**体力不足不得由本函数阻断动作**——归零只降效、不断电，语义在 `API-CHR-007`
- 后置条件：扣减即时生效；恢复侧按 ↑ 恢复式经定点累加器攒满整点才进位（周期与取整口径都读 `DT_PressureCfg`）
- 幂等 / 副作用：非幂等；副作用 = 写 `RUN-CHR-PRESSURES` + 跨档时发 `EVT-CHR-001`
- 失败语义：`Delta ≤ 0` 或未初始化 → 断言失败
- 调用方清单：`MOD-CHT`（攻击）、`MOD-MGC`（施法/戏法）、`MOD-ECO`（挖矿/伐木）、`MOD-ITEM`（超载扣体力，节拍归 `JOB-PRESSURE-TICK`）
- ⛔ 缺口：**`OPEN-0223`**——`1 + (体质调整值 ÷ 5)` 的取整口径需求层 `[待定]`（`需/12-character 第 3.5.2 节`）。本层处置：口径进 `DT_PressureCfg.RoundingMode` 列，**缺值即启动断言并报号**（`GWT-ATTR-08`）；裁决后只填表，签名与调用方不动

### API-CHR-010 / 011  `AddSanityContribution(Contribution)` ｜ `RevokeSanityContributions(SourceId)`  [契约已定]
- 上游：↑ `INT-SANITY` `INT-SANITY-POOL`（⛔`[待立项]`）· `INV-05` · `FORM-STACK-01`
- 签名：010 入池（载荷 `TYP-SANITY-CONTRIBUTION`：`Pool`/`Value`/`Mode`/`SourceId`/可选到期）；011 按 `SourceId` 撤销，返回移除条数
- 前置条件：`Pool` 必须是四池之一（↑ `需/12-character 第 3.5.3 节`）；`Mode` 取 `INSTANT`（受击类）或 `SUSTAINED`（黑暗类）；`SourceId` 唯一
- 后置条件：**只入列表，绝不直接改理智值**；净值按"池内取最高、池间相加"求出（↑ `FORM-STACK-01` 第①条），净恢复受日增封顶约束（↑ `INV-05`）、扣除不受限
- 幂等 / 副作用：010 幂等（同 `SourceId` 的 `SUSTAINED` 不重复登记），`INSTANT` 应用即出列表；011 幂等（重复撤销返回 0 不报错——进入光照范围前可能已被清）；副作用 = 改列表 + 跨档时发 `EVT-CHR-001`
- 失败语义：池名非法、或同 `SourceId` 的 `Mode` 不一致 → Development 断言（那意味着两系统抢同一身份）
- 调用方清单：`MOD-BLD`（住所/篝火/教堂）、`MOD-FOOD`（特定食物）、`MOD-ECO`（黑暗环境、光源变化）、`MOD-DUN`（深层恐怖事件、邪教接触）、`MOD-CHT`（受击）、`MOD-MGC`（禁忌法术，↑ `OPEN-0200` 已决）、`SEQ-EXTRACT`（B13 离场清项）
- ⛔ 缺口：**`INT-SANITY-POOL` 需求层 `[待立项]`**——各池贡献值与封顶的具体数值不在本层发明；本组只给容器与入口，值走 `DT_PressureCfg` 且逐行标 `⛔`

### API-CHR-012  `GetRingTierSplit(MaxSlotLevel)`  [契约已定]
- 上游：↑ `INT-RING-TIER`（划分式与"奇数取偏高"）
- 签名：`static TYP-RING-TIER-SPLIT GetRingTierSplit(int32 MaxSlotLevel)`
- 前置条件：`MaxSlotLevel ≥ 1`；无环位施法者由调用方自己短路（本函数不接受 0，避免"空划分还是全划分"的歧义）
- 后置条件：划分式与奇数归属一律 `↑ INT-RING-TIER`（该接口已定"多出的那一档归偏高阶"），本层不重述、不改
- 幂等 / 副作用：幂等，纯静态函数，无副作用
- 失败语义：超过需求层环位上限 → 断言失败（↑ `INT-RING-TIER` 的上限口径）
- 调用方清单：`MOD-MGC`（环位恢复与施法限制）、`MOD-CHR` 内部（`API-CHR-007` 的阻断档求值）
- ⛔ 缺口：-

### API-CHR-013  `GetArmorClassInputs()`  [契约已定]
- 上游：↑ `INT-AC`（定义体在 `需/13-combat 第 3.3.3 节`）
- 签名：`TYP-AC-INPUTS GetArmorClassInputs() const`（只出**加值来源**：护甲来源值、敏捷调整值是否适用、盾加值、其他加值集合）
- 前置条件：装备面已初始化（`MOD-ITEM`）
- 后置条件：**不求和、不判定、不含"加速期间额外加值"这类状态合成**——合计一律在 `MOD-CHT` 的 AC 读取路径（防两处 AC 各算各的）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：某来源缺失记为"未登记"，与"该来源值为 0"**区分**（后者合法，前者是 bug）
- 调用方清单：`MOD-CHT`（命中结算）、`MOD-UI`（面板 AC 明细）
- ⛔ 缺口：-

### API-CHR-014  `GrantDistributablePoints(Delta, CauseId)`  [契约已定]（**B10 补一条**）
- 上游：↑ `需/12-character 第 3.1.2b 节`（「+2 点自由分配、不自动成长」，`OPEN-0014` ✅）· `ADR-S-0016` D-4
- 签名：`void GrantDistributablePoints(int32 Delta, FName CauseId)`
- 前置条件：`Delta > 0`；`CauseId` 是已登记的成长来源行 ID（`DT_ClassCfg` 的 `CLASS-*`／`FEATURE-*` 行）
- 后置条件：`RUN-CHR-ATTRIBUTES.DistributablePoints` **+= Delta**（**唯一 writer = `MOD-CHR`**）；**不自动落到任何属性**（分配仍走 `API-CHR-003`，由玩家决定）
- 幂等 / 副作用：非幂等（写余额）；**同一升级沿只准调一次**（调用方以 `EVT-CLS-001` 的等级为幂等键）
- 失败语义：`Delta ≤ 0` 或 `CauseId` 未登记 ⇒ Development 断言 + 零写入；加点量缺表行 ⇒ 断言报号（`OPEN-0008`），**不猜 +2**
- 调用方清单：**`MOD-CLS`**（`API-CLS-002` 升级时**请求**加点，`ADR-S-0016` D-4：`MOD-CLS` 自己不写该字段）；玩家分配消费仍走 `API-CHR-003`（`MOD-CHR`）
- ⛔ 缺口：加点量走 `DT_ClassCfg` 行，值 ⛔`OPEN-0008`（本批不填数）

### API-CHR-015  `ApplyGoldDelta(Delta, CauseId)`  [契约已定]（**B12 补一条：金币唯一写入口**）
- 上游：↑ `INT-PRICE` · `需/12-character 第 3.1.2d 节`（初始金币）· `需/11-world 第 6.2.3 节`（死亡扣金币）· `ADR-S-0018` D-6
- 签名：`double ApplyGoldDelta(double Delta, FName CauseId)` → 应用后的余额
- 前置条件：`CauseId` 是已登记的金币来源行 ID（交易/缴费/死亡惩罚/创建注入）；扣减时余额须足额（不足由调用方先判，本函数不垫付）
- 后置条件：`RUN-CHR-ATTRIBUTES.GoldBalance` **+= Delta**（**唯一 writer = `MOD-CHR`**）；余额钳 ≥0；**不触发任何定价/交易逻辑**（那些归 `MOD-ECON`）
- 幂等 / 副作用：非幂等（写余额）；同一交易/缴费沿只准调一次（调用方以事件键幂等）
- 失败语义：`CauseId` 未登记 ⇒ Development 断言 + 零写入；扣减致负 ⇒ 断言报号（调用方须先验余额），**不静默钳 0 掩盖透支**
- 调用方清单：**`MOD-ECON`**（`API-ECON-002` 交易、`API-ECON-004` 缴费）、**B13** 死亡惩罚（简单模式扣 20%）、**B15** 创建链（初始 20 金注入）；`MOD-ECON` 自己不持金币字段（`ADR-S-0018` D-6）
- ⛔ 缺口：-（初始值与死亡比例 ↑ 需求层，本组不填数）

### API-CHR-016  `SpendHitDie()` ｜ `ResetHitDice()`  [契约已定]（**B15 补一条：生命骰唯一写入口**）
- 上游：↑ `需/13-combat 第 2.3.8 节`（HD 数量 = 等级、短休消耗、长休全部回满）· ↑ `需/15-class:42`（生命骰**不掷骰**取固定值）· `INV-02` · `ADR-S-0022` D-5
- 签名：`TYP-HIT-DIE-OUTCOME SpendHitDie()`；`void ResetHitDice()`
- 前置条件：`SpendHitDie` 剩余 > 0（剩余 = `API-CLS-001` 的 `Level` − `HitDiceSpent`，**现算**）；调用方是 `SEQ-REST` 短休段（`50-SEQ/57` S4）；`ResetHitDice` 只由长休段调（L5）
- 后置条件：`SpendHitDie` 写 `HitDiceSpent` **+= 1** → 恢复值 = **固定值（经 `API-CLS-003 HpFixedPerLevel`）+ 体质调整值（经 `API-CHR-002`）** → 经 `API-CHT-005` **治疗侧**投递（不经伤害管线）；`ResetHitDice` 置 `HitDiceSpent = 0`。**HD 总数不落盘**（派生 = 等级）
- 幂等 / 副作用：`SpendHitDie` **非幂等**（每次消耗一颗 + 回一次 HP）；`ResetHitDice` **幂等**（已 0 则短路）；副作用 = 写 `HitDiceSpent` + 经 `API-CHT-005` 改 HP
- 失败语义：剩余不足 ⇒ 返回失败 + **零副作用**（不扣颗数、不回 HP）；`DT_ClassCfg` 每级固定值行缺失 ⇒ 断言报号（⛔`OPEN-0008`），**禁止**回退默认值；**本入口零随机**（生命骰取固定值，与回气治疗骰经 `API-CHT-DIE` 不同型）
- 调用方清单：`SEQ-REST`（`50-SEQ/57`，短休 S4 / 长休 L5，**唯一调用方**）；`MOD-UI` 只读剩余（不直调写入口）
- ⛔ 缺口：每级固定值行值 ⛔`OPEN-0008`；**存档面**：`HitDiceSpent` 随 #3 `SEC-CHR-ATTR`（`62` 第 2.8 节），`schema_version` **8→9** + `Migrate_v8_to_v9` 补 0（声明零值，**不得**按等级反推已用数）

### API-CHR-DAILY  `DailySettlement(AnchorSimSeconds)`  [契约已定]
- 上游：↑ `INT-HUNGER-RATE` `INT-HUNGER` `INV-05` `INT-SAVE`；调用点 = `SEQ-DAILY-TICK` **S4**
- 签名：`void DailySettlement(int64 AnchorSimSeconds)`
- 前置条件：仅 `JOB-DAILY-TICK` 调用（同链其余步不得调，`SEQ-DAILY-TICK` I-9）
- 后置条件：① 按 ↑ `INT-HUNGER-RATE` 扣当日代谢，并遵守"单日总消耗封顶"与"长休期间倍率"两条已定口径；② 理智日增封顶的**当期已用量清零**（↑ `INV-05`）；③ 当期日序与 `API-WRL-002` 一致。**不在此步做**：口粮发放与腐坏（S2）、建造消耗（`MOD-BLD` 实时经 `API-CHR-008`）
- 幂等 / 副作用：以 `AnchorSimSeconds` 为幂等键（`ARC-TICK` D-5），重复投递在入口短路且不报错；副作用 = 写 `RUN-CHR-PRESSURES` + 跨档时发 `EVT-CHR-001`
- 失败语义：步内错误按 `SEQ-DAILY-TICK` 第 3 节处置（Development 断言 / Shipping 记录并继续），**不得**部分扣完后崩溃
- 调用方清单：`JOB-DAILY-TICK`（S4，唯一）
- ⛔ 缺口：缺粮惩罚档与回复数值 ↑ `MOD-FOOD`（**B8**，用户 2026-11-11 指派；原标 B5 属批次错位）；本步只按已定口径扣减

## 3. 本组事件（`EVT-CHR-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-CHR-001` `OnPressureBandChanged` | `TYP-PRESSURE-BAND-CHANGED`（压力 ID + 前档 + 现档 + 发生时刻） | `MOD-CHR`（值变后的沿，唯一发布点） | `MOD-MGC`、`MOD-CHT`、`MOD-BLD`、`MOD-ECO`、`MOD-SAV`、`MOD-UI` |
| `EVT-CHR-002` `OnRestSettled` | `TYP-REST-SETTLED`（休息种类 + 实际到达的绝对时刻） | `MOD-CHR`（休息入口拿到 `API-WRL-008` 的返回值之后） | `MOD-SAV`（↑ 存档时机）、`MOD-MGC`（长休后环位重算）、`MOD-UI` |

**发布纪律**：① **只发沿，不发每帧**，档未变则不发；订阅方禁止轮询 `API-CHR-006` 做沿检测（`ARC-TICK` GWT-TICK-03 同类违例）。② 载荷只带**身份与绝对时刻**，不带"该怎么反应"——低理智刷哪只怪归 `MOD-ECO`，归零怎么扣血归 `MOD-CHT`（↑ `INV-02`）。③ 快进期间同一日多次跨过同一档 → **只发最终沿一次**（与 `SEQ-DAILY-TICK` I-5/I-6 一致；睡一觉不该产生十条理智事件）。

## 8. 可验收断言（GWT-ATTR-*，交实装转自动化测试）

- **GWT-ATTR-01**（B3 判据①）：Given 需求层调整值表的**每一档边界值**（用例由 ↑ `INT-ATTR-MOD` 与 `需/12-character 第 3.1.2 节` 的表逐行生成），When 调 `API-CHR-002`，Then 逐档相等；且对高于值域上界的输入**仍按公式算**（不得钳制）。
- **GWT-ATTR-02**（上限式）：Given 体质/智力实时值已知，When 调 `API-CHR-006`，Then 三条压力上限与 `↑` 对应式逐一相等，理智取**智力**调整值。
- **GWT-ATTR-03**（归零只降效）：Given 体力 = 0，When 分别发起攻击与建造，Then 攻击允许但带"强制劣势"位、建造被阻断且在建项降速位为真；判定全在 `API-CHR-007`，本断言只查位。
- **GWT-ATTR-04**（日结算幂等）：Given 同一 `AnchorSimSeconds`，When 两次调 `API-CHR-DAILY`，Then 第二次短路，压力值与封顶用量不变。
- **GWT-ATTR-05**（快进等价）：Given 同一初始存档与同一随机种子，When 分别以「逐帧推进若干日」与「`API-WRL-008` 一次快进同样日数」，Then 三压力当前值、池列表、`EVT-CHR-001` 最终档逐项相等（`ARC-TICK` GWT-TICK-04 在本组的实例）。
- **GWT-ATTR-06**（池以列表为源）：Given 若干 `SUSTAINED` 项，When 撤销其中"池内最高"那条，Then 净值等于剩余列表按"池内取最高、池间相加"重算的结果（不是"加回一个固定的数"）。
- **GWT-ATTR-07**（封顶只限恢复）：Given 当期恢复用量已达 ↑ `INV-05` 封顶，When 同时施加一条扣除与一条恢复，Then 恢复为 0、扣除照常生效。
- **GWT-ATTR-08**（接缝不猜值）：Given `DT_PressureCfg` 缺 `RoundingMode` 取值，When 启动 `SEQ-BOOT`，Then 断言失败并报出 `OPEN-0223`；**不得**按任一种取整继续跑（L3）。
- **GWT-ATTR-09**（无第二事实源）：Given 全工程，When grep ①压力阈值/周期/倍率的裸字面量 ②`MOD-CHR` 之外对阈值做比较分支的读取处 ③`RUN-CHR-*` 中名为 `Band|Effects|AcTotal` 的持久化字段，Then 三处命中均 = 0（派生量不落盘，闸门唯一出口，`ADR-S-0009` D-2/D-6/D-7）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*`）；给未定项拍值（L3）——本组红线四条：**不得给 `OPEN-0223` 猜一种取整**、**不得给 `INT-SANITY-POOL` 填贡献值**、**不得给 `OPEN-0227` 择"截断"或"不截断"**、**不得给 `OPEN-0228` 填伤害类型实参**（后两条 = 第十九批二次回流，落点见 `CG-DICE` 的 `GWT-CHT-09`）。
- 在 `API-CHR-*` 内自算 AC 合计、自算伤害或自调随机数（↑ `INV-01`/`INV-02`）：归零扣 HP 只能转 `API-CHT-DAMAGE`（该转交的类型实参 ✅已解除〔`ADR-0028`〕`OPEN-0228`），低理智刷怪只能由 `MOD-ECO` 订阅事件后自行判。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/22` 第 4 节）；把"档"或"效果位"存进存档载荷（`ADR-S-0009` D-2/D-7）。
- 用"今天是否结算过"的布尔位做幂等（读档后不可靠）——幂等键一律 `AnchorSimSeconds`。
