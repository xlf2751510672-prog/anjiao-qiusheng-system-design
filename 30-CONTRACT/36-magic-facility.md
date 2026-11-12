# 契约组：法术位与设施驱动契约组

<!--HEAD id="CG-MAGIC" kind="contract" status="设计中" max_lines="200"
  upstream="INT-SPELL-SLOT INT-SPELL-DC INT-CONCENTRATION INT-SPELL-COOLDOWN INT-HALF-CASTER INT-BUFF-SLOT INT-DRIVE INT-TIER INT-DURA-MODEL INT-FOOTPRINT INT-CRAFT-MULT INT-SPOILAGE-MODEL INT-PROJECTILE INT-HUNGER INT-VIGOR INT-GAME-DAY INV-02 INV-04 可运行必需"
  req_src="需/40-INTERFACE.md 第六节 需/20-SYSTEM/21-building.md 第 1.3 节 第 3 节 第 4.0.5 节 第 4.2.1 节 第 4.10 节 第 8 节 需/20-SYSTEM/24-equip-item.md 第 3.4.1 节 第 3.4.2 节 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="API-MGC-* API-BLD-001 API-BLD-002 API-BLD-003 API-BLD-004 API-BLD-005 API-BLD-006 API-BLD-007 API-BLD-008 API-BLD-009 API-BLD-010 API-BLD-011 API-BLD-012 API-BLD-013 API-BLD-014 API-BLD-015 API-BLD-016 API-BLD-017 API-BLD-018 API-BLD-019 API-BLD-020 API-BLD-DAILY API-BLD-DAILY-ASSESS EVT-BLD-001 EVT-BLD-002 EVT-BLD-003 EVT-BLD-004"
  consumes="MOD-MGC MOD-BLD MOD-FOOD MOD-ITEM MOD-CHR MOD-WRL MOD-SAV MOD-UI MOD-ECON"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0014-facility-production.md 60-DATA-MODEL/67-structs-facility.md 60-DATA-MODEL/61-enums.md 30-CONTRACT/32-attributes.md 30-CONTRACT/34-container-item.md 30-CONTRACT/39-food-craft.md 40-STATE/44-facility-equip-dura.md 50-SEQ/53-daily-tick.md 50-SEQ/55-craft-flow.md"
  blocks="OPEN-0008"
-->

