# 数据管线：30-DATA 表 → DataTable/RowStruct → 运行时只读快照 ｜ `ARC-DATAPIPELINE` 架构决定

<!--HEAD id="ARC-DATAPIPELINE" kind="arch" status="契约已定" max_lines="400"
  upstream="可运行必需 INV-08 INV-07 INT-RARITY-LADDER INT-SPOILAGE-MODEL INT-QUALITY-TIER INT-WEIGHT-CAP INT-SLOT INT-HOSTILITY TAB-ITEMS TAB-RECIPES TAB-FACILITIES TAB-CREATURES TAB-SPELLS TAB-FOOD TAB-EQUIPMENT TAB-ASSETS"
  req_src="需/30-DATA/30-SCHEMA.md 需/01-IMPACT.md 需/20-SYSTEM/24-equip-item.md 第 1.3 节"
  provides="ARC-DATAPIPELINE TYP-* RUN-*" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/64-asset-binding.md 95-DECISION/51-ADR/ADR-S-0006-persistence.md 95-DECISION/51-ADR/ADR-S-0007-asset-strategy.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 95-DECISION/51-ADR/ADR-S-0012-content-snapshot.md"
  blocks="OPEN-0008 OPEN-0133"
-->

> 状态：`[契约已定]`（2026-11-11 · B6）。本文件只回答一件事：**需求层写的表，怎么变成引擎能读、运行时不可改的东西**。列契约的事实源在需求层 `30-SCHEMA`，取值域的事实源在 `40-INTERFACE`，逐列映射的落点在 `60-DATA-MODEL/63`，绑定表在 `64`——**本文件不重列任何表的任何列**（L1）。

## 1. 决定（一条一段，每条可判定）

### D-1 · 派生方向单向：`30-SCHEMA` 列契约 → 本层 `TYP-*-ROW` 字段 → `Content/Data/DT_*.uasset`

- 唯一事实源 = 需求层 `需/30-DATA/30-SCHEMA.md` 的**八类表**列契约（七类业务表 `TAB-ITEMS`/`TAB-RECIPES`/`TAB-FACILITIES`/`TAB-CREATURES`/`TAB-SPELLS`/`TAB-FOOD`/`TAB-EQUIPMENT` + 第八类 `TAB-ASSETS`）。本层把**列**翻成 RowStruct **字段**，方向只能 需求层 → 本层。
- 本层**不得**新增列、改名、改序、写设计理由；列名一旦定稿即冻结，改名须走需求层 ADR + 存档版本号（↑ `INV-07`，需求层宪法 R1/R3 的本层镜像）。
- 逐列落点：七类业务表在 `60-DATA-MODEL/63-table-mapping.md`；`TAB-ASSETS` 的逐列映射**只在其权威文件** `60-DATA-MODEL/64-asset-binding.md`（本管线派生 `DT_AssetBinding`，不建第二张绑定表）。
- **服务于** `INV-08`（数值只能来自 30-DATA 表或 40-INTERFACE 公式）的前半段：先保证"表 → 字段"这条路是唯一的路。

### D-2 · 形状与值的分工（本批的边界，一句话）

- **B6 只交「列 → 字段 + UE 类型 + 取值域指针」**；行数据与数值一律由内容批次（B8 生产／B9 生态／B12 经济／B13 地牢）填进 `DT_*` 资产。
- B2~B5 已交出的四张本层技术配置表（`DT_GameCalendar`／`DT_PressureCfg`／`DT_CombatCfg`／`DT_ItemCfg`）的**十处 `⛔` 空列接缝原样保留，一个值都不填**：`OPEN-0221` `OPEN-0222` `OPEN-0223` `OPEN-0224` `OPEN-0225` `OPEN-0226` `OPEN-0227` `OPEN-0229` `OPEN-0230` `OPEN-0026`。
- ~~行数据导入的前置不在本批：需求层阶段二尚未把逐件内容从系统稿拆进 `30-DATA` 表文件（`OPEN-0008` ✅已决-执行未开工），现存分册（`36a`/`36b`/`35`/`32`/`31-spells-*`）以 `#` 记行、其列集 ⊄ `30-SCHEMA` ⇒ 本层判据**只到"逐列有字段"**，不声称任何行已导入。~~ **第二十八批更新（2026-11-12，需求库 `ADR-0029`）**：需求层七类业务表**行数据已建成**（ITEMS 1267／FACILITIES 126／CREATURES 162／RECIPES 63／FOOD 63／SPELLS 283／EQUIPMENT 217 + 消耗品 46），`30-SCHEMA` 升 v2.1（装备表补列五件，`63` 第 2.7 节同批补字段），跨表检查通过 ⇒ **行数据上游就绪、可导入**；`OPEN-0008` 执行面已完成（需求库总表同批留痕）。`DT_*` 资产的实际生成仍归 Windows 侧内容导入批次，本层（MacBook）不碰 `.uasset` 的红线不变；**本层九张技术配置表的行值仍留空**（需求层建成的是业务表，不是技术配置表）。
- **不新立号**：该不对齐归 `OPEN-0008` 承载（避免同一事实两个号），本批只在 D-2 声明边界。需求层新立 R 组两号（`OPEN-0239` 食谱恢复量公式 vs 表值、`OPEN-0240` upcast_note 残留列）已在 `63` 第 3.2b 节登记接缝，本层不代决。

