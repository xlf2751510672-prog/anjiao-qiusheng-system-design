# 模块卡：背包/容器/装备/耐久权威 ｜ `MOD-ITEM`

<!--HEAD id="MOD-ITEM" kind="module" status="契约已定" max_lines="300"
  upstream="INT-WEIGHT-CAP INT-STACK INT-SLOT INT-INVENTORY INT-DURA-MODEL INT-QUALITY-TIER INT-RARITY-LADDER INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT INT-PROJECTILE INT-AC INT-ATTR-MOD FORM-STACK-01 INV-02 INV-07 可运行必需"
  req_src="需/20-SYSTEM/24-equip-item.md 第 1 节 第 2.6 节 第 3 节 第 5 节 第 7 节 需/40-INTERFACE.md 第四节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-ITEM-001 API-ITEM-002 API-ITEM-003 API-ITEM-004 API-ITEM-005 API-ITEM-006 API-ITEM-007 API-ITEM-008 API-ITEM-009 API-ITEM-010 API-ITEM-011 API-ITEM-012 API-ITEM-013 API-ITEM-014 API-ITEM-015 API-ITEM-016 API-ITEM-017 API-ITEM-018 API-ITEM-019 EVT-ITEM-001 EVT-ITEM-002 EVT-ITEM-003 EVT-ITEM-004 EVT-ITEM-005 TYP-SLOT TYP-ITEM-KIND TYP-QUALITY TYP-DURA-BAND TYP-ENCUMBRANCE-BAND TYP-WEAR-CAUSE TYP-STACK-KEY RUN-ITEM-INSTANCE RUN-INVENTORY RUN-EQUIPPED RUN-SPOILAGE RUN-ITEM-PRESET"
  consumes="API-CHR-004 API-CHR-005 API-CHR-009 API-CHR-013 API-CHT-003 API-CHT-004 API-CHT-005 API-WRL-001 API-WRL-007"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/34-container-item.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 60-DATA-MODEL/66-structs-container.md 60-DATA-MODEL/61-enums.md 40-STATE/42-encumbrance.md 40-STATE/47-equip-dura.md"
  blocks="OPEN-0010 OPEN-0026 OPEN-0066 OPEN-0133"
-->

