# 契约组：容器·堆叠·穿戴·耐久·到期契约组

<!--HEAD id="CG-ITEM" kind="contract" status="契约已定" max_lines="210"
  upstream="INT-WEIGHT-CAP INT-STACK INT-SLOT INT-INVENTORY INT-DURA-MODEL INT-QUALITY-TIER INT-RARITY-LADDER INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT INT-PROJECTILE INT-AC INT-ATTR-MOD FORM-STACK-01 INV-02 INV-07 可运行必需"
  req_src="需/40-INTERFACE.md 第四节 需/20-SYSTEM/24-equip-item.md 第 1 节 第 2.6 节 第 3 节 第 5 节 第 7 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-ITEM-001 API-ITEM-002 API-ITEM-003 API-ITEM-004 API-ITEM-005 API-ITEM-006 API-ITEM-007 API-ITEM-008 API-ITEM-009 API-ITEM-010 API-ITEM-011 API-ITEM-012 API-ITEM-013 API-ITEM-014 API-ITEM-015 API-ITEM-016 API-ITEM-017 API-ITEM-018 API-ITEM-019 API-ITEM-020 EVT-ITEM-001 EVT-ITEM-002 EVT-ITEM-003 EVT-ITEM-004 EVT-ITEM-005"
  consumes="MOD-ITEM"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 60-DATA-MODEL/66-structs-container.md 60-DATA-MODEL/61-enums.md 40-STATE/42-encumbrance.md 40-STATE/47-equip-dura.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md"
  blocks="OPEN-0010 OPEN-0026 OPEN-0066 OPEN-0133"
-->

> 本文件的定义体是 `API-ITEM-*` / `EVT-ITEM-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。
> 状态：`[契约已定]`（2026-11-10 · B5）。口径依据（重量轨唯一、派生档不落盘、耐久两层解耦、到期队列复用、贡献项外包求值、单调实例号）在 `ADR-S-0011`，字段名在 `66-structs-container`，枚举成员在 `61-enums` 第 2.5 节，本文件不重抄。
> ⚠ **准入范围**：本组**没有整条不准入实装的契约条**；两处接缝按 L7 收窄到"一条原因路径"与"一组空表行"——① ✅已解除〔`ADR-0028`〕`OPEN-0230` 使 `API-ITEM-011` 的 **`TOOL_USE` 一条原因路径**停在 `[设计中]`（`ToolUseCount` 字段照旧落盘、百分比轴与其余十条原因照常可交实装）；② ✅已解除〔`ADR-0028`〕`OPEN-0229` 卡的是**本组之外**的结算侧（CW／WP 无接口条目、失温判定与后果无 owner）⇒ `API-ITEM-010` 只出**只读合计**，`DT_ItemCfg` 的 `CW-*`／`WP-*` 两组行留空、缺行即 `SEQ-BOOT` 断言报号，**本组不实现任何失温档判定**。另有 ✅已解除〔`ADR-0028`〕`OPEN-0226`（装备逐件抗性档位值归 B8）、⛔`OPEN-0026`（投射物上限与回收率）、⛔`OPEN-0066`（堆叠键是否含品质段）、⛔`OPEN-0133`（体积轨**零字段**）、⛔`OPEN-0010`（"格"字三义消歧）。缺口关闭后**只填表**，签名与调用方一字不动。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-WEIGHT-CAP` | `[已定 · 派生数值待定]` | `API-ITEM-005` + `SM-ENCUMBRANCE` | **上限侧在 `API-CHR-005`（B3 已交）、占用与档侧归本组**，两侧不得各算一遍（`ADR-S-0011` D-1，判据 `GWT-ITEM-01`） |
| `INT-STACK` | `[待立项 · 首版不实装]` | `API-ITEM-004` + `TYP-STACK-KEY` | 键 = `(RowId, Quality, DuraState)`；⛔`OPEN-0066` 关闭只改 `STACK-KEY-*` 的 FLAG 行 |
| `INT-SLOT` | `[待立项 · 首版不实装]` | `API-ITEM-006`/`007`/`008` + `TYP-SLOT` | 十三槽 + 结构性校验归本组；⛔`OPEN-0133` 体积轨**零字段**、⛔`OPEN-0010` 三义消歧 |
| `INT-INVENTORY` | `[待立项 · 首版不实装]` | `API-ITEM-001`~`003` + `RUN-INVENTORY` | 容器面只存"哪个容器装着哪些实例号"，无容积无重量结论 |
| `INT-DURA-MODEL` | `[已定]` | `API-ITEM-011`/`012`/`014`/`015` + `SM-EQUIP-DURA` | 装备侧与设施侧**彻底解耦**（↑ `需/24-equip-item 第 3.5 节`、↑ `ADR-0006`）；`SM-EQUIP-DURA` 自此独立成文（`40-STATE/47`） |
| `INT-QUALITY-TIER` / `INT-RARITY-LADDER` | `[已定]` | `TYP-QUALITY`（**落盘**）／`TYP-RARITY`（**表行常量、不落盘**） | 定价归 B12；本组只引用，且 ↑ `需/24-equip-item 第 1.7 节`「稀有度不决定数值」 |
| `INT-SPOILAGE-MODEL` | `[已定]` | `API-ITEM-018` + `RUN-SPOILAGE` | **复用 B2 的 `RUN-EXPIRY-QUEUE`**、本组零新 `JOB-*`；ITEM 持数据、FOOD／ECO 结算、BLD 给减缓倍率 |
| `INT-SC-TRAILEFFECT` | `[已定]`（`OPEN-0175` ✅ 生态口径：鞣制后 SC 归 0） | `API-ITEM-009` | 索敌结算归 B9 `API-ECO-TRAIL`；本组只出全身合计读数与逐槽明细 |
| `INT-PROJECTILE` | `[已定 · 初值待校准]` | `API-ITEM-017` + `EVT-ITEM-005` | 消耗判定入口**唯一在本组**；⛔`OPEN-0026` 只填 `PROJ-CAP-*` 行；**回收产出结算归 B8** |
| `FORM-STACK-01` / `INT-AC` / `INT-ATTR-MOD` | `[已定]` | `API-ITEM-013` → `API-CHT-003` / `API-CHR-013` / `API-CHR-004` | 本组**只产出贡献项**，不求和、不比阈值（`ADR-S-0011` 备选 D 已否决"本模块自建求值"）；穿戴前置不足的后果 = 贡献项 + 标记位，数值走 `PREREQ-*` 行 |
| ⛔ **CW／WP 无接口条目、失温结算无 owner** | 跨五稿引用而 `40-INTERFACE` 无条目；↑ `需/24-equip-item 第 2.6 节` 却把 CW 列为**首版全量实装 + 验收口径第一条** | `API-ITEM-010`（**只出读数**）+ `DT_ItemCfg` 的 `CW-*`／`WP-*` 空列组 | `OPEN-0229`（本批按 L4 新立）；失温档判定与后果**一律不实现**，缺行即断言报号。**它是本批唯一使"首版验收无法闭合"的口子**——**owner 已指派 = B9 `MOD-ECO`**（用户 2026-11-11），结算侧交付件见 `04-BACKLOG` 第二章 B9 行第③件 |
| ⛔ **工具次数轴两处互指、"每 N 次"无值** | ↑ `需/24-equip-item 第 3.5 节` 引《建造》L3，而 `需/21-building` 反指"工具属装备耐久" | `API-ITEM-011` 的 **`TOOL_USE` 一条原因路径** + `ToolUseCount` 字段 | `OPEN-0230`（本批按 L4 新立）；该路径 `[设计中]` **不准入实装**，百分比轴不受影响 |
| ⛔ **装备逐件抗性档位值** | 需求层已定三渠道（装备／法术／职业能力）但未给逐件值 | `API-ITEM-013` 的 `Mitigations` 出口（渠道 `EQUIP`） | `OPEN-0226`（B4 已立）；档位值与两条平衡红线归 B8，本组只出注入通道 |