### D-3 · 运行时只读快照：`RUN-CONTENT-SNAPSHOT`，启动期一次成型

- `SEQ-BOOT` 内一步把每张 `DT_*` 转成**不可变**内存快照：按 `FName` 行 ID 索引，容器形状与访问器由 `ADR-S-0012` 定；模块只经各契约组 `API-*` 取读数，或取 `const` 行引用。
- **不落盘**：静态内容不进存档（↑ `ADR-S-0006`、`64` 第 4 节），所以填一行数值、改一个系数都不触发存档迁移，`schema_version` 只在**字段面**变更时递增（↑ `INV-07`）。
- 快照的唯一 writer = 本管线；逐帧／快进／读档三条路径读同一份快照，不各算一遍（`ADR-S-0008` D-2 同型手法）。
- **服务于** `INV-08` 的后半段：数值来自表之后，运行时**不得再被改写**。

### D-4 · 派生校验：缺列/幽灵列即断言，禁止回落默认值

- `SEQ-BOOT` 对每张表三条断言：① RowStruct 字段集 = `63` 第 2 节的映射结果（多一个字段 = 幽灵列，少一个 = 漏派生）；② 每行首列行 ID 非空、唯一、改名后不复用（需求层 R3）；③ `API-*` 所需表行缺失 → 断言失败并**报 `OPEN-*` 号**，禁止用默认值继续（延续 `62` 第 4 节、`65` 第 4 节、`66` 第 4 节的同一条令）。
- **作废列跳过**：`TAB-FACILITIES` 的 `exposure_delta` 永不派生为字段（`OPEN-0219` 已闭；需求层 `INV-09`/`R10` 令列名留痕不删、永不据此实现）；`wear_layer` 字段的取值域只允许需求层已定的两档（`L1` 结构耐久已由 `ADR-0006` 取消，该值永不填）。

### D-5 · 「需求层必填列 + 本层首版不实装」这一类的处置

- `TAB-ITEMS.slots` / `TAB-FOOD.slots` 是需求层必填列，但体积轨接口 `INT-SLOT` 在需求层是 `[待立项 · 首版不实装]`（`OPEN-0133`）⇒ 本层令：**该列不建字段**，`63` 对应行写处置 + `⛔OPEN-0133`，与 `ADR-S-0011` D-1「体积轨零字段」同源；`OPEN-0133` 关闭后**只加字段**，其余列与签名不动。
- `TAB-CREATURES.hostility` 引 `INT-HOSTILITY`（需求层 ⛔待立项）⇒ 字段照映射，**枚举成员零建**（取值域待需求层重列，见 `61` 第 2.6 节的接缝行）。
- 这两条**都不回流新号**：需求层已有对应待立项条目，本层只声明处置，不代决（L3/L4）。

### D-6 · 谁读快照（依赖方向，写死不给自由发挥）

- 物品与装备 → `MOD-ITEM`（`30-CONTRACT/34`）；经济与价格 → `MOD-ECON`（`35`）；法术与设施 → `MOD-MGC`/`MOD-BLD`（`36`）；生态与掉落来源 → `MOD-ECO`（`37`）；等级与地牢 → `MOD-CLS`/`MOD-DUN`（`38`）；食谱与腐坏 → `MOD-FOOD`（`30-CONTRACT/39`，**B8 已建组并 `[契约已定]`**）。
- 呈现只经 `TAB-ASSETS` 生成的 `DT_AssetBinding`（`ARC-ASSET` 第 ⑤⑥ 环）；逻辑代码**永不**引用资产路径或资产对象（`ADR-S-0007` D-2）。
- UI（B14）读快照的读数与 `EVT-*`，不得反向要求快照提供可写入口（判据 B-2）。

## 2. 备选与否决理由

| 备选 | 否决/采纳理由 |
|---|---|
| A 运行期直读 `UDataTable` 并把可写行指针交给各模块 | ❌ 否。任何模块都能就地改行 ⇒ `INV-08` 破，且逐帧／快进／读档三条路径结果不再一致（`ADR-S-0008` D-2 判据同型） |
| B 表以 CSV 随包、游戏内解析 | ❌ 否。解析成本与失败面落在游戏内；列名拼错要到运行时才暴露。本层要求"列名以 `30-SCHEMA` 为准 + 启动断言"，导入期就报错 |
| C 数值硬编进 C++（`switch`/`if` 分支） | ❌ 否。直接违 `INV-08`，并废掉"改数只改表、不迁存档"的既有收益（`ADR-S-0011` D-4/D-7） |
| D 数据库（SQLite 等）承载内容表 | ❌ 否。引擎方案已定：零第三方 C++ 依赖、静态值走 DataTable、存档走 `USaveGame`（`ADR-S-0002`/`ADR-S-0006`） |
| E 热更／分包加载内容表 | ❌ 否。`ADR-S-0007` 影响面明令 DLC/热更分包不做；热更改表 = D-3 的只读前提失效 |
| F 本层另立一张绑定表 + 一张内容表快照（两份权威） | ❌ 否。绑定权威已在需求层 `TAB-ASSETS`（`ADR-0026`，用户择 A）；本层只派生、不另立（`64` 第 1 节同令） |
| G **启动期一次加载 → 不可变快照 + 逐列断言 + `⛔` 行缺失即报号 + 作废列跳过**（本 ADR 采） | ✅ **采**。与 `ADR-S-0008`/`0009`/`0010`/`0011` 同构：真源最少、派生全算、三路径同一段代码 |