> 本文件的定义体是 `API-MGC-*`／`API-BLD-*`／`EVT-BLD-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。
> **状态：分裂交付** —— BLD 半边 `[契约已定]`（2026-11-11 · B8），MGC 半边仍 `[未开工]`（归 B11）⇒ **整卡 HEAD 记 `[设计中]`**（L7：只有整卡 `[契约已定]` 才可整文件交实装；实装侧按**逐条**状态取用）。口径依据（时间单位读法、腐坏与进度全派生、到期队列兑现生产节拍、设施身份与生成权、`SEC-FACILITY` 面形状）在 `ADR-S-0014`，字段名在 `67-structs-facility`，本文件不重抄。
> ⚠ **准入范围**：本组**没有整条不准入实装的契约条**，只有**两条只准交一半**——① ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232` 使 `API-BLD-015` 只准交**来源行 ID 的读写**，倍率值与作用轴**零字段**（`SlowdownSourceRowId` 为空即无减缓 ⇒ 无仓储路径照常可跑）；② ✅已解除〔`ADR-0028`〕`OPEN-0233` 使 `API-BLD-020` 只准交**只读产能读数**，蒸汽房／隔离棚／焚化炉／剥皮架的"解除中毒／疾病""疾病不扩散""消除疾病源"三类**效果一律不实现**、`DT_FacilityCfg` 的 `MEDICAL-*` 组留空列。缺口关闭后**只填表**，签名与调用方一字不动。 🗂 **留痕（同批撤除一处误判）**：本节原有第①条「⛔`OPEN-0026` 使 `API-BLD-017` 整条停在 `[设计中]`」，经复核**撤除**——回收率需求层 `[已定]` 且有值（↑ `需/21-building 第 5.1 节 链 E`「战斗后现场回收 **40% 未损箭矢**」），`OPEN-0026` 的现状态只余**叠加上限数值仍留实装期**（↑ `需/50-DECISION/52-OPEN.md` 该号行）⇒ 该号卡的是 `MOD-ITEM` 的 `PROJ-CAP-*` 侧、**不在本组**。`API-BLD-017` 与 `API-BLD-011`~`013` **同型**：契约已定、只等内容批次落 `RECOVERY-*` 行值（⛔`OPEN-0008`）。结论与 `97-OPEN-S` 第二十二批"不登记"四项之② 一致（原写法属本层叙述错误，对齐 `ADR-S-0010` D-8 手法改正、原文留痕不删）。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-FOOTPRINT` | `[已定]` | `API-BLD-001 CanPlaceAt`（**占地判定唯一入口**） | 格键**形状**来自 `API-WRL-011`，**判定不在 `MOD-WRL`**（`ARC-OWNERSHIP` D-4）；多格占地与"残骸仍占格"都在本条 |
| `INT-TIER` | `[已定]` | `API-BLD-002`（新建／升级同一报价口）+ `TYP-FACILITY-TIER` | **无损耗层 L1**（↑ `ADR-0006`）；**升级不吃同类递增项**（↑ `需/21-building 第 3.3 节`），`N` 现算不落盘 |
| `INT-DRIVE` | `[已定]` | `API-BLD-008`/`010` + `TYP-DRIVE`（成员 B6 已列） | 五类驱动是**行常量、不落盘**；"火熄即停产"= `SM-FACILITY-STATE` 的**派生态**，不是状态位（`ADR-S-0014` D-3） |
| `INT-DURA-MODEL`(设施层) | `[已定 · 两层]` | `API-BLD-014`（**损耗层 L3 唯一 writer**）+ `SM-FACILITY-STATE`（`40-STATE/44`） | **损耗层 L2 零字段**（余量 = 燃料物品实例的 `Quantity`，每日税在 S3 扣一次）；与装备耐久**彻底解耦**（`ADR-S-0011` D-3） |
| `INT-CRAFT-MULT` | `[已定]`★ | `API-BLD-011`~`013`（**非料理生产链**）+ `RUN-FACILITY-SLOTS` | 料理侧归 `39`（`RUN-CRAFT-SLOTS`，两张槽表按 writer 分家）；工艺档在本组同样**只作分类与过滤标签，不参与乘法**（`ADR-S-0014` 备选 D） |
| `INT-SPOILAGE-MODEL` ③ | `[已定]` | `API-BLD-015 GetStorageSlowdown` + `RUN-FACILITY-STORAGE` | **只出来源行 ID、不出倍率值**；本组**不写** `RUN-SPOILAGE`（writer 唯一 = `MOD-ITEM`），只在其重绑时提供来源行 |
| `INT-PROJECTILE` | `[已定 · 初值待校准]` | `API-BLD-017 SettleProjectileRecovery` | **回收产出结算归本组**（消耗判定唯一入口在 `API-ITEM-017`，B5）；回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，行值随内容批次落 `RECOVERY-*`（⛔`OPEN-0008`）；**叠加上限 ⛔`OPEN-0026` 不在本条**（归 `MOD-ITEM` 的 `PROJ-CAP-*`） |
| `INT-HUNGER` / `INT-VIGOR` | `[已定]` | 建造／拆除／补料的体力与饥饿成本 → `API-CHR-009`／`API-CHR-008` | 本组**不写任何压力值**，只报 `CauseId`；开工前置查 `API-CHR-006`（体力为零无法开工、饥饿不足无法开工） |
| `INT-GAME-DAY` | `[已定]` | 一切工时／周期经 `API-WRL-007` 换绝对模拟秒；落成与周期完成投 `EXP-BUILD`／`EXP-PRODUCTION` | 单位读法见 `ADR-S-0014` D-1；**本组零新 `JOB-*`** |
| ⛔ **装备维修与保养的执行侧** | 报价侧 `[已定]`（B5） | `API-BLD-018`/`019` | 报价在 `API-ITEM-014`／`API-ITEM-015`，本组只**执行**并回写 `RepairCount`；**禁止**自建第二份维修公式（`GWT-ITEM-02` 同型） |
| ⛔ **医疗与防疫四件的效果侧** | 需求层无定义体（本批 L4 新立） | `API-BLD-020 GetMedicalReadout`（**只读产能**） | `OPEN-0233`；↑ `需/21-building 第 4.10 节`「疾病系统唯一的落点」一句与 ↑ `需/22-food 第 2.4 节`、↑ `需/24-equip-item` 的中毒条款并存 ⇒ 本组**不裁决**，只交产能读数 |
| ⛔ **逐件抗性档位值 / 行数据导入** | 前者 owner 已指派本批、后者已决未开工 | `DT_ItemCfg` 的 `MITIG-*` 组与 `DT_FacilityCfg` 全部行组：**列与行 ID 形状已定、值一律留空** | `OPEN-0226`／`OPEN-0008`；按 `ADR-S-0012` D-2，**行值与档位值同批落在内容导入那一批**，本批不填值、不编来源表 |

**通用约定**（本组共守，逐条不再重复）：
- 本组**零新 `JOB-*`**：建造落成走 `EXP-BUILD`、生产链周期完成走 `EXP-PRODUCTION`（两类别本批新增于 `10-ARCH/13` §3.1；B2 在 §3.2 预登记的「生产链进度推进 T2」由它兑现，**不发新号**）；损耗层 L3 按 `WEAR-L3-*` 行的**触发标签列**（`TYP-WEAR-TRIGGER` 四成员，`61-enums` 第 2.8 节）分派：`PER_PERIOD_DAY` → S3、`PER_SEASON` → 订阅 `EVT-WRL-004`、`PER_OUTPUT`／`PER_USE` → 对应入口调 `API-BLD-014`。**没有「每日一次」的统一节拍**（`ADR-S-0014` D-3）。
- **本组是「设施与生产链 Actor」的唯一 `SpawnActor`／`DestroyActor` 调用方**，且只落在表现层模块；`AnjiaoSim` 内 grep 命中 = 0（`ADR-S-0014` D-4，判据 `GWT-BLD-02`）。⚠ **范围由 B10 收窄**（原写"全工程唯一"）：**角色 Pawn 归 B15**（`SEQ-CHAR-CREATE`）、**怪物与地牢物件归 B13**（`MOD-DUN`／`MOD-ECO` 的表现侧），它们各自 spawn 自己的 Actor，**不经本组**；`AnjiaoSim` 内零 spawn 这条**不变**（`ARC-OWNERSHIP` D-3）。
- 一切工时、周期、回收率、系数、档边界一律 `↑` 需求层或走 `DT_FacilityCfg`：本组正文不出现任何具体点数与倍率（grep 到裸数字 = 违 L1，`GWT-BLD-05`）。重量 `double`（kg 制）、数量与工时 `int32`、比率千分比定点、时刻 `int64` 绝对模拟秒。
- **记号纪律**：一律写"损耗层 L2／L3"与"火源线（L1 线）"，**禁止**裸写 `L1`／`L2`／`L3`（↑ `需/21-building 第 4.0.5 节` 命名冲突警示）。

## 2. 定义体（BLD 半边）

### 2.1 建造面（↑ `需/21-building 第 3 节`）

#### API-BLD-001 / 002  `CanPlaceAt` ｜ `QuoteBuild`  [契约已定]
- 上游：↑ `INT-FOOTPRINT` · ↑ `需/21-building 第 3.1 节`（选位 → 预览 → 确认）· 第 3.2 节（体力）· 第 3.3 节（饥饿与同类递增项）· 第 3.4 节（分段）
- 签名：`TYP-PLACE-CHECK CanPlaceAt(FName RowId, TYP-FACILITY-TIER TargetTier, FAnjiaoCellKey AnchorCell)`；`TYP-BUILD-QUOTE QuoteBuild(FName RowId, TYP-FACILITY-TIER TargetTier, FAnjiaoCellKey AnchorCell)`
- 前置条件：**两者都是纯查询、零扣料、零占用**（预览免费且可撤销，↑ 第 3.1 节）；`002` 的报价同时服务**新建与升级**（`TargetTier` 高于现存即升级），同类递增项的 `N` 由同 `RowId` 的现存实例数**现算**
- 后置条件：`001` 返回逐格冲突清单与可放判定（含"残骸仍占格"与多格占地）；`002` 返回材料清单、工时、体力成本、饥饿成本、**是否可分段**（工时 ≥ 阈值才可分段，↑ 第 3.4 节）、**升级时递增项恒不生效**的标记位
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：`RowId` 缺行、`BUILD-*` 行缺失、锚点格键越出世界边界 → Development 断言并报号；**禁止**回退"默认可放"或"工时为零"
- 调用方清单：`MOD-UI`（选位与预览）、`SEQ-CRAFT`（`50-SEQ/55`）、`API-BLD-003`（开工前复核）
- ⛔ 缺口：`OPEN-0008`（行值）；`OPEN-0221`（区块边长）**不影响本条**——占地只用格键，不用区块键

#### API-BLD-003 / 004 / 005  `BeginBuild` ｜ `InterruptBuild` ｜ `FinishBuild`  [契约已定]
- 上游：↑ `需/21-building 第 3.1 节`（工时锁定可被打断）· 第 3.2 节（每满若干模拟秒扣一点体力、体力不足降速）· 第 3.4 节（材料开工时一次扣、体力按实际工时、饥饿仅落成时扣、被砸退料）
- 签名：`TYP-BUILD-QUOTE BeginBuild(FName RowId, TYP-FACILITY-TIER TargetTier, FAnjiaoCellKey AnchorCell)`；`TYP-BUILD-QUOTE InterruptBuild(int64 FacilityInstanceId, FName ReasonRowId)`；`TYP-FACILITY-READOUT FinishBuild(int64 FacilityInstanceId)`
- 前置条件：`003` 要求 `002` 的报价仍成立且**体力非零、饥饿达标**（查 `API-CHR-006`，不足即无法开工）；`004` 的 `ReasonRowId` 区分**玩家放弃**与**被砸**（两条退料率不同，↑ 第 3.1／3.4 节）；`005` 只准由 `EXP-BUILD` 的到期回调调用
- 后置条件：`003` = **一次扣全部材料**（经 `API-ITEM-002`，**原子**：任一料扣除失败即整单回滚）+ 发实例号 + 写 `OccupiedCells` + 经 `API-WRL-007` 写 `BuildDeadlineSimSeconds` + **投一项 `EXP-BUILD`**；`004` = 按 `ReasonRowId` 查退料率退还 + **重写截止时刻**（新截止 = `now + 剩余 × 降速系数`）或整条移除（放弃／被砸）+ 撤到期项；`005` = 清 `BuildDeadlineSimSeconds` 为哨兵 + **此时才扣一次饥饿**（经 `API-CHR-008`）+ 发 `EVT-BLD-002` + 同步 `RUN-FACILITY-STORAGE`（若该件是仓储宿主）
- 幂等 / 副作用：三条均非幂等；副作用 = 写 `RUN-FACILITY-INSTANCE` + 改库存 + 扣压力（经 `MOD-CHR` 的唯一入口）+ 投／撤到期队列 + 发事件。**体力按实际工时结算**（经 `API-CHR-009`），**不预扣**
- 失败语义：实例号不存在、`BUILD-*`／`DEMOLISH-*` 行缺失、`005` 被非回调方调用 → 断言并报号；**禁止**把"进度"存成累计工时或剩余量（`ADR-S-0014` D-2 推论三）
- 调用方清单：`MOD-UI`、`SEQ-CRAFT`、`JOB-EXPIRY-TICK`（`005` 的唯一合法驱动方）、B12 的聚落袭击结算（`004` 的被砸路径）
- ⛔ 缺口：袭击判定与选中权重归 B12；动作锁定与"工时锁定期间能否移动"**B10 已交门控半边**（`API-INP-001`／`003`；移动的执行归 B14）

#### API-BLD-006 / 007  `QuoteTeardown` ｜ `ExecuteTeardown`  [契约已定]
- 上游：↑ `需/21-building 第 3.5 节`（拆除／清理砸毁残骸／降级三条路径，各有独立工时与退料率）
- 签名：`TYP-BUILD-QUOTE QuoteTeardown(int64 FacilityInstanceId, TYP-TEARDOWN-MODE Mode)`；`TYP-FACILITY-READOUT ExecuteTeardown(int64 FacilityInstanceId, TYP-TEARDOWN-MODE Mode)`
- 前置条件：`Mode` ∈ 拆除／清理残骸／降级三成员（`61-enums` 第 2.8 节）；**降级只退该级升级所用材料的一部分**，不是"退回上一档的全部建价"
- 后置条件：`007` = 扣工时对应的体力（经 `API-CHR-009`）+ 按 `DEMOLISH-*` 行退料（经 `API-ITEM-001`）+ 改 `Tier`／`IsRubble` 或整条移除 + 撤该件名下所有到期项与槽 + 同步 `RUN-FACILITY-STORAGE` + 发 `EVT-BLD-001`
- 幂等 / 副作用：非幂等；副作用同上。**清理残骸后整条实例移除**（发号器**不回退**）
- 失败语义：对非残骸件调"清理残骸"、对最低档调"降级"、`DEMOLISH-*` 行缺失 → 断言并报号；**禁止**静默改模式
- 调用方清单：`MOD-UI`、B12（袭击后的残骸清理提示）
- ⛔ 缺口：`OPEN-0008`（三组退料率的行值）

### 2.2 运行面

#### API-BLD-008 / 009  `GetFacilityReadout` ｜ `GetProductionReadout`  [契约已定]
- 上游：↑ `需/21-building 第 1.3 节`（两层损耗）· 第 5 节（生产链）· ↑ `ADR-S-0014` D-2/D-3
- 签名：`TYP-FACILITY-READOUT GetFacilityReadout(int64 FacilityInstanceId)`；`TYP-PRODUCTION-READOUT GetProductionReadout(int64 FacilityInstanceId)`
- 前置条件：**两者都是只读合计**；状态档（在建／运行／停产／残骸）由 `SM-FACILITY-STATE` 的守卫**现算**，损耗层 L2 余量由燃料物品实例的 `Quantity` **现算**
- 后置条件：`008` 出 `Tier`、状态档、损耗层 L3 逐维度读数（当前值 + 档 + 触发标签）、L2 槽余量与停产判定；`009` 出逐槽 `(配方行 ID, 完成绝对秒, 剩余派生读数, 投入清单)` 与并行槽数上限。**一律不落盘、不改状态**
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：实例号不存在、`WEAR-L3-*`／`PRODUCTION-*` 行缺失或档区间不连续 → `SEQ-BOOT` 断言并报号；**禁止**回退"永远运行"或"档位为空"
- 调用方清单：`MOD-UI`、`SM-FACILITY-STATE`（守卫）、`API-FOOD-001`/`002`（设施可用性校验）、`API-BLD-DAILY`（S3 对账）、`API-BLD-DAILY-ASSESS`（S6 的 F 档输入）
- ⛔ 缺口：`OPEN-0008`（逐维度行值）

#### API-BLD-010  `FeedFuel`  [契约已定]（**损耗层 L2 的唯一入口**）
- 上游：↑ `需/21-building 第 1.3 节`（"补料需一次工具动作"、"槽空了就不出活"）· ↑ `INT-DRIVE`
- 签名：`TYP-FACILITY-READOUT FeedFuel(int64 FacilityInstanceId, int64 ItemInstanceId, int32 Count)`
- 前置条件：投入件的行 ID 必须与该设施的驱动类相容（`PRODUCTION-*`／驱动列给出）；`Count ≥ 1`；**动作时长由 B10 已交的动作锁定执行**（`API-INP-001`）、**体力成本由本模块经 `API-CHR-009` 结算**（门控只读不扣，`ADR-S-0003` D-3），本条只回报"这是一次工具动作"
- 后置条件：写 `FuelSlotItemInstanceId`（换件即换指向，**旧件余量不并入**——并入等于自建第二份堆叠规则，归 `API-ITEM-004`）+ 从库存移除投入件（经 `API-ITEM-002`）+ 若此前为停产派生态则由下一次投料/产出自然恢复（**不写任何状态位**）
- 幂等 / 副作用：非幂等；副作用 = 写一个字段 + 改库存
- 失败语义：驱动类不相容、实例号不存在、槽已满（上限由行给） → 断言并报号；**禁止**静默截断投入量
- 调用方清单：`MOD-UI`、`SEQ-CRAFT`、`API-FOOD-003`（料理侧的耗材税**只经本条**，`MOD-FOOD` 不碰燃料）
- ⛔ 缺口：`OPEN-0008`（槽容量上限的行值）

#### API-BLD-011 / 012 / 013  `CommitProduction` ｜ `CancelProduction` ｜ `CollectProduction`  [契约已定]（**非料理生产链**）
- 上游：↑ `需/21-building 第 5 节`（生产链与输入输出总账）· 第 4.2.1 节（扣料原子性、取消退还）· ↑ `INV-04`
- 签名：`TYP-PRODUCTION-READOUT CommitProduction(FName RecipeRowId, int64 FacilityInstanceId)`；`TYP-PRODUCTION-READOUT CancelProduction(int64 FacilityInstanceId, int32 SlotIndex)`；`TYP-PRODUCTION-READOUT CollectProduction(int64 FacilityInstanceId, int32 SlotIndex)`
- 前置条件：`011` 要求料齐（**全部投入一次性齐备**）、槽空、设施非停产派生态；扣料顺序计划由 `API-BLD-016` 一次算出，`011` 只执行不重排
- 后置条件：`011` = 原子扣料 + 写 `InputPlan` + 经 `API-WRL-007` 写 `CompleteSimSeconds` + **投一项 `EXP-PRODUCTION`**；`012` = 按 `InputPlan` 原额退还 + 释放槽 + 撤到期项；`013` = 由到期回调**产出入库**（经 `API-ITEM-001`）+ 推进标为"每次产出"的损耗层 L3 维度（经 `API-BLD-014`）+ 发 `EVT-BLD-003`
- 幂等 / 副作用：三条均非幂等；副作用 = 写 `RUN-FACILITY-SLOTS` + 改库存 + 投／撤到期队列 + 推进 L3 + 发事件
- 失败语义：`011` **必须原子**（任一料扣除失败即整单回滚，禁止半成品）；`PRODUCTION-*` 行缺失、槽越界 → 断言并报号；**禁止**在 `013` 之外产出入库
- 调用方清单：`MOD-UI`、`JOB-EXPIRY-TICK`（`013` 的唯一合法驱动方）、`API-BLD-DAILY`（S3 对账补算，**走同一入口**）、`MOD-FOOD`（只读槽数上限）
- ⛔ 缺口：`OPEN-0008`（周期时长与投入产出行值）；**料理侧不走本三条**（归 `39` 的 `API-FOOD-003`~`005`）

#### API-BLD-014  `SettleWear`  [契约已定]（**损耗层 L3 的唯一 writer**）
- 上游：↑ `INT-DURA-MODEL`（设施层）· ↑ `需/21-building 第 1.3 节`（每个衰减维度独立数值）· ↑ `ADR-S-0014` D-3
- 签名：`TYP-FACILITY-READOUT SettleWear(int64 FacilityInstanceId, FName DimensionRowId, TYP-WEAR-TRIGGER Trigger)`
- 前置条件：**调用方只报维度与触发标签、不报数值**——每步量与档边界一律由本条查 `WEAR-L3-*` 行得出；`Trigger` 必须与该维度行声明的触发标签一致（`TYP-WEAR-TRIGGER`，`61-enums` 第 2.8 节；不一致即调用方用错了入口）
- 后置条件：写 `CurrentValue`（钳在行给的区间内）+ 必要时进位 `CycleCount` + 跨档时发 `EVT-BLD-004`（**只发沿**）+ 标为"每游戏日／每季"的维度重写 `NextDueSimSeconds`（经 `API-WRL-007`）。**按次失效／按批重养的维度靠 `CycleCount` 判，不投到期项**
- 幂等 / 副作用：非幂等（一次调用一次推进）；副作用 = 写 `RUN-FACILITY-WEAR` + 发沿事件
- 失败语义：`DimensionRowId` 不属该设施、`WEAR-L3-*` 行缺失或档区间不连续、触发标签不匹配（如把 `PER_OUTPUT` 报给一个 `PER_USE` 维度） → Development 断言并报号；**禁止**回退"推进量为零"
- 调用方清单：`API-BLD-DAILY`（S3，每游戏日维度）、`EVT-WRL-004` 订阅（每季维度）、`API-BLD-013`（每次产出）、`API-BLD-010`（每次使用型，如滤芯）
- ⛔ 缺口：`OPEN-0008`（逐维度的量与档边界）；**本条与 `API-ITEM-011` 无任何共用**（两套耐久彻底解耦，`ADR-S-0011` D-3）

### 2.3 仓储与产业面

#### API-BLD-015 / 016  `GetStorageSlowdown` ｜ `GetDeductionOrder`  [契约已定]（015 的**倍率值零字段**，✅已解除〔`ADR-0028`〕`OPEN-0231`/`0232`）
- 上游：↑ `INT-SPOILAGE-MODEL` ③（仓储乘算）· ↑ `需/21-building 第 4.2.1 节`（扣料顺序：背包 → 最近密封仓 → 分类柜 → 木箱 → 地窖，且同容器内优先临期）
- 签名：`TYP-SLOWDOWN-READOUT GetStorageSlowdown(int64 FacilityInstanceId)`；`TArray<TYP-INGREDIENT-USED> GetDeductionOrder(TArray<TYP-ITEM-AMOUNT> Need, FAnjiaoCellKey FromCell)`
- 前置条件：`015` **只出来源行 ID 与宿主容器行清单**，**不出倍率值、不出作用轴**；`016` 的族序由 `STORAGE-ORDER-*` 行给、"最近"由格键与 `OccupiedCells` **现算**、"同容器内优先临期"经 `API-FOOD-014` 的鲜度读数排序
- 后置条件：`015` 幂等只读；`016` 返回**逐料的取用计划**（容器行 ID + 物品实例号 + 数量），供 `API-FOOD-002`／`API-BLD-011` 一次算出后由执行侧**只执行不重排**
- 幂等 / 副作用：两者幂等，纯查询，无副作用（**016 不扣料**）
- 失败语义：`STORAGE-ORDER-*` 行缺失 → `SEQ-BOOT` 断言并报号；`SlowdownSourceRowId` **非空而倍率缺行 → 断言并报出 ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232`**，**禁止**按"倍率 = 1"继续跑（那等于宣布仓储无效）；`SlowdownSourceRowId` **为空即无减缓** ⇒ 该路径不受两号影响
- 调用方清单：`015` ← `API-ITEM-018`（投／重绑腐坏绑定）、`API-FOOD-013`（合成 span）；`016` ← `API-FOOD-002`、`API-BLD-011`
- ⛔ 缺口：`OPEN-0231`（作用轴：倍率乘在保质期上还是乘在剩余比例上）／`OPEN-0232`（逐件倍率值）；关闭后**只填 `SLOWDOWN-*` 行**，span 合成式与签名一字不动

