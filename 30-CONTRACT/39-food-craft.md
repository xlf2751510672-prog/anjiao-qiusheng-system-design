# 契约组：食谱·制作·进食·腐坏结算契约组

<!--HEAD id="CG-FOOD" kind="contract" status="契约已定" max_lines="200"
  upstream="INT-CRAFT-MULT INT-HUNGER-RATE INT-SPOILAGE-MODEL INT-BUFF-SLOT INT-HUNGER INT-VIGOR INT-SANITY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-GAME-DAY INT-CARCASS-SPOIL FORM-STACK-01 INV-01 INV-02 INV-04 可运行必需"
  req_src="需/40-INTERFACE.md 需/20-SYSTEM/22-food.md 第 1 节 第 2.4 节 第 2.5 节 第 2.6 节 第 3 节 第 5 节 第 6 节 需/20-SYSTEM/21-building.md 第 4.2.1 节 第 4.2.2 节 需/10-CORE/12-character.md 第 3.5.1 节"
  provides="API-FOOD-001 API-FOOD-002 API-FOOD-003 API-FOOD-004 API-FOOD-005 API-FOOD-006 API-FOOD-007 API-FOOD-008 API-FOOD-009 API-FOOD-010 API-FOOD-011 API-FOOD-012 API-FOOD-013 API-FOOD-014 API-FOOD-015 API-FOOD-016 API-FOOD-DAILY EVT-FOOD-001 EVT-FOOD-002 EVT-FOOD-003 EVT-FOOD-004"
  consumes="MOD-FOOD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0014-facility-production.md 60-DATA-MODEL/67-structs-facility.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/63-table-mapping.md 30-CONTRACT/34-container-item.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 50-SEQ/53-daily-tick.md 50-SEQ/55-craft-flow.md"
  blocks="OPEN-0008 OPEN-0179"
-->

