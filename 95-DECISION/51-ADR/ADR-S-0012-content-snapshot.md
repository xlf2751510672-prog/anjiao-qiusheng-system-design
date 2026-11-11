# ADR-S-0012 · 内容表加载与只读快照口径：启动期一次成型 / 值拷贝不进模块依赖图 / 比率定点 / 静态内容零存档列 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0012" kind="adr" status="已接受" max_lines="200"
  upstream="INV-07 INV-08 INV-09 INT-WEIGHT-CAP INT-SLOT INT-QUALITY-TIER INT-SPOILAGE-MODEL INT-CRAFT-MULT TAB-ITEMS TAB-FOOD TAB-EQUIPMENT TAB-ASSETS 可运行必需"
  req_src="需/30-DATA/30-SCHEMA.md 需/01-IMPACT.md 需/40-INTERFACE.md 第四节"
  provides="ADR-S-0012 TYP-ITEM-ROW TYP-RECIPE-ROW TYP-FACILITY-ROW TYP-CREATURE-ROW TYP-SPELL-ROW TYP-FOOD-ROW TYP-EQUIP-ROW TYP-ITEM-AMOUNT TYP-DROP-ENTRY RUN-CONTENT-SNAPSHOT"
  consumes="MOD-ITEM MOD-BLD MOD-FOOD MOD-ECO MOD-ECON MOD-MGC MOD-DUN MOD-SAV MOD-UI"
  load_with="00-ENTRY 10-ARCH/14-data-pipeline.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/64-asset-binding.md 95-DECISION/51-ADR/ADR-S-0006-persistence.md 95-DECISION/51-ADR/ADR-S-0007-asset-strategy.md"
  blocks="OPEN-0008 OPEN-0133"
-->

**状态**：已接受（用户 2026-11-11 批准 B6 施工清单＝授权按本层推荐推进；本 ADR 只定"程序怎么长"，**不新增也不改动任何需求层数值**） ｜ **日期**：2026-11-11 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

需求层 `30-DATA/30-SCHEMA.md` 把八类表的**列契约**写死了（列名、类型、必填、说明），`01-IMPACT` 的 `INV-08` 又规定"数值只能来自 30-DATA 表或 40-INTERFACE 公式"。但从"文档里的一张表"到"运行时读到一个值"中间有五件事需求层不管、而 B6 不定就会各长一套：

- **加载时机**：谁在什么时候把 `DT_*` 变成内存里的东西？没有约定就会有人在 `Tick` 里现取、有人在首次使用时懒加载 → 首帧卡顿与"同一个值两次取到不同结果"。
- **快照形状**：给模块的是 `UDataTable*`、行指针、还是值拷贝？给前两者等于把可写入口发给全体模块（`INV-08` 直接破），而且 `UDataTable` 会进各模块的依赖图。
- **比率与浮点**：`craft_mult` 这类倍率列用 `float` 还是定点？`ADR-S-0010` D-4 已为叠加比率定了千分比定点，内容表若走浮点，两条路径的舍入结果必然不同。
- **作废列与未立项列**：`exposure_delta` 是留痕列（需求层明令"永不据此实现"），`slots` 是必填列但体积轨 `[待立项 · 首版不实装]`。派生时"跳过"还是"建了不用"，本层必须择一。
- **存档面影响**：内容表进不进存档？`ADR-S-0006` 已定"静态内容只读、不进存档"，但**没写**"填一行数值算不算字段面变更"，这条直接决定 `INV-07` 的迁移面大小。

另外两条是外部约束，不是本层能选的：零第三方 C++ 依赖（无数据库可用）、`ADR-S-0007` 明令不做热更/分包。

## 备选与否决