> 一句话身份：**全工程唯一的"哪一件、在哪个容器、占多重、还剩多少耐久"四问的权威**——别的模块可以决定"该给什么加值、该扣多少耐久、该在哪一档惩罚"，只有本模块决定"实例的身份、堆叠的合并、耐久的当前值、重量的合计"。
> 状态：`[契约已定]`（2026-11-10 · B5）。⚠ 准入范围见第 8 节：**本模块没有整条不准入实装的契约条**；只有 `API-ITEM-011` 的 **`TOOL_USE` 一条原因路径**停在 `[设计中]`（`OPEN-0230`，字段照落盘、规则与 N 值不猜），另有 `OPEN-0229` 卡在**本组之外**（CW／WP 无接口条目、无结算 owner ⇒ `API-ITEM-010` 只出只读合计、`CW-*`／`WP-*` 行留空）。其余 19 条 `API-*` 与 5 条 `EVT-*` 可交 Windows 实现。
> 契约正文一律在 `30-CONTRACT/34`，本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0011`（D-1 重量轨唯一／D-2 堆叠键／D-3 耐久两层解耦／D-4 派生五档／D-5 到期队列复用／D-6 槽位分工／D-7 存储面与实例号／D-8 缺口分流），字段名在 `66-structs-container`，枚举成员在 `61-enums` 第 2.5 节。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **重量轨的占用侧唯一实现**：逐件读内容表重量列求和（背包 + 穿戴 + 腰带挂载），合计不落盘；上限只经 `API-CHR-005` **原样转交** —— ↑ `INT-WEIGHT-CAP`、`ADR-S-0011` D-1。
2. **堆叠键的唯一实现**（`(RowId, Quality, DuraState)` 三段；无品质无耐久的类别后两段恒为常量 ⇒ 实际按 `RowId` 合并计数）—— ↑ `INT-STACK`、D-2。
3. **十三槽的结构性校验与穿戴事实**（同槽不叠穿、双手占两槽、双持需轻量、盾只进副手、戒指双槽不可同件两副本），以及三套装束预设的落盘面 —— ↑ `INT-SLOT`、D-6。
4. **装备侧耐久当前值的唯一 writer**（`API-ITEM-011`）+ 五档派生 + 维修报价纯函数 —— ↑ `INT-DURA-MODEL`、D-3／D-4（与 `INV-02` 的"唯一管线"同型手法）。
5. **逐件实例的身份发号**（`int64` 单调递增、World 级、发号器落盘）与"容器 ↔ 实例号"的寻址表 —— ↑ `需/11-world 第 6.2.1 节`、D-7。
6. **四类时间型到期的绑定明细面**（腐坏／锈蚀／冻裂／久置），投递 `MOD-WRL` 统一到期队列，本模块零节拍 —— ↑ `INT-SPOILAGE-MODEL`、D-5。
7. **SC 痕迹合计读数与投射物消耗判定入口**（每次远程攻击消耗一支，判定唯一在此）—— ↑ `INT-SC-TRAILEFFECT`、↑ `INT-PROJECTILE`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 负重上限与绝对上限的**公式**（力量 × 系数 + 扩容） | `MOD-CHR`（B3，`API-CHR-005`） | 本模块出现上限复算，或对 `WeightLimitKg`／`AbsoluteStopKg` 赋值（`GWT-ITEM-01`） |
| "池内取最高／池间相加／比率连乘"的实现 | `MOD-CHT`（B4，`API-CHT-003` 全库唯一） | 本模块自己求和、自己比阈值、自己实现压制 |
| AC 合计、抗性倍率判定、HP 写入 | `MOD-CHT`（B4，`API-CHT-001`／`004`／`005`） | 本模块直写 `CurrentHp` 或算出第二个 AC |
| 设施侧两层损耗（L2 耗材税 + L3 状态衰减） | `MOD-BLD`（B8，`SM-FACILITY-STATE` 留在 `40-STATE/44`） | 两侧共用 HP 组件、共用公式或共用状态机（↑ `ADR-0006`、`OPEN-0096` ✅） |
| 食材三层腐坏与尸体四阶段的**结算后果** | `MOD-FOOD`（**B8**）／`MOD-ECO`（B9） | 本模块在到期回调里自己改可食性或阶段 |
| 仓储减缓倍率的**数值与作用轴**（冰窖／防腐地窖／烘干） | ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232`（B8 复核：两轴互斥 + 烘干架同轴两值；B8 已交 `API-BLD-015` 但**只出来源行 ID**） | 本模块给 `SlowdownSourceRowId` 配一个倍率值 |
| 装备逐件**抗性档位值** | ✅已解除〔`ADR-0028`〕`OPEN-0226`（B8 复核：本层不编来源表，`MITIG-*` 首版空集；装备注入路径待该号关闭后由内容批次落值） | 本模块编一张抗性档位表 |
| 失温档判定与后果、CW／WP 的**环境需求档** | ✅已解除〔`ADR-0028`〕`OPEN-0229` 未指派（预计 B9） | 本模块把 CW 合计与某档比较后发后果 |
| 移速比率的**应用点**、换装的动作锁定与输入门控 | **B10 已交门控半边**：`API-INP-001`／`003`（`30-CONTRACT/40`）。**移速比率的执行与合算应用点归 B14 角色移动组件**、**"先报价后起锁"的换装链归 B14**（`20-MODULE/33` 第 8.1 节第 8/9 行）；`IMMOBILE` 那条千分比 0 的贡献项**产出方仍是本模块／`SM-ENCUMBRANCE`**（`40-STATE/42`） | 本模块直接写移动组件或自己锁输入 |
| 维修的**执行**（锻打台／缝纫架、工时、驱动、体力节拍） | `MOD-BLD`（B8） | 本模块自己扣工时或为此起节拍 |
| 弹药**回收产出**的结算 | B8 弹药产业 | 本模块在 `API-ITEM-017` 里发回收物 |
| 品质／稀有度／材质档的**系数与权重数值** | 需求层内容稿 + B6 数据表 | 本模块出现档位系数常量或稀有度权重 |
| 经济定价 | B12 | 本模块出现金币列或价格字段 |
| 存档落盘与迁移、UI 呈现 | `MOD-SAV`（B7）／`MOD-UI`（B14） | 本模块写盘或直接操作控件 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-ITEM-001` | 取得物品：建实例、发号、入容器，返回实例号 | ↑ `INT-INVENTORY` | `30-CONTRACT/34` 第 2 节 |
| `API-ITEM-002` | 移除物品：按件数扣减，理由走行 ID | ↑ `INT-INVENTORY` | 同上 |
| `API-ITEM-003` | 容器间搬移（含腰带挂载位） | ↑ `INT-INVENTORY` | 同上 |
| `API-ITEM-004` | 堆叠键求值与"可否同堆"判定（全库唯一实现） | ↑ `INT-STACK` | 同上 |
| `API-ITEM-005` | 负重读数：占用合计 + 三档 + **上限原样转交** | ↑ `INT-WEIGHT-CAP` | 同上 |
| `API-ITEM-006` | 槽位结构校验（能不能进这个槽、占几个槽） | ↑ `INT-SLOT` | 同上 |
| `API-ITEM-007` | 穿戴：写 `RUN-EQUIPPED` 并出换装耗时读数 | ↑ `INT-SLOT` | 同上 |
| `API-ITEM-008` | 卸下：撤贡献项与注入，返回耗时读数 | ↑ `INT-SLOT` | 同上 |
| `API-ITEM-009` | SC 痕迹合计读数（供生态侧结算消费） | ↑ `INT-SC-TRAILEFFECT` | 同上 |
| `API-ITEM-010` | CW／WP 合计读数（**只读，首版无合法消费方**） | ✅已解除〔`ADR-0028`〕`OPEN-0229` | 同上 |
| `API-ITEM-011` | **耐久唯一 writer**：按原因扣耐久，返回档读数 | ↑ `INT-DURA-MODEL` | 同上（`TOOL_USE` 路径 ✅已解除〔`ADR-0028`〕`OPEN-0230`） |
| `API-ITEM-012` | 耐久读数：上限现算 + 五档查表（双轴分别给） | ↑ `INT-DURA-MODEL` | 同上 |
| `API-ITEM-013` | 单件贡献项产出（AC／属性／抗性／移速／CW／WP／SC） | ↑ `FORM-STACK-01` | 同上 |
| `API-ITEM-014` | 维修报价纯函数（不改 `RepairCount`） | ↑ `INT-DURA-MODEL` | 同上 |
| `API-ITEM-015` | 保养执行（改到期时刻，不改耐久上限） | ↑ `需/24-equip-item 第 3.4.2 节` | 同上 |
| `API-ITEM-016` | 消耗品使用判定（五类；效果一律以贡献项交出） | ↑ `INT-QUALITY-TIER` | 同上 |
| `API-ITEM-017` | 投射物消耗判定入口（唯一） | ↑ `INT-PROJECTILE` | 同上（上限值 ⛔`OPEN-0026`） |
| `API-ITEM-018` | 到期绑定／解绑（投递 `RUN-EXPIRY-QUEUE`） | ↑ `INT-SPOILAGE-MODEL` | 同上 |
| `API-ITEM-019` | 装束预设存取与缺口读数（只提示不自动换） | ↑ `需/24-equip-item 第 5.3 节` | 同上 |
| `EVT-ITEM-001` | 耐久跨档沿（只发沿，不发每次扣减） | ↑ `INT-DURA-MODEL` | `30-CONTRACT/34` 第 3 节 |
| `EVT-ITEM-002` | 负重跨档沿 | ↑ `INT-WEIGHT-CAP` | 同上 |
| `EVT-ITEM-003` | 穿戴变化（槽 + 实例号 + 绝对时刻） | ↑ `INT-SLOT` | 同上 |
| `EVT-ITEM-004` | 到期项触发（逐项各发一条，快进不合并） | ↑ `INT-SPOILAGE-MODEL` | 同上 |
| `EVT-ITEM-005` | 投射物消耗（含是否回收判定读数） | ↑ `INT-PROJECTILE` | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`API-CHR-005`（B3）**：负重上限与绝对上限的**唯一来源**。本模块把它原样放进 `TYP-ENCUMBRANCE-READOUT.Capacity`，**两侧都不求第二份和**（`GWT-ITEM-01`）。
- **`API-CHR-013`（B3）**：AC 来源项的投递口。损毁件（`BROKEN`）→ 该来源项**缺席**，与"值为 0"区分对待（B3 语义）；本模块不合计 AC。
- **`API-CHR-004`（B3）**：装备属性加值的投递口，来源标识 = 实例号；卸下即撤销。
- **`API-CHR-009`（B3）**：超重周期扣体力的合法调用方。**节拍归 `JOB-PRESSURE-TICK`**，本模块只置"超重扣体力标记位"供其读取，不自起周期。
- **`API-CHT-003`（B4）**：所有合算（移速比率、AC、属性、压制明细）经它完成；本模块只**产出贡献项**，`IMMOBILE` 也表达为"一条千分比为 0 的比率贡献项"，不是第二套输入闸门。
- **`API-CHT-004`（B4）**：抗性以 `EQUIP` 渠道注入／撤销；**逐件档位值 ✅已解除〔`ADR-0028`〕`OPEN-0226` 归 B8**，本批只打通渠道。
- **`API-CHT-005`（B4）**：绷带类治疗的调用方之一——`API-ITEM-016` 只判"能不能用、用掉几件"，HP 的变化只经此。
- **`API-WRL-001`（`SimSeconds`）**：到期时刻与沿事件载荷的绝对时刻唯一来源（`ADR-S-0008` D-1）。**禁止**读实时秒或帧计数。
- **`API-WRL-007`（`DeadlineOf`）**：把"日偏移 + 时"换算成绝对截止模拟秒，供 `API-ITEM-018` 投递 `RUN-EXPIRY-QUEUE`（队列宿主 `MOD-WRL`，`Category = SPOILAGE`）。
- **消费的 `EVT-*`**：本模块**不订阅任何事件**——它只被调用与被回调（`JOB-EXPIRY-TICK` 到期分派）。理由：一旦订阅就要自己判"何时该扣耐久"，而成立判定归 `MOD-ECO`／`MOD-WRL`（D-5）。
- **只读内容表**：`DT_ItemCfg`（本层自有技术配置：`ENC-*`／`WEAR-*`／`DURA-BAND-*`／`REPAIR-*`／`MAINT-*`／`STACK-*`／`PROJ-CAP-*`／`SWAP-*`／`SC-*` 九组行；形状见 `66-structs-container` 第 4 节，**四组空列 = 四个接缝**）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoItemSubsystem : UWorldSubsystem` | **World 级**（单实例，随 World 生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 五个 `RUN-ITEM-*` + 实例号发号器 | 001、002、003、005、007、008、009、010、015、016、017、018、019 + 011 的**写入侧** + 五条 `EVT-ITEM-*` 的唯一发布点 |
| `AnjiaoItemRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + 实现（C6 落点修正，见下注） | 无状态 | 004、006、012、013、014 + 011 的**求值侧**（四条皆可静态单测 = B5 判据①） |
| （**不设** Actor 级组件） | — | — | — | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。
- **§4 落点注（C6 实装修正，同 `21`/`22`/`23` §4 先例）**：`AnjiaoItemRules` 原写「Core 声明 + Sim 实现」，但 `ANJIAOCORE_API` 导出自由函数跨模块定义触发 MSVC **C4273** ⇒ 声明 + 实现同落 `AnjiaoCore`（`Public/Services/AnjiaoItemRules.h` + `Private/Services/AnjiaoItemRules.cpp`）。写入侧 `UAnjiaoItemSubsystem` 仍 Core 接口声明 + Sim 实现，不变。
- **为什么是 World 级而不是 Actor 级**：物品的宿主是**容器**（`RUN-INVENTORY` 按 `ContainerRowId` 寻址），不是持物者；把实例表挂到角色 Actor 上会让"地面堆、箱子、腰带挂载"三类容器无处安放，也会让发号器变成每 Actor 一份 ⇒ 读档后撞号（D-7 要求发号器随存档落盘，`GWT-ITEM-06`）。
- **为什么"求值"与"写入"分两个对象**：耐久上限、档、维修报价、贡献项、堆叠键全是"表值 + 现算"的纯函数，分开才能不构造 World 就单测（同 B4 把 `UAnjiaoStackRules` 独立的理由）；写入侧集中在 Subsystem 才能守住"唯一 writer"（`GWT-ITEM-02`）。
- 判定：本模块 `SpawnActor` 调用点 = 0（掉落物与尸体 Actor 由 **B13** 生成，本模块只给实例号与行 ID；B10 复核改派——命中链只调 `API-ECO-003`，尸体生成本就在 `MOD-ECO` 侧，`ADR-S-0016` D-3）。
- 判定：本模块**不实现**任何环境判定（是否涉水／是否极寒／是否在仓储内）、不实现动作时长与输入门控、不实现设施损耗；它只接受调用方报的**原因**（`TYP-WEAR-CAUSE`）与**来源行 ID**。
- 判定：本模块出现的随机函数调用点 = 0（掉落概率、刷怪、稀有度抽取归 `MOD-DUN`／`MOD-ECO`，经 `API-CHT-DIE`，↑ `INV-01`）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-ITEM-INSTANCE`（逐件实例：行 ID、件数、品质、当前耐久、`RepairCount`、工具次数、两个到期时刻 + **发号器**） | `MOD-ITEM`（唯一：001／002／011／015／016／017） | 013／012／014、`MOD-FOOD`、`MOD-SAV`、`MOD-UI` | **Y**（B7 汇总，发号器不落则读档撞号） | `[契约已定]`（`ToolUseCount` 的规则 ✅已解除〔`ADR-0028`〕`OPEN-0230`） |
| `RUN-INVENTORY`（容器 → 实例号列表，判定一律按升序） | `MOD-ITEM`（唯一：001／002／003） | 005、`MOD-UI`、`MOD-SAV` | **Y** | `[契约已定]`（容积列 ⛔`OPEN-0133` 首版零字段） |
| `RUN-EQUIPPED`（十三槽 → 实例号；空槽 = 键缺席） | `MOD-ITEM`（唯一：007／008） | 005／013、`MOD-CHR`、`MOD-UI` | **Y** | `[契约已定]` |
| `RUN-SPOILAGE`（逐实例到期绑定 + 减缓倍率来源行 ID + 结算方标签） | `MOD-ITEM`（唯一：018） | `JOB-EXPIRY-TICK` 回调、`MOD-FOOD`、`MOD-ECO` | **Y** | `[契约已定]`（B8 已写实：来源行 ID 由 `MOD-BLD` 经 `API-ITEM-018` 重绑注入；**倍率值与作用轴仍 ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232` 空列**，本模块不存倍率） |
| `RUN-ITEM-PRESET`（三套 × 十三槽的**行 ID** + 名字） | `MOD-ITEM`（唯一：019） | `MOD-UI`（缺口高亮）、`MOD-SAV` | **Y**（玩家输入，不是派生量） | `[契约已定]` |
| 负重合计与档、耐久上限与档、CW／WP／SC 合计、AC 与属性合算值、移速比率、维修成本、堆叠键、增益位内容 | **无人写**（每次现算：内容表 + `API-CHT-003`） | 经 `API-*` 查询 | **N**（D-7；`GWT-ITEM-03` 的 grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：上表前五行的"谁写"各只有一个模块，第六行无 writer（派生量）。所有写入口要求 `ReasonRowId`／`CauseId`／`SourceId`，以便面板解释与审计；**耐久当前值的写入口全工程只有 `API-ITEM-011` 一个**（与 `INV-02` 的伤害管线同型）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`，`ADR-S-0011` D-5） | — | — | — |