> 本文件的定义体是 `API-FOOD-*` / `EVT-FOOD-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。号段 `API-FOOD-001~099`／`EVT-FOOD-001~099` **由本批自己声明**（L10），此前本层任何文件不得引用该号段。
> 状态：`[契约已定]`（2026-11-11 · B8）。口径依据（时间单位读法、腐坏层全派生、生产周期落点、设施实例身份、存档面）在 `ADR-S-0014`，字段名在 `67-structs-facility`，枚举成员在 `61-enums` 第 2.8 节，本文件不重抄。
> ⚠ **准入范围**：本组**只有一条后果路径不准入实装**——✅已解除〔`ADR-0028`〕`OPEN-0233`（「疾病」全库零定义体）使 `API-FOOD-010` 的**"饮水风险 → 患病"一条分支**停在 `[设计中]`：该分支**只掷骰、不投递任何后果**（不建状态、不加 `TYP-*` 成员、不动 `API-CHR-007`）。同一条里的**毒素伤害分支照常可交实装**（`TYP-DAMAGE-TYPE.POISON` B4 已存在 ⇒ 与 `OPEN-0228` 的"无类型可填"不同型）。另有 ✅已解除〔`ADR-0028`〕`OPEN-0231`/`OPEN-0232`（仓储减缓的两轴互斥与烘干架同轴两值 ⇒ 只卡**有仓储减缓**那一条路径，`SlowdownSourceRowId` 为空即无减缓、span 直接取表内基准 ⇒ 无仓储路径可跑）、✅已解除〔`ADR-0028`〕`OPEN-0228`（归零扣 HP **不在本组**）、✅已解除〔`ADR-0028`〕`OPEN-0223`（体力恢复取整归 `API-CHR-009`）、⛔`OPEN-0179`（食谱账目，已约定延后）、⛔`OPEN-0008`（行数据导入的执行面）。缺口关闭后**只填表**，签名与调用方一字不动。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-CRAFT-MULT` | `[已定]` | `TYP-CRAFT-TIER`（B6 已落 `61-enums` 第 2.6 节）+ `TYP-FOOD-ROW.Tier` | **工艺档在本组只作分类与过滤标签，不参与任何乘法**——`TYP-FOOD-ROW.HungerRecover` 是"已含工艺倍率的成品基准值"（↑ `需/22-food 第 6.0 节`「恢复量全部由第 1.2 节公式推出」），再乘一次即重复计（判据 `GWT-FOOD-03`） |
| `INT-HUNGER-RATE` | `[已定]` | `API-FOOD-016` `GetDailyMetabolism()`（**纯参数出口**）→ 消费方 `API-CHR-DAILY`（S4） | 日代谢的**结算在 `MOD-CHR`、数值 owner 在本组**（`53-daily-tick` S4 已写明"`MOD-CHR` 只接受其调用参数"）；本组只出参数、**不计账**（封顶与长休倍率的计账唯一在 `API-CHR-DAILY`，同一规则算两遍 = 违 I-9） |
| `INT-SPOILAGE-MODEL` | `[已定]` | `API-FOOD-013`（② 层唯一结算方）+ `API-FOOD-014` 读数 + `EVT-FOOD-002` | **① 尸体层归 B9 `MOD-ECO`、③ 仓储减缓归 B8 `MOD-BLD`**；数据面（截止时刻、减缓来源行、结算方标签）在 `MOD-ITEM` 的 `RUN-SPOILAGE`（B5 已交，本组**只读不写**）；本组**零腐坏字段**（`ADR-S-0014` D-2） |
| `INT-CARCASS-SPOIL` | ⛔`[待立项]`（内容已并入 ① `[已定]`，`OPEN-0210` 降级） | **不在本组** | ↑ `需/40-INTERFACE.md` 独立条目待立项、内容已并入 `INT-SPOILAGE-MODEL` ① 层 ⇒ 尸体四阶段计时归 B9 `MOD-ECO`（`API-ECO-CARCASS`）；**基地卫生取消（`OPEN-0234`）⇒ 本组 `EVT-FOOD-002` 不再给 `MOD-ECO` 留卫生订阅口**（原留口撤除、留痕不删，与 `02`/`37` 同口径） |
| `INT-BUFF-SLOT` | `[已定]` | **本组零字段**（B11 接缝） | 料理增益位面归 B11 的 `RUN-BUFF-SLOTS`；本组只把"这道菜请求什么增益"以 `BuffRowId` 转交，**不持槽、不判共存、不做到期清空**（`GWT-FOOD-10`）；↑ `需/22-food 第 4.1 节` 的"吃无增益料理不清 buff"因此**不由本组实现** |
| `INT-HUNGER` / `INT-VIGOR` / `INT-SANITY` | `[已定]` | `API-FOOD-015`（缺粮档三类贡献项）+ `API-FOOD-010` 的进食注入 | 三压力的**闸门唯一在 `API-CHR-007`**、档位唯一在 `SM-HUNGER`（`40-STATE/41`）；本组只出贡献项与请求量，**不自建第二套档**、不比阈值 |
| `INT-DIE-ROLL` / `INT-DAMAGE-PIPELINE` / `FORM-STACK-01` | `[已定]` | 风险掷骰 → `API-CHT-DIE`；毒素伤害 → `API-CHT-DAMAGE`（`POISON`）；撑胀 → 贡献项 → `API-CHT-003`／`API-CHR-009` | `INV-01`/`INV-02` 的落点；本组**零随机数、零伤害自算、零叠加求值**（`GWT-FOOD-04`） |
| `INT-GAME-DAY` | `[已定]` | 单调窗口、腐坏 span、进食时长一律经 `API-WRL-007` 换算为**绝对模拟秒** | 需求层的"小时／游戏时"一律读作**游戏小时**（`ADR-S-0014` D-1）；`AnjiaoSim` 内禁实时秒、禁倒计时字段（`ADR-S-0008` D-5） |
| ⛔ **仓储减缓两轴互斥** | 需求层 `[已定]` 与 `[待定]` 各给一轴 | `API-FOOD-013`/`014` 的减缓入参**只收来源行 ID**；`DT_FoodCfg` 的 `SPOIL-EXCEPT-*` 行组留空 | `OPEN-0231`；本组不择轴、不填倍率（轴与值归 B8 `MOD-BLD` 的只读读数） |
| ⛔ **烘干架同轴两值** | 两稿相差 2 倍且已被 `[已定]` 食谱表消费 | 同上（`SPOIL-EXCEPT-*` 的烘干一行留空） | `OPEN-0232`；缺行即 `SEQ-BOOT` 断言报号 |
| ⛔ **「疾病」无定义体** | 需求层给了概率、没给后果本体 | `API-FOOD-010` 的**"饮水风险 → 患病"一条后果路径** `[设计中]` | `OPEN-0233`；**只掷骰、不投递**；禁止用"扣理智/扣体力"临时顶替患病 |
| ⛔ **周期性扣血的管线归属** | 需求层未表态 | **不在本组**：饥饿归零扣 HP 属 `MOD-CHR` 的 `API-CHR-007` 归零位 → `MOD-CHT` | `OPEN-0228`；本组 `API-FOOD-015` 只出三类贡献项，**不含扣血** |
| ⛔ **体力恢复取整** | 需求层 `[待定]` | 撑胀的"体力恢复修正"以贡献项交出，取整归 `API-CHR-009` | `OPEN-0223`；本组不择取整口径 |
| ⛔ **食谱账目 / 行数据导入** | 前者待用户拍板（已约定延后）、后者已决未开工 | 食谱行以 ↑ `需/22-food 第 6 节` 为准，本组不建账目；`DT_FoodCfg` 各组**只定列与行 ID 形状** | `OPEN-0179`／`OPEN-0008`；数据管线按"表为准"（`ADR-S-0012` D-2） |

**通用约定**（本组共守，逐条不再重复）：
- 本组**零新 `JOB-*`、且只向到期队列投腐坏一类**：腐坏走 `JOB-EXPIRY-TICK` 的 `EXP-SPOILAGE` 类别；**出菜与焦糊都是 `ReadySimSeconds` 与 `BURNT-*` 宽限行的派生读数，本组不投到期项、不开进度节拍**（`ADR-S-0014` D-2 推论三）——同 JOB 的 `EXP-PRODUCTION` 类别（本批新增，登记于 `10-ARCH/13` 第 3.1 节）**只服务非料理生产链**（周期完成 → 产出入库，归 `MOD-BLD`），B2 在 §3.2 预登记的「生产链进度推进 T2」即由它兑现，**不发新 `JOB-*` 号**（留痕手法同 `JOB-SPOILAGE-TICK`，口径见 `ADR-S-0014` D-3）；进食与取菜的时长走 B10 的动作锁定、单调窗口按绝对模拟秒现算（判据 `GWT-FOOD-01`）。
- **一切系数、概率、时长、档位边界一律 `↑` 需求层或走 `DT_FoodCfg`**：本组正文与实现里不出现任何具体点数、倍率与百分比（grep 到裸数字 = 违 L1，`GWT-FOOD-02`）。
- 重量用 `double`（kg 制，↑ `需/22-food 第 1.1.1 节`）；恢复量、理智、次数用 `int32`；比率型修正一律**千分比定点**（同 `ADR-S-0010` D-4）；时刻一律 `int64` 绝对模拟秒。
- `63-table-mapping` 第 2.2 节预留的读方占位名 `API-FOOD-CRAFT` **不是号段内 ID**，本组落地为 `API-FOOD-003`；该文件同批把占位名换成具体号（L2 无孤儿）。

