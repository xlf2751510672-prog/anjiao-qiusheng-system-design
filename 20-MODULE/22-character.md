# 模块卡：角色实体与三大生存压力 ｜ `MOD-CHR`

<!--HEAD id="MOD-CHR" kind="module" status="契约已定" max_lines="300"
  upstream="INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-HUNGER-RATE INT-SANITY-POOL INT-AC INT-RING-TIER FORM-STACK-01 INV-02 INV-05 可运行必需"
  req_src="需/10-CORE/12-character.md 需/40-INTERFACE.md 第二节"
  provides="API-CHR-001 API-CHR-002 API-CHR-003 API-CHR-004 API-CHR-005 API-CHR-006 API-CHR-007 API-CHR-008 API-CHR-009 API-CHR-010 API-CHR-011 API-CHR-012 API-CHR-013 API-CHR-014 API-CHR-015 API-CHR-016 API-CHR-DAILY EVT-CHR-001 EVT-CHR-002"
  consumes="API-WRL-001 API-WRL-002 API-WRL-008 API-CHT-DAMAGE"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/32-attributes.md 40-STATE/41-primary-pressures.md 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md 10-ARCH/13-tick-scheduling.md 50-SEQ/53-daily-tick.md"
  blocks="-"
-->

> 一句话身份：**全工程唯一的"人"的账本与压力闸门**——六属性、饥饿/体力/理智的当前值由本模块持有；其他模块可以决定"该扣多少"，只有本模块决定"现在是多少、处在第几档、闸门开不开"。
> 状态：`[契约已定]`（2026-11-10 · B3）。⚠ 准入范围见第 8 节：`API-CHR-009` 的**取整口径**与 `API-CHR-010/011` 的**池内数值**仍是接缝，不准入实装；其余 13 条可交实现。
> 本文件**可以单独喂给 AI**：`load_with` 列出的就是它需要的其余文件（L5/第三章施工包）。契约正文一律在 `30-CONTRACT/32`，本卡只列 ID 与一句话（L1 层内版）。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. 持有六属性的**基础值 + 修改器集合**，并给出"调整值"的唯一实现 —— ↑ `INT-ATTR-MOD`。
2. 持有三大压力的**当前值**与周期节拍的 next-due，按 `ADR-S-0009` D-1 批量补算 —— ↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-HUNGER-RATE`。
3. 提供**全工程唯一的压力闸门出口**（`API-CHR-007`）与档位沿事件 —— ↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY`、↑ `INV-05`（日增封顶的计量方在本模块）。
4. 持有理智四池的**贡献项容器**（池内取最高、池间相加的**求值口径** ↑ 需求层，容器形状 ↑ `ADR-S-0009` D-3）—— ↑ `INT-SANITY` `INT-SANITY-POOL`（⛔）。
5. 给出负重（重量轨）、环位划分、AC 加值来源三类**派生查询** —— ↑ `INT-WEIGHT-CAP` `INT-RING-TIER` `INT-AC`。
6. 作为 `SEQ-DAILY-TICK` **S4** 的被调用方，只按已定口径扣日代谢 —— ↑ `INT-HUNGER-RATE`、↑ `可运行必需`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 口粮回复量、缺粮惩罚档的具体数值 | `MOD-FOOD`（**B8**，↑ `需/22-food`；原标 B5 属批次错位，2026-11-11 用户裁定归 B8） | 本模块出现"吃了 X 回 Y"的常量 |
| 建造/挖矿/伐木等动作的体力消耗值 | `MOD-BLD` / `MOD-ECO`（数值 owner 在需求层对应稿） | 本模块替动作定价，只接受 `Delta` 注入 |
| 多条修改器怎么合算（叠加/同型压制） | `MOD-CHT` 的叠加求值服务（`30-CONTRACT/33`，B4，↑ `FORM-STACK-01`） | 本模块内写叠加规则或排序字段 |
| 归零扣 HP、劣势骰、AC 合计与命中 | `API-CHT-DAMAGE` / `MOD-CHT`（↑ `INV-02`；转交时的类型实参 ✅已解除〔`ADR-0028`〕`OPEN-0228`） | 本模块自算伤害或自求 AC 和 |
| 低理智刷什么怪、概率与数量 | `MOD-ECO`（B9） | 本模块调随机数或发"刷某怪"事件 |
| 环位/冷却的推进 | `MOD-MGC`（B11），它只读 `API-CHR-007` 的阻断位 | 本模块存环位状态 |
| 存档字段的落盘与迁移 | `MOD-SAV`（B7） | 本模块出现写盘调用 |
| "几点恢复一点"的日历语义 | `MOD-WRL`（B2） | 本模块自己数日子或读实时秒 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-CHR-001` | 读某属性的**实时值**（基础值经修改器求值） | ↑ `INT-ATTR-MOD` | `30-CONTRACT/32` 第 2 节 |
| `API-CHR-002` | 属性值 → 调整值（纯静态，不钳上界） | ↑ `INT-ATTR-MOD` | 同上 |
| `API-CHR-003` | 写基础值（创建点购／成长节点，全工程唯一） | ↑ `需/12-character 第 3.1.2d 节` | 同上 |
| `API-CHR-004` | 注入／撤销属性修改器（`SourceId` 唯一，不求值） | ↑ `FORM-STACK-01` | 同上 |
| `API-CHR-005` | 负重上限（首版只重量轨，体积轨 ⛔） | ⛔ `OPEN-0133` | 同上（接缝） |
| `API-CHR-006` | 某压力读数：当前值 + 上限 + **派生档** | ↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY` | 同上 |
| `API-CHR-007` | **压力闸门唯一出口**（阻断位／降效位集合） | ↑ 三张阈值效果表 | 同上 |
| `API-CHR-008` | 应用饥饿增量（日代谢／进食／建造共用入口） | ↑ `INT-HUNGER` `INT-HUNGER-RATE` | 同上 |
| `API-CHR-009` | 扣体力（恢复侧由 `JOB-PRESSURE-TICK` 驱动） | ✅已解除〔`ADR-0028`〕`OPEN-0223` | 同上（接缝） |
| `API-CHR-010` | 理智贡献值入池（只入列表，不改总值） | ↑ `INT-SANITY` `INT-SANITY-POOL` ⛔ | 同上（接缝） |
| `API-CHR-011` | 按 `SourceId` 撤销池贡献项（幂等） | ↑ `INT-SANITY-POOL` ⛔ | 同上（接缝） |
| `API-CHR-012` | 环位"偏高／偏低阶"划分（奇数归偏高） | ↑ `INT-RING-TIER` | 同上 |
| `API-CHR-013` | AC 的**加值来源**（不求和） | ↑ `INT-AC` | 同上 |
| `API-CHR-014` | 请求加可分配点（`MOD-CLS` 升级时调，writer 仍本模块） | ↑ `需/12-character 第 3.1.2b 节` | 同上（B10 补） |
| `API-CHR-015` | **金币唯一写入口**（交易/缴费/死亡惩罚经它请求） | ↑ `INT-PRICE` | 同上（B12 补） |
| `API-CHR-016` | **生命骰唯一写入口**（短休消耗一颗／长休全部回满；固定值不掷骰） | ↑ `需/13-combat 第 2.3.8 节` | 同上（B15 补） |
| `API-CHR-DAILY` | 日代谢与日增封顶清零（`SEQ-DAILY-TICK` S4） | ↑ `INT-HUNGER-RATE` `INV-05` | 同上 |
| `EVT-CHR-001` | 压力跨档（**只发沿**） | ↑ 三张阈值表 | `30-CONTRACT/32` 第 3 节 |
| `EVT-CHR-002` | 休息结算完成（载荷只带种类与绝对时刻） | ↑ `INT-SAVE`（存档时机） | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`API-WRL-001`（`SimSeconds`）**：一切节拍的唯一时间源；`ADR-S-0009` D-1 的 next-due 与批量补算都建立在它之上。**禁止**读 `GetRealTimeSeconds` 或帧计数（`40-STATE/41` 第 3 节禁区⑥）。
- **`API-WRL-002`（日序）**：日增封顶的"当期"归属、`RegainCountedDayIndex` 的对账基准（↑ `INV-05`）。
- **`API-WRL-008`（快进）**：休息与过夜；本模块的补算代码与之同一段（`GWT-ATTR-05`）。
- **`API-CHT-DAMAGE`**（B4）：饥饿/理智归零后果只**转交**，本模块不自算（↑ `INV-02`）。⚠ 这条转交的**类型实参 ✅已解除〔`ADR-0028`〕`OPEN-0228`**——需求层未声明周期性状态扣血算不算"伤害"，故 `CG-DICE` 侧该路径停在 `[设计中]`；本模块照常出 `API-CHR-007` 的归零扣血位，卡的是转交时的实参，不在本层择一。
- **叠加求值服务**（`MOD-CHT`，`30-CONTRACT/33`，**B4 已交 `API-CHT-003`**）：`API-CHR-001` 的后置条件依赖它，↑ `FORM-STACK-01`。B3 当时首版无人注入修改器，故只把入口先行（否则 B8/B11 各自发明）；现在装备（B8）、法术（B11）、料理（B5）**必须注入同一个服务**，本模块不实现任何合算分支。
- **只读内容表**：`DT_PressureCfg`（阈值行、周期行、倍率行、`RoundingMode`，形状见 `62-structs` 第 2.11 节；数据落地归 B6）。这是本层自有技术配置，不是需求层业务表。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoCharacterComponent : UActorComponent`（挂在玩家／可操作角色 Actor 上） | **Actor 级**（随角色生死） | `AnjiaoSim`（接口在 `AnjiaoCore`） | `RUN-CHR-ATTRIBUTES`、`RUN-CHR-PRESSURES` | 001、003~011、013、`DAILY` |
| `AnjiaoAttributeRules : 无状态纯函数集（`AnjiaoCore` 头 + `AnjiaoCore` 实现） | **纯数据级**（无 UObject） | `AnjiaoCore` 声明 + 实现（C4 落点修正，见下注） | 无状态 | 002、012（两者皆可静态单测 = B3 判据①） |
| `UAnjiaoPressureTickService : World 级节拍持有者` | **World 级** | `AnjiaoSim` | 仅注册 `JOB-PRESSURE-TICK`，不持数值 | 无（调用 `UAnjiaoCharacterComponent` 的补算体） |

