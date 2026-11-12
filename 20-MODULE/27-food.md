# 模块卡：食谱/腐坏链/日代谢数值 owner ｜ `MOD-FOOD`

<!--HEAD id="MOD-FOOD" kind="module" status="契约已定" max_lines="300"
  upstream="INT-HUNGER-RATE INT-SPOILAGE-MODEL INT-CRAFT-MULT INT-BUFF-SLOT INT-HUNGER INT-VIGOR INT-SANITY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-GAME-DAY FORM-STACK-01 INV-01 INV-02 INV-04 可运行必需"
  req_src="需/20-SYSTEM/22-food.md 第 1 节 第 2.4 节 第 2.5 节 第 2.6 节 第 3 节 第 5 节 第 6 节 需/20-SYSTEM/21-building.md 第 4.2.1 节 第 4.2.2 节 需/10-CORE/12-character.md 第 3.5.1 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-FOOD-001 API-FOOD-002 API-FOOD-003 API-FOOD-004 API-FOOD-005 API-FOOD-006 API-FOOD-007 API-FOOD-008 API-FOOD-009 API-FOOD-010 API-FOOD-011 API-FOOD-012 API-FOOD-013 API-FOOD-014 API-FOOD-015 API-FOOD-016 API-FOOD-DAILY EVT-FOOD-001 EVT-FOOD-002 EVT-FOOD-003 EVT-FOOD-004 RUN-CRAFT-SLOTS RUN-FOOD-MONOTONY TYP-FOOD-LAYER TYP-RISK-TIER TYP-INGEST-SIZE TYP-FLAVOR-TAG TYP-PREPROCESS-KIND TYP-CRAFT-HIGHLIGHT TYP-MONOTONY-TIER"
  consumes="MOD-ITEM MOD-BLD MOD-CHR MOD-CHT MOD-WRL MOD-MGC MOD-ECO MOD-INP MOD-SAV MOD-UI API-ITEM-001 API-ITEM-002 API-ITEM-018 API-BLD-008 API-BLD-010 API-BLD-015 API-BLD-016 API-CHR-008 API-CHR-009 API-CHR-010 API-CHR-DAILY API-CHT-003 API-CHT-DIE API-CHT-DAMAGE API-MGC-012 API-WRL-001 API-WRL-007 JOB-EXPIRY-TICK EVT-CHR-001 EVT-BLD-001 INV-01 INV-02 INV-04 INT-CRAFT-MULT INT-HUNGER-RATE INT-SPOILAGE-MODEL INT-HUNGER INT-SANITY INT-VIGOR"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/39-food-craft.md 30-CONTRACT/36-magic-facility.md 95-DECISION/51-ADR/ADR-S-0014-facility-production.md 60-DATA-MODEL/67-structs-facility.md 60-DATA-MODEL/61-enums.md 50-SEQ/55-craft-flow.md 50-SEQ/53-daily-tick.md 10-ARCH/13-tick-scheduling.md"
  blocks="OPEN-0008 OPEN-0179"
-->