## 2. 定义体

### 2.1 制作面（扫描式烹饪七步，↑ `需/21-building 第 4.2.1 节`）

#### API-FOOD-001 / 002  `ScanCraftableRecipes` ｜ `QuoteRecipe`  [契约已定]
- 上游：↑ `需/21-building 第 4.2.1 节`（① 扫描 → ② 匹配 → ③ 高亮 → ④ 选择）· ↑ `需/22-food 第 5.4 节`（扫描式烹饪是**全设施通用机制**：一套 UI 逻辑、五套过滤规则）· ↑ `需/22-food 第 6 节`（食谱表）
- 签名：`TYP-CRAFT-SCAN ScanCraftableRecipes(int64 FacilityInstanceId)`；`TYP-CRAFT-QUOTE QuoteRecipe(FName RecipeRowId, int64 FacilityInstanceId)`
- 前置条件：**两者都是纯查询、零扣料**；扫描半径、三档高亮的缺项数边界、逐设施的菜系过滤一律从 `DT_FacilityCfg` 的 `SCAN-*` 行与 `TYP-RECIPE-ROW.FacilityRowId` 读入，**不在代码里写死**；库存遍历经 `MOD-ITEM` 的只读面（`API-ITEM-001`/`003`），本组**不持容器索引**
- 后置条件：`001` 返回逐食谱的 `(行 ID, 高亮档, 缺项清单)`，档成员 = `TYP-CRAFT-HIGHLIGHT`；`002` 返回 `(逐料需求, 扣料来源计划, 节拍时长, 预计恢复读数)`——**扣料顺序计划**（背包 → 最近仓储 → 同容器内优先临期）在此一次算出，`003` 只执行不重排
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：设施实例号不存在、`SCAN-*` 行缺失、食谱行缺失 → Development 断言并报号；**禁止**回退"半径为 0"或"全部高亮"
- 调用方清单：`MOD-UI`（烹饪界面；**界面的增量刷新周期归 B14**，本组只保证"调用即得当期结果"）、`MOD-BLD`（设施可用性校验）
- ⛔ 缺口：`OPEN-0008`（`SCAN-*` 行值随内容导入落表）

#### API-FOOD-003 / 004 / 005  `CommitCraft` ｜ `CancelCraft` ｜ `CollectCraft`  [契约已定]
- 上游：↑ `需/21-building 第 4.2.1 节`（⑤ 扣料 → ⑥ 计时 → ⑦ 出菜；**扣料原子性**；取消退还）· ↑ `需/22-food 第 5.4 节`（投料即时**无动作成本**；取菜是**一次工具动作**；无人值守 → 焦糊）
- 签名：`TYP-CRAFT-COMMIT-REPORT CommitCraft(FName RecipeRowId, int64 FacilityInstanceId)`；`TYP-CRAFT-CANCEL-REPORT CancelCraft(int64 FacilityInstanceId, int32 SlotIndex)`；`TYP-CRAFT-COLLECT-REPORT CollectCraft(int64 FacilityInstanceId, int32 SlotIndex)`
- 前置条件：`003` 要求 `002` 的报价仍成立（料齐、出锅槽空、设施可用）——**全部食材一次性齐备才可开始**，不做"缺一点也能做"；`005` 的动作时长与体力成本由**动作锁定侧（B10）执行**，本组只回报"这是一次工具动作"（↑ `需/22-food 第 5.4 节`：锁的是取菜那次动作，不是整个人）
- 后置条件：`003` = 扣料（经 `API-ITEM-002`）+ 占一个出锅槽（`RUN-CRAFT-SLOTS`，writer = `MOD-FOOD`）+ 经 `API-WRL-007` 写**绝对出菜模拟秒**（不存剩余量）+ 记一份**退还计划**（`RefundPlan`，供 `004` 原额退还）+ 耗材税转 `MOD-BLD` 的损耗层 L2 入口（本组不扣燃料）；`004` = 按 `RefundPlan` 退还全部已扣料 + 释放槽（**无到期项可撤**）；`005` = 生成成品实例（经 `API-ITEM-001`）+ 按 `006` 求值 + 投腐坏绑定（经 `API-ITEM-018`）+ 发 `EVT-FOOD-001`。**节拍走完未取 → 焦糊**：`now ≥ ReadySimSeconds + BURNT-* 宽限` 即**派生**为焦糊（**不删槽、不丢料、不发事件、不投队列**），此后 `005` 的恢复与理智修正改走 `BURNT-*` 行、且**增益请求返回空集**；**进度条与剩余时长一律是 `ReadySimSeconds − now` 的派生读数**，本组不存进度、不开进度节拍（`ADR-S-0014` D-2 推论三）
- 幂等 / 副作用：三条均非幂等；副作用 = 写 `RUN-CRAFT-SLOTS` + 改库存 + 投腐坏绑定（仅 `005`，经 `API-ITEM-018`）+ 发事件；**本组不向 `RUN-EXPIRY-QUEUE` 投任何非腐坏项**
- 失败语义：槽已被占、料在扣除途中被移走、`BURNT-*` 行缺失 → 断言并报号；**`003` 必须原子**：任一料扣除失败即整单回滚，**禁止**留下半成品（↑ 第 4.2.1 节「避免玩家做出半成品后卡在锅里」）
- 调用方清单：`MOD-UI`（选菜／取消／取菜）、`MOD-BLD`（并行槽数与耗材税）、`SEQ-CRAFT`（`50-SEQ/55`，本批）
- ⛔ 缺口：**并行份数**是设施属性（锅内 1 道／多灶眼 3 道），走 `DT_FacilityCfg` 的槽数列，本组不写死；`OPEN-0008`