#### API-BLD-017  `SettleProjectileRecovery`  [契约已定]
- 上游：↑ `INT-PROJECTILE` · ↑ `需/21-building 第 5.1 节 链 E`（战斗后现场回收 40% 未损箭矢，`[已定]`）· ↑ `需/21-building 第 8 节`（弹药产业）
- 签名：`TYP-RECOVERY-OUTCOME SettleProjectileRecovery(int64 FacilityInstanceId, TArray<int64> SpentInstanceIds)`
- 前置条件：回收率从 `RECOVERY-*` 行读；**消耗侧不在本组**（`API-ITEM-017` 是消耗判定的唯一入口，B5）；**叠加上限也不在本组**（⛔`OPEN-0026` 归 `MOD-ITEM` 的 `PROJ-CAP-*`）
- 后置条件：产出未损箭矢入库（经 `API-ITEM-001`）+ 推进该设施的损耗层 L3 维度（经 `API-BLD-014`）+ 发 `EVT-BLD-003`
- 幂等 / 副作用：非幂等；副作用 = 改库存 + 推进 L3 + 发事件
- 失败语义：`RECOVERY-*` 行缺失 → `SEQ-BOOT` 断言并报出 **`OPEN-0008`**，**不猜回收率**；对非弹药件调用 → 断言
- 调用方清单：`MOD-UI`（弹药产业界面）、`API-BLD-013`（作为一条产业配方时**不走本条**，走通用生产链）
- ⛔ 缺口：`OPEN-0008`（`RECOVERY-*` 行值随内容批次落表）——与 `API-BLD-011`~`013` 同型，接缝形态 = 空列 + 断言报号，**签名可交实装**

