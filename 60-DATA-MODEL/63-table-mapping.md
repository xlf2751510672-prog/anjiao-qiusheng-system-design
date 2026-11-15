# 数据模型：需求层七类业务表 → RowStruct 列映射

<!--HEAD id="TAB-*→TYP-*" kind="model" status="契约已定" max_lines="300"
  upstream="可运行必需 INV-07 INV-08 INV-09 INT-WEIGHT-CAP INT-SLOT INT-STACK INT-QUALITY-TIER INT-RARITY-LADDER INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT INT-PROJECTILE INT-CRAFT-MULT INT-DRIVE INT-TIER INT-FOOTPRINT INT-BODY-SIZE INT-ZONE-DIFFICULTY INT-HOSTILITY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-DAMAGE-TYPE INT-SPELL-DC INT-SPELL-COOLDOWN INT-BUFF-SLOT INT-HUNGER INT-SANITY INT-ATTR-MOD INT-GAME-DAY INT-FACTION-DIPLOMACY INT-WARMTH INT-WETNESS TAB-ITEMS TAB-RECIPES TAB-FACILITIES TAB-CREATURES TAB-SPELLS TAB-FOOD TAB-EQUIPMENT TAB-ASSETS"
  req_src="需/30-DATA/30-SCHEMA.md 需/01-IMPACT.md 需/10-CORE/11-world.md 第 6.2.1 节"
  provides="TYP-* RUN-*" consumes="MOD-ITEM MOD-BLD MOD-FOOD MOD-ECO MOD-ECON MOD-MGC MOD-DUN MOD-SAV MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 10-ARCH/14-data-pipeline.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/64-asset-binding.md 95-DECISION/51-ADR/ADR-S-0012-content-snapshot.md"
  blocks="OPEN-0008 OPEN-0133 OPEN-0239 OPEN-0240"
-->

> 状态：`[契约已定]`（2026-11-11 · B6；**2026-11-12 · 本层第二十八批同步需求层 v2.1**：`TAB-EQUIPMENT` 补列五件映射 + spoils/shelf_life 驱动列声明 + 行数据上游就绪登记，↑ 需求库 `ADR-0029`）。本目录是第三层（代码）与第四层（持久化）的**唯一交接面**：字段命名在此定，代码与存档都不得自造字段。
> 口径对齐：需求层 `30-SCHEMA` **v2.1** 是**八类表** = 七类业务表 + 第八类 `TAB-ASSETS`。本文件只做**七类业务表**的逐列映射；`TAB-ASSETS` 的逐列映射**唯一落点在 `60-DATA-MODEL/64-asset-binding.md`**（权威在需求层 `ADR-0026`，本层不建第二张绑定表），本文件只留指针。**v2.1 三处变化对本层的影响**：① `TAB-EQUIPMENT` 补列五件（`material_tier`/`cw`/`wp`/`sc`/`obtain`）⇒ 第 2.7 节同批补五个字段行（11→16 列，全表 89→94 列）；② spoils/shelf_life 驱动列声明（食物以 `TAB-FOOD.shelf_life` 为唯一权威、`spoils` 周期段为派生镜像）⇒ 第 2.1/2.6/2.7 节三处口径注同步，**两列仍各建字段、不合并不改名**（镜像一致性由导入管线校验，属数据面）；③ 四处陈旧表述需求层已自修 ⇒ 本层第 2.1 节 `quality_tier` 行的"陈旧表述已报告"注记转已解决留痕。
> 三条纪律：**①** 列名一律取需求层原名列，本层不改名、不合并、不补列；**②** 取值域来自需求层时只写 `↑ INT-*`，不重列成员（L1）；**③** 本表全部是**静态内容**，运行时只经 `RUN-CONTENT-SNAPSHOT` 只读取得（`ARC-DATAPIPELINE` D-3），逐列"持久化"列恒 `N` —— 运行时状态在 `62`/`65`/`66` 的 `RUN-*` 侧，不在这里。

## 1. 清单（B6）

| 节点 | UE 名 | 类型 | 定义位置 | 持久化 | 上游 |
|---|---|---|---|---|---|
| `TYP-ITEM-ROW` | `FAnjiaoItemRow` | `FTableRowBase` 派生 | 第 2.1 节 | N（随包静态） | ↑ `TAB-ITEMS` |
| `TYP-RECIPE-ROW` | `FAnjiaoRecipeRow` | 同上 | 第 2.2 节 | N | ↑ `TAB-RECIPES` |
| `TYP-FACILITY-ROW` | `FAnjiaoFacilityRow` | 同上 | 第 2.3 节 | N | ↑ `TAB-FACILITIES` |
| `TYP-CREATURE-ROW` | `FAnjiaoCreatureRow` | 同上 | 第 2.4 节 | N | ↑ `TAB-CREATURES` |
| `TYP-SPELL-ROW` | `FAnjiaoSpellRow` | 同上 | 第 2.5 节 | N | ↑ `TAB-SPELLS` |
| `TYP-FOOD-ROW` | `FAnjiaoFoodRow` | 同上 | 第 2.6 节 | N | ↑ `TAB-FOOD` |
| `TYP-EQUIP-ROW` | `FAnjiaoEquipmentRow` | 同上 | 第 2.7 节 | N | ↑ `TAB-EQUIPMENT` |
| `TYP-ITEM-AMOUNT` | `FAnjiaoItemAmount` | `USTRUCT`（`{行 ID, 数量}` 对内联结构） | 第 2.8 节 | N | ↑ `INT-STACK` ↑ `INT-CRAFT-MULT` |
| `TYP-DROP-ENTRY` | `FAnjiaoDropEntry` | `USTRUCT`（`{行 ID, 数量, 概率}`） | 第 2.8 节 | N | ↑ `INT-DIE-ROLL` |
| `RUN-CONTENT-SNAPSHOT` | `FAnjiaoContentSnapshot` | 只读快照（进程级聚合，七表各一格） | 第 2.9 节 | **N** | `ARC-DATAPIPELINE` D-3 ↑ `INV-08` |