#### API-FOOD-006 / 007 / 008  `EvaluateMeal` ｜ `GetMonotonyFactor` ｜ `GetPreprocessReadiness`  [契约已定]
- 上游：↑ `需/22-food 第 1.2 节`（恢复公式与七条结算规则）· 第 1.3 节（饱腹系数）· 第 1.4 节（单调递减）· 第 2.5 节（六风味标签）· 第 2.6 节（七项预处理）
- 签名：`TYP-MEAL-VALUE EvaluateMeal(FName RecipeRowId, TArray<TYP-INGREDIENT-USED> ActualIngredients)`；`TYP-MONOTONY GetMonotonyFactor(FName RecipeRowId)`；`TYP-PREPROCESS-READINESS GetPreprocessReadiness(int64 InstanceId)`
- 前置条件：**三条都是纯函数**（同输入必得同输出）。`006` 的基准恢复量与理智修正**直接读 `TYP-FOOD-ROW` 的 `HungerRecover`／`SanityRecover` 两列**——↑ 第 1.2 节 那条公式是**该两列的生成口径，不是运行时求值式**，在 `AnjiaoSim` 内重算它即造出第二数值源（R1/L1）；单调五档系数、腐坏层修正、焦糊修正、封顶与最小用量走 `MONOTONY-*`／`SPOIL-BAND-*`／`BURNT-*`／`MEAL-CAP-*` 行
- 后置条件：`006` 出 `(饥饿恢复, 理智修正, HP 恢复, 保质期基准, 增益请求清单)`；**溢出部分如实报为浪费、不设过饱态**（↑ 第 1.2 节）；HP 恢复只对表内声明了它的料理非零。`007` 按 ↑ 第 1.4 节的**重置条件**现算：`now − LastIngestSimSeconds >` 窗口即计数归零，否则读 `ConsecutiveCount` 查档——**窗口长度换算成绝对模拟秒**（`ADR-S-0014` D-1），**次数落盘、系数不落盘**。`008` 出该件食材的 `(必需预处理清单, 已完成清单, 未做的后果 ID 清单)`；**预处理的执行走 `003`**（它就是一条 `TYP-RECIPE-ROW`，不是第二套动作系统）。⇒ **「已完成」不是实例上的标志位**：处理后的产物是**另一个行 ID**（↑ `需/22-food 第 3.3 节` 把「根茎（去泥后）」列为独立食材即此意），本条只比对实例的 `RowId` 与 `PREPROC-*` 行声明的对象行，**零新增持久化字段**（`61-enums` 第 2.8 节 `TYP-PREPROCESS-KIND`）
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：`MONOTONY-*`／`SPOIL-BAND-*`／`PREPROC-*`／`FLAVOR-*` 行缺失或档区间不连续 → `SEQ-BOOT` 断言并报号；**禁止**回退"系数 = 1.0"或"单调不递减"；**不计入递减的类别**（纯调味料／饮用水／应急生食）由 `MONOTONY-*` 的 FLAG 行表达，不是代码分支
- 调用方清单：`006` ← `005`（出菜求值）、`009`（进食报价）、`MOD-UI`（悬停显示本顿实际恢复量）；`007` ← `006`、`MOD-UI`（"吃腻 ×N" 角标）；`008` ← `002`（缺项标注）、`MOD-UI`
- ⛔ 缺口：`OPEN-0179`（食谱账目，已约定延后）；`OPEN-0008`（四组行值）

### 2.2 进食面