> 一句话身份：**全工程唯一的"这一口吃什么、值多少、坏了没有、吃腻没有"四问的权威**——别的模块可以决定"饥饿闸门在哪一档、扣多少 HP、增益位怎么共存"，只有本模块决定"一餐的求值、食材三层腐坏的②层结算、单调计数的事实、日代谢与缺粮档的参数"。
> 状态：`[契约已定]`（2026-11-11 · B8，**只转三面**：食谱与制作倍率／腐坏结算／日代谢与缺粮档数值 owner；**2026-11-12 · B11 补料理增益位面**）。⚠ **准入范围**：① **料理增益位面已由 B11 交**——`INT-BUFF-SLOT` 的增益位结构（`RUN-BUFF-SLOTS`）与 `EXP-BUFF` 到期类别归 **`MOD-MGC`**（`ADR-S-0017` D-4，与法术增益同批定形，`FORM-STACK-01` 全库仍只有一处合算实现 `API-CHT-003`）⇒ 本模块只把"这道菜请求什么增益"以 `BuffRowId` **转交 `API-MGC-012`（唯一入料口）**，**不持槽、不判共存、不做到期清空**（`GWT-FOOD-10`）；↑ `需/22-food 第 4.1 节` 的"吃无增益料理不清 buff"由 `API-MGC-012` 空请求短路实现、**不由本模块实现**。② **一条后果路径不准入实装**——✅已解除〔`ADR-0028`〕`OPEN-0233`（「疾病」全库零定义体）使 `API-FOOD-010` 的**"饮水风险 → 患病"一条分支**停在 `[设计中]`：该分支**只掷骰、不投递任何后果**（不建状态、不加 `TYP-*` 成员、不动 `API-CHR-007`），**禁止**用扣理智或扣体力顶替患病；同一条里的**毒素伤害分支照常可交实装**（`TYP-DAMAGE-TYPE.POISON` B4 已存在 ⇒ 与 ✅已解除〔`ADR-0028`〕`OPEN-0228` 的"无类型可填"不同型）。其余 15 条 `API-FOOD-*` + 1 条日结算 + 4 条 `EVT-FOOD-*` 可交实装。
> 契约正文一律在 `30-CONTRACT/39`（**号段 `API-FOOD-001~099`／`EVT-FOOD-001~099` 由 B8 自己声明**，L10；此前本层任何文件不得引用该号段），本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0014`（D-1 时间单位读法／D-2 腐坏层全派生／D-3 料理侧不投到期队列／D-5 `SEC-FOOD` 面），字段名在 `67-structs-facility` 第 2.3／2.6 节，枚举成员在 `61-enums` 第 2.8 节。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **一餐求值的唯一权威**（`EvaluateMeal` 纯函数）：基准恢复量与理智修正**直接读 `TYP-FOOD-ROW` 的 `HungerRecover`／`SanityRecover` 两列**——↑ `需/22-food 第 1.2 节` 那条公式是**该两列的生成口径，不是运行时求值式**，在 `AnjiaoSim` 内重算它即造出第二数值源（R1/L1，判据 `GWT-FOOD-03`）—— ↑ `INT-CRAFT-MULT`。**工艺档 `TYP-CRAFT-TIER` 只作分类与过滤标签、不参与任何乘法**（`HungerRecover` 已含工艺倍率，再乘即重复计）。
2. **扫描式烹饪七步的入口**（扫描／报价／扣料／取消／取菜）：一套逻辑、逐设施五套过滤规则一律从 `DT_FacilityCfg` 的 `SCAN-*` 行读入，**不在代码里写死** —— ↑ `需/22-food 第 5.4 节`（全设施通用机制）、↑ `需/21-building 第 4.2.1 节`。
3. **食材三层腐坏（② 层）的唯一结算方** + 鲜度读数：**① 尸体层归 B9 `MOD-ECO`、③ 仓储减缓归 B8 `MOD-BLD`**；数据面（截止时刻、减缓来源行、结算方标签）在 `MOD-ITEM` 的 `RUN-SPOILAGE`（B5 已交），本模块**只读不写**；**本模块零腐坏字段**——层与剩余比例是"`now` vs 一条绝对截止时刻"的纯派生读数（`ADR-S-0014` D-2）—— ↑ `INT-SPOILAGE-MODEL`。
4. **单调计数的事实持有与档系数现算**：`LastIngestSimSeconds` 与 `ConsecutiveCount` **落盘**、五档系数与窗口**不落盘**（查 `MONOTONY-*` 行）；**不计入递减的类别**（纯调味料／饮用水／应急生食）由 FLAG 行表达、**不是代码分支** —— ↑ `需/22-food 第 1.4 节`。
5. **进食的六件事编排**（消耗件数／饥饿恢复／理智修正／风险掷骰／毒素伤害／撑胀贡献项）：掷骰经 `API-CHT-DIE`、伤害经 `API-CHT-DAMAGE`（类型恒为 `POISON`）、撑胀以贡献项交出 —— ↑ `INV-01`／`INV-02`／`FORM-STACK-01`。**本模块零随机数、零伤害自算、零叠加求值**（`GWT-FOOD-04`）。
6. **日代谢与缺粮惩罚档的数值 owner**：`GetDailyMetabolism()` 出**四个参数**（基础量／昼夜分账比／长休倍率／单日封顶）交 `API-CHR-DAILY` 应用与计账；`GetHungerBandContributions()` 出**三类贡献项**（体力恢复千分比／`TYP-SANITY-CONTRIBUTION` 的 `SUSTAINED` 项／环位闸门位）—— ↑ `INT-HUNGER-RATE`、↑ `需/12-character 第 3.5.1 节`。**结算在 `MOD-CHR`、数值 owner 在本模块**；本模块**只出参数、不计账**（封顶与长休倍率的计账唯一在 `API-CHR-DAILY`，同一规则算两遍 = 违 I-9）。
7. **`SEQ-DAILY-TICK` 的 S2 入口**（`API-FOOD-DAILY`）：只做三件可断言的事——到期对账与补算（**走同一个 `API-FOOD-013` 入口**，不另开链）／"库存条目数只减不增"断言／回报未完成项数给 S8 —— ↑ `INV-04`。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| **增益位结构**（持槽、判共存、到期清空） | **B11** `MOD-MGC`（`RUN-BUFF-SLOTS` + `EXP-BUFF`） | 本模块出现 `RUN-BUFF-SLOTS`／槽位字段／"到期清空"实现（`GWT-FOOD-10`） |
| 三压力的闸门与档位（饥饿档枚举） | `MOD-CHR`（B3，`API-CHR-007` 唯一闸门 + `SM-HUNGER`／`40-STATE/41`） | 本模块自建第二套饥饿档枚举，或比阈值判档（档成员一律用 B3 的 `TYP-PRESSURE-BAND`） |
| **饥饿归零扣 HP** | `MOD-CHR` 的 `API-CHR-007` 归零位 → `MOD-CHT`（✅已解除〔`ADR-0028`〕`OPEN-0228`） | 本模块的 `API-FOOD-015` 出任何扣血项 |
| 体力恢复的**取整口径** | `MOD-CHR`（`API-CHR-009`，✅已解除〔`ADR-0028`〕`OPEN-0223`） | 本模块择一取整方式或自算恢复量 |
| 叠加合算（"池内取最高／池间相加／比率连乘"） | `MOD-CHT`（B4，`API-CHT-003` 全库唯一） | 本模块自己求和、自己比阈值、自己实现压制 |
| 骰子与伤害 | `MOD-CHT`（B4，`INV-01`／`INV-02`） | 本模块出现 `FMath::Rand`／`FRandomStream` 或任何 HP 加减 |
| 库存增删、堆叠合并、腐坏绑定明细（`RUN-SPOILAGE`） | `MOD-ITEM`（B5，`API-ITEM-001`／`002`／`004`／`018`） | 本模块写 `RUN-SPOILAGE` 任一字段或自持容器索引（`ARC-OWNERSHIP` D-5） |
| 设施占地、建造执行、**耗材税**、维修执行、并行槽数上限 | `MOD-BLD`（B8，`30-CONTRACT/36`） | 本模块扣燃料（**料理侧的耗材税只经 `API-BLD-010`**）、写 `RUN-FACILITY-*` 任一字段、或走 `API-BLD-011`~`013` 做料理 |
| 仓储减缓的**倍率值与作用轴** | `MOD-BLD` 出来源行 ID（值 ✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232`） | 本模块择轴、填倍率，或按"倍率 = 1"续跑 |
| 尸体四阶段、基地卫生（"腐坏尸体 > N 日每晚扣理智"）、污物去向 | B9 `MOD-ECO`（相位档 + ①层） | 本模块在 S2 里做每游戏夜结算或改尸体阶段 |
| 动作锁定与输入门控（进食三档时长、取菜的一次工具动作） | B10 `MOD-INP`（`SM-ACTION-LOCK`） | 本模块自己锁输入、为进食时长起节拍 |
| 环位闸门的**消费**（缺粮档能否施法） | B11 `MOD-MGC` | 本模块持 `RUN-SPELL-SLOTS` 或自行阻断施法（只出闸门位） |
| 食谱账目与一切**行值**（恢复量／概率／倍率／时长／系数／档边界） | 内容导入批次（`ADR-S-0012` D-2；⛔`OPEN-0008`、⛔`OPEN-0179` 待用户拍板） | 本模块正文或实现里出现裸数值（`GWT-FOOD-02`），或自建食谱账目 |
| 定价与交易、存档落盘与迁移、UI 呈现 | B12／`MOD-SAV`（B7）／`MOD-UI`（B14） | 本模块出现价格字段、写盘或操作控件 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-FOOD-001` | `ScanCraftableRecipes`：扫描半径内可做食谱 + 三档高亮 + 缺项清单 | ↑ `需/22-food 第 5.4 节` | `30-CONTRACT/39` 第 2.1 节 |
| `API-FOOD-002` | `QuoteRecipe`：逐料需求 + **扣料来源计划**（一次算出）+ 节拍时长 | ↑ `需/21-building 第 4.2.1 节` | 同上 |
| `API-FOOD-003` | `CommitCraft`：**原子**扣料 + 占出锅槽 + 写绝对出菜秒 + 记退还计划 | ↑ `需/21-building 第 4.2.1 节` | 同上 |
| `API-FOOD-004` | `CancelCraft`：按 `RefundPlan` **原额退还** + 释放槽（无到期项可撤） | ↑ `需/21-building 第 4.2.1 节` | 同上 |
| `API-FOOD-005` | `CollectCraft`：出菜入库 + 求值 + 投腐坏绑定 + 发 `EVT-FOOD-001` | ↑ `需/22-food 第 5.4 节` | 同上 |
| `API-FOOD-006` | `EvaluateMeal`：**一餐求值唯一权威**（纯函数，含焦糊修正与浪费报数） | ↑ `INT-CRAFT-MULT` | 同上 |
| `API-FOOD-007` | `GetMonotonyFactor`：单调窗口与五档系数**现算**（纯函数） | ↑ `需/22-food 第 1.4 节` | 同上 |
| `API-FOOD-008` | `GetPreprocessReadiness`：七项预处理就绪度（**零新增持久化字段**） | ↑ `需/22-food 第 2.6 节` | 同上 |
| `API-FOOD-009` | `QuoteIngest`：进食报价（时长档、预计恢复、风险档、是否撑胀） | ↑ `需/22-food 第 3.2 节` | 同上（第 2.2 节） |
| `API-FOOD-010` | `IngestItem`：**六件事的唯一编排口** | ↑ `INV-01` `INV-02` | 同上（✅已解除〔`ADR-0028`〕`OPEN-0233` 使"饮水风险 → 患病"一条分支 `[设计中]`） |
| `API-FOOD-011` | `InterruptIngest`：打断的食物损失与理智惩罚 | ↑ `需/22-food 第 3.2 节` | 同上 |
| `API-FOOD-012` | `GetSatietyReadout`：撑胀／单调／溢出浪费的**只读面板出口**（全派生） | ↑ `需/22-food 第 3.5 节` | 同上 |
| `API-FOOD-013` | `SettleSpoilage`：**② 层腐坏的唯一结算入口**（`Settler = MOD-FOOD`） | ↑ `INT-SPOILAGE-MODEL` | 同上（第 2.3 节） |
| `API-FOOD-014` | `GetFreshnessReadout`：层与剩余比例**现算**（剧毒是派生 `bool`，不占层位） | ↑ `需/22-food 第 2.4 节` | 同上 |
| `API-FOOD-015` | `GetHungerBandContributions`：缺粮档的**三类贡献项**（不含扣血） | ↑ `需/12-character 第 3.5.1 节` | 同上（第 2.4 节） |
| `API-FOOD-016` | `GetDailyMetabolism`：日代谢**四参数纯出口**（不计账） | ↑ `INT-HUNGER-RATE` | 同上 |
| `API-FOOD-DAILY` | **S2**：腐坏到期对账与补算（走 `013` 同一入口）+ 库存只减不增断言 | ↑ `INV-04` | 同上 |
| `EVT-FOOD-001` | 取菜事实（**发在取菜那一次调用，不发在出菜时刻**） | ↑ `需/22-food 第 5.4 节` | `39` 第 3 节 |
| `EVT-FOOD-002` | 腐坏到期沿（**逐项各发一条**，快进不合并；**临期沿不发**） | ↑ `INT-SPOILAGE-MODEL` | 同上 |
| `EVT-FOOD-003` | 进食事实（**不带结算结果**——恢复量是 `API-CHR-008` 的返回值） | ↑ `需/22-food 第 3.2 节` | 同上 |
| `EVT-FOOD-004` | 单调计数跨档沿 | ↑ `需/22-food 第 1.4 节` | 同上 |

## 3. 消费的 `EVT-*` / 上游依赖

- **`API-ITEM-002`（B5）**：扣料与进食消耗的唯一出口（`003` 要求**原子**：任一料扣除失败即整单回滚，禁止留半成品）。
- **`API-ITEM-001`（B5）**：成品入库的唯一出口（`005`）。**禁止**在 `005` 之外产出入库。
- **`API-ITEM-018`（B5）**：腐坏绑定的投递口（`005` 出菜时投一项 `EXP-SPOILAGE`，`Settler = MOD-FOOD`）。**绑定明细的 writer 是 `MOD-ITEM`**，本模块只读。
- **`API-BLD-010`（B8）**：**料理侧的耗材税只经这一条**——本模块**不碰燃料**、不写 `RUN-FACILITY-*`。
- **`API-BLD-008`／`016`（B8）**：设施可用性校验（C1）与扣料族序计划（背包 → 最近密封仓 → 分类柜 → 木箱 → 地窖，同容器内优先临期）。**`016` 不扣料**，`003` 只执行不重排。
- **`API-BLD-015`（B8）**：仓储减缓的**来源行 ID**（`013`/`014` 合成 span 时消费）。✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232` ⇒ 只卡**有仓储减缓**那一条路径；`SlowdownSourceRowId` **为空即无减缓**，span 直接取表内基准 ⇒ 无仓储路径照常可跑。
- **`API-CHR-008`／`009`／`010`（B3）**：饥饿恢复、体力恢复修正、理智贡献项的三个注入口。**"每日 −N"型后果必须以 `SUSTAINED` 模式表达，不得写成一次性扣减**。
- **`API-CHR-DAILY`（B3）**：S4 的唯一计账方——本模块的 `016` 只把四个参数交给它。
- **`API-CHT-DIE`（B4）**：风险掷骰的唯一入口（`INV-01`）。概率走 `RISK-*` 行，**本模块不自掷**。
- **`API-CHT-DAMAGE`（B4）**：毒素伤害的唯一入口（`INV-02`），类型实参**恒为 `TYP-DAMAGE-TYPE.POISON`**（B4 已存在 ⇒ 不受 ✅已解除〔`ADR-0028`〕`OPEN-0228` 影响）。
- **`API-CHT-003`（B4）**：撑胀的移速比率贡献项投递口（全库唯一合算实现）。**撑胀不占增益位**（↑ `需/22-food 第 3.5 节` 是软限制不是 buff）。
- **`API-WRL-001`／`007`**：绝对模拟秒的唯一来源与"游戏内刻度 → 绝对截止秒"的换算口。**禁止**读实时秒（`ADR-S-0008` D-5）；需求层的"小时／游戏时／min"一律读作**游戏内刻度**（`ADR-S-0014` D-1）。
- **`JOB-EXPIRY-TICK`（B2）**：`API-FOOD-013` 的**唯一合法驱动方**（`EXP-SPOILAGE` 类别）。本模块**零新 `JOB-*`**。
- **消费的 `EVT-*`（两条）**：`EVT-CHR-001`（饥饿档沿）——**档变化时重注入／撤销 `015` 的三类贡献项，不得轮询**；`EVT-BLD-001`（设施状态档沿）——设施可用性重判。**除此之外不订阅任何事件**。
- **只读内容表**：`DT_FoodCfg`（十组行：`SPOIL-BAND-*`／`SPOIL-EXCEPT-*`／`MONOTONY-*`／`BURNT-*`／`MEAL-CAP-*`／`SATIETY-*`／`PREPROC-*`／`FLAVOR-*`／`RISK-*`／`INGEST-*`·`INGEST-INTERRUPT-*`／`HUNGER-EFFECT-*`／`METAB-*`；形状见 `67-structs-facility` 第 3 节）+ `DT_FacilityCfg` 的 `SCAN-*`／`STORAGE-ORDER-*` 两组（**只读，writer 侧归 `MOD-BLD`**）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoFoodSubsystem : UWorldSubsystem` | **World 级**（单实例，随 World 生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | `RUN-CRAFT-SLOTS` + `RUN-FOOD-MONOTONY` | 003、004、005、010、011、013 + `DAILY` + 四条 `EVT-FOOD-*` 的唯一发布点 |
| `UAnjiaoFoodRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 001、002、006、007、008、009、012、014、015、016（十条皆可静态单测） |
| （**不设** Actor 级组件） | — | — | — | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。
- **为什么是 World 级而不是 Actor 级**：出锅槽按 **`FacilityInstanceId`** 寻址（不是按厨师），单调计数是**全局一份**（"吃腻"是玩家这一局的饮食史，不是某个角色的属性）。挂到角色 Actor 上会让"设施被拆时锅里的料理"与"换角色后单调是否重置"两件事无处安放，也会让 `EVT-FOOD-004` 的载荷失去稳定身份。
- **为什么不设 Actor 级组件**：料理的宿主是**设施实例号 + 物品实例号**，两者都不是 Actor 引用（`ARC-OWNERSHIP` D-3）；设施 Actor 归 `MOD-BLD` 的表现层，本模块**不 `SpawnActor`**（生成权唯一在 `MOD-BLD`，`ADR-S-0014` D-4）。
- **为什么"求值"与"写入"分两个对象**：一餐求值、单调系数、鲜度层、预处理就绪度、缺粮档贡献项、日代谢四参数全是"表值 + 现算"的纯函数，分开才能不构造 World 就单测（同 B4 的 `UAnjiaoStackRules`、B5 的 `UAnjiaoItemRules`、B8 的 `UAnjiaoFacilityRules`）；写入侧集中在 Subsystem 才能守住"`RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY` 的 writer 唯一"。
- **判定（可 grep）**：① 本模块 `SpawnActor|DestroyActor` 命中 = 0；② 随机函数调用点 = 0（`INV-01`）；③ HP 加减点 = 0（`INV-02`）；④ 对 `RUN-SPOILAGE`／`RUN-FACILITY-*`／`RUN-INVENTORY`／`RUN-BUFF-SLOTS` 的赋值点 = 0；⑤ 对 `TYP-FOOD-ROW.HungerRecover` 之外的恢复量求值式命中 = 0，`TYP-RECIPE-ROW.CraftMult` 在料理求值路径上的运行时消费方命中 = 0（`GWT-FOOD-03`）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-CRAFT-SLOTS`（**料理出锅槽**：槽序、食谱行 ID、绝对出菜秒、`RefundPlan`） | `MOD-FOOD`（唯一：003／004／005） | `API-FOOD-005`/`006`、`MOD-BLD` **只读**（并行槽数与耗材税对账）、`MOD-UI`、`MOD-SAV` | **Y** | `[契约已定]` |
| `RUN-FOOD-MONOTONY`（逐食谱：`RecipeRowId` 冗余身份 + `LastIngestSimSeconds` + `ConsecutiveCount`） | `MOD-FOOD`（唯一：010） | `API-FOOD-007`（纯函数）、`MOD-UI`、`MOD-SAV` | **Y** | `[契约已定]` |
| 腐坏层与剩余比例、剧毒判定、单调系数与档、一餐求值结果、撑胀成立与到期、溢出浪费量、鲜度读数、缺粮档三类效果、日代谢四参数 | **无人写**（每次现算：内容表 + `now` + `API-WRL-*` + 注入方持有的到期时刻） | 经 `API-FOOD-*` 查询 | **N**（`ADR-S-0014` D-2；`GWT-FOOD-05` 的 grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：上表前两行的"谁写"各只有一个模块，第三行无 writer（派生量）。**与 `MOD-BLD` 的槽表按 writer 分家**——`RUN-CRAFT-SLOTS`（料理，writer `MOD-FOOD`）与 `RUN-FACILITY-SLOTS`（非料理生产链，writer `MOD-BLD`）**形状同族但互不共用**：同一张槽表被两个模块写会让 writer 唯一判据失效（`ADR-S-0014` D-5）。
**撑胀不占本模块任何字段**：贡献项与其到期时刻随注入交给 `API-CHT-003`／`API-CHR-009` 的撤销机制持有，`API-FOOD-012` 只**转交读数**（`GWT-FOOD-05` 的 `SatietyBand` grep 项即此意）。
**存档面**：`SEC-FOOD`（`10-ARCH/15` 第 2 节清单第 14 面，**两个节点**，本批新增）；`schema_version` 自 **2** 起，v1 槽经 `Migrate_v1_to_v2` 补空集读回**没做过饭、没吃过腻的基地**（**不得**从 `DT_*` 反推）。↑ `需/11-world 第 6.2.1 节` 的八类存档范围**未列**"料理单调计数与出锅槽"⇒ 本层按**最小事实入档**（只两个节点、五个字段）并已报用户，**不因此立号**。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`，`ADR-S-0014` D-3） | — | — | — |