- **七张表 = 七个 `DT_*.uasset`**：`DT_Items` / `DT_Recipes` / `DT_Facilities` / `DT_Creatures` / `DT_Spells` / `DT_Food` / `DT_Equipment`，加 `DT_AssetBinding`（由需求层 `TAB-ASSETS` 生成，见 `64`）与**十三张本层技术配置表**（`DT_GameCalendar` B2／`DT_PressureCfg` B3／`DT_CombatCfg` B4／`DT_ItemCfg` B5，形状在 `62`/`65`/`66`；`DT_FacilityCfg`／`DT_FoodCfg` B8，形状在 `67`；`DT_EcoCfg` B9，形状在 `68`；`DT_ClassCfg`／`DT_ActionCfg` B10，形状在 `69` 第 3 节；`DT_MgcCfg` B11，形状在 `70` 第 3 节；`DT_EconCfg` B12，形状在 `71` 第 3 节；**`DT_DunCfg` B13**，形状在 `72` 第 3 节；**`DT_SaveCfg` B16**，形状在 `74` 第 4 节）。**共二十一张，无第二套加载路径。**（计数由 B13 补齐至十二张／共二十张；**B16 补 `DT_SaveCfg` 形状 ⇒ 十三张／共二十一张**，闭合下方 B7 遗留报告项。）**七类业务表的 `SPELLS` 归本文件第 2.5 节 `TYP-SPELL-ROW` 派生、不新建业务表**；`DT_MgcCfg` 只承载法术位/恢复/冷却/专注/增益/记忆等规则参数（`ADR-S-0017` D-7）；`DT_EconCfg` 只承载定价/账单/好感/袭击/限购等规则参数（`ADR-S-0018` D-8），**七类业务表无商人表/任务表**（⛔`OPEN-0247`）。
  > ✅ **B7 遗留已由 B16 闭合**（原文留痕不删，R10）：~~`10-ARCH/15` 第 225 行的 `API-SAV-007` 引用了 `DT_SaveCfg` 的 `SAVE-GATE-*` 行，但全库没有任何地方给出它的 RowStruct 形状 ⇒ 它既不在上面的十张里、也没有定义处。这是 B7 的 loose end（不是需求层缺口，不立 `OPEN-*`），补形状归 `MOD-SAV` 的后续批次或 B16；本批不发明列名（L3）。~~ **B16 处置**：`DT_SaveCfg`（RowStruct `FAnjiaoSaveCfgRow`、行组 `SAVE-GATE-*`）形状已补于 **`74` 第 4 节**（`ADR-S-0023` D-4），计入**第十三张**技术配置表；**行值仍留空** ⛔`OPEN-0008`、缺行即 `SEQ-BOOT` 断言报号；它是静态内容表、**不进存档** ⇒ **不递增 `schema_version`**。
- 「谁写」在本表只有一种合法答案 = **数据管线导入流程**（`ARC-DATAPIPELINE` D-1）；运行期任何模块出现"写回内容行"即违例（GWT-DATA-02）。「谁读」写的是消费该字段的**契约入口**，不是模块内部自由读。
- 「持久化」列全为 `N` 的理由见 `ADR-S-0006` 与 `64` 第 4 节：静态内容不进存档 ⇒ 填数值不触发 `schema_version` 递增（↑ `INV-07`）。

## 2. 逐列映射（95 列，列名 = 需求层原名列；v2.1 补列五件后 89→94；第五十九批补 `release_first` 94→95）

> 模板列序固定：`需求层列名 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游`。取值域只给指针，不给值。