**通用约定**（本组共守，逐条不再重复）：
- 本组**零 `JOB-*`、全部同步**：调用返回即终态。定时类需求（腐坏／锈蚀／冻裂／久置／保养到期／涂层到期）一律投递 `MOD-WRL` 的统一到期队列（`ARC-TICK` D-4、`ADR-S-0011` D-5）；`JOB-SPOILAGE-TICK` 的号保持改派留痕、**不复活**。
- 重量用 `double`（全 kg 制，↑ `需/24-equip-item 第 1.5 节`）；耐久、AC、属性调整值、比率一律整型，倍率与比率型加值走**千分比定点**（同 `ADR-S-0010` D-4）。
- **档位边界、损耗量、系数、耗时一律 `↑` 需求层或走 `DT_ItemCfg`**：本组正文不出现任何具体点数与倍率（grep 到裸数字 = 违 L1，`GWT-ITEM-03`）。消费方禁止复算负重上限、禁止在 `API-ITEM-011` 之外改耐久、禁止自建叠加求值。

## 2. 定义体

### API-ITEM-001 / 002 / 003  `AcquireItem` ｜ `RemoveItem` ｜ `MoveItem`  [契约已定]
- 上游：↑ `INT-INVENTORY` · ↑ `需/11-world 第 6.2.1 节`（逐件存）· ↑ `需/24-equip-item 第 5.4 节`（丢弃是独立路径）
- 签名：`int64 AcquireItem(FName RowId, int32 Quantity, TYP-QUALITY Quality, FName ContainerRowId)` → 新实例号（可合并时返回既有实例号）；`int32 RemoveItem(int64 InstanceId, int32 Count, FName ReasonRowId)` → 实际移除数；`bool MoveItem(int64 InstanceId, FName FromContainer, FName ToContainer, int32 Count)`
- 前置条件：`RowId` 必须是内容表实存行；`Count ≥ 1`；**丢弃与损毁是两条不同路径**（损毁不删实例，↑ 第 3.3 节）
- 后置条件：`AcquireItem` 先按 `API-ITEM-004` 判可否并入既有实例（无品质无耐久类别才合并），否则发号新建；三条都只改 `RUN-ITEM-INSTANCE` 与 `RUN-INVENTORY`，**不触发任何负重结论**（档由 `API-ITEM-005` 现算、沿由 `SM-ENCUMBRANCE` 发）
- 幂等 / 副作用：非幂等；副作用 = 写两张表 + 发号器进位 + 必要时投／撤到期绑定（`API-ITEM-018`）
- 失败语义：`RowId` 缺行、容器行不存在、`Count` 越出该实例件数 → Development 断言，**禁止**静默截断或回退"默认背包"
- 调用方清单：`MOD-UI`（拾取／丢弃／整理）、`MOD-ECO`（采集与剥皮产出，B9）、`MOD-DUN`（掉落，B13）、`MOD-BLD`（生产与仓储进出，B8）、`MOD-FOOD`（进食消耗）、`SEQ-EXTRACT`（离场清理）
- ⛔ 缺口：容器**容积**与"每容器几格" ⛔`OPEN-0133`（首版零字段）；"格"字三义 ⛔`OPEN-0010`