| 方案 | 否决/采纳理由 |
|---|---|
| A 运行期把 `UDataTable*` 或可写行指针交给各模块 | ❌ 否。任何模块可就地改行 ⇒ `INV-08` 失效；且逐帧／快进／读档三条路径不再读同一份数据（`ADR-S-0008` D-2 判据同型）；`UDataTable` 进依赖图还违 `10-ARCH/11` 判据 B-2/B-4 |
| B 懒加载（首次用到某行才 load） | ❌ 否。缺表/缺列的错误从"启动即报"退化为"玩到第 N 分钟才崩"，与 `SEQ-BOOT` 断言口径冲突；`10-ARCH/18` 已禁止在 `Tick` 里同步加载资产 |
| C 运行时直读 CSV 随包文件 | ❌ 否。解析成本落在游戏内，且列名拼错要到运行时才暴露；本层要求"列名以 `30-SCHEMA` 为准 + 启动期逐列断言"，导入期就得报错 |
| D 数据库承载内容表 | ❌ 否。零第三方 C++ 依赖 + 静态值走 DataTable 已定（`ADR-S-0002`/`ADR-S-0006`） |
| E 热更／分包替换内容表 | ❌ 否。`ADR-S-0007` 影响面明令不做；且热更改表 = 只读前提失效 |
| F 快照里再存一份 `TAB-ASSETS` 绑定列（两份权威） | ❌ 否。绑定权威在需求层（`ADR-0026`），本层 `DT_AssetBinding` 由其生成（`64` 第 1 节同令）；本快照只装**数值列** |
| G **启动期一次加载 → `TMap<FName, RowStruct 值拷贝>` 不可变快照 + 比率千分比定点 + 作废/未立项列不建字段 + 静态内容零存档列**（本 ADR 采） | ✅ **采**。真源最少、派生全算、三路径同一段代码——与 `ADR-S-0008`/`0009`/`0010`/`0011` 四批同构 |

## 结论（定案）

### D-1 · 加载时机：`SEQ-BOOT` 内一步，全量同步成型；缺表即断言失败并报号

- 启动序列里**只有一个**"内容表加载"步：把七张业务表 `DT_*` + `DT_AssetBinding` + **九张**本层技术配置表全部读进 `RUN-CONTENT-SNAPSHOT`，之后再无第二次。（**计数由 B10 回填**：本 ADR 原文写"四张"，是 B6 当时的实况；B8 加 `DT_FacilityCfg`／`DT_FoodCfg`、B9 加 `DT_EcoCfg`、B10 加 `DT_ClassCfg`／`DT_ActionCfg` ⇒ 现为九张，清单以 `60-DATA-MODEL/63` 第 30 行为准。**本 D 的结论一字未改**：仍是"一步、全量、同步、缺表即断言"。）
- 失败语义三档，全部**不回退**：① 整张 `DT_*` 缺失 → 启动断言失败并报错表（不允许"空表继续跑"）；② 某行被 `API-*` 请求但表里没有 → 记入 `MissingRows` 并断言失败（**禁止默认值**，延续 `62`/`65`/`66` 第 4 节"缺行即报号"同一条令）；③ 表行的 `⛔` 组列缺值 → 报对应 `OPEN-*` 号。
- 表现层与模拟层都从同一快照读数，`MOD-UI` 不额外取表（`10-ARCH/11` 判据 B-2）。

### D-2 · 快照形状：`TMap<FName, RowStruct>` **值拷贝**，行指针与表对象一律不出管线

- **采值拷贝**，三理由：① 行是定长小结构，拷贝成本只在启动期付一次；② 不出 `UObject` 引用 ⇒ 不进 GC 图、不进模块依赖图、可被任意只读方安全持有；③ 行指针方案在编辑器内重载表后立刻悬垂，值拷贝不会。
- 对外访问器只两类：`FindRow(RowId) -> const FAnjiao*Row*`（返回 `const`）与逐字段读数函数（由各 `30-CONTRACT/*` 声明）。**没有**任何 `TMap` 可写引用、任何 `UDataTable*` 出口。
- 快照**不落盘、不参与 GC、不进存档**（`63` 第 2.9 节）；与 `RUN-ASSET-LEDGER`（`64` 第 2 节）是两个独立快照，**不得互相内嵌**——一个是呈现台账，一个是数值事实。
- 索引键只用 `FName` 行 ID（`ARC-OWNERSHIP` D-3）。运行时**逐件身份**仍用 `int64` 实例号（`ADR-S-0011` D-7），两者不混用。