#### API-FOOD-009 / 010 / 011  `QuoteIngest` ｜ `IngestItem` ｜ `InterruptIngest`  [契约已定] · **010 的"饮水风险 → 患病"一条后果路径 `[设计中]`**（✅已解除〔`ADR-0028`〕`OPEN-0233`）
- 上游：↑ `需/22-food 第 3.2 节`（三档进食时长、锁定、可打断、打断的食物损失与理智惩罚）· 第 3.3 节（六档生食风险 + 饮水风险）· 第 3.4 节（与三大次生属性的交互）· 第 3.5 节（胃容量软限制）· ↑ `INV-01` `INV-02`
- 签名：`TYP-INGEST-QUOTE QuoteIngest(int64 InstanceId)`；`TYP-INGEST-OUTCOME IngestItem(int64 InstanceId)`；`TYP-INGEST-INTERRUPT InterruptIngest()`
- 前置条件：`009` 纯报价（时长档、预计恢复、风险档、是否触发撑胀），**动作锁定与输入门控归 B10**；`010` 要求 `009` 的报价仍成立、且 `014` 的层**不是腐败**、且无"污物"标签
- 后置条件：`010` 依次做六件事——① 消耗件数（`API-ITEM-002`）② 饥饿恢复（`API-CHR-008`，量由 `006` 出）③ 理智修正（`API-CHR-010` 的贡献项；**"每日 −N"型后果必须以 `SUSTAINED` 模式表达，不得写成一次性扣减**）④ **风险掷骰经 `API-CHT-DIE`**（`INV-01`；概率走 `RISK-*` 行，本组不自掷）⑤ 命中极高／禁止生食档的毒素伤害**经 `API-CHT-DAMAGE`、类型 `TYP-DAMAGE-TYPE.POISON`**（`INV-02`）⑥ 撑胀成立则投**移速比率贡献项**（→ `API-CHT-003`）与**体力恢复修正**（→ `API-CHR-009`）并绑一个绝对到期时刻——**撑胀不占增益位**（↑ 第 3.5 节 是软限制不是 buff，`INT-BUFF-SLOT` 的槽不给它）；末尾发 `EVT-FOOD-003`，并在单调计数跨档时发 `EVT-FOOD-004`。`011` 按 ↑ 第 3.2 节 扣食物损失与理智惩罚，损失量走 `INGEST-INTERRUPT-*` 行
- 幂等 / 副作用：`009` 幂等无副作用；`010`／`011` 非幂等（消耗 + 注入 + 掷骰流水进位 + 写 `RUN-FOOD-MONOTONY` + 发事件）
- 失败语义：实例不可入膳、`RISK-*`／`INGEST-*` 行缺失 → 断言并报号。**`OPEN-0233` 未关闭前，"饮水风险 → 患病"这一条只掷骰、不投递任何后果**（L3/L7，判据 `GWT-FOOD-07`）；**禁止**用扣理智或扣体力顶替患病，也**禁止**在本组新建状态枚举成员
- 调用方清单：`MOD-UI`（进食与打断）、`SEQ-*`（B10 动作锁定）、`MOD-CHR`（三压力注入的接收方）、`MOD-CHT`（毒素伤害与移速比率池）
- ⛔ 缺口：`OPEN-0233`（**局部阻塞**）；`OPEN-0223`（取整归 `API-CHR-009`）；`OPEN-0008`

#### API-FOOD-012  `GetSatietyReadout`  [契约已定]
- 上游：↑ `需/22-food 第 3.5 节`（撑胀 + 溢出浪费 + 单调递减三条软限制）· 第 1.4 节（UI 角标）
- 签名：`TYP-SATIETY-READOUT GetSatietyReadout()`
- 前置条件：**只读面板出口**——撑胀的成立判定（窗口内进食次数）与剩余时长在此现算，本组**不持"撑胀态"字段**
- 后置条件：出 `(是否撑胀, 撑胀到期绝对时刻, 逐道单调计数与当前系数, 最近一餐的溢出浪费量)`；**全部派生、一律不落盘**（落盘的只有 `RUN-FOOD-MONOTONY` 的两个事实字段）
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：`SATIETY-*` 行缺失 → 断言报号；**禁止**把"溢出浪费"实现为负面状态（↑ 第 1.2 节 明写"不设过饱负面状态"）
- 调用方清单：`MOD-UI`（角标与悬停）、`MOD-SAV`（读档不变式：撑胀到期时刻必须已结算或晚于存档时刻）
- ⛔ 缺口：`OPEN-0008`

### 2.3 腐坏结算面（`INT-SPOILAGE-MODEL` 的 ② 层）