### 2.1 `TYP-ITEM-ROW` ← `TAB-ITEMS`（14 列）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `item_id` | `RowId` | `FName` | 行 ID，唯一、改名不复用 | 导入 | 全体（快照索引键） | N | ↑ `ARC-OWNERSHIP` D-3 ↑ `INT-STACK` |
| `name` | `DisplayName` | `FText` | 本地化文案 | 导入 | `MOD-UI` | N | ↑ 需求层本地化口径（`64` 第 5 节：本层不定义文案） |
| `category` | `Category` | `EAnjiaoItemCategory` | `TYP-ITEM-CATEGORY`（成员清单见 `61` 第 2.6 节） | 导入 | `MOD-ITEM`（堆叠与槽位规则分派） | N | ↑ `TAB-ITEMS.category` |
| `weight_kg` | `WeightKg` | `double` | 单位 ↑ 需求层通用约定（重量列一律 kg）；合计侧归 `API-ITEM-005` | 导入 | `API-ITEM-005` → `SM-ENCUMBRANCE` | N | ↑ `INT-WEIGHT-CAP`（重量轨唯一实装，`ADR-S-0011` D-1） |
| `slots` | **不建字段** | — | ⛔ 首版不实装：体积轨零字段令 | — | — | N | ⛔ `OPEN-0133`（↑ `INT-SLOT` `[待立项]`；`ADR-S-0011` D-1；关闭后只加字段） |
| `stack_max` | `StackMax` | `int32` | 件数堆叠上限；`0` = 不可堆叠 | 导入 | `API-ITEM-004` → `TYP-STACK-KEY` | N | ↑ `INT-STACK`（是否含品质段 ⛔`OPEN-0066`） |
| `rarity` | `Rarity` | `EAnjiaoRarity` | `TYP-RARITY` 五档，**行标签、不落盘** | 导入 | `MOD-ECON`（定价）、母材质着色 | N | ↑ `INT-RARITY-LADDER` |
| `quality_tier` | `Quality` | `EAnjiaoQuality` | `TYP-QUALITY` **四档**（↑ `INT-QUALITY-TIER` 定义体）；~~本层不采 `30-SCHEMA` 说明列的"三档"表述~~ 需求层 v2.1 已改四档（`ADR-0029` A1），两库口径自此一致 | 导入 | `API-ITEM-004`/`012`（耐久上限式、堆叠键）、B12 定价 | N | ↑ `INT-QUALITY-TIER` ↑ `需/24-equip-item 第 1.3 节`（原报告项已解决，留痕） |
| `base_value_gold` | `BaseValueGold` | `double` | 基准价值；交易价由 `MOD-ECON` 算，**本层不预判** | 导入 | `API-ECON-PRICE` | N | ↑ `INT-PRICE`（买/卖口径 ⛔`OPEN-0032`） |
| `spoils` | `bSpoils` + `SpoilPeriodDays` | `bool` + `int32` | 需求层一列两值 ⇒ 本层两字段；周期单位 ↑ `INT-GAME-DAY`。**v2.1 驱动列声明**：`category=食物` 的行本列是 `TAB-FOOD.shelf_life` 的**派生镜像**（不一致时以 shelf_life 为准，导入管线校验）；非食物行以本列为唯一来源 | 导入 | `API-ITEM-018` → `RUN-SPOILAGE` | N | ↑ `INT-SPOILAGE-MODEL`（结算方分派见 `ADR-S-0011` D-5）↑ 需/`30-SCHEMA` v2.1 驱动列声明（`ADR-0029` A1） |
| `source_refs` | `SourceRowIds` | `TArray<FName>` | 其他表**行 ID**，不填名称 | 导入 | `MOD-UI`（图鉴来源页） | N | ↑ `TAB-CREATURES` ↑ `TAB-FACILITIES` |
| `use_refs` | `UseRowIds` | `TArray<FName>` | 同上（配方／锻造／料理输入） | 导入 | `MOD-UI`、`MOD-FOOD` | N | ↑ `TAB-RECIPES` |
| `durability` | `BaseDura` | `int32` | **类别基准耐久**（上限 = 基准 × 材质系数 × 品质系数 × 维修衰减，四项现算、上限不落盘） | 导入 | `API-ITEM-012` → `SM-EQUIP-DURA` | N | ↑ `INT-DURA-MODEL`（装备层）`ADR-S-0011` D-4 |
| `tags` | `Tags` | `TArray<FName>` | 检索标签，不参与任何结算 | 导入 | `MOD-UI`（搜索） | N | ↑ `TAB-ITEMS.tags` |

### 2.2 `TYP-RECIPE-ROW` ← `TAB-RECIPES`（12 列）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `recipe_id` | `RowId` | `FName` | 行 ID | 导入 | `MOD-FOOD`/`MOD-BLD` | N | ↑ `TAB-RECIPES` |
| `product_item_id` | `ProductId` | `FName` | → `TAB-ITEMS` 行 ID | 导入 | `API-FOOD-003 CommitCraft`（`30-CONTRACT/39`，B8 已建组） | N | ↑ `TAB-ITEMS` |
| `inputs[]` | `Inputs` | `TArray<TYP-ITEM-AMOUNT>` | `{行 ID, 数量}`；材料族名互换口径归需求层（`M-3`） | 导入 | 制作判定（B8） | N | ↑ `INT-CRAFT-MULT` ↑ `需/32-recipes-materials` |
| `facility_id` | `FacilityRowId` | `FName` | → `TAB-FACILITIES` 行 ID | 导入 | `API-BLD-*` | N | ↑ `TAB-FACILITIES` |
| `drive` | `Drive` | `EAnjiaoDrive` | `TYP-DRIVE` 五类 | 导入 | `SM-FACILITY-STATE`（B8） | N | ↑ `INT-DRIVE` |
| `work_s` | `WorkSeconds` | `int32` | 绝对模拟秒口径 ↑ `INT-GAME-DAY` | 导入 | 制作执行（B8）、`API-ITEM-014` 同型求值 | N | ↑ `INT-GAME-DAY` |
| `vigor_cost` | `VigorCost` | `int32` | 体力；闸门唯一出口 `API-CHR-007` | 导入 | `API-CHR-DAILY`（S4） | N | ↑ `INT-VIGOR` |
| `hunger_cost` | `HungerCost` | `int32` | 额外饥饿；需求层标注该列依赖尚未闭合项 | 导入 | 同上 | N | ↑ `INT-HUNGER` ↑ `OPEN-0108` |
| `craft_mult` | `CraftMult` | `int32` | **千分比定点**（比率不走浮点，`ADR-S-0010` D-4 同口径） | 导入 | 制作结算（B8） | N | ↑ `INT-CRAFT-MULT` |
| `tier` | `Tier` | `EAnjiaoFacilityTier` | `TYP-FACILITY-TIER` 六档（↑ `INT-TIER` 的 T0–T5，科技档） | 导入 | `API-BLD-*` | N | ↑ `INT-TIER` |
| `unlock_req` | `UnlockReqRowId` | `FName` | 前置行 ID（科技/图纸），不填自然语言 | 导入 | `MOD-UI`（可制作性） | N | ↑ `TAB-ITEMS`（`tags`/`use_refs` 侧） |
| `output_per_cycle` | `OutputPerCycle` | `int32` | 每周期产出件数 | 导入 | 制作结算（B8） | N | ↑ `TAB-RECIPES` |