### API-ITEM-004  `GetStackKey` ｜ `CanStackWith`  [契约已定]
- 上游：↑ `INT-STACK` · ↑ `需/11-world 第 6.2.1 节`
- 签名：`TYP-STACK-KEY GetStackKey(int64 InstanceId)`；`bool CanStackWith(int64 A, int64 B)`
- 前置条件：两实例均已存在；键的三段组成从 `STACK-KEY-*` 的 FLAG 行读入，**不在代码里硬编码**
- 后置条件：键 = `(RowId, Quality, DuraState)`；**有品质或耐久的类别逐件不合并**（合并即丢逐件信息）；无品质无耐久类别后两段恒为常量 ⇒ 实际按 `RowId` 合并计数
- 幂等 / 副作用：幂等，纯查询，无副作用（**键不落盘**，每次现算）
- 失败语义：FLAG 行缺失 → `SEQ-BOOT` 断言并报出 `OPEN-0066`；对不同 `RowId` 调用 `CanStackWith` 返回假即可，不断言
- 调用方清单：`API-ITEM-001`（入包合并）、`MOD-UI`（堆叠显示）、`MOD-BLD`（生产产出归并，B8）
- ⛔ 缺口：`OPEN-0066`（品质是否参与合并）——关闭后**只改 FLAG 行**；若裁"合并"，`Quantity` 语义随之变，须同批出迁移规则（`ADR-S-0011` 复判触发 2）

### API-ITEM-005  `GetEncumbranceReadout`  [契约已定]
- 上游：↑ `INT-WEIGHT-CAP` · ↑ `需/24-equip-item 第 1.5 节`
- 签名：`TYP-ENCUMBRANCE-READOUT GetEncumbranceReadout()`
- 前置条件：负重**上限**只经 `API-CHR-005` 取得；本函数**禁止**出现"力量 × 系数 + 扩容"的任何复算（`GWT-ITEM-01`）
- 后置条件：`CarriedKg` = 背包 + 穿戴 + 腰带挂载逐件重量求和（**损毁件仍计入**，↑ 第 3.3 节）；`Band` 由 `CarriedKg` 与 `Capacity` 查 `ENC-BAND-*` 行现算；`Capacity` 原样转交，不改字段
- 幂等 / 副作用：幂等，纯查询；**合计与档均不落盘**
- 失败语义：`ENC-BAND-*` 行缺失或档区间不连续 → `SEQ-BOOT` 断言报号，**禁止**回退"永远 `NORMAL`"
- 调用方清单：`SM-ENCUMBRANCE`（守卫）、`MOD-UI`（重量条）、`MOD-SAV`（读档不变式校验）、`JOB-PRESSURE-TICK`（超重扣体力的成立判定，经 `API-CHR-009`）
- ⛔ 缺口：体积轨 ⛔`OPEN-0133` ⇒ 档守卫首版只看重量一轨；关闭后守卫改"两轨任一超限"，**惩罚数值不另开一套**

### API-ITEM-006 / 007 / 008  `CanEquip` ｜ `Equip` ｜ `Unequip`  [契约已定]
- 上游：↑ `INT-SLOT` · ↑ `需/24-equip-item 第 1.1 节`（十三槽与共用规则）· 第 5.1 节（穿戴前置）· 第 5.2 节（换装耗时）
- 签名：`TYP-SLOT-CHECK CanEquip(TYP-SLOT Slot, int64 InstanceId)`；`TYP-SWAP-QUOTE Equip(TYP-SLOT Slot, int64 InstanceId)`；`TYP-SWAP-QUOTE Unequip(TYP-SLOT Slot)`
- 前置条件：**结构性校验**归本组（同槽不可叠穿、双手武器占两槽、双持需轻量、盾只进副手、远程独立、戒指双槽不可同件两副本）；耗时与"战斗内是否允许"从 `SWAP-*` 行读
- 后置条件：`Equip`／`Unequip` 只改 `RUN-EQUIPPED.SlotMap` 与被换下件的容器归属，并**同步注入／撤销**该件的贡献项（经 `API-ITEM-013` → `API-CHR-013`／`API-CHR-004`／`API-CHT-004`／`API-CHT-003`）；空槽 = 键缺席
- 幂等 / 副作用：`CanEquip` 幂等无副作用；`Equip`／`Unequip` 非幂等（写表 + 注入/撤销 + 发 `EVT-ITEM-003`）
- 失败语义：结构性校验不过 → 返回失败原因 ID，**不写表**；`SWAP-*` 行缺失 → 断言报号；穿戴前置不足**不阻止穿戴**，只产出贡献项 + 标记位（后果归 B10／B14）
- 调用方清单：`MOD-UI`（穿脱）、`MOD-CLS`（职业限定校验）、`SEQ-*`（B10 换装动作锁定）、`MOD-SAV`（读档校验：槽内实例号必须实存）
- ⛔ 缺口：动作锁定与输入门控归 B10；逐件抗性档位值 ✅已解除〔`ADR-0028`〕`OPEN-0226`（归 B8）