## 3. 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `60-DATA-MODEL/63` | 七类业务表**逐列**映射（本批交付并转正） | B6 本批 |
| `60-DATA-MODEL/61` 第 2.6 节 | 内容表派生枚举子集十条（由"待填"改为实际清单；`TYP-HOSTILITY` 留接缝零成员） | B6 本批 |
| `60-DATA-MODEL/64` | `TAB-ASSETS` → `DT_AssetBinding` 由本管线派生；本批**零字段改动** | B17（替换队列） |
| `10-ARCH/15` + `MOD-SAV`（B7） | 静态内容不进存档 ⇒ 本批不改存档 schema、不加 `DB-*` | B7 红线：**未动** |
| `30-CONTRACT/34`~`38` | 各 `API-*` 的数值来源自此有唯一入口（读快照，不读表对象） | 各批开工时引用本 D-6 |
| `02-CONTRACT-REGISTRY` 第二章 | 增 `TYP-*-ROW` × 七 + `RUN-CONTENT-SNAPSHOT` 横切行 | B6 本批 |
| `04-BACKLOG` B8/B9/B12/B13 | 行数据与十处 `⛔` 组的**值**归内容批次填 | 后续批次 |
| 需求层 `30-DATA/30-SCHEMA` | 本层不改列名、不补列、不裁三档/四档；发现的陈旧表述**只报告** | ~~待用户授权（本批未动需求库）~~ **已解决（需求库第二十八批 `ADR-0029`，用户授权执行）**：四处陈旧表述需求层自修 + 补列五件，本层 `63` 同批补字段映射 |

## 4. 本批明确不做（防越界清单）

- 不填任何数值、不导任何行数据（十处 `⛔` 接缝零改动）。
- 不碰 B7 存档 schema、不碰 B8 设施表数值、不碰 `DT_AssetBinding` 的六列权威。
- 不新增 `INT-*`；不为"分册列集与 `30-SCHEMA` 不对齐"新立 `OPEN-*`（归 `OPEN-0008`）。
- 不改需求库任何文件（发现的四处陈旧表述写入本批 `98-CHANGELOG-S` 回执，~~等授权~~ **需求库第二十八批已获用户授权执行并自修**，本层只同步映射）。
- 不在 `63` 之外重复 `TAB-ASSETS` 的逐列映射（`64` 是唯一落点）。

## 5. 可验证断言

- **GWT-DATA-01**（逐列闭合）：Given 需求层 `30-SCHEMA` 的任一**未作废**列，When 查 `63` 第 2 节，Then 该列要么有一个 RowStruct 字段行，要么有一条带 `⛔OPEN-*` 的"首版不建字段"处置——两者必居其一，无第三种。
- **GWT-DATA-02**（无运行时改表路径）：Given 全工程源码，When grep `AddRow`／`DeleteRow`／`Empty`／任何写回 `DT_*` 的调用，Then 命中 = 0；`RUN-CONTENT-SNAPSHOT` 对外只暴露 `const` 读数（D-3）。
- **GWT-DATA-03**（幽灵列）：Given 某 RowStruct 出现 `30-SCHEMA` 未定义的字段，When 跑 `SEQ-BOOT` 断言，Then 失败并报出字段名，**不回落默认值**。
- **GWT-DATA-04**（作废列）：Given `TAB-FACILITIES.exposure_delta` 仍在需求层留痕，When 派生设施表，Then 设施 RowStruct 无对应字段；`wear_layer` 字段取值域只两档（D-4）。
- **GWT-DATA-05**（未立项列）：Given `TAB-ITEMS.slots` 与 `TAB-FOOD.slots`，When 查 `63`，Then 处置 = 不建字段 + `⛔OPEN-0133`；若日后建了字段而 `OPEN-0133` 未关闭，即违 `ADR-S-0011` D-1。
- **GWT-DATA-06**（数值改动不迁存档）：Given 一次只填某表一行数值的提交，When 读旧存档，Then 不触发迁移、`schema_version` 不变（↑ `INV-07`）。
- **GWT-DATA-07**（接缝零填）：Given 本批 diff，When 检查四张已交表，Then `⛔` 空列接缝改动 = 0 行、填值 = 0 处。