### 2.3 `TYP-FACILITY-ROW` ← `TAB-FACILITIES`（11 列 + 1 作废列）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `facility_id` | `RowId` | `FName` | 行 ID | 导入 | `MOD-BLD`（生成权唯一） | N | ↑ `TAB-FACILITIES` |
| `footprint` | `FootprintCells` | `TArray<int32>` 或 `FIntPoint` | 取值域 ↑ `INT-FOOTPRINT`；占地判定归 `API-BLD-*`（`ARC-OWNERSHIP` D-4） | 导入 | `API-BLD-*`、`API-WRL-011` 格键 | N | ↑ `INT-FOOTPRINT` |
| `build_cost[]` | `BuildCost` | `TArray<TYP-ITEM-AMOUNT>` | `{行 ID, 数量}` | 导入 | 建造执行（B8） | N | ↑ `TAB-ITEMS` |
| `work_s` | `BuildWorkSeconds` | `int32` | ↑ `INT-GAME-DAY` | 导入 | 建造执行（B8） | N | ↑ `INT-GAME-DAY` |
| `drive` | `Drive` | `EAnjiaoDrive` | `TYP-DRIVE` | 导入 | `SM-FACILITY-STATE` | N | ↑ `INT-DRIVE` |
| `inputs[]` | `CycleInputs` | `TArray<TYP-ITEM-AMOUNT>` | 每周期消耗 | 导入 | `SM-FACILITY-STATE`（L2 耗材税） | N | ↑ `INT-DURA-MODEL`（设施层，归 B8） |
| `cycle_s` | `CycleSeconds` | `int32` | ↑ `INT-GAME-DAY` | 导入 | 同上 | N | ↑ `INT-GAME-DAY` |
| `outputs[]` | `CycleOutputs` | `TArray<TYP-ITEM-AMOUNT>` | 每周期产出 | 导入 | `API-ECO-*`（尸体来源）/`MOD-ECON` | N | ↑ `TAB-ITEMS` |
| `wear_layer` | `WearLayer` | `EAnjiaoDuraLayer` | **只允许需求层已定的两档**（`L1` 结构耐久已取消 ⇒ 该值永不填、永不建成员） | 导入 | `SM-FACILITY-STATE` | N | ↑ `INT-DURA-MODEL` ↑ `ADR-0006` |
| `category` | `FacilityCategory` | `EAnjiaoFacilityCategory` | `TYP-FACILITY-CATEGORY`（成员名见 `61` 第 2.6 节，定义在 `需/21-building 第 91.1.1 节`） | 导入 | `MOD-BLD`、`MOD-UI` | N | ↑ `需/21-building 第 91.1.1 节` |
| `exposure_delta` | **不派生** | — | ⛔ 作废留痕列，`永不据此实现`；本层不建字段、不建枚举、不留默认值 | — | — | N | ↑ `INT-EXPOSURE` `[作废]` ↑ `OPEN-0219`（已闭）↑ `INV-09` |

### 2.4 `TYP-CREATURE-ROW` ← `TAB-CREATURES`（13 列）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `creature_id` | `RowId` | `FName` | 行 ID | 导入 | `MOD-ECO`、`MOD-DUN` | N | ↑ `TAB-CREATURES` |
| `name` | `DisplayName` | `FText` | 文案 | 导入 | `MOD-UI` | N | ↑ `TAB-CREATURES` |
| `biome` | `BiomeRowId` | `FName` | 群系行 ID（不填自然语言） | 导入 | `API-ECO-*` | N | ↑ `需/20-SYSTEM/23-ecology.md` |
| `danger` | `Danger` | `EAnjiaoRegionDifficulty` | 复用 B2 已定 `TYP-REGION-DIFFICULTY`，**不新建第二套档位枚举** | 导入 | `API-WRL-009`、`MOD-DUN` | N | ↑ `INT-ZONE-DIFFICULTY` |
| `size` | `BodySize` | `EAnjiaoBodySize` | `TYP-BODY-SIZE` | 导入 | `API-CHT-001`（AC 输入）、灰盒尺寸回退 | N | ↑ `INT-BODY-SIZE` ↑ `64` 第 2 节 |
| `hp` | `MaxHp` | `int32` | 生物侧 HP；玩家侧走 `RUN-CHT-VITALS` | 导入 | `API-CHT-DAMAGE` | N | ↑ `INT-DAMAGE-PIPELINE` |
| `ac` | `BaseAc` | `int32` | **来源项**，合计只求一次 | 导入 | `API-CHR-013` → `API-CHT-001` | N | ↑ `INT-AC` |
| `damage_dice` | `DamageDice` | `TYP-DICE-EXPR` | **复用 B4 骰子表达式类型**，不自写随机 | 导入 | `API-CHT-DIE` → `API-CHT-DAMAGE` | N | ↑ `INT-DIE-ROLL` ↑ `INT-DAMAGE-PIPELINE` |
| `hostility` | `Hostility` | `FName`（行 ID 占位） | **字段照映射、枚举成员零建**：取值域待需求层重列 | 导入 | `MOD-ECO` | N | ⛔ `INT-HOSTILITY`（需求层 `[待立项]`，本层不裁决取值域） |
| `yield_total_kg` | `YieldTotalKg` | `double` | 单位 ↑ 需求层通用约定（kg） | 导入 | `API-ECO-*`（尸体产出） | N | ↑ `INT-WEIGHT-CAP` |
| `drops[]` | `Drops` | `TArray<TYP-DROP-ENTRY>` | `{行 ID, 数量, 概率}`；概率段是骰子表达式，不写百分数（`OPEN-0139` ✅已转骰式，需求库第三十一批 D-12） | 导入 | `API-DUN-006 ConsumeLoot`（兑现占位名 `API-DUN-LOOT`，B13；经 `API-CHT-DIE` `LOOT` 域消费，唯一数值源 `24-equip-item 第 4.6 节`） | N | ↑ `INT-DIE-ROLL` ↑ `TAB-ITEMS` |
| `respawn_days` | `RespawnPeriodDays` | `int32` | 游戏日；换算只经 `API-WRL-002`/`API-WRL-012` 出口 | 导入 | `JOB-DAILY-TICK` 侧的刷新（B9） | N | ↑ `INT-GAME-DAY` |
| `notes` | `Notes` | `FString` | 不参与任何结算（呈现或调试用） | 导入 | `MOD-UI` 调试面板 | N | ↑ `TAB-CREATURES` |