#### API-FOOD-013 / 014  `SettleSpoilage` ｜ `GetFreshnessReadout`  [契约已定]
- 上游：↑ `INT-SPOILAGE-MODEL` ② 层 · ↑ `需/22-food 第 2.4 节`（三层 + 剧毒摄入判定 + 冷冻例外 + 罐装例外 + 不可腐坏清单 + 污物转化）· ↑ `ADR-S-0011` D-5（到期队列复用）
- 签名：`TYP-SPOILAGE-SETTLE SettleSpoilage(int64 InstanceId)`；`TYP-FRESHNESS-READOUT GetFreshnessReadout(int64 InstanceId)`
- 前置条件：**`013` 是 `EXP-SPOILAGE` 里 `Settler = MOD-FOOD` 的唯一结算入口**（`10-ARCH/13` 第 3.1 节），由 `JOB-EXPIRY-TICK` 回调驱动，本组**零新 `JOB-*`**；绑定明细（截止时刻、减缓来源行、结算方标签）由 `MOD-ITEM` 的 `RUN-SPOILAGE` 持有（B5 已交），本组**只读不写数据面**；`014` 允许查已腐败件（它没被删）
- 后置条件：**层与剩余比例是"当前模拟秒 vs 一条绝对截止时刻"的纯派生读数**（`ADR-S-0014` D-2）——span = `TYP-FOOD-ROW.ShelfLifeDays` 经 `API-WRL-007` 换算 × `SPOIL-EXCEPT-*` 的例外倍率 × `SlowdownSourceRowId` 指的减缓倍率，剩余比例 = `(Deadline − now) ÷ span`，层由 `SPOIL-BAND-*` 行查；**本组零腐坏字段、不持进度**。`013` 的副作用只有两项：发 `EVT-FOOD-002`（一次）+ 回报结算事实；**临期沿不发事件**（需求层对临期的三条后果——恢复打折、理智修正、增益失效——**全部在摄入时求值**，无订阅方需要在"变成临期的那一刻"被通知）。**剧毒不占层位、不占到期项**：它是 `010` 的摄入判定，由 `014` 现算"是否已过腐败沿 + N 日"给出。**冷冻例外**（跳过临期）与**罐装例外**（拉长保质期 + 额外倍率）由 `SPOIL-EXCEPT-*` 的 FLAG 行与倍率行表达，**不是代码分支**
- 幂等 / 副作用：`013` **按到期时刻幂等**（同实例同截止时刻重复调用只发一次事件，靠队列项被消费保证）；`014` 幂等纯查询
- 失败语义：`SPOIL-BAND-*`／`SPOIL-EXCEPT-*` 行缺失或档区间不连续 → `SEQ-BOOT` 断言并报号；**`SlowdownSourceRowId` 非空而减缓倍率缺行 → 断言并报出 `OPEN-0231`／`OPEN-0232`**，**禁止**按"倍率 = 1"继续跑（那等于宣布仓储无效）；`SlowdownSourceRowId` **为空即无减缓**，span 直接取表内基准 ⇒ 该路径不受两号影响；**不可腐坏**清单里的行**根本没有绑定**（表行差异，不是 `013` 的分支）
- 调用方清单：`013` ← `JOB-EXPIRY-TICK`（唯一驱动方）、`API-FOOD-DAILY`（S2 的对账补算，**走同一入口**）；`014` ← `002`（扣料优先临期）、`006`（层修正）、`010`（可入膳判定）、`MOD-UI`（鲜度条）
- ⛔ 缺口：`OPEN-0231`／`OPEN-0232`（只卡有仓储减缓那一条路径）；`OPEN-0008`

### 2.4 日结算与档值面

#### API-FOOD-DAILY  `DailySettlement(AnchorSimSeconds)`  [契约已定]（= `SEQ-DAILY-TICK` **S2**）
- 上游：↑ `INT-SPOILAGE-MODEL` · `50-SEQ/53` S2 行（**B8 已写实**）· ↑ `INV-04`
- 签名：`TYP-DAILY-OUTCOME DailySettlement(int64 AnchorSimSeconds)`
- 前置条件：幂等键 = S0 的 `AnchorSimSeconds`（已处理即短路，同 `API-CHR-DAILY`）
- 后置条件：**S2 不是第二条腐坏结算路径**（I-9 一周期一处结算）——它只做三件可断言的事：① **对账与补算**：断言所有 `Settler = MOD-FOOD` 且 `Deadline ≤ AnchorSimSeconds` 的 `EXP-SPOILAGE` 项均已结算，未结算的**经同一个 `API-FOOD-013` 入口补算**（不另开一条链）② **库存条目数只减不增**（S2 的声明判据）③ 回报"N 项未完成"给 S8 的汇总。**明确不做**：日代谢（S4 经 `016`）、生产产出（S3 经 `API-BLD-DAILY`）、基地卫生的"腐坏尸体 > N 日每晚扣理智"（**已由用户裁定取消 `OPEN-0234`，本作不采用卫生机制**；尸体四阶段腐坏计时仍归 B9 `MOD-ECO`，但与卫生惩罚解耦、且那是每游戏夜相位档不是日链）
- 幂等 / 副作用：按 `AnchorSimSeconds` 幂等；副作用 = 补算所经的 `013` 的副作用
- 失败语义：对账不平（有条目已过期却未结算且补算失败）→ Development 断言、Shipping 记入 S8 的未完成计数（同 `53-daily-tick` 第 4 节）；**禁止**静默把过期项标记为已结算
- 调用方清单：`JOB-DAILY-TICK`（唯一）
- ⛔ 缺口：-