> **C4 落点修正（`AnjiaoAttributeRules`）**：本表原写「`AnjiaoCore` 头、`AnjiaoSim` 实现」。实装发现 `ANJIAOCORE_API` 导出的自由函数**必须在导出模块内实现**——跨模块定义触发 MSVC C4273「dll 链接不一致」。故声明与实现同落 `AnjiaoCore`（`Public/Services/AnjiaoAttributeRules.h` + `Private/Services/AnjiaoAttributeRules.cpp`，`namespace` 自由函数集、非 UClass）。这是导出链接约束下的落点调整，非契约签名改动；记第四十七批回执。下方「实现只在 `AnjiaoSim`」指**服务/组件接口实现体**（`IAnjiaoCharacterApi` → `UAnjiaoCharacterComponent`、`UAnjiaoPressureTickService`），纯函数集 `AnjiaoAttributeRules` 不在此列。

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1/D-7）。
- **数值归角色组件、节拍归 World 服务**：若把 `RUN-CHR-*` 提升成 WorldSubsystem 的字段，多角色（队伍/随从，**归后续批次**——B10 复核：战斗环与成长面**不含**队伍系统，原写"B10"是错位指针）会立刻出现第二份压力账本；本模块因此按"每角色一份"的形态建档。
- 判定：本模块内 `SpawnActor` 调用点 = 0（角色 Actor 由 **B15**／`SEQ-CHAR-CREATE` 生成，本模块只挂组件；B10 改派，`ADR-S-0016` D-3 推论二）。
- 判定：本模块**不实现**任何叠加规则与骰子（第 1 节禁止清单），故 `AnjiaoSim` 里 `FRand`/`FMath::RandRange` 的命中点归 `MOD-CHT` 一家（↑ `INV-01`）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-CHR-ATTRIBUTES`（基础值、可分配点数、修改器列表） | `MOD-CHR`（唯一，`API-CHR-003`/`004`） | 本模块 `API-CHR-001`/`005`；他模块只能经 `API-*` | **Y**（B7 汇总，B16 落表） | `[契约已定]` |
| `RUN-CHR-PRESSURES`（三压力当前值、定点余数、池贡献项、周期 next-due、当期封顶已用量与所属日序） | `MOD-CHR`（唯一：写入口 `008`/`009`/`010`/`011`/`DAILY` + `JOB-PRESSURE-TICK`） | 本模块 `API-CHR-006`/`007`/`013`；他模块只能经 `API-*` 或订阅 `EVT-CHR-001` | **Y** | `[契约已定]`（余数宽度与 `RoundingMode` ✅已解除〔`ADR-0028`〕`OPEN-0223`） |
| 档位／效果位／调整值／负重上限／理智净变化 | **无人写**（每次查 `DT_PressureCfg` + 当前值算出） | 同上 | **N**（`ADR-S-0009` D-2/D-7：能重算的量不落盘） | `[契约已定]` |
| `RUN-CHR-PRESSURES.RegenAccumulators`（定点分子/分母） | `JOB-PRESSURE-TICK` | 内部进位 | **Y**（不存则读档后恢复节奏漂移） | ⛔ 口径待 `OPEN-0223` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 的自检）：上表每行"谁写"只有一个模块；本模块对外**只读**，写入口全部要求 `CauseId`/`SourceId` 以便面板解释与审计。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| `JOB-PRESSURE-TICK` | World 级周期登记；每项周期规则按 next-due 批量补算（`n = floor((SimSeconds − LastApplied)/Period)`） | T2 1Hz（`ADR-S-0004`） | ≤ 3 ms，超预算按 `ADR-S-0004` D-1 分摊 |

- `API-CHR-DAILY` **不是** `JOB-*`：它是 `SEQ-DAILY-TICK`（`50-SEQ/53`）的 S4 步，由 `JOB-DAILY-TICK` 调用（`ADR-S-0009` D-1 明确"日推进与补算共用同一入口"，两条路径不得各算一遍）。
- 档位与预算的定义处是 `ADR-S-0004`，登记处是 `ARC-TICK`（`10-ARCH/13`）第 3.2 节，**本卡不重抄**其表。
- 本模块**不得**新增第二个 `JOB-*`：新增周期项只能往 `JOB-PRESSURE-TICK` 的 next-due 表里加一行，或投递到 `MOD-WRL` 的统一到期队列（`ARC-TICK` D-4）。

## 7. 接缝与状态机 / 时序落点

- **状态机**：`SM-HUNGER` / `SM-VIGOR` / `SM-SANITY`（`40-STATE/41-primary-pressures.md`）——三机都是**派生档位机**，态不落盘，迁移表只定义沿。
- **时序**：`SEQ-DAILY-TICK` S4（`50-SEQ/53`）；`EVT-CHR-002` 的发布点在 `API-WRL-008` 返回之后（快进结果已知）。
- **架构**：`ARC-TICK`（`10-ARCH/13`）第 3.2 节登记 `JOB-PRESSURE-TICK`；`ARC-OWNERSHIP` D-2/D-5；`ARC-TOPOLOGY` D-4。
- **口径决策**：`ADR-S-0009`（D-1 节拍 / D-2 派生 / D-3 池 / D-4 求值外包 / D-5 定点 / D-6 表集中 / D-7 存档面）、`ADR-S-0008`（时钟与绝对截止时刻形态）。
- **下游指针**：叠加求值与伤害 → `MOD-CHT`（B4）；存档字段与迁移 → `MOD-SAV`（B7）；`DT_PressureCfg` 数据落地 → B6；压力条与图标 → `MOD-UI`（B14）。
- **创建与成长**：`SEQ-CHAR-CREATE`（**B15 已交**，`50-SEQ/52`）、`MOD-CLS` 成长节点（**B10 已交**，`20-MODULE/25`）——升级加可分配点走 **`API-CHR-014`**（B10 在 `30-CONTRACT/32` 补的请求入口，writer 仍是本模块，`ADR-S-0016` D-4）；玩家分配走 `API-CHR-003`（经 `EVT-UI-008` 意图，B15）。本模块不定义创建流程。
- **休息链（B15 已交）**：`SEQ-REST`（`50-SEQ/57`）——本模块是**休息入口与 `EVT-CHR-002` 发布点**：经 `API-WRL-008` 快进（短休/长休跨夜）、睡眠期代谢 ×0.5 在补算内应用、生命骰经 `API-CHR-016`（短休消耗/长休回满）；长休完成后按序直调 `API-CLS-011(LONG)` 与 `API-MGC-005` 长休批量，**增益/专注清空沿用 `MOD-MGC` 对 `EVT-CHR-002` 的既有订阅**（不直调，`ADR-S-0022` D-3）。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B3 |
|---|---|---|---|
| 体力恢复式 `1 + (体质调整值 ÷ 5)` 的取整口径 `[待定]` | `OPEN-0223`（`[待系统设计 · 需求层补定义体]`，本批按 L4 新立） | 口径进 `DT_PressureCfg.RoundingMode` 列；`TYP-ROUNDING-MODE` 只给三种备选形状不择一；**缺值即启动断言并报号**（`GWT-ATTR-08`） | 卡 `API-CHR-009` 的恢复侧实装与 `RegenAccumulators` 字段宽度；不阻塞其余 13 条 |
| 理智四池未立项（`INT-SANITY-POOL` `[待立项]`） | 归 `OPEN-0050` / `OPEN-0058`（需求层已 ⏳，非本层新立） | 只定容器与入口（`API-CHR-010`/`011` + `TYP-SANITY-CONTRIBUTION`）；**逐条贡献值与封顶数值留 `⛔`**，不猜 | 卡池内数值实装；形状与沿检测可交实现 |
| 负重体积轨（`INT-SLOT`/`INT-STACK` `[待立项]`） | `OPEN-0133`（归 B5/需求层，非本模块裁决） | `API-CHR-005` 的 `VolumeTrack` 恒为 `NOT_IMPLEMENTED`（**不是 0**）；不准补第二轨字段 | 不阻塞 B3 |
| 低理智刷怪的概率／种类 | 需求层 `[待定]`，归 B9/B13 | `API-CHR-007` 只出"该不该触发"的位 | 不阻塞 B3 |

> `OPEN-0223` 的登记与证据在需求库 `52-OPEN` Q 组（第十七批 · 2026-11-10，提出方＝系统设计层），本库镜像在 `95-DECISION/97-OPEN-S.md`。**本层不代用户裁决、不代需求层立项**（L4）。

## 9. 可运行验收

- **GWT-CHR-01**（B3 判据①，纯函数全覆盖）：`API-CHR-002` 与 `API-CHR-012` 的每条分支可在**不构造 Actor** 的前提下被单测覆盖；`GWT-ATTR-01` 的边界用例由需求层调整值表逐行生成。
- **GWT-CHR-02**（唯一 writer）：Given 全工程代码，When 扫描 `RUN-CHR-ATTRIBUTES` / `RUN-CHR-PRESSURES` 的赋值点，Then 全部命中本模块的写入口（`API-CHR-003`/`004`/`008`/`009`/`010`/`011`/`DAILY`）与 `JOB-PRESSURE-TICK`，**他模块直改 = 0 处**。
- **GWT-CHR-03**（闸门唯一出口）：Given 全工程，When grep ①对压力阈值的比较分支 ②`RUN-CHR-*` 里名为 `Band|Effects|AcTotal` 的字段，Then 命中 = 0；所有"能不能施法／能不能开工／是否劣势"的判定都读 `API-CHR-007`（`GWT-ATTR-09` 的模块级实例）。
- **GWT-CHR-04**（沿事件不刷屏）：Given 一次快进若干游戏日，When 期间同一压力反复跨档，Then `EVT-CHR-001` 对每个**最终档变化**恰发一次；订阅方无轮询（`30-CONTRACT/32` 第 3 节发布纪律①③）。
- **GWT-CHR-05**（节拍可重放）：Given 同一存档读两次，When 各自推进到同一 `SimSeconds`，Then 三压力当前值、池列表、next-due 集合逐项相等（`ARC-TICK` I-5 / `ADR-S-0009` D-1）。
- **GWT-CHR-06**（跨模块不越界）：Given 体力归零且饥饿归零，When 分别触发建造与攻击，Then 建造阻断只体现为 `API-CHR-007` 的位、扣 HP 只出现在 `API-CHT-DAMAGE` 的调用记录里，本模块自身无任何伤害或骰子计算（第 1 节禁止清单 + ↑ `INV-02`）。
- **GWT-CHR-07**（接缝不猜值）：Given `DT_PressureCfg` 的 `RoundingMode` 与池数值为空，When 启动 `SEQ-BOOT`，Then 断言失败并分别报出 `OPEN-0223` 与 `INT-SANITY-POOL`；**禁止**按任一种取整或默认贡献值继续跑（L3）。