### 2.5 `TYP-SPELL-ROW` ← `TAB-SPELLS`（16 列；第五十九批补 `release_first` 映射，闭合第五十八批代码补列的文档同步）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `spell_id` | `RowId` | `FName` | 行 ID | 导入 | `MOD-MGC` | N | ↑ `TAB-SPELLS` |
| `name` | `DisplayName` | `FText` | 文案 | 导入 | `MOD-UI` | N | ↑ `TAB-SPELLS` |
| `level` | `Level` | `int32` | 位阶；法术位侧规则不在本层 | 导入 | `RUN-SPELL-SLOTS` | N | ↑ `INT-SPELL-SLOT` |
| `casting_time_s` | `CastingSeconds` | `int32` | ↑ `INT-GAME-DAY` 绝对秒口径；动作锁定 **B10 已交** | 导入 | **`API-INP-001`**（B10；原写 `API-AGI-*` 是**命名漂移**，全库无 `AGI` 命名空间，B10 修正）· 施法侧消费归 B11 `MOD-MGC` | N | ↑ `INT-ACTION-SPEED` |
| `range` | `RangeCells` | `int32` | **以格计**（↑ `INT-FOOTPRINT` 格键）；单位换算不写在字段名里 | 导入 | `MOD-MGC`、`MOD-CHT` | N | ↑ `INT-FOOTPRINT` ↑ `INT-PROJECTILE` |
| `duration` | `DurationSimSeconds` | `int32` | 换算成**绝对截止模拟秒**后投递到期队列 | 导入 | `JOB-EXPIRY-TICK`（`EXP-BUFF`/`EXP_COOLDOWN` 分类归 B11） | N | ↑ `INT-GAME-DAY` ↑ `ARC-TICK` D-4 |
| `concentration` | `bConcentration` | `bool` | 同时仅一条 | 导入 | `SM-CONCENTRATION` | N | ↑ `INT-CONCENTRATION` |
| `save_or_attack` | `Resolution` | `EAnjiaoSpellResolution` | 豁免 or 攻击骰；DC 纯函数在 `30-CONTRACT/36` | 导入 | `API-CHT-*`/`API-MGC-DC` | N | ↑ `INT-SPELL-DC` ↑ `INT-SAVE` |
| `damage` | `DamageExpr` | `TYP-DICE-EXPR` | 表达式，**只能交唯一管线** | 导入 | `API-CHT-DAMAGE` | N | ↑ `INT-DAMAGE-PIPELINE`（`INV-02`） |
| `damage_type` | `DamageType` | `EAnjiaoDamageType` | `TYP-DAMAGE-TYPE` 十三成员（B4 已定，**不建第二套**） | 导入 | `API-CHT-004` | N | ↑ `INT-DAMAGE-TYPE` |
| `vigor_cost` | `VigorCost` | `int32` | 闸门 `API-CHR-007` | 导入 | `MOD-CHR` | N | ↑ `INT-VIGOR` |
| `cooldown_s` | `CooldownSeconds` | `int32` | 非全局 CD；到期分类同 `66` 第 4 节留痕手法 | 导入 | `JOB-EXPIRY-TICK`（`EXP-COOLDOWN`） | N | ↑ `INT-SPELL-COOLDOWN` |
| `upcast_note` | `UpcastNote` | `FText` | 升环说明，**不参与结算** | 导入 | `MOD-UI` | N | ↑ `TAB-SPELLS` |
| `class_list[]` | `ClassRowIds` | `TArray<FName>` | 极限职业行 ID 列表（表驱动，不在代码里 `switch`） | 导入 | **`API-CLS-009`**（B10 已交；具体职业行 ID 落 `DT_ClassCfg.CLASS-*`，`69` 第 3.1 节） | N | ↑ `INT-HALF-CASTER` ↑ `需/10-CORE/15-class.md` |
| `ip_status` | `IpStatus` | `EAnjiaoIpStatus` | 三值（SRD／需改名／已改名），成员见 `61` 第 2.6 节 | 导入 | `MOD-UI`（改名呈现）、许可留证 | N | ↑ `OPEN-0017` |
| `release_first` | `bReleaseFirst` | `bool` | 首发实装标记（283 条全量保留、首发 50 条 true，其余 false 后期补）；**只承载事实，不参与结算** | 导入 | `MOD-MGC`（门控消费归 B11 法术批次） | N | ↑ 需/`30-DATA/31-spells-README`「首发实装清单」↑ `ADR-0030` D-6（第五十八批代码补列、第五十九批补映射同步） |