- 所有契约为**同步纯链**：调用返回即终态，不存在"待决损耗队列"。
- 六类定时项（腐坏、锈蚀、冻裂、久置未修、保养到期、涂层到期）一律换算成**绝对截止模拟秒**（`API-WRL-007`）后投递 `MOD-WRL` 的 `RUN-EXPIRY-QUEUE`，由 `JOB-EXPIRY-TICK`（T2 1Hz）回调本模块（`ARC-TICK` D-4／D-5）。
- **`JOB-SPOILAGE-TICK` 的号保持改派留痕，不复活**（`02-CONTRACT-REGISTRY` 第 34 组；`ADR-S-0008` 已把它吸收进 `EXP-*` 类别）。
- 超重扣体力的周期归 `JOB-PRESSURE-TICK`（B3），本模块只置标记位；**不得**为此新开 `JOB-*`。

## 7. 接缝与状态机 / 时序落点

- **状态机（两台派生档位机，态一律不落盘）**：
  - `SM-ENCUMBRANCE`（`40-STATE/42`，本批转 `[契约已定]`）：三档 `NORMAL`／`OVERLOADED`／`IMMOBILE`，**占用侧归本批、上限侧在 B3**，两处不各算一遍；只发跨档沿。
  - `SM-EQUIP-DURA`（`40-STATE/47`，本批**新建**并 `[契约已定]`）：五档 `GOOD`／`WORN`／`DAMAGED`／`FAILING`／`BROKEN`；`BROKEN` ≠ 删实例。
  - `SM-FACILITY-STATE`（`40-STATE/44`）**自 B5 起收为设施独占**、B8 已写实并转 `[契约已定]`（四态派生态机 + 迁移表）。节点 ID 未变，是**定义位置迁移**，不是改派（↑ `需/24-equip-item 第 3.5 节`「两边不再共用任何机制或公式」、↑ `ADR-0006`）。