- **本模块只向到期队列投一类**：`EXP-SPOILAGE`（腐坏）。`EXP-PRODUCTION` **只服务非料理生产链**（归 `MOD-BLD`），本模块不投。
- **出菜与焦糊都是派生读数，不投到期项、不开进度节拍**：`now` vs `ReadySimSeconds` 与 `BURNT-*` 宽限行现算即得（`ADR-S-0014` D-2 推论三）；**焦糊不删槽、不丢料、不发事件、不投队列**，此后 `005` 的恢复与理智修正改走 `BURNT-*` 行、**增益请求返回空集**。
- **单调与撑胀同理零节拍**：单调窗口按绝对模拟秒现算，撑胀到期时刻由注入方持有。
- S2 由 `JOB-DAILY-TICK`（B2）调用，**本模块不为其新开节拍**；链内**禁止**调任何存档写入口（I-7）。
- **不得**为"临期提示""做好了"新开沿事件：若日后 UI 要弹提示，按 `ADR-S-0014` 的复判触发 3 加沿，**不改现有签名**（否则"没人来取"的料理会在一次快进里刷出成百条无人消费的事件，L2 无孤儿的反面）。
- 进食三档时长与取菜的一次工具动作归 B10 的 `SM-ACTION-LOCK`，本模块只回报"这是一次工具动作"。