#### API-BLD-018 / 019  `ExecuteRepair` ｜ `ExecuteMaintenance`  [契约已定]（**执行侧；报价不在本组**）
- 上游：↑ `需/24-equip-item 第 3.4.1 节`（锻打台／缝纫架、工时、驱动、体力）· 第 3.4.2 节（保养四动作）· ↑ `ADR-S-0011` D-3
- 签名：`TYP-FACILITY-READOUT ExecuteRepair(int64 FacilityInstanceId, int64 ItemInstanceId)`；`TYP-FACILITY-READOUT ExecuteMaintenance(int64 FacilityInstanceId, int64 ItemInstanceId, TYP-MAINT-ACTION Action)`
- 前置条件：**成本一律取自 `API-ITEM-014 QuoteRepair`／`API-ITEM-015 ApplyMaintenance` 的报价**，本组**不得自建第二份公式**；设施可用性、驱动类相容、工时与体力由本组校验并扣（经 `API-CHR-009`）
- 后置条件：扣材料与工时对应体力 + **回写 `RepairCount`**（这是 `MOD-ITEM` 之外唯一被允许改的装备侧字段，且**只能加一**，`GWT-ITEM-02`）+ 耐久值的实际恢复**仍经 `API-ITEM-011` 之外的维修路径由 `MOD-ITEM` 执行**——本组只回报"执行成功"，**不直接写 `CurrentDura`**；同步推进该设施的损耗层 L3 维度
- 幂等 / 副作用：非幂等；副作用 = 改库存 + 扣体力 + 回写一个计数字段 + 推进 L3 + 发 `EVT-BLD-003`
- 失败语义：报价与执行之间状态变化（件已被损毁丢弃、材料已被移走） → **整单回滚**并断言报号；**禁止**扣了材料不修
- 调用方清单：`MOD-UI`（维修面板的"执行"按钮）、`MOD-CLS`（职业能力触发的保养）
- ⛔ 缺口：✅已解除〔`ADR-0028`〕`OPEN-0230`（`TOOL_USE` 次数轴）使"维修是否重置次数计数"无法判定 ⇒ 本组**不重置 `ToolUseCount`**（不猜）；`MITIG-*` 档位值 ✅已解除〔`ADR-0028`〕`OPEN-0226` 与本两条无关（那是装备抗性，不经维修）