### D-3 · 类型与定点：比率一律千分比 `int32`，重量/金额 `double` 且只在求和读数里出现

- **比率/倍率/系数类**（`craft_mult`、材质系数、品质系数、维修衰减、损耗倍率、叠加上限、移速惩罚）：`int32` 千分比定点，与 `ADR-S-0010` D-4 同一条口径；内容表与本层技术配置表不得一边浮点一边定点。
- **重量与金额类**（`weight_kg`、`yield_total_kg`、`base_value_gold`、`price_gold`）：`double`，但**只进求和读数**（`TYP-ENCUMBRANCE-READOUT.CarriedKg` 已是 `double`，B5 已定），**不参与任何骰子、判定或档位比较**——档位比较只用整数边界行（`ENC-BAND-*`/`DURA-BAND-*`）。
- **时间类**：`int32` 秒，跨日周期用游戏日整数值，换算只经 `API-WRL-007`/`API-WRL-012` 出口，禁止各处自写系数（`INT-UNIT-SCALE` 唯一出口纪律的镜像）。
- **骰子类**：`damage_dice`/`drops[].Chance` 一律是 `TYP-DICE-EXPR`（B4 已定类型），本层不建第二种随机表达式；随机数只能由 `API-CHT-DIE` 产生（`INV-01`）。

### D-4 · 存档面：静态内容零存档列 ⇒ 填数值不迁移

| 变更 | 是否触发 `schema_version` 递增与迁移 |
|---|---|
| 填一行数值、改一个系数、加一行新内容 | ❌ 不触发（快照重建即可，存档里根本没有这些值） |
| 内容 RowStruct **新增/删除字段** | ✅ 触发——但迁移的是 `RUN-*` 侧引用该字段语义的存档面（`66` 第 3 节对账表），不是表本身 |
| 改列名（须需求层先改 `30-SCHEMA` + 走需求层 ADR） | ✅ 触发，且本层必须**后于**需求层改（L1/L4 顺序不可逆） |
| 资产替换（`TAB-ASSETS` 改 `final`/`status`） | ❌ 不触发（`64` 第 4 节，`ADR-S-0007` D-2） |

- 这条把 `INV-07` 的迁移面缩到最小，并兑现 `ADR-S-0011` D-7 承诺的收益："改档边界、改损耗量、改维修系数全部只改表、不迁存档"。

### D-5 · 作废列与未立项列：择"不建字段"，并留可判定的处置行

- `TAB-FACILITIES.exposure_delta` → **永不派生为字段**（需求层 `INV-09`/`R10` 留痕不删、永不据此实现；`OPEN-0219` 已闭）。
- `TAB-ITEMS.slots` / `TAB-FOOD.slots` → **首版不建字段**（`INT-SLOT` `[待立项 · 首版不实装]`；`ADR-S-0011` D-1"体积轨零字段"与本层 `TYP-VOLUME-TRACK ≡ NOT_IMPLEMENTED`）。`OPEN-0133` 关闭后**只加字段**，签名与其余列不动。
- `TAB-CREATURES.hostility` → 字段照映射（`FName` 行 ID 占位），**枚举成员零建**（取值域待需求层重列）。
- 需求层分册（`36a`/`36b`/`35`/`32`/`31-spells-*`）里 `30-SCHEMA` 没有的列（材质档、CW、WP、SC、获取途径、效果、时长、备注）→ **本层不派生**，等需求层阶段二拆表时一并定；该执行面归 `OPEN-0008`，**本批不新立号**。
- 一处新发现的**同指两列**（`TAB-ITEMS.spoils` 的周期段 vs `TAB-FOOD.shelf_life`）：本层两列各建字段、不合并、不择一，驱动方归 ↑ `INT-SPOILAGE-MODEL` 的 owner 批次裁定；本批只报告，**不新立号**（等用户裁定）。