#### API-FOOD-015 / 016  `GetHungerBandContributions` ｜ `GetDailyMetabolism`  [契约已定]
- 上游：↑ `需/12-character 第 3.5.1 节`（饥饿阈值表与逐档后果）· ↑ `需/22-food 第 3.1 节`（日代谢速率、昼夜分账、长休倍率、单日封顶）· ↑ `INT-HUNGER-RATE`
- 签名：`TYP-HUNGER-BAND-EFFECTS GetHungerBandContributions(TYP-PRESSURE-BAND Band)`；`TYP-METABOLISM-PARAMS GetDailyMetabolism()`
- 前置条件：**两条都是纯函数**；档成员一律用 B3 的 `TYP-PRESSURE-BAND`（**本组不建第二套饥饿档枚举**）；逐档值走 `DT_FoodCfg` 的 `HUNGER-EFFECT-*` 行组，日代谢四参数走 `METAB-*` 行组
- 后置条件：`015` 出**三类**贡献项——① 体力恢复倍率（千分比定点 → `API-CHR-009`）② 理智连锁（`TYP-SANITY-CONTRIBUTION`：池 = 生理、模式 = `SUSTAINED`、`SourceId = HUNGER-BAND` → `API-CHR-010`）③ 环位闸门位（→ `MOD-MGC`，B11）。**归零扣 HP 不在本组**——它属 `MOD-CHR` 的 `API-CHR-007` 归零位 → `MOD-CHT`（✅已解除〔`ADR-0028`〕`OPEN-0228`）。`016` 出**四个参数**（基础日代谢量、昼夜分账比、长休倍率、单日封顶值）交 `API-CHR-DAILY` 应用与计账，**本组不算当日总量**（I-9）
- 幂等 / 副作用：幂等，纯查询，无副作用；**读数一律不落盘**
- 失败语义：`HUNGER-EFFECT-*`／`METAB-*` 行缺失或档区间不连续 → `SEQ-BOOT` 断言并报号；**禁止**回退"无惩罚"或"代谢为 0"
- 调用方清单：`015` ← `JOB-PRESSURE-TICK`（B3）与 `MOD-CHR`——**档变化时由 `MOD-FOOD` 订阅 `EVT-CHR-001` 在饥饿档沿重注入／撤销，不得轮询**；`016` ← `API-CHR-DAILY`（S4，唯一）
- ⛔ 缺口：`OPEN-0228`（扣血侧）；`OPEN-0050`／`OPEN-0058`（理智各池贡献值与封顶，B3 已立接缝）；`OPEN-0008`

## 3. 本组事件（`EVT-FOOD-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-FOOD-001` `OnCraftCollected` | `TYP-CRAFT-COLLECTED`（设施实例号 + 食谱行 ID + 成品实例号清单 + 是否焦糊 + 绝对时刻） | `MOD-FOOD`（`API-FOOD-005`，唯一发布点） | `MOD-UI`（出锅提示）、`MOD-BLD`（产能与耗材税对账）、`MOD-SAV`（诊断导出，不存载荷） |
| `EVT-FOOD-002` `OnFoodSpoiled` | `TYP-FOOD-SPOILED`（实例号 + 行 ID + 结算前的层 + 绝对时刻） | `MOD-FOOD`（`API-FOOD-013` 的到期沿，唯一发布点） | `MOD-UI`、`MOD-BLD`（堆肥／炼金线的入料校验）。**留痕**：原列 `MOD-ECO`（基地卫生与污物去向，B9），因基地卫生经用户裁定取消（`OPEN-0234`）⇒ B9 撤除该订阅口（原文不删，R10 同规；与 `37` 第 111 行⑤同步） |
| `EVT-FOOD-003` `OnMealIngested` | `TYP-MEAL-INGESTED`（实例号 + 食谱行 ID + 风险档 + 是否撑胀 + 绝对时刻） | `MOD-FOOD`（`API-FOOD-010`） | `MOD-CHR`（三压力注入的沿）、`MOD-MGC`（环位闸门重判，B11）、`MOD-UI` |
| `EVT-FOOD-004` `OnMonotonyTierChanged` | `TYP-MONOTONY-CHANGED`（食谱行 ID + 前后次数 + 绝对时刻） | `MOD-FOOD`（`API-FOOD-010` 的计数沿，唯一发布点） | `MOD-UI`（"吃腻 ×N" 角标与悬停恢复量） |

**发布纪律**：① 载荷只带**事实**（谁、什么、何时），**不带结算结果**——`EVT-FOOD-003` 不带"这次恢复了多少饥饿值"（那是 `API-CHR-008` 的返回值，塞进载荷即成第二事实源）。② **临期沿不发事件**（层是派生读数，见 `013` 后置条件）；**出菜时刻本身也不发事件**（"可取"是派生读数），`EVT-FOOD-001` 发在**取菜**那一次调用——否则"没人来取"的料理会在一次快进里刷出成百条无人消费的事件（L2 无孤儿的反面）。若日后 UI 要弹"快坏了／做好了"提示，按 `ADR-S-0014` 复判触发 3 加沿，**不改现有签名**。③ 快进跨多个到期项 → **逐项各发一条**（与 `EVT-ITEM-004` 同口径：腐坏是玩家要逐件看见的事实）；但**同一道料理在快进中被吃多次**只发最终档的一条 `EVT-FOOD-004`。④ 载荷**一律不落盘**（`67-structs-facility` 第 3 节）。

## 8. 可验收断言（GWT-FOOD-*，交实装转自动化测试）