#### API-BLD-020  `GetMedicalReadout`  [契约已定]（**只读产能；效果侧 ✅已解除〔`ADR-0028`〕`OPEN-0233` 不实现**）
- 上游：↑ `需/21-building 第 4.10 节`（绷带制作架／手术台／★草药蒸汽房／隔离棚／焚化炉）· ↑ `需/22-food 第 2.4 节`（污物转化）
- 签名：`TYP-MEDICAL-READOUT GetMedicalReadout(int64 FacilityInstanceId)`
- 前置条件：**只出产能与工时读数**（该件能做哪些配方行、每周期时长、并行槽数、驱动类）；**不出任何"解除中毒／疾病""疾病不扩散""消除疾病源"的效果字段**
- 后置条件：幂等只读；剥皮架与焚化炉的**产物去向**（骨灰、生皮）走通用生产链（`API-BLD-011`~`013`），本条不重复实现
- 幂等 / 副作用：幂等，纯查询，无副作用
- 失败语义：`MEDICAL-*` 组为空列时**本条仍可跑**（它不读该组）；若调用方请求效果读数 → `SEQ-BOOT` 断言并报出 **`OPEN-0233`**，**禁止**回退"效果为零"或"必定成功"
- 调用方清单：`MOD-UI`（医疗界面）、B11（四条法术的落点核对）
- ⛔ 缺口：**`OPEN-0233`** —— 疾病状态无定义体；↑ `需/21-building 第 4.10 节`「疾病系统唯一的落点」一句与 ↑ `需/22-food 第 2.4 节`、↑ `需/24-equip-item` 的中毒条款并存（**已报用户，本层不裁决**，R12）。关闭后**只填 `MEDICAL-*` 行 + 在 B11 与 `39` 各接一条后果路径**，本条签名不变