### 2.6 `TYP-FOOD-ROW` ← `TAB-FOOD`（13 列）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `food_id` | `RowId` | `FName` | 行 ID | 导入 | `MOD-FOOD` | N | ↑ `TAB-FOOD` |
| `name` | `DisplayName` | `FText` | 文案 | 导入 | `MOD-UI` | N | ↑ `TAB-FOOD` |
| `tier` | `Tier` | `EAnjiaoCraftTier` | 工艺档位 = `TYP-CRAFT-TIER` 四档（↑ `INT-CRAFT-MULT`，定义体 `需/22-food 第 1.2 节`）；**与 `TAB-RECIPES.tier` 的科技档两轴**，不得互填 | 导入 | `API-FOOD-001`/`006`（`30-CONTRACT/39`，B8 已建组；**只作分类与过滤标签，不参与乘法**，`ADR-S-0014` 备选 D） | N | ↑ `INT-CRAFT-MULT` |
| `hunger_recover` | `HungerRecover` | `int32` | 档位效果经 `API-CHR-007`，**本层不判档** | 导入 | `MOD-CHR`/`MOD-FOOD` | N | ↑ `INT-HUNGER` |
| `sanity_recover` | `SanityRecover` | `int32` | 理智池贡献：⛔ 各池贡献值需求层未给 ⇒ 只落字段不解读 | 导入 | `API-CHR-010`/`011` | N | ↑ `INT-SANITY` ↑ `INT-SANITY-POOL`（需求层 `[待立项]`） |
| `buff_id` | `BuffRowId` | `FName` | → buff 定义行；增益位三槽归 B11 | 导入 | `RUN-BUFF-SLOTS`（B11）→ `API-CHT-003` | N | ↑ `INT-BUFF-SLOT` ↑ `FORM-STACK-01` |
| `slots` | **不建字段** | — | ⛔ 与第 2.1 节同一令：体积轨零字段 | — | — | N | ⛔ `OPEN-0133` |
| `weight_kg` | `WeightKg` | `double` | 单位 ↑ 需求层通用约定（kg）；与 `TAB-ITEMS` 同列同名同类型 | 导入 | `API-ITEM-005` | N | ↑ `INT-WEIGHT-CAP` |
| `shelf_life` | `ShelfLifeDays` | `int32` | 游戏日；**食物类物品腐坏周期的唯一权威列**（v2.1 驱动列声明，`ADR-0029` A1）；第 2.1 节 `spoils` 周期段对食物行是其派生镜像 ⇒ 两列仍各建字段、不合并不改名，镜像一致性由导入管线校验 | 导入 | `API-ITEM-018` → `RUN-SPOILAGE` | N | ↑ `INT-SPOILAGE-MODEL` ↑ `INT-GAME-DAY` ↑ 需/`30-SCHEMA` v2.1 |
| `raw_risk` | `bRawRisk` | `bool` | 生食风险开关；后果规则不在本层 | 导入 | `MOD-FOOD`（B8） | N | ↑ `需/20-SYSTEM/22-food.md` |
| `ingredients[]` | `Ingredients` | `TArray<TYP-ITEM-AMOUNT>` | `{行 ID, 数量}` | 导入 | 料理制作（B8） | N | ↑ `TAB-ITEMS` |
| `facility_id` | `FacilityRowId` | `FName` | → `TAB-FACILITIES` | 导入 | `API-BLD-*` | N | ↑ `TAB-FACILITIES` |
| `price_gold` | `PriceGold` | `double` | **本层不预判**；一律经 `API-ECON-PRICE` 三口径 | 导入 | `MOD-ECON`（B12） | N | ↑ `INT-PRICE` ↑ `INT-PRICE-BUY` ↑ `INT-PRICE-SELL` |

### 2.7 `TYP-EQUIP-ROW` ← `TAB-EQUIPMENT`（16 列；v2.1 补列五件后 11→16，`ADR-0029` A1）

| 需求层列 | 本层字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|---|
| `equip_id` | `RowId` | `FName` | 行 ID | 导入 | `MOD-ITEM`（实例化时写进 `TYP-ITEM-ENTRY.RowId`） | N | ↑ `TAB-EQUIPMENT` ↑ `需/11-world 第 6.2.1 节` |
| `slot` | `Slot` | `EAnjiaoSlot` | `TYP-SLOT` **十三成员**（颈槽与护符槽分属两槽，不可互替） | 导入 | `API-ITEM-006` → `RUN-EQUIPPED` | N | ↑ `需/24-equip-item 第 1.1 节`（`OPEN-0097` ✅已决） |
| `ac_bonus` | `AcBonus` | `int32` | 来源项，**不求和**；合算点唯一 `API-CHT-001` | 导入 | `API-CHR-013` → `API-CHT-001` | N | ↑ `INT-AC` |
| `damage_dice` | `DamageDice` | `TYP-DICE-EXPR` | 复用 B4 类型；随机只能走 `API-CHT-DIE` | 导入 | `API-CHT-DIE` | N | ↑ `INT-DIE-ROLL` |
| `properties[]` | `PropertyRowIds` | `TArray<FName>` | 武器/护甲属性（术语 ↑ `需/13-combat.md`） | 导入 | `MOD-CHT`、`MOD-UI` | N | ↑ `需/10-CORE/13-combat.md` |
| `str_req` | `StrRequirement` | `int32` | 力量门槛；不足时后果以**贡献项 + 标记位**交出，本层不判 | 导入 | `API-ITEM-013`、`API-CHR-004` | N | ↑ `INT-ATTR-MOD` ↑ `需/15-class 第 5.1 节` |
| `stealth_disadv` | `bStealthDisadvantage` | `bool` | 隐匿劣势标记（**来源位由 B10 已交** `API-INP-004`；呈现归 B14） | 导入 | `API-CHT-006` 的输入位侧（✅已解除〔`ADR-0028`〕`OPEN-0224` **整条不准入实装**，B4 原状；B10 只交 `TYP-ADVANTAGE-SOURCE` 的来源侧） | N | ↑ `INT-STAND-STILL`（细则 ⛔`OPEN-0024`） |
| `weight_kg` | `WeightKg` | `double` | 实重，直接进负重；与 `TAB-ITEMS` 同列同名同类型 | 导入 | `API-ITEM-005` | N | ↑ `INT-WEIGHT-CAP` |
| `rarity` | `Rarity` | `EAnjiaoRarity` | `TYP-RARITY` 五档（独特装备一律唯一档） | 导入 | `MOD-ECON`、母材质着色 | N | ↑ `INT-RARITY-LADDER` |
| `durability` | `BaseDura` | `int32` | 类别基准耐久，与第 2.1 节同语义（装备本体耐久自成一层，不复用设施 L1） | 导入 | `API-ITEM-012` | N | ↑ `INT-DURA-MODEL`（装备层）↑ `OPEN-0096` ✅ |
| `spoils` | `bSpoils` + `SpoilPeriodDays` | `bool` + `int32` | 同第 2.1 节拆两字段；~~⛔ 逐件 CW／WP／SC 值**不在本表**（需求层 `30-SCHEMA` 无该列，见第 3.2 节）~~ **v2.1 已补列**：逐件 CW／WP／SC 值在本表下方三行（`ADR-0029` A1），原报告项解决留痕 | 导入 | `API-ITEM-018`/`009`/`010` | N | ↑ `INT-SPOILAGE-MODEL` ↑ `INT-SC-TRAILEFFECT` |
| `material_tier` | `MaterialTier` | `EAnjiaoMaterialTier` | `TYP-MATERIAL-TIER` 五档 M0–M4（**复用 B5 既有枚举**，`61` 第 2.5 节，不建第二套）；行标签不落盘 | 导入 | `API-ITEM-012`（耐久上限的材质系数项）、`API-ITEM-014`（维修材料口径） | N | ↑ 需/`24-equip-item 第 1.4 节`（五档系数全表在那一节）↑ 需/`30-SCHEMA` v2.1 补列说明 |
| `cw` | `Cw` | `int32` | 逐件保暖值（整数）；"—"＝该件无此维度 ⇒ 导入为 `0`；**合计走 `API-ITEM-010` 只读读数**，本字段不求和 | 导入 | `API-ITEM-010 GetThermalReadout()` → B9 `API-ECO-THERMAL` | N | ↑ `INT-WARMTH`（`ADR-0028` 第 9 条）↑ `FORM-STACK-01` |
| `wp` | `Wp` | `int32` | 逐件防水值（整数）；"—"＝该件无此维度 ⇒ 导入为 `0`；合计同上 | 导入 | 同 `cw` 行 | N | ↑ `INT-WETNESS`（`ADR-0028` 第 9 条）↑ `FORM-STACK-01` |
| `sc` | `Sc` | `int32` | 逐件气息索敌参数（整数）；鞣制后归 0 的口径在需求层（`OPEN-0175` ✅生态口径），本层只搬值 | 导入 | `API-ITEM-009` → B9 `API-ECO-TRAIL` | N | ↑ `INT-SC-TRAILEFFECT` ↑ 需/`24-equip-item 第 2.4 节` |
| `obtain` | `Obtain` | `EAnjiaoObtain` | `TYP-OBTAIN` 两成员（`CRAFT` 制作／`LOOT_SHOP` 战利品·商店；**本批新切**，`61` 第 2.6 节）；行标签不落盘 | 导入 | `MOD-ECON`（B12 定价渠道）、`MOD-UI`（图鉴获取途径页）、B13 掉落配额核对 | N | ↑ 需/`30-SCHEMA` v2.1 补列说明（`OPEN-0185`~`0188` ✅ A5 制作收缩配额） |