## 7. 接缝与状态机 / 时序落点

- **状态机**：**本模块不持任何状态机**。饥饿档在 `SM-HUNGER`（`40-STATE/41`，B3）——本模块只出**贡献项与参数**，档位与守卫一律在那台机上；**腐坏三层不是状态机**（层是 `f(now, Deadline, span)` 的派生读数，落盘即第二事实源）；**焦糊与撑胀同样不是态**（派生 `bool`）。`SM-FACILITY-STATE`（`40-STATE/44`）归 `MOD-BLD`，本模块只经 `API-BLD-008`／`EVT-BLD-001` 读设施可用性。
- **时序**：`SEQ-CRAFT`（`50-SEQ/55`，本批转 `[契约已定]`）的 **F1~F7 料理段全部由本模块写**（F1 扫描／F2 匹配与高亮是**同一次返回**／F3 选择→报价／F4 扣料／**F5 计时＝本链零步零到期项**／F6 取菜／F7 取消原额退还），并共用前置 C1~C6（C2 的驱动相容校验在 `MOD-BLD`，**本模块不碰燃料**）。`SEQ-DAILY-TICK`（`50-SEQ/53`）的 **S2 = `API-FOOD-DAILY`**（本批写实）、**S4 消费 `API-FOOD-016`**。`SEQ-BOOT`（`50-SEQ/51`）是本批空列的断言落点。**进食不在 `SEQ-CRAFT` 内**（它是独立玩家动作，归 B10 的动作锁定链）。
- **架构**：`ARC-OWNERSHIP` D-1（宿主级别）／D-3（禁 Actor 引用 ⇒ 双实例号寻址）／D-5（唯一写入方）／D-7（持久化归属）；`ARC-TOPOLOGY` D-2／D-7；`ARC-TICK` D-4／D-5（到期队列）；`ARC-SAVEPIPELINE`（B7 汇总 + B8 的 `SEC-FOOD` 面）；`ARC-DATAPIPELINE` D-2（本层只定列与类型，行值归内容批次）。
- **口径决策**：`ADR-S-0014`（D-1~D-5，本批新建）；与 `ADR-S-0008`／`0009`／`0010`／`0011`／`0012`／`0013` 同构（真源最少、派生全算、比率一律千分比定点、缺行即断言）。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7，`schema_version = 5`）；`DT_FoodCfg` 十组行落地 → 内容导入批次（⛔`OPEN-0008`）；**增益位结构、`EXP-BUFF`、料理增益的注入与撤销、`015` 的环位闸门位消费** → **B11 已交**（`MOD-MGC` 的 `RUN-BUFF-SLOTS` + `API-MGC-012` 唯一入料口 + `API-MGC-005`/`006` 消费环位闸门位，`ADR-S-0017` D-4；本模块只转交 `BuffRowId` 请求）；鲜度条／"吃腻 ×N"角标／悬停恢复量／烹饪界面的增量刷新周期 → `MOD-UI`（B14）；进食与取菜的动作锁定 → B10；尸体四阶段与基地卫生、`EVT-FOOD-002` 的污物去向 → B9；堆肥／炼金线的入料校验 → B12。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B8 |
|---|---|---|---|
| 「疾病」全库零定义体（给了概率、没给后果本体） | **`OPEN-0233`**（本批 L4 新立） | `API-FOOD-010` 的**"饮水风险 → 患病"一条分支**标 `[设计中]`：**只掷骰、不投递任何后果**；`RISK-*` 的饮水一行照落、后果侧零字段；缺后果即断言报号。**禁止**用扣理智／扣体力顶替，**禁止**新建状态枚举成员 | 卡该**一条分支**；**不卡**同一条里的毒素伤害分支（`POISON` B4 已存在） |
| 仓储减缓的**作用轴**两稿各给一轴 | **`OPEN-0231`**（本批 L4 新立） | `013`/`014` 的减缓入参**只收来源行 ID**；`SPOIL-EXCEPT-*` 相关行组留空；**本层不择轴**（轴与值归 `MOD-BLD` 的只读读数） | 只卡**有仓储减缓**那一条路径；`SlowdownSourceRowId` 为空即无减缓 ⇒ 无仓储路径可跑 |
| 烘干架同轴两值（两稿相差 2 倍且已被 `[已定]` 食谱表消费） | **`OPEN-0232`**（本批 L4 新立） | 同上（`SPOIL-EXCEPT-*` 的烘干一行留空）；缺行即 `SEQ-BOOT` 断言报号，**本层不择值**（R12） | 同上 |
| 周期性扣血走不走伤害管线、类型实参填什么 | **`OPEN-0228`**（B4 立） | **不在本模块**：饥饿归零扣 HP 属 `MOD-CHR` 的 `API-CHR-007` 归零位 → `MOD-CHT`；`API-FOOD-015` **只出三类贡献项、不含扣血** | 不阻塞本模块（B9 开工前需与 `OPEN-0229` 同批裁口径） |
| 体力恢复式 `1 + (体质调整值 ÷ 5)` 的取整口径 `[待定]` | **`OPEN-0223`**（B3 立，B7 已收口存档侧） | 撑胀的"体力恢复修正"以**千分比贡献项**交出，取整归 `API-CHR-009` 的 `RoundingMode` 列；**本层不择一** | 不阻塞：贡献项形状已定，裁决后只填一行 |
| 制作域账目未收敛（171 vs 213） | **`OPEN-0179`** ★需用户拍板（已约定延后） | 食谱行以 ↑ `需/22-food 第 6 节` 为准，**本模块不建账目**；数据管线按"表为准"（`ADR-S-0012` D-2） | 不阻塞契约，阻塞**食谱行数** |
| 一切行值（恢复量／概率／倍率／时长／系数／档边界） | **`OPEN-0008`**（需求层 ✅已决·**执行已完成**〔需求库第二十八批 `ADR-0029`〕；食谱/食物**业务表**各 63 行已建成可导入〔恢复量公式 vs 表值差异 ⛔`OPEN-0239`，表值按源稿实点〕，但本表是**本层技术配置表**，其行值仍留空待内容导入批次） | `DT_FoodCfg` 十组行**只定列与行 ID 形状**；缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认值（`ADR-S-0012` D-1） | 不阻塞契约，阻塞**可玩** |
| 理智各池贡献值与日增封顶 | `OPEN-0050`／`OPEN-0058`（B3 已立接缝） | `015` 的 `TYP-SANITY-CONTRIBUTION` 只出**池 = 生理、模式 = `SUSTAINED`、`SourceId = HUNGER-BAND`** 的形状，**值走 `HUNGER-EFFECT-*` 行并逐行 ⛔** | 不阻塞 |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0231`／`OPEN-0232`／`OPEN-0233` 三号的镜像登记在 `95-DECISION/97-OPEN-S.md`，需求层侧已由本批 L4 回流立号（`52-OPEN.md`）。
>
> **B8 复核后"不登记"的四项**（原列观察项，取证发现需求层**已定**或属**本层工程自决**，登记即造假缺口）：
> ① **三层腐坏的模型本身** —— ↑ `需/22-food 第 2.4 节` `[已定]`（2026-11-05 定案）已给三层、剧毒摄入判定、冷冻例外、罐装例外、不可腐坏清单、污物转化；`INT-CARCASS-SPOIL` 已**并入 ①层** ⇒ 归 B9。本层只切符号：`TYP-FOOD-LAYER` **三成员**（不建 `NORMAL`、**不建 `TOXIC`**——剧毒不占层位，建成员就会有人拿它当第四层）。
> ② **扫描式烹饪的高亮取值域** —— 需求层未列，但它是扫描结果的**三分划**（`READY`／`MISSING`／`BLOCKED`，互斥且完备）、**不承载任何游戏数值** ⇒ 属本层工程面自决（`61-enums` 第 2.8 节）；加第四档 = 改 `API-FOOD-001` 的后置条件，是 B14 的 UI 需求，**不是需求层缺口、不立号**。
> ③ **"预处理已完成"怎么存** —— ↑ `需/22-food 第 3.3 节` 已把「根茎（去泥后）」列为**独立食材行 ID** ⇒ 处理后的产物是**另一个行 ID**，"已完成"不是实例上的标志位；本层 `API-FOOD-008` 只比对实例 `RowId` 与 `PREPROC-*` 行声明的对象行，**零新增持久化字段**（`TYP-PREPROCESS-KIND` 七成员）。
> ④ **出菜与焦糊要不要到期项** —— 需求层无条文，`ADR-S-0014` D-2 推论三已在本层裁定为**全派生**（不投队列、不发沿、不开节拍）⇒ 属本层工程自决。
> **另需报告一项（不立号）**：↑ `需/11-world 第 6.2.1 节` 的八类存档范围**未列**"料理单调计数与出锅槽"，而 ↑ `需/22-food 第 1.4 节` 的单调递减跨日生效、↑ `需/21-building 第 4.2.1 节` 的"取消退还全部"要求出锅槽可还原 ⇒ 本层按**最小事实入档**（`SEC-FOOD` 一面两节点五字段），已报用户。

## 9. 可运行验收

**本卡不重抄 `GWT-FOOD-01`~`10`**（唯一落点在 `30-CONTRACT/39` 第 8 节，两处并存即第二事实源，L1 层内版）。本卡只补**模块卡层**的四条装配与归属判据：

- **GWT-FOOD-M1**（装配边界）：Given 全工程，When grep ① `AnjiaoSim` 的 `.Build.cs` 依赖列表 ② `MOD-FOOD` 内的 `SpawnActor|DestroyActor` ③ `UAnjiaoFoodSubsystem` 的注入点，Then ① 不含 UMG／Slate ② 命中 = 0（生成权唯一在 `MOD-BLD` 的表现层）③ 唯一命中装配根 `AnjiaoGame`。
- **GWT-FOOD-M2**（World 级理由可测）：Given 一锅料理在出锅前该设施被 `API-BLD-007(DOWNGRADE)` 降级（实例保留），When 查 `RUN-CRAFT-SLOTS`，Then 该槽**仍在**且 `ReadySimSeconds` 未变（降级不影响锅中料理）；Given 同一件被 `DEMOLISH` 整条移除，Then 该槽随实例移除且 `RefundPlan` **原额退还**、不留孤儿槽（`ARC-OWNERSHIP` D-5）。
- **GWT-FOOD-M3**（三面分家、增益位面零字段）：Given 全工程，When grep ① `MOD-FOOD` 内对 `RUN-FACILITY-*`／`RUN-SPOILAGE`／`RUN-INVENTORY` 的赋值点 ② `RUN-BUFF-SLOTS`／增益槽字段／"到期清空"实现 ③ `MOD-BLD` 内对 `RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY` 的赋值点，Then 三处命中均 = 0；料理增益只以 `BuffRowId` 转交 B11（`GWT-FOOD-10` 的模块卡侧镜像）。
- **GWT-FOOD-M4**（数值 owner 与计账方分家，I-9）：Given 一个日锚点，When 追 S4 的调用栈，Then `API-FOOD-016` **只返回四个参数**、当日总量与封顶的计账点只有 `API-CHR-DAILY` 一处；grep `MOD-FOOD` 内的"当日代谢总量"求值式命中 = 0（同一规则算两遍即违 I-9）。