### API-ITEM-020  `QuoteSwap(Slot, InstanceId)`  [契约已定]（**B14 新增只读报价面**，兑现 B10「先报价后起锁」）
- 上游：↑ `INT-SLOT` · ↑ `需/24-equip-item 第 5.2 节`（换装耗时）· `ADR-S-0021` D-5
- 签名：`TYP-SWAP-QUOTE QuoteSwap(TYP-SLOT Slot, int64 InstanceId)`（复用 `TYP-SWAP-QUOTE`，`66` 第 2.7 节：`Slot`/`SecondsCost`/`bAllowedInCombat`/`UnmetPrereqIds`）
- 前置条件：只读；`InstanceId` 实存（`bUnequip` 场景由调用方传当前槽内件）；结构性校验同 `API-ITEM-006`
- 后置条件：现算换装耗时（查 `DT_ItemCfg.SWAP-*` 行）+「战斗内是否允许」位 + 未满足前置清单；**零写入、零注入、零发沿**（与写入口 `API-ITEM-007`/`008` 的报价输出同形，但本入口不改变任何状态）
- 幂等 / 副作用：幂等、纯查询、无副作用
- 失败语义：`SWAP-*` 行缺失 → 断言报号（`OPEN-0008`）；结构性校验不过 → 返回失败原因 ID（不写表）
- 调用方清单：`MOD-ITEM`（消费 `EVT-UI-005` 换装意图时**先报价**）→ 经 `API-INP-001` 起锁 → 锁内调 `API-ITEM-007`/`008` 执行（`30-CONTRACT/41`／`ADR-S-0021` D-5）；`MOD-UI`（装备栏悬停预览，只读）
- ⛔ 缺口：换装耗时行值 ⛔`OPEN-0008`；护甲饰品「非战斗才可换」分支消费 `API-INP-005`（完整判据已交，`ADR-S-0021` D-4）

### API-ITEM-009 / 010  `GetTrailReadout` ｜ `GetThermalReadout`  [契约已定]（010 的消费方自 B9 起 = `API-ECO-THERMAL`，**只交一半**；失温后果判定侧 ✅已解除〔`ADR-0028`〕`OPEN-0229`）
- 上游：↑ `INT-SC-TRAILEFFECT`（009）· ↑ `需/24-equip-item 第 2.2 节`／第 2.3 节（010，**需求层无对应 `INT-*` 条目**）
- 签名：`TYP-TRAIL-READOUT GetTrailReadout()`；`TYP-THERMAL-READOUT GetThermalReadout()`
- 前置条件：两者都是**只读合计**——逐件值取自内容表列（↑ `需/36a-armor` 的 CW／WP／SC 三列），本组不发明任何单件值
- 后置条件：只出合计与逐槽明细；**不判档、不比阈值、不产出任何后果**（009 的索敌结算归 B9、010 的失温结算归 **B9 `MOD-ECO`**＝✅已解除〔`ADR-0028`〕`OPEN-0229` 的 owner，用户 2026-11-11 指派）
- 幂等 / 副作用：幂等，纯查询，无副作用；**读数一律不落盘**
- 失败语义：`SC-*` 行缺失 → 断言报号；`CW-*`／`WP-*` 行缺失 → `SEQ-BOOT` 断言并报出 `OPEN-0229`，**禁止**按"需求档为 0"继续跑（那等于宣布永不失温）
- 调用方清单：009 → `MOD-ECO`（B9 `API-ECO-TRAIL`）、`MOD-UI`；010 → `MOD-ECO`（B9 `API-ECO-THERMAL`，**只交一半**：消费合计 + 环境需求档比较形状）、`MOD-UI`（显示合计）；**失温四档后果判定侧仍 ✅已解除〔`ADR-0028`〕`OPEN-0229`**（owner = B9 `MOD-ECO`，用户 2026-11-11 指派，需求层未裁后果）
- ⛔ 缺口：**`OPEN-0229`** —— CW／WP 跨五稿引用而 `40-INTERFACE` 无条目；**结算 owner 已指派 = B9 `MOD-ECO`**（用户 2026-11-11），但"环境需求档"的合成口径（群系 + 昼夜 + 天气）与**失温四档后果**需求层未裁 ⇒ 本批 `API-ECO-THERMAL` **只交一半**（消费 `API-ITEM-010` 合计 + 比较形状），后果侧 ⛔ 不实现；且 ↑ `需/24-equip-item 第 2.6 节` 把 CW 列为**首版全量实装 + 验收口径第一条** ⇒ 本号是唯一使首版验收无法闭合的口子。建议与 `OPEN-0228` 同批裁决（"扣 HP 走不走统一入口"是同一句话）