### 2.4 日结算（`SEQ-DAILY-TICK` 的 S3 与 S6）

#### API-BLD-DAILY  `DailySettlement(AnchorSimSeconds)`（= **S3**）｜ API-BLD-DAILY-ASSESS  `AssessSettlement(AnchorSimSeconds)`（= **S6**）  [契约已定]
- 上游：↑ `50-SEQ/53-daily-tick.md` 第 2 节 S3／S6 · ↑ `INV-04` · ↑ `需/21-building 第 3.6.2 节`（F0–F3 双因子）· 第 6.3 节（住所品质）
- 签名：`TYP-BLD-DAILY-OUTCOME DailySettlement(int64 AnchorSimSeconds)`；`TYP-ASSESS-OUTCOME AssessSettlement(int64 AnchorSimSeconds)`
- 前置条件：幂等键 = S0 的 `AnchorSimSeconds`（重放短路）；**S3 不是第二条生产结算路径**（I-9）
- 后置条件：**S3 只做三件可断言的事**——① 对账与补算：断言所有 `Settler = MOD-BLD` 且 `Deadline ≤ AnchorSimSeconds` 的 `EXP-BUILD`／`EXP-PRODUCTION` 项均已结算，未结算的**经 `API-BLD-005`／`API-BLD-013` 同一入口补算**（不另开链）② **损耗层 L2 的每日税扣一次**（经 `API-ITEM-002` 从燃料实例扣，槽空即停产派生态）③ **损耗层 L3 里触发标签为 `PER_PERIOD_DAY` 的维度**推进（经 `API-BLD-014`；其余三类各挂自己的入口，本步**不得**代劳），并回报"N 项未完成"给 S8。**S6** 出 F 档双因子与住所品质的**输入面读数**（`Tier` 总和与件数），**结论与关系写入归 `MOD-ECON`（B12）**，本组不写 `SM-SETTLEMENT-RELATION`
- 幂等 / 副作用：非幂等但**重放安全**（同一锚点第二次短路）；副作用 = 改库存（税）+ 写 `RUN-FACILITY-WEAR`（经 `014`）+ 补算到期项
- 失败语义：链内错误按 `53-daily-tick` 第 3 节处置（Development 断言、Shipping 跳过并计数）；**禁止**在 S3/S6 内调任何存档写入口（I-7）
- 调用方清单：`JOB-DAILY-TICK`（唯一）
- ⛔ 缺口：F 档的**双因子边界值** ⛔`OPEN-0008`（`ASSESS-*` 行）；每游戏夜项（袭击概率）**不在本链**（走相位档，I-9）