## 影响面

| 受影响 | 影响 |
|---|---|
| `10-ARCH/14`（`ARC-DATAPIPELINE`） | D-1~D-5 是其第 1 节 D-3/D-4/D-5 的技术前提；两处不各写一遍加载规则 |
| `60-DATA-MODEL/63` | 第 2 节逐列映射的类型口径全部按 D-3；第 2.9 节快照形状按 D-2；第 4 节持久化标记按 D-4 |
| `60-DATA-MODEL/61` 第 2.6 节 | 新增**内容表派生枚举子集**九条（`TYP-ITEM-CATEGORY`／`TYP-FACILITY-CATEGORY`／`TYP-FACILITY-TIER`／`TYP-CRAFT-TIER`／`TYP-DRIVE`／`TYP-BODY-SIZE`／`TYP-DURA-LAYER`／`TYP-SPELL-RESOLUTION`／`TYP-IP-STATUS`），全部只切成员名、零持久化；`TYP-HOSTILITY` 留接缝**零成员**（取值域待需求层重列） |
| `10-ARCH/15` + `MOD-SAV`（B7） | 内容表零存档列 ⇒ B7 的 `USaveGame` 槽不新增 `TAB-*` 面；**本批未动存档** |
| `30-CONTRACT/34`~`38` | 各 `API-*` 的实现只读快照；出现"模块自己 load 表"即违例 |
| B8/B9/B12/B13 | 行数据与 `⛔` 组的**值**由这几批填表，管线不再改动 |
| B16（第四层） | 唯一输入面 = `63` 第 2 节"持久化"列（全 `N`）+ `RUN-*` 落盘面；不得从内容字段派生存档列 |
| B17（资产队列） | 与本 ADR 无耦合：改绑定行不动快照，快照不知道资产（`ADR-S-0007` D-2） |
| 需求层 | 本层不代决。发现的四处陈旧表述（`OPEN-0131` 作废仍被引、`slots`/`rarity`/`spoils` 三处 ⚠ 未记结论、`quality_tier` 说明写三档）**只报告**；D-5 的"同指两列"同样只报告 |

## 复判触发

1. `OPEN-0133`（体积轨）关闭 → `TAB-ITEMS.slots`/`TAB-FOOD.slots` 各加一个字段，`63` 第 2.1/2.6 节处置行改回普通映射行；`ADR-S-0011` 复判触发 1 同步生效，**快照形状与签名不动**。
2. `OPEN-0008`（内容从系统稿拆进 30-DATA）执行完毕 → 行数据导入启用，本 ADR 的 D-1"缺行即断言"开始对全量行生效；若需求层拆表时改了列名，须先改 `30-SCHEMA` 与本层 `63`（L1 顺序）。
3. `INT-HOSTILITY` 立项 → `TYP-HOSTILITY` 成员照需求层取值域新建（`61` 第 2.6 节那条接缝行随之撤除），`hostility` 字段类型从 `FName` 改为该枚举（本层唯一一次允许改字段类型的情形）。
4. 需求层裁"腐坏周期以哪列为准" → 合并为单列映射，另一列改标 `[作废]` 处置；本层随之删字段并出迁移（D-4 第二行）。
5. 若将来引入热更／分包加载 → D-1 的"启动期一次成型"与 D-2 的"不可变"同时失效，须整体重议本 ADR（不是局部修补）。
6. 若做回放或联机 → 快照已是只读、无副作用，不受影响；但 `MissingRows` 的报号路径须确定性化（`ADR-S-0010` 复判触发 4 同型手法）。