### API-ITEM-011 / 012  `ApplyWear(InstanceId, Cause, DamageType)` ｜ `GetDuraReadout(InstanceId)`  [契约已定] · **011 是全工程唯一耐久 writer**（`TOOL_USE` 一条原因路径 `[设计中]`，✅已解除〔`ADR-0028`〕`OPEN-0230`）
- 上游：↑ `INT-DURA-MODEL` · ↑ `需/24-equip-item 第 3.1 节`（分层耐久基准）· 第 3.2 节（损耗事件表）· 第 3.2.1 节（材质 × 伤害类型抗性）· 第 3.3 节（五档与"损毁不等于消失"）· ↑ `INV-02` 同型手法
- 签名：`TYP-DURA-READOUT ApplyWear(int64 InstanceId, TYP-WEAR-CAUSE Cause, TYP-DAMAGE-TYPE DamageType)`（`DamageType` 仅 `TYPED_HIT` 用，其余原因传哨兵）；`TYP-DURA-READOUT GetDuraReadout(int64 InstanceId)`
- 前置条件：**调用方只报原因、不报数值**——损耗量与材质抗性倍率一律由 011 按 `(材质档, DamageType)` 查 `WEAR-*` 行得出，伤害类型**复用 B4 的 `TYP-DAMAGE-TYPE`，不建第二套枚举**；012 允许查损毁件（它没被删）
- 后置条件：011 写 `CurrentDura`（钳在 `[0, 上限]`）、濒毁档损耗加倍由内部读 `WEAR-MULT-*` 行（**不由调用方传**）、跨档时发 `EVT-ITEM-001`（只发沿）、归零即 `BROKEN` 且**实例不删**（停止注入贡献项、仍占重量）；012 现算 `MaxDura`（= 类别基准 × 材质系数 × 品质系数 × 维修衰减，**上限不落盘**，实例只落 `RepairCount`）并查 `DURA-BAND-*` 行出 `Band`，`ToolUseCount` 原样交出作显示读数
- 幂等 / 副作用：011 非幂等（一次调用一次损耗；写实例 + 发沿事件 + 必要时投到期绑定）；012 幂等、纯查询、无副作用
- 失败语义：`Cause` 非成员、实例号不存在、`WEAR-*`／`DURA-BAND-*` 行缺失或档区间不连续 → Development 断言并报号；`Cause = TOOL_USE` 而 `TOOL-WEAR-*` 行缺失 → `SEQ-BOOT` 断言并报出 **`OPEN-0230`**，**不猜 N**；**禁止**回退"损耗为 0"或"永远 `GOOD`"；无耐久类别（消耗品／弹药／戒指护符／颈披风腰带，↑ 第 3.1 节）→ 012 返回"无耐久轴"标记，**不断言**
- 调用方清单：011 ← `MOD-CHT`（战斗侧六条原因：命中／暴击／被击／被暴击／类型命中／格挡成功）、`MOD-WRL`（`FALL` 坠落）、`JOB-EXPIRY-TICK` 回调（`WATER_EXPOSURE`／`COLD_EXPOSURE`／`UNMAINTAINED` 三条时间型，成立判定归 `MOD-ECO`／`MOD-WRL`）、`MOD-ITEM` 内部（`TOOL_USE`，⛔ 该路径 `[设计中]`）；012 ← `SM-EQUIP-DURA`（守卫）、`MOD-UI`（耐久条与档色、双轴分别显示）、`API-ITEM-014`（维修报价）、**`MOD-INP` 门控侧**（"损毁件不可攻击"的**准入**判定，B10；原写 `MOD-CHT` 由 B10 改派——`API-CHT-006` 整条 ✅已解除〔`ADR-0028`〕`OPEN-0224` 不准入实装，判定放那里会连带被卡，而准入侧 `API-INP-001` 照常可交，落点见 `30-CONTRACT/40` 与 `50-SEQ/54` 的 A1）
- ⛔ 缺口：`OPEN-0230`（次数轴的规则与 N 值；关闭前 012 的 `ToolUseCount` 只作显示、不参与任何判定）；`WATER_EXPOSURE`／`COLD_EXPOSURE` 的**环境成立判定**依赖 ✅已解除〔`ADR-0028`〕`OPEN-0229`（本模块不判环境）

### API-ITEM-013  `GetEquipmentContributions(InstanceId)`  [契约已定]
- 上游：↑ `FORM-STACK-01` · ↑ `INT-AC` · ↑ `INT-ATTR-MOD` · ↑ `需/24-equip-item 第 1.3 节`（品质词条数）· 第 5.1 节（前置不足后果）
- 签名：`TYP-EQUIP-CONTRIBUTIONS GetEquipmentContributions(int64 InstanceId)`
- 前置条件：**本函数只求值单件、不求全身和**；来源行的数值由内容表给出（B6 落地）
- 后置条件：产出四类出口——AC 来源项（→ `API-CHR-013`）、属性修改器（→ `API-CHR-004`）、抗性注入条目（渠道 `EQUIP` → `API-CHT-004`）、移速比率贡献（→ `API-CHT-003`）；**损毁件返回空集**（`ADR-S-0011` D-4）；穿戴前置不足的后果以额外贡献项 + 标记位表达
- 幂等 / 副作用：幂等，纯函数；**注入动作不在本函数内**（由 `Equip`／`Unequip` 调它之后再投，避免"查询改状态"）
- 失败语义：来源行缺失 → 断言报号；**禁止**在本函数内做"池内取最高"或任何合算
- 调用方清单：`API-ITEM-007`/`008`（穿脱时注入／撤销）、`MOD-CHR`（读档后重建注入集合）、`MOD-UI`（单件明细）
- ⛔ 缺口：逐件抗性档位值 ✅已解除〔`ADR-0028`〕`OPEN-0226`（归 B8）；增益位三槽的内容 ⛔ 归 B11 `RUN-BUFF-SLOTS`，本组不预留节点