## 3. 本组事件（`EVT-BLD-*`）

| `EVT-*` | 载荷（`TYP-*`，禁止塞裸数值） | 发布方 | 主要订阅方 |
|---|---|---|---|
| `EVT-BLD-001` `OnFacilityStateChanged` | `TYP-FACILITY-STATE-CHANGED`（设施实例号 + 行 ID + 前后状态档 + 绝对时刻） | `MOD-BLD`（`SM-FACILITY-STATE` 的跨档沿，唯一发布点） | `MOD-UI`、`MOD-FOOD`（设施可用性）、`MOD-ECON`（B12 的 F 档重判） |
| `EVT-BLD-002` `OnBuildFinished` | `TYP-BUILD-FINISHED`（设施实例号 + 行 ID + `Tier` + 绝对时刻） | `MOD-BLD`（`API-BLD-005`） | `MOD-UI`、`MOD-ECON`（B12）、`MOD-SAV`（诊断导出，不存载荷） |
| `EVT-BLD-003` `OnProductionCompleted` | `TYP-PRODUCTION-COMPLETED`（设施实例号 + 配方行 ID + 成品实例号清单 + 绝对时刻） | `MOD-BLD`（`API-BLD-013`／`017`／`018`） | `MOD-UI`、`MOD-FOOD`（食材入膳校验）、`MOD-ECON`（B12 供需） |
| `EVT-BLD-004` `OnFacilityWearBandChanged` | `TYP-FACILITY-WEAR-CHANGED`（设施实例号 + 维度行 ID + 前后档 + 绝对时刻） | `MOD-BLD`（`API-BLD-014` 的跨档沿） | `MOD-UI`（荒凉感提示）、`SM-FACILITY-STATE`（守卫重判） |

**发布纪律**：① **只发跨档沿与落成／产出事实**，不发每帧进度、不发每次 L3 推进；订阅方禁止轮询 `BuildDeadlineSimSeconds` 或 `CurrentValue` 自己做沿检测（同 `ADR-S-0009` D-2 手法）。② 载荷只带**身份 + 数值 + 绝对时刻**，不带"该怎么反应"——停产之后怎么办归 `SM-FACILITY-STATE` 的守卫与 `MOD-UI`，袭击后果归 B12。③ 快进期间跨多个档 → **只发最终档的一条沿**；但到期项**逐项各发一条** `EVT-BLD-003`（产出是玩家要逐件看见的事实）。④ 事件载荷**一律不落盘**（`67-structs-facility` 第 2.7 节）。

## 8. 可验收断言（GWT-BLD-*，交实装转自动化测试）