### 2.8 内联小结构（跨表复用，不另立业务表）

| 节点 | UE 名 | 字段 | 用途（出现处） | 上游 |
|---|---|---|---|---|
| `TYP-ITEM-AMOUNT` | `FAnjiaoItemAmount` | `ItemRowId`（`FName`）、`Count`（`int32`） | `TAB-RECIPES.inputs[]`、`TAB-FACILITIES.build_cost[]/inputs[]/outputs[]`、`TAB-FOOD.ingredients[]` | ↑ `INT-STACK` ↑ `TAB-ITEMS` |
| `TYP-DROP-ENTRY` | `FAnjiaoDropEntry` | `ItemRowId`（`FName`）、`Count`（`int32`）、`Chance`（`TYP-DICE-EXPR`） | `TAB-CREATURES.drops[]`（未来地牢掉落表同型复用） | ↑ `INT-DIE-ROLL` ↑ `TAB-ITEMS` |

- **两结构都不含任何百分比字面量**：概率一律是骰子表达式，随机数只能由 `API-CHT-DIE` 产生（`INV-01`）。
- 数组元素用 `FName` 行 ID，**不得**用 `TObjectPtr`、不得用数组下标（`ARC-OWNERSHIP` D-3；实例身份另有 `int64` 实例号，见 `66` 第 2.1 节）。

### 2.9 `RUN-CONTENT-SNAPSHOT` `FAnjiaoContentSnapshot` `[契约已定]`

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `Items` | `TMap<FName, FAnjiaoItemRow>` | 只读；键 = 行 ID，**写入后不可变** | 数据管线（`SEQ-BOOT` 内一步） | `API-ITEM-*`、`API-ECON-*` | **N** | `ARC-DATAPIPELINE` D-3 |
| `Recipes` | `TMap<FName, FAnjiaoRecipeRow>` | 同上 | 同上 | `API-FOOD-001`~`006`（`30-CONTRACT/39`，B8 已建组） | N | 同上 |
| `Facilities` | `TMap<FName, FAnjiaoFacilityRow>` | 同上 | 同上 | `API-BLD-*` | N | 同上 |
| `Creatures` | `TMap<FName, FAnjiaoCreatureRow>` | 同上 | 同上 | `API-ECO-*`、`API-DUN-*` | N | 同上 |
| `Spells` | `TMap<FName, FAnjiaoSpellRow>` | 同上 | 同上 | `API-MGC-*` | N | 同上 |
| `Food` | `TMap<FName, FAnjiaoFoodRow>` | 同上 | 同上 | `API-FOOD-*`、`API-CHR-*`（恢复量侧） | N | 同上 |
| `Equipment` | `TMap<FName, FAnjiaoEquipmentRow>` | 同上 | 同上 | `API-ITEM-*`、`API-CHR-013` | N | 同上 |
| `MissingRows` | `TArray<FName>` | **被 `API-*` 请求但表里没有**的行 ID；断言与报号用 | 快照自身 | `SEQ-BOOT` 断言、校验工具 | N | `ADR-S-0012` D-3 |

- 快照**不进存档**、**不参与 GC 对象图**（值拷贝或 `const` 引用，形状取舍见 `ADR-S-0012` D-2）；`RUN-*` 运行时状态仍在 `62`/`65`/`66`。
- 与 `RUN-ASSET-LEDGER`（`64` 第 2 节）是**两个不同快照**：那个是呈现台账统计，这个是内容数值；两者都以 `FName` 行 ID 为键，**不得互相内嵌**。