### API-ITEM-014  `QuoteRepair(InstanceId)`  [契约已定]
- 上游：↑ `需/24-equip-item 第 3.4.1 节` `[已定]`（材料／时间／体力三系数、每若干次维修上限递减、M4 需同种奇物、第 6 次起材料加价）
- 签名：`TYP-REPAIR-QUOTE QuoteRepair(int64 InstanceId)`
- 前置条件：系数一律从 `REPAIR-*` 行读；**执行侧不在本组**（锻打台／缝纫架、工时、驱动、体力扣除的节拍归 B8）
- 后置条件：**纯函数**——同实例同状态必得同报价；`PostRepairMaxDura` 反映维修衰减（由 `RepairCount` 查表）；已到永久上限档时如实回报"上限不再恢复"
- 幂等 / 副作用：幂等，无副作用（**不改 `RepairCount`**——那由 B8 执行成功后回写）
- 失败语义：`REPAIR-*` 行缺失、实例无耐久轴 → 断言报号；**禁止**在本函数扣任何资源
- 调用方清单：`MOD-UI`（维修报价面板）、`MOD-BLD`（B8 执行前的可行性与成本核算）
- ⛔ 缺口：-（需求层 `[已定]`；本组只出求值，两侧不各写一份公式）

### API-ITEM-015 / 016  `ApplyMaintenance` ｜ `ApplyConsumable`  [契约已定]
- 上游：↑ `需/24-equip-item 第 3.4.2 节`（保养四动作）· 第 7.1 节（五类消耗品）· 第 7.2 节（增益位三独立槽）
- 签名：`bool ApplyMaintenance(int64 InstanceId, TYP-MAINT-ACTION Action)`；`bool ApplyConsumable(int64 InstanceId, TYP-CONSUMABLE-KIND Kind)`
- 前置条件：保养**不改耐久上限**（上限衰减只由维修次数触发）；消耗品的生效方式 ∈ `DRINK`／`APPLY_WEAPON`／`APPLY_EQUIP`／`THROW`（与物品大类**正交**）
- 后置条件：保养写 `MaintNextDueSimSeconds` 并投到期绑定；`APPLY_WEAPON`／`APPLY_EQUIP` 写 `CoatingNextDueSimSeconds`；`DRINK`／增益效果**一律以贡献项交出**（→ `API-CHR-004`／`API-CHR-010`／`API-CHT-003`／`API-CHT-004`），本组**不持有增益位**；`THROW` 转 `API-ITEM-017`
- 幂等 / 副作用：非幂等（消耗件数 + 写到期时刻）；副作用 = 写实例 + 投队列 + 发 `EVT-ITEM-004`（到期时）
- 失败语义：`MAINT-*` 行缺失 → 断言报号；对无耐久轴物品调保养 → 返回假并记警告；⛔"磨料延长间隔"的作用轴未定（`OPEN-0230`）→ 缺行即断言，**不自择**
- 调用方清单：`MOD-UI`、`MOD-FOOD`（饮食侧的进食归 FOOD，本组只管"这件被用掉了"）、`MOD-BLD`（B8 保养设施）、`MOD-CLS`（职业能力触发的保养）
- ⛔ 缺口：增益位三槽字段面归 B11；`OPEN-0230` 的磨料作用轴

### API-ITEM-017  `SpendProjectile(InstanceId)`  [契约已定]
- 上游：↑ `INT-PROJECTILE`（每次远程攻击消耗一支）· ↑ `需/24-equip-item 第 3.1 节`（弹药无耐久、可回收）
- 签名：`TYP-PROJECTILE-SPENT SpendProjectile(int64 InstanceId)`
- 前置条件：叠加上限与回收率从 `PROJ-CAP-*` 行读；**消耗判定入口唯一在本组**（远程攻击不得自己减件数）
- 后置条件：件数减一并发 `EVT-ITEM-005`；件数归零即该实例移除（弹药无耐久轴 ⇒ 与"损毁不删实例"不冲突）
- 幂等 / 副作用：非幂等；副作用 = 写实例 + 发事件
- 失败语义：`PROJ-CAP-*` 行缺失 → `SEQ-BOOT` 断言并报出 `OPEN-0026`；对非弹药类别调用 → 断言
- 调用方清单：`SEQ-ATTACK`（B10 远程攻击）、`MOD-UI`（弹药计数）
- ⛔ 缺口：`OPEN-0026`（**仅叠加上限**；B8 复核收窄——回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，不在本号）；**回收的产出结算归 B8 的 `API-BLD-017`**，本组只给"消耗一次判定 + 库存读数"

### API-ITEM-018  `BindExpiry` ｜ `UnbindExpiry`  [契约已定]
- 上游：↑ `INT-SPOILAGE-MODEL` · ↑ `ARC-TICK` D-4（统一到期队列）· `ADR-S-0011` D-5
- 签名：`void BindExpiry(int64 InstanceId, TYP-WEAR-CAUSE CauseOnExpire, FName SlowdownSourceRowId)`；`int32 UnbindExpiry(int64 InstanceId)` → 撤销条数
- 前置条件：截止时刻经 `API-WRL-007` 换算为**绝对模拟秒**（不存剩余量）；减缓倍率**只传来源行 ID、不传倍率值**（值归 B8）
- 后置条件：写 `RUN-SPOILAGE` 一条绑定 + 向 `MOD-WRL` 的 `RUN-EXPIRY-QUEUE` 投一项（`Category = SPOILAGE`）；同实例再投即取代；到期回调按 `Settler` 分派（食材 → `MOD-FOOD`、尸体 → `MOD-ECO`、装备时间型 → 本组 `API-ITEM-011`）
- 幂等 / 副作用：绑定幂等（覆盖）、撤销幂等（不存在返回 0）；副作用 = 写两张表
- 失败语义：`RowId` 无腐坏行 → **不投**并记信息（生皮会坏、鞣革不坏 = 表行差异，不是代码分支）；队列投递失败 → 断言（不得静默丢到期）
- 调用方清单：`API-ITEM-001`/`002`（入包／出包时同步投撤）、`MOD-BLD`（B8 仓储减缓倍率变更时重绑）、`MOD-ECO`（B9 尸体阶段）、`MOD-FOOD`（食材三层）
- ⛔ 缺口：减缓倍率的值归 B8；**环境成立判定**（是否涉水／是否极寒）归 `MOD-ECO`／`MOD-WRL`，且 ✅已解除〔`ADR-0028`〕`OPEN-0229` 使"极寒且 CW 不足"这一条件首版无法判定