- **GWT-FOOD-01**（零新 `JOB-*`、只投一类到期项）：Given `MOD-FOOD`，When grep `JOB-` 与任何 `FTimerHandle|SetTimer|Tick(` 驱动的周期结算，Then 命中 = 0；When 枚举本组向 `RUN-EXPIRY-QUEUE` 投递的类别，Then **只有 `EXP-SPOILAGE` 一种**；出菜、焦糊、单调、撑胀四项均能按绝对模拟秒**现算**得出，`RUN-CRAFT-SLOTS` 与 `RUN-FOOD-MONOTONY` 里 grep `Progress|Remaining|IsBurnt|Factor` 命中 = 0。
- **GWT-FOOD-02**（无裸数值）：Given 本组正文、`20-MODULE/27` 与 `MOD-FOOD` 实现，When grep 恢复量／概率／倍率／时长／系数类字面量（不含 `[技术值]` 与行 ID），Then 命中 = 0；每个数都能指到 `↑` 或 `DT_FoodCfg` 的一行。
- **GWT-FOOD-03**（恢复量单一来源）：Given 全工程，When grep `TYP-FOOD-ROW.HungerRecover` 之外的恢复量求值式，以及 `TYP-RECIPE-ROW.CraftMult` 的运行时消费方，Then 前者命中 = 0（**公式不得在运行时重算**）、后者在料理求值路径上命中 = 0（**再乘一次即重复计**）。
- **GWT-FOOD-04**（骰子与伤害唯一入口，`INV-01`/`INV-02`）：Given 全工程，When grep `MOD-FOOD` 内的 `FMath::Rand|FRandomStream` 与任何 HP 加减，Then 两处命中均 = 0；风险掷骰全部经 `API-CHT-DIE`、毒素伤害全部经 `API-CHT-DAMAGE` 且类型实参恒为 `POISON`。
- **GWT-FOOD-05**（派生量不落盘）：Given 全工程，When grep `RUN-*` 中名为 `FreshnessBand|RemainingRatio|MonotonyFactor|MealValue|SatietyBand|IsBurnt|IsToxic` 的字段，Then 命中 = 0；持久化的食物面只有 `RUN-FOOD-MONOTONY` 的两个事实字段。
- **GWT-FOOD-06**（腐坏结算唯一入口）：Given 一件食材到期，When 追调用栈，Then 结算点只有 `API-FOOD-013`；`MOD-ITEM` 只持数据不结算、`API-FOOD-DAILY` 的补算也走同一入口（grep 第二条结算路径 = 0）。
- **GWT-FOOD-07**（接缝不猜值）：Given `DT_FoodCfg` 的 `SPOIL-EXCEPT-*`／`HUNGER-EFFECT-*`／`METAB-*` 三组为空列，When 启动 `SEQ-BOOT` 并分别触发 ①一次带仓储减缓的鲜度读数 ②一次缺粮档求值 ③一次日代谢取参 ④一次"饮水风险 → 患病"分支，Then 前三处断言失败并报出 `OPEN-0231`／`OPEN-0232`（第一处）、`OPEN-0008`（第二三处），第四处**掷骰后不产生任何状态变化**并报出 `OPEN-0233`；**不得**按任何默认值继续跑（L3）。
- **GWT-FOOD-08**（三轨等价）：Given 同一起点，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的腐坏结算次数、单调计数、撑胀到期、`EVT-FOOD-*` 条数逐项相等；快进跨越 N 个到期时刻 → `013` 恰被调 N 次。
- **GWT-FOOD-09**（S2 判据）：Given 一个锚点，When 连续两次调 `API-FOOD-DAILY`，Then 第二次短路；When 链跑完，Then 库存条目数相对 S1 时点**只减不增**，且不存在"已过期却未结算"的 `EXP-SPOILAGE` 项。
- **GWT-FOOD-10**（增益位零字段）：Given 全工程，When grep `MOD-FOOD` 内的 `RUN-BUFF-SLOTS`／槽位字段／"到期清空"实现，Then 命中 = 0；料理增益只以 `BuffRowId` 转交 B11（↑ `需/22-food 第 4.1 节` 的共存规则不由本组实现）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*` 或指到 `DT_FoodCfg` 的一行）；给未定项拍值（L3）——本组红线六条：**不得给 `OPEN-0233` 造疾病状态或用它顶替扣理智**、**不得给 `OPEN-0231` 择轴**、**不得给 `OPEN-0232` 择值**、**不得给 `OPEN-0228` 决定扣血走不走管线**、**不得给 `OPEN-0223` 择取整口径**、**不得给 `OPEN-0066`／`OPEN-0133` 在食物侧加容积或堆叠字段**。
- 在运行时重算 ↑ `需/22-food 第 1.2 节` 的恢复公式（那一列已由内容表给出）；把 `CraftMult` 再乘一遍；自建第二套饥饿档枚举（用 `TYP-PRESSURE-BAND`）。
- 自掷随机数（`INV-01`）；自算伤害或自建"毒素扣血"通道（`INV-02`）；在本模块求叠加或自实现"池内取最高"（唯一实现是 `API-CHT-003`）。
- 新开 `JOB-*`，或为腐坏／单调／撑胀各开一个节拍；把到期时刻存成"剩余量"而非绝对模拟秒；在 `AnjiaoSim` 内使用实时秒（`ADR-S-0008` D-5）。
- 持有增益位、判增益共存、做到期清空（归 B11）；写 `RUN-SPOILAGE` 的任何字段（writer 唯一 = `MOD-ITEM`，`ARC-OWNERSHIP` D-5）；在 S2 里做日代谢（S4）、生产产出（S3）或基地卫生（**已取消 `OPEN-0234`**，零实装、零相位档）。
- 用 `FString` 传风险档、层、工艺档或食谱身份（grep 到即违例）；把 `Readout`／`Band`／事件载荷塞进任何 `RUN-*`；用数组下标或 `TObjectPtr<AActor>` 当设施或物品身份（只准 `FName` 行 ID + `int64` 实例号，`ARC-OWNERSHIP` D-3）。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/29` 第 4 节）；在本文件写进食与取菜的动作锁定、输入门控（归 B10）；写设施占地校验、建造执行、耗材税与维修执行（归 `30-CONTRACT/36` 的 `API-BLD-*`）；写定价与交易（归 B12）；写尸体四阶段（归 B9）。