## 3. 边界与接缝（本批不越的部分）

### 3.1 与 `TAB-ASSETS` 的关系：只留指针

`TAB-ASSETS` 是需求层第八类表（`ADR-0026`，用户择 A），其逐列映射**唯一落点是 `60-DATA-MODEL/64-asset-binding.md`**（前六列原样 + 后八列本层 `[技术值]`）。本文件不重复那十四列，也不建第二张绑定表；导入流程从 `TAB-ASSETS` 一行进一行生成 `DT_AssetBinding`（`ARC-ASSET` 第 ⑤⑥ 环）。

### 3.2 三条已声明的接缝（都不新立号；**第二十八批两条转已解决**）

| 接缝 | 本层处置 | 为什么不新立号 |
|---|---|---|
| ~~需求层分册（`36a`/`36b`/`35`/`32`/`31-spells-*`）以 `#` 记行、列集 ⊄ `30-SCHEMA`（材质档、CW、WP、SC、获取途径、效果、时长、备注等无对应列）~~ **已解决（需求库第二十八批 `ADR-0029`，2026-11-12）**：七类业务表全部建成、四分册列对齐（`30-SCHEMA` v2.1 补列五件），本文件第 2.7 节同批补五字段；消耗品效果扩展表（`41-consumables`）列集待需求层下一版立项，仍归 `OPEN-0008` 承载 | ~~本文件只对 `30-SCHEMA` 的列契约逐列闭合；那些列不派生字段，等需求层阶段二拆表时一并定~~ 原处置留痕；现状 = 逐列闭合 + 补列五件已派生，行数据可导入（`DT_*` 资产生成仍归 Windows 侧内容导入） | 该执行面由 `OPEN-0008` 承载（**执行已完成**，需求库总表同批留痕），不另立号 |
| ~~腐坏周期两处同指（`TAB-ITEMS.spoils` 的周期段 vs `TAB-FOOD.shelf_life`）~~ **已解决（v2.1 驱动列声明）**：食物以 `TAB-FOOD.shelf_life` 为唯一权威列、`spoils` 周期段为派生镜像（非食物以 spoils 为唯一来源） | 两列**仍各建字段、不合并不改名**；镜像一致性由导入管线校验（数据面）；到期投递 owner 不变（B8/B9） | 需求层已裁（`ADR-0029` A1），本层只同步口径，无裁决动作 |
| ~~逐件 CW／WP／SC 值无表列~~ **已解决（v2.1 补列）**：`cw`/`wp`/`sc` 三列已在 `TAB-EQUIPMENT`，本文件第 2.7 节已派生字段 | 逐件值自表读入；`API-ITEM-009`/`010` 仍只出**只读读数**；**失温档判定与后果仍不属本文件**（`INT-WARMTH`/`INT-WETNESS` 已立项，后果侧归 B9 `API-ECO-THERMAL`，其准入状态以 `97-OPEN-S` 为准） | `OPEN-0229` 已由 `ADR-0028` 第 9 条裁决关闭；本行只更新数据面，不涉结算 |

### 3.2b 第二十八批新登记的两个接缝（需求层 R 组，镜像 `97-OPEN-S`）

| 接缝 | 本层处置 | 上游 |
|---|---|---|
| `TAB-FOOD.hunger_recover` 表值与公式复算 48 道不一致 | **表值一律按源稿实点导入**（本层不重算、不择一）；`API-FOOD-*` 消费表值，若日后按公式实现须先等口径收敛 | ⛔`OPEN-0239`（需求库第二十八批新立，`[待系统设计]`） |
| `TAB-SPELLS.upcast_note` 列与升环取消的残留矛盾 | `UpcastNote` 字段**照映射**（第 2.5 节），283 行恒空 ⇒ 导入空串；**不参与任何结算**（原口径不变）；删列与否等需求层裁决，本层不预删 | ⛔`OPEN-0240`（需求库第二十八批新立，`[待系统设计]`，建议保留空列） |

### 3.3 值不归本批

第 2 节全部是**列与类型**。行数据、数值、`⛔` 组的值由内容批次填（B8 生产／B9 生态／B12 经济／B13 地牢），十处接缝在 `62`/`65`/`66` 第 4 节原样保留（`ARC-DATAPIPELINE` D-2 与 GWT-DATA-07）。

> **第二十八批状态更新（2026-11-12）**：需求层七类业务表**行数据已建成**（需求库 `ADR-0029`：ITEMS 1267／FACILITIES 126／CREATURES 162／RECIPES 63／FOOD 63／SPELLS 283／EQUIPMENT 217 + 消耗品 46，跨表检查通过）⇒ **七表行数据上游就绪、可导入**；`DT_*` 资产的实际生成与 `⛔` 组之值仍归 Windows 侧内容导入批次（MacBook 不碰 `.uasset`，红线不变）。**本层技术配置表（九张 `DT_*Cfg`）的行值仍留空**——需求层建成的是七类业务表，不是本层技术配置表，两者不得混同。

## 4. 持久化标记（第四层输入）

- **七类业务表全部 = 静态内容 ⇒ 零存档字段**：存档只存行 ID（`FName`）与实例身份（`int64` 实例号 + `Quality` + `CurrentDura` + `RepairCount`…），见 `66` 第 2.1 节与第 3 节对账表。
- 因此**改一列数值不触发存档迁移**；只有**新增/删除字段**才递增 `schema_version` 并出迁移规则（↑ `INV-07`，`ADR-S-0006`、`ADR-S-0012` D-4）。
- 列名改名 = 需求层走 ADR + 版本号（`30-SCHEMA` 通用约定）；本层**不得**先把字段改名再去等需求层（L1/L4 顺序不可逆）。
- 第四层（B16）读什么：读本文件第 2 节的"持久化"列（全 `N`）+ `66`/`62`/`65` 的 `RUN-*` 落盘面，**不得**从内容表字段派生任何存档列。