### API-ITEM-019  `SavePreset` ｜ `GetPresetGap`  [契约已定]
- 上游：↑ `需/24-equip-item 第 5.3 节`（三套快速装束）
- 签名：`void SavePreset(int32 Index, FName Name, TMap<TYP-SLOT, FName> SlotRows)`；`TYP-PRESET-GAP GetPresetGap(int32 Index)`
- 前置条件：预设存**内容行 ID 而非实例号**（换一件同型武器不该让整套失效）；`Index` ∈ 三套
- 后置条件：`GetPresetGap` 只回报"哪些槽缺件／背包里有几件可用"，**不自动换装**（↑ 第 5.3 节"只提示"）；套用耗时 = 逐槽 `SWAP-*` 行累加
- 幂等 / 副作用：`SavePreset` 非幂等（写 `RUN-ITEM-PRESET`，**落盘**——它是玩家输入不是派生量）；`GetPresetGap` 幂等无副作用
- 失败语义：`Index` 越界 → 断言；`SlotRows` 含非法槽或空行 ID → 断言
- 调用方清单：`MOD-UI`（预设面板与缺口高亮）
- ⛔ 缺口：套用的动作锁定归 B10

## 3. 本组事件（`EVT-ITEM-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-ITEM-001` `OnDuraBandChanged` | `TYP-DURA-BAND-CHANGED`（实例号 + 行 ID + 前后档 + 绝对时刻） | `MOD-ITEM`（`API-ITEM-011` 的跨档沿，唯一发布点） | `MOD-UI`（档色与警告）、`MOD-CHT`（损毁件不可攻击）、`MOD-SAV`（诊断导出，不存载荷） |
| `EVT-ITEM-002` `OnEncumbranceBandChanged` | `TYP-ENCUMBRANCE-BAND-CHANGED`（前后档 + 当前负重 + 绝对时刻） | `MOD-ITEM`（`SM-ENCUMBRANCE` 的跨档沿） | `MOD-CHR`（超重扣体力经 `API-CHR-009`）、`MOD-CHT`（移速比率池）、`MOD-UI` |
| `EVT-ITEM-003` `OnEquipChanged` | `TYP-EQUIP-CHANGED`（槽 + 新旧实例号 + 行 ID + 绝对时刻） | `MOD-ITEM`（`API-ITEM-007`/`008`） | `MOD-CHR`（重建属性与 AC 来源）、`MOD-CHT`（重注入抗性集合）、`MOD-UI` |
| `EVT-ITEM-004` `OnItemExpired` | `TYP-ITEM-EXPIRED`（实例号 + 行 ID + 原因 + 结算方 + 绝对时刻） | `MOD-ITEM`（`JOB-EXPIRY-TICK` 回调分派后） | `MOD-UI`（到期提示）、`MOD-SAV`（诊断导出，不存载荷）。**结算方（`MOD-FOOD`/`MOD-ECO`/`MOD-ITEM`）经 `JOB-EXPIRY-TICK` 直接 `Settler` 回调结算、不订阅本事件**（避免双路径，`GWT-FOOD-06`/`GWT-ECO-03`；原列 `MOD-FOOD`/`MOD-ECO` 为订阅方属 B5 陈旧表述，B9 校正） |
| `EVT-ITEM-005` `OnProjectileSpent` | `TYP-PROJECTILE-SPENT`（实例号 + 行 ID + 余量 + 绝对时刻） | `MOD-ITEM`（`API-ITEM-017`） | `MOD-UI`（弹药计数）、`MOD-BLD`（B8 回收产出）、`MOD-ECO`（声响与惊动，B9） |

**发布纪律**：① **只发跨档沿，不发每次扣耐久、不发每帧负重**；订阅方禁止轮询 `CurrentDura` 或 `CarriedKg` 自己做沿检测（同 `ADR-S-0009` D-2 手法）。② 载荷只带**身份 + 数值 + 绝对时刻**，不带"该怎么反应"——超重之后扣多少体力归 `JOB-PRESSURE-TICK`（B3）、损毁之后能不能攻击归 B10。③ 快进期间跨多个档 → **只发最终档的一条沿**（与 `EVT-CHR-001` 同口径）；但到期项**逐项各发一条** `EVT-ITEM-004`（腐坏是玩家要逐件看见的事实）。④ 事件载荷**一律不落盘**（`66-structs-container` 第 2.6 节）。

## 8. 可验收断言（GWT-ITEM-*，交实装转自动化测试）