- **时序**：`SEQ-BOOT`（`50-SEQ/51`，仍 `[未开工]`）是本批四组空列的断言落点（缺行即报 `OPEN-0226`／`0229`／`0230`／`0026`，`GWT-ITEM-07`）；`SEQ-CRAFT`（`50-SEQ/55`，B8 已写实并转 `[契约已定]`）消费 001 的取得入口；`SEQ-EXTRACT`（`50-SEQ/56`，仍 `[未开工]`）消费 002／003 与卸载清理；`SEQ-DAILY-TICK` 不含本批步骤（周期项已全数交给到期队列）。
- **架构**：`ARC-OWNERSHIP` D-1（宿主级别）／D-3（禁 Actor 引用 ⇒ 实例号寻址）／D-5（唯一写入方）／D-7（持久化归属）；`ARC-TOPOLOGY` D-2／D-7；`ARC-TICK` D-4／D-5；`ARC-SAVEPIPELINE`（B7 汇总五个 `RUN-ITEM-*`）。
- **口径决策**：`ADR-S-0011`（D-1~D-8）；与 `ADR-S-0008`／`0009`／`0010` 同构（真源最少、派生全算、三条路径共用同一段代码）。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7）；`DT_ItemCfg` 九组行落地 → B6；重量条／耐久条与档色／预设缺口高亮／双轴分别显示 → `MOD-UI`（B14）；维修执行（`API-BLD-018`/`019`）、弹药回收（`API-BLD-017`）、仓储减缓来源行读写（`API-BLD-015`）→ **B8 已写实**（`30-CONTRACT/36`）；逐件抗性档位值仍 ✅已解除〔`ADR-0028`〕`OPEN-0226`；SC 结算与 CW 环境需求档 → B9；**投射物触发点与"损毁件不可攻击"→ B10 已交**（`API-ITEM-017` 由 `SEQ-ATTACK` A3 恰调一次；损毁判定**改派到门控准入** `API-INP-001` 读 `API-ITEM-012`，原写 `MOD-CHT` 会连带被 ✅已解除〔`ADR-0028`〕`OPEN-0224` 卡住）；**换装链与移速应用点 → B14**（门控读数 B10 已交）。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B5 |
|---|---|---|---|
| CW／WP 是跨四稿共享字段，但 `40-INTERFACE` 无条目 ⇒ 结算 owner 无依据 | **`OPEN-0229`**（`[待系统设计 · 需求层补定义体]`，第二十批按 L4 新立） | `API-ITEM-010` 只出**只读合计**、`DT_ItemCfg` 的 `CW-*`／`WP-*` 留空列、缺行即启动断言；**失温档判定与后果不实现** | 卡在本组**之外**（无接口条目、首版无消费方）；↑ `需/24-equip-item 第 2.6 节` 明写 CW **首版全量实装**且是验收口径第一条 ⇒ **owner 已指派 = B9 `MOD-ECO`**（用户 2026-11-11），结算侧交付件见 `04-BACKLOG` 第二章 B9 行第③件；本组签名与读数一字不动 |
| 「工具兼武器」次数轴：`需/24-equip-item 第 3.5 节` 引《建造》L3「每 N 次使用需磨」，而该条在 `需/21-building` 无定义体，两处互指、N 无值无 owner | **`OPEN-0230`**（同上，第二十批新立） | `ToolUseCount` 字段**照落盘**，`API-ITEM-011` 的 `TOOL_USE` 一条原因路径标 `[设计中]`、缺值即断言；**不猜 N、不猜磨料作用轴** | 卡该**一条原因路径**（不卡 011 本体、不卡其余十条原因、不卡百分比轴） |
| "固定减伤"数值 owner 未指派 ⇒ 装备逐件抗性档位无值 | `OPEN-0226`（B4 第十九批已立） | `API-CHT-004` 的 `EQUIP` 渠道**只打通不填值**，`MITIG-*` 留空列 | 不阻塞：渠道通即本批交付；档位值归 B8 |
| 投射物叠加上限 `[初值]`（**B8 复核收窄**：回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，不在本号，归 `API-BLD-017` + `RECOVERY-*` 行值 ⛔`OPEN-0008`） | `OPEN-0026`（需求层既有 ⏳） | `PROJ-CAP-*` 行留空，`API-ITEM-017` 的消耗判定照写、上限查表缺值即断言 | 不阻塞：消耗一次判定 + 库存读数已可实装 |
| 品质三档是否合并堆叠 | `OPEN-0066`（需求层既有 ⏳） | 堆叠键组成做成 `STACK-KEY-*` 的 FLAG 行；关闭后**只改 FLAG**，签名与调用方一字不动 | 不阻塞 |
| 体积轨（"格"的第三义）是否实装 | `OPEN-0133`（需求层既有 ⏳） | `TYP-VOLUME-TRACK ≡ NOT_IMPLEMENTED`，`RUN-INVENTORY` **零容积字段**；关闭后只加列（`GWT-ITEM-10`） | 不阻塞：重量轨是首版唯一实装轨 |
| "格"字三义（堆叠位／空间格／容器容积） | `OPEN-0010`（需求层既有 ⏳） | 本层三个符号名**不得互借**：`StackSlot`（本模块）／`TYP-CELL-KEY`（B2）／容器容积（首版无字段） | 不阻塞：消歧已在本层完成，术语统一归需求层 |
| 上限**下调**时当前值是否自动截断（HP／三压力／负重五量同型） | `OPEN-0227`（B4 第十九批已立） | 负重侧不适用（占用量不是被钳的当前值）；`API-ITEM-011` 遇耐久上限下调 → **断言 + 报号、不静默截断**，与 `API-CHT-005`／`API-CHR-008` 同口径 | 不阻塞 |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0229`／`OPEN-0230` 两号的镜像登记在 `95-DECISION/97-OPEN-S.md`。
>
> **第二十批复核后"不登记"的三项**（原列观察项，取证发现需求层**已定**，登记即造假缺口）：
> ① **装备的逐件身份** —— ↑ `需/11-world 第 6.2.1 节`（按 `equip_id` + 实例属性、品质与耐久逐件存）已定"逐实例"这一事实；"运行时实例号用什么形状"是本层工程问题 → D-7 自决（`int64` 单调、World 级发号、发号器落盘），并**接管** `65-structs-combat` 第 2.6 节原留给 B10/B13 的指针。
> ② **维修的设施、工时与体力口径** —— ↑ `需/24-equip-item 第 3.4.1 节` 明写锻打台／缝纫架、时间系数、体力同制作三成向上取整；本层出纯函数求值（`API-ITEM-014`），**执行归 B8**。
> ③ **品质四档与材质五档的系数** —— ↑ `需/24-equip-item 第 1.3 节`（耐久上限系数／AC 与伤害修正／原价值系数）与 `第 1.4 节`（AC 加值／耐久 ×0.8~×2.0／保暖增减）已给全表；本层 `TYP-QUALITY`／`TYP-MATERIAL-TIER` 只切符号、**一行值不抄**，逐件值归 **内容批次落表**（B6 只派生列与类型 —— `ARC-DATAPIPELINE` D-2）。

## 9. 可运行验收

- **GWT-ITEM-01**（B5 判据①，上限不复算）：Given 全工程，When grep `MOD-ITEM` 内的负重上限公式片段与对 `WeightLimitKg`／`AbsoluteStopKg` 的赋值，Then 命中 = 0；`TYP-ENCUMBRANCE-READOUT.Capacity` 的值逐项等于 `API-CHR-005` 的返回。
- **GWT-ITEM-02**（耐久唯一 writer）：Given 全工程，When grep 对 `RUN-ITEM-INSTANCE.CurrentDura` 的赋值点，Then 全部命中 `API-ITEM-011`；不存在任何"调用方自己算损耗量再传进来"的路径（调用方只报 `TYP-WEAR-CAUSE`）。
- **GWT-ITEM-03**（派生量零落盘 + 无裸数值）：Given 全工程，When grep ①`RUN-ITEM-*` 中名为 `WeightTotal|EncumbranceBand|MaxDura|DuraBand|AcTotal|MoveSpeedRatio` 的合成字段 ②本模块正文与实现里的耐久／重量／倍率裸字面量，Then 两处命中均 = 0（数值一律 ↑ 或走 `DT_ItemCfg`）。
- **GWT-ITEM-04**（零新 `JOB-*`）：Given `10-ARCH/13` 第 3 节任务表，When 查本批新增行，Then = 0；六类定时项全部能在 `RUN-EXPIRY-QUEUE` 里找到对应 `EXP-*` 类别项，且 `JOB-SPOILAGE-TICK` 未被复活。
- **GWT-ITEM-05**（叠加外包）：Given 戒指双槽 + 词条 + 增益三槽各一条同类加值，When 求值一次，Then 合算发生在 `API-CHT-003`、本模块只产出贡献项；全工程实现"池内取最高"的代码位置仍 = 1 处。
- **GWT-ITEM-06**（实例号确定性）：Given 同一存档，When ①存读档后继续取得新件 ②打乱 `RUN-INVENTORY.InstanceIds` 的写入顺序后重跑同一段操作，Then ①不撞号（发号器已落盘）②逐件品质、耐久、合计重量与档逐项相等（一切判定按实例号升序，与列表顺序无关）。
- **GWT-ITEM-07**（接缝不猜值）：Given `DT_ItemCfg` 的 `CW-*`／`WP-*`、`TOOL-WEAR-*`、`MITIG-*` 三组为空列且 `PROJ-CAP-*` 无值，When 启动 `SEQ-BOOT`，Then 四处分别断言失败并报出 `OPEN-0229`／`OPEN-0230`／`OPEN-0226`／`OPEN-0026`；**不得**按任一猜测值继续跑（L3）。
- **GWT-ITEM-08**（损毁 ≠ 消失）：Given 一件武器进入 `BROKEN`，When 查询容器与负重，Then 该件仍在 `RUN-INVENTORY`、仍占重量、仍可被 `API-ITEM-014` 报价；但 013 返回**空贡献集**、`API-CHR-013` 的对应来源项**缺席**（不是 0）。
- **GWT-ITEM-09**（三路径等价）：Given 同一初始存档，When 分别以「逐帧推进」「`API-WRL-008` 快进」「存读档后继续」跑同一段"锈蚀到期 + 超重 + 维修"序列，Then 实例表、两个档、`RepairCount`、`EVT-ITEM-001`／`002`／`004` 的序列逐项相等（快进期档沿只发最终一条，到期项逐条各发一条 `EVT-ITEM-004`）。
- **GWT-ITEM-10**（体积轨零字段）：Given `66-structs-container` 与 `MOD-ITEM` 实现，When grep 容积／体积／格子数相关字段，Then 命中 = 0，且 `TYP-VOLUME-TRACK` 恒为 `NOT_IMPLEMENTED`（⛔`OPEN-0133` 关闭后只加列，不改签名）。