- **GWT-BLD-01**（零新 `JOB-*`）：Given `MOD-BLD`，When grep `JOB-` 与任何 `FTimerHandle|SetTimer|Tick(` 驱动的周期结算，Then 命中 = 0；建造落成能在 `RUN-EXPIRY-QUEUE` 找到 `EXP-BUILD` 项、生产链周期完成能找到 `EXP-PRODUCTION` 项、损耗层 L3 的每季维度能挂到 `EVT-WRL-004`。
- **GWT-BLD-02**（生成权唯一，`ADR-S-0014` D-4；**范围 B10 收窄**）：Given 一次**设施**放置／拆除，When grep 该调用链上的 `SpawnActor|DestroyActor`，Then 全部命中 `MOD-BLD` 的表现层实现（**不得**据此断言"全工程只有 `MOD-BLD` 能 spawn"——角色 Pawn 归 B15、怪物与地牢物件归 B13）；`AnjiaoSim` 模块内命中 = **0**（这条仍是全工程口径）；任一 `RUN-*` 字段里 grep `TObjectPtr|AActor\*` 命中 = 0。
- **GWT-BLD-03**（派生量不落盘）：Given 全工程，When grep `RUN-FACILITY-*`／`RUN-CRAFT-SLOTS`／`RUN-FOOD-MONOTONY` 中名为 `67-structs-facility` 第 4 节所列的派生字段名，Then 命中 = 0。
- **GWT-BLD-04**（损耗层 L3 唯一 writer）：Given 全工程，When grep 对 `CurrentValue`／`CycleCount`／`NextDueSimSeconds`（L3 三字段）的赋值点，Then 全部命中 `API-BLD-014`；不存在第二条推进路径（含 `MOD-UI` 与 S3——S3 只能调 `014`）。
- **GWT-BLD-05**（无裸数值）：Given 本组正文、`20-MODULE/26` 与 `MOD-BLD` 实现，When grep 工时／回收率／倍率／系数／档边界类字面量（不含 `[技术值]` 与行 ID），Then 命中 = 0；每个数都能指到 `↑` 或 `DT_FacilityCfg` 的一行。
- **GWT-BLD-06**（两套耐久不共用）：Given `MOD-BLD`，When grep `TYP-DURA-BAND`／`CurrentDura`／`API-ITEM-011`／`SM-EQUIP-DURA`，Then 命中 = 0（唯一例外：`API-BLD-018` 回写 `RepairCount` 一处，且只能加一）。
- **GWT-BLD-07**（接缝不猜值）：Given `DT_FacilityCfg` 的 `SLOWDOWN-*`／`MEDICAL-*`／`RECOVERY-*` 三组为空列，When 启动 `SEQ-BOOT` 并分别触发 ①一次带仓储的腐坏结算 ②一次医疗效果读数请求 ③一次弹药回收，Then 三处分别断言失败并报出 `OPEN-0231`／`OPEN-0232`、`OPEN-0233`、`OPEN-0008`；**不得**按任何默认值继续跑（L3）。
- **GWT-BLD-08**（三轨等价）：Given 同一起点，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的设施状态档、在建进度、L3 逐维度值、槽内容、到期项结算次数逐项相等；快进跨越 N 个到期时刻 → 到期项恰结算 N 次。
- **GWT-BLD-09**（扣料原子 + S3 不是第二条路径）：Given 一次投入清单里有一件在扣除途中被移走，When 调 `API-BLD-011`，Then 整单回滚、库存逐项等于调用前、槽仍为空；Given 一个锚点，When 连续两次调 `API-BLD-DAILY`，Then 第二次短路且 L2 税**只扣一次**。
- **GWT-BLD-10**（发号器确定性）：Given 一局存档，When 读档 → 再存 → 再读档，Then `FacilityInstanceId` 集合与 `NextFacilityInstanceId` 逐项不回退、不撞号，且与 `SEC-ITEM.NextInstanceId` **互不影响**（两台发号器各自单调）；When 打乱 `Instances` 顺序后重跑任一结算，Then 结果逐项相等（一切判定按实例号升序）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*`）；给未定项拍值（L3）——本组红线四条：**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0231` 择作用轴**、**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0232` 填倍率值**、**不得给 ✅已解除〔`ADR-0028`〕`OPEN-0233` 编疾病／防疫效果或"解除中毒"的实现**、**不得给 ⛔`OPEN-0008` 提前落任何行值（含 `RECOVERY-*` 的回收率）**。
- 裸写 `L1`／`L2`／`L3`（记号冲突，↑ `需/21-building 第 4.0.5 节`）；把**升级线号**当损耗层号引用；给设施加任何 HP 条、结构耐久、失修档或损毁档（↑ `ADR-0006`：**无损耗层 L1**）；把损耗层 L3 与装备耐久共用 HP、公式、档位枚举或状态机；在 `API-BLD-014` 之外推进 L3；在 `API-BLD-018` 之外回写 `RepairCount`，或直接写 `CurrentDura`。
- 给损耗层 L2 建 next-due 字段或余量字段（`ADR-S-0014` D-3）；把"停产"实现为落盘状态位而不是派生态；新开 `JOB-*`，或为建造／生产／L3 各开一个节拍；把到期时刻存成"剩余量"或"累计工时"而非绝对模拟秒；在 `AnjiaoSim` 内使用实时秒（`ADR-S-0008` D-5）。
- 用格键、数组下标或 `TObjectPtr<AActor>` 当设施身份；用 `FString` 传档位、维度、驱动类或原因；在 S3/S6 内调存档写入口（I-7）；在 S3 里做日代谢（S4）、腐坏对账（S2，归 `39`）、袭击判定（每游戏夜的相位档，归 B12）；写 `SM-SETTLEMENT-RELATION`（归 B12）。
- 写料理侧的制作与进食（归 `39`）；写 `RUN-SPOILAGE` 任何字段（writer 唯一 = `MOD-ITEM`）；写增益位面（归 B11）；写经济定价与交易（归 B12）；写尸体四阶段（归 B9）；写 `UCLASS` 名与宿主细节（归 `20-MODULE/26` 第 4 节）；**MGC 半边（`API-MGC-*`）在本批零改动**——`RUN-SPELL-SLOTS`、`SM-CONCENTRATION`、DC 纯函数、`TYP-CASTER-KIND` 全部归 B11，本批**不预占号、不写接缝正文**（L3）。