- **GWT-ITEM-01**（上限不复算，`ADR-S-0011` D-1）：Given 全工程，When grep `MOD-ITEM` 内对负重上限的表达式（力量系数、腰带／背包扩容、增益四项）与 `WeightLimitKg|AbsoluteStopKg` 的赋值点，Then 命中 = 0；上限只经 `API-CHR-005` 的返回值转交。
- **GWT-ITEM-02**（耐久唯一 writer，↑ `INV-02` 同型）：Given 全工程，When grep 对 `CurrentDura` 与 `ToolUseCount` 的赋值点，Then 全部命中 `API-ITEM-011`；不存在第二条改耐久的路径（含 `MOD-UI`、`MOD-BLD` 维修执行侧——它只能回写 `RepairCount`）。
- **GWT-ITEM-03**（派生量不落盘 + 无裸数值）：Given 全工程，When grep ① `RUN-ITEM-*`／`RUN-INVENTORY`／`RUN-EQUIPPED` 中名为 `DuraBand|EncBand|MaxDura|WeightTotal|CarriedKg|CwTotal|WpTotal|ScTotal|StackKey|Volume*` 的字段 ②本组正文与模块卡里的重量／耐久／倍率裸字面量，Then 两处命中均 = 0。
- **GWT-ITEM-04**（零新 `JOB-*`，`ADR-S-0011` D-5）：Given `MOD-ITEM`，When grep `JOB-` 与任何 `FTimerHandle|SetTimer|Tick(` 驱动的周期结算，Then 命中 = 0；腐坏／锈蚀／冻裂／久置／保养／涂层六类到期**全部**能在 `RUN-EXPIRY-QUEUE` 里找到对应项。
- **GWT-ITEM-05**（叠加外包）：Given 全身装备的 AC／属性／抗性／移速四条，When 求合算，Then 实现"池内取最高"的代码位置仍 = 1 处（`API-CHT-003`）；`MOD-ITEM` 内无任何求和与阈值比较。
- **GWT-ITEM-06**（实例号确定性）：Given 一局存档，When 读档 → 再存 → 再读档，Then `InstanceId` 集合与 `NextInstanceId` 逐项不回退、不撞号；When 打乱 `RUN-INVENTORY.Slots` 与各 `InstanceIds` 的列表顺序后重跑任一结算，Then 结果逐项相等（一切判定按实例号升序）。
- **GWT-ITEM-07**（接缝不猜值）：Given `DT_ItemCfg` 的 `CW-*`／`WP-*`／`TOOL-WEAR-*`／`MITIG-*` 四组为空列，When 启动 `SEQ-BOOT` 并分别触发 ①一次失温判定 ②一次 `TOOL_USE` 损耗 ③一次装备抗性注入 ④一次投射物叠加，Then 四处分别断言失败并报出 `OPEN-0229`／`OPEN-0230`／`OPEN-0226`／`OPEN-0026`；**不得**按任何默认值继续跑（L3）。
- **GWT-ITEM-08**（损毁 ≠ 消失，↑ `需/24-equip-item 第 3.3 节`）：Given 一件武器耐久归零，When 读 `RUN-ITEM-INSTANCE` 与 `API-ITEM-005`，Then 该实例**仍在表内**、仍计入 `CarriedKg`、`API-ITEM-013` 返回空集、`API-ITEM-014` 仍可报价；When 丢弃它，Then 走的是 `API-ITEM-002`（两条路径不混用）。
- **GWT-ITEM-09**（三轨等价）：Given 同一起点，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的负重档、耐久档、到期项结算次数逐项相等；快进跨越 N 个到期时刻 → 到期项恰结算 N 次（不多不少）。
- **GWT-ITEM-10**（体积轨零字段）：Given 全工程，When grep `RUN-*` 与本组载荷中的容积／格数字段，Then 命中 = 0；`TYP-VOLUME-TRACK` 的取值恒为 `NOT_IMPLEMENTED`（⛔`OPEN-0133` 关闭前不得出现第二取值）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*`）；给未定项拍值（L3）——本组红线七条：**不得给 `OPEN-0229` 编失温判定或"环境需求档"的合成方**、**不得给 `OPEN-0230` 猜"每 N 次"或磨料的作用轴**、**不得给 `OPEN-0066` 自择堆叠键组成**、**不得给 `OPEN-0133` 加任何容积字段**、**不得给 `OPEN-0026` 填投射物上限与回收率**、**不得给 `OPEN-0226` 编装备逐件抗性档位表**（归 B8）、**不得给 `OPEN-0010` 把 `StackSlot`／`TYP-CELL-KEY`／容器容积三个名字互借**。
- 在 `API-ITEM-011` 之外改耐久；复算负重上限；在本模块求 AC／属性／抗性／移速的和或自实现"池内取最高"（↑ `FORM-STACK-01` 唯一实现是 `API-CHT-003`）。
- 新开 `JOB-*`，或为腐坏／锈蚀／冻裂／久置各开一个节拍（`ADR-S-0011` 备选 E 已否决）；把到期时刻存成"剩余量"而非绝对模拟秒。
- 用数组下标、`TObjectPtr` 或 `AActor*` 当实例身份；用 `FString` 传伤害类型、槽位或原因（grep 到即违例）；把 `Band`／`Readout`／事件载荷塞进任何 `RUN-*`。
- 把装备耐久与设施耐久共用组件、公式或状态机（↑ `需/24-equip-item 第 3.5 节`、↑ `ADR-0006`）；把 `BROKEN` 实现为删除实例。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/29` 第 4 节）；在本文件写换装动作锁定、输入门控、移速比率的应用点（归 B10）；写经济定价与交易（归 B12）；写维修的执行侧与弹药回收产出（归 B8）。
