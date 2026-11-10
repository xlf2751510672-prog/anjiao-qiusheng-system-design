# 数据模型：资产绑定与呈现台账（`TAB-*` 行 ↔ 引擎资产）

<!--HEAD id="TYP-ASSET-*" kind="model" status="契约已定" max_lines="300"
  upstream="可运行必需 TAB-ASSETS TAB-ITEMS TAB-FACILITIES TAB-CREATURES TAB-EQUIPMENT TAB-FOOD TAB-SPELLS INT-FOOTPRINT INT-BODY-SIZE"
  req_src="需/30-DATA/30-SCHEMA.md"
  provides="TYP-ASSET-BINDING TYP-VISUAL-SLOT TYP-ASSET-TIER RUN-ASSET-LEDGER" consumes="MOD-ITEM MOD-BLD MOD-ECO MOD-DUN MOD-UI"
  load_with="00-ENTRY 10-ARCH/18-asset-pipeline.md 95-DECISION/51-ADR/ADR-S-0007-asset-strategy.md 60-DATA-MODEL/63-table-mapping.md"
  blocks="-"
-->

> 状态：`[契约已定]`（B1 起草 · 需求层第十四批 `ADR-0026` 后转正，2026-11-10）。**权威归属已定**：绑定键落需求层新立第八类表 **`TAB-ASSETS`**（`OPEN-0218` 用户择 A），本文件因此从"过渡实现"转为**正式派生**——本层的字段表与它**一对一**，本层只准追加 `[技术值]` 工程列，**不得另立第二张绑定表**。
> 本文件与 `63-table-mapping` 一样，是第三层（代码）与第四层（持久化）的交接面：**呈现资产的字段名只准在这里出现。**

## 1. 清单

| 节点 | 类型 | 定义位置 | 持久化 | 上游 |
|---|---|---|---|---|
| `TYP-ASSET-ID` | 值类型（`FName` 语义键） | 本文 第 2 节 | Y（存档只存 ID，不存路径） | ↑`TAB-ASSETS.asset_id` |
| `TYP-VISUAL-SLOT` | 枚举 | 本文 第 2 节 | N（静态表，随包） | ↑`可运行必需` |
| `TYP-ASSET-TIER` | 枚举（灰盒档位 L0–L3） | 本文 第 2 节 | N | `ADR-S-0007` D-3 |
| `TYP-ASSET-BINDING` | 结构体（DataTable 行，**一行 = 一个业务行 × 一个呈现槽**） | 本文 第 2 节 | N | ↑`TAB-ASSETS`（权威）+ 七类 `TAB-*` |
| `RUN-ASSET-LEDGER` | 运行时只读快照 + 统计 | 本文 第 2 节 | N | `TYP-ASSET-BINDING` |

## 2. 字段定义

### `TYP-ASSET-ID` —— 绑定键 **`FName AssetId`**  `[已定 · 权威 = 需/30-DATA/30-SCHEMA 的 TAB-ASSETS]`

- **不是**资产路径、**不是** `UObject` 引用。它是 `TAB-ASSETS.asset_id` 的原值，命名规则由需求层定：`ASSET_<域>_<row_ref>_<槽>`（例 `ASSET_ITEM_EQ-SWORD-LONG_MESH`、`ASSET_FACILITY_F07_ICON`），`域` ∈ `ITEM` `RECIPE` `FACILITY` `CREATURE` `SPELL` `FOOD` `EQUIP`。
- 谁写：导入流程（由 `TAB-ASSETS` 生成 `DT_AssetBinding`）。谁读：`MOD-*` 装配 Actor 时、`MOD-UI` 取图标时。
- 规则：**一行业务内容最多四条本表行**（每槽一条），同一 `row_ref` + `kind` 只准一行（重复即需求层 R1 违规，本层校验脚本据此报警）；行 ID 改名 → 已生成的 `AssetId` 不复用（沿用需求层 R3）。

### `TYP-VISUAL-SLOT` **`enum class EAnjiaoVisualSlot : uint8`**  `[已定]`（= 需求层 `TAB-ASSETS.kind` 的四值）

| 值 | 含义 | 缺失回退 |
|---|---|---|
| `Mesh` | 世界内可见网格（物品/设施/生物/房间） | L1 灰盒（尺寸来自 `↑ INT-FOOTPRINT` / `↑ INT-BODY-SIZE`） |
| `Icon` | UI 图标（背包/提示/图鉴） | 纯色占位 |
| `Sound` | 交互音效（拾取/使用/受击/环境） | 静音不报错 |
| `Vfx` | 特效/材质表现（命中、法术、腐坏阶段） | 无特效，用 UI 反馈代替 |
回退列的判据即 `10-ARCH/18` 第 3 节 GWT-ASSET-01/04：**空槽永不崩**。

### `TYP-ASSET-TIER` **`enum class EAnjiaoAssetTier : uint8`**  `[已定]`

`Placeholder_Engine`（L0） / `Placeholder_Sized`（L1） / `Formal_Mesh`（L2） / `Formal_Full`（L3） —— 语义与升档条件见 `ADR-S-0007` D-3。**这一列就是"还剩多少方块"的答案来源**。

### `TYP-ASSET-BINDING` **`struct FAnjiaoAssetBindingRow : FTableRowBase`**  `[已定 · 与需求层 `TAB-ASSETS` 一对一]`

> **前 6 列 = `TAB-ASSETS` 的六列**（原名、原义、原取值域，权威在需求层）；**后 8 列 = 本层 `[技术值]` 工程列**（需求层不管）。改前 6 列的任何语义必须**先回需求层改表**（L1/L4），不得在本层就地扩值。

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `AssetId` | `FName` | = `TAB-ASSETS.asset_id`，唯一、非空 | 导入流程 | 装配层 | N | ↑`TAB-ASSETS` |
| `RowRef` | `FName` | = `TAB-ASSETS.row_ref`（七类 `TAB-*` 的首列值） | 导入流程 | 校验工具 | N | ↑ 七类 `TAB-*` |
| `SlotKind` | `EAnjiaoVisualSlot` | = `TAB-ASSETS.kind`：`Mesh` `Icon` `Sound` `Vfx` | 导入流程 | 装配层 / `MOD-UI` | N | 本文 第 2 节 |
| `Placeholder` | `FSoftObjectPath` | = `TAB-ASSETS.placeholder`；**允许空**，空则由兜底规则给引擎默认方块（`10-ARCH/18` 第 3 节） | 导入流程 | Actor 装配 / UI | N | `ADR-S-0007` D-2 |
| `Final` | `FSoftObjectPath` | = `TAB-ASSETS.final`；空 = 仍在用占位。**替换一行 = 只改本列 + `Status` + `Tier`** | 导入流程 | 同上 | N | 同上 |
| `Status` | `enum`（`Unbound`/`Greybox`/`Replaced`/`Rejected`） | = `TAB-ASSETS.status` 四值一一映射（`未绑`/`灰盒`/`已替换`/`退回`） | 台账流程 | 队列统计 / 校验脚本 | N | ↑`TAB-ASSETS` |
| `MatInstance` | `TSoftObjectPtr<UMaterialInterface>` | 母材质 `M_AnjiaoStandard` 的实例 | 导入流程 | 装配层 | N | `10-ARCH/18` 第 4 节 |
| `CollisionProfile` | `FName` | 引擎 profile 名，**灰盒期即须已配** | 导入流程 | 物理 | N | `ADR-S-0007` D-5 |
| `SocketHints` | `TArray<FName>` | 交互锚点/挂点名称，替换时**必须保持同名** | 导入流程 | 装配层/UI | N | `ARC-OWNERSHIP` D-4 |
| `Tier` | `EAnjiaoAssetTier` | L0–L3，由 `Status`+`Final` 推导后冗余存放（便于分组统计） | 台账流程 | 队列/统计 | N | `ADR-S-0007` D-3 |
| `SourceKind` | `enum`（`EngineDefault`/`Generated`/`Marketplace`/`Handmade`） | 单值 | 导入流程 | 许可留证 | N | `ADR-S-0007` D-5 许可项 |
| `SourceNote` | `FString` | 工具/模型/许可一句话 | 导入流程 | 台账 | N | 同上 |
| `Tris` / `TexSize` | `int32` / `int32` | 面数 / 贴图最长边 | 导入流程 | 预算守门 | N | `ADR-S-0007` D-5 `[技术值]` 上限 |

**类型怎么定**：`Placeholder`/`Final` 只有一对 `FSoftObjectPath` 列，真实类型由 `SlotKind` 决定 —— 访问器负责 cast：`GetMesh()`→`UStaticMesh`（角色走 `USkeletalMesh` 变体）、`GetIcon()`→`UTexture2D`、`GetSound()`→`USoundBase`、`GetVfx()`→`UMaterialInterface`。**取值器对 `Mesh` 槽还必须处理 `↑ INT-FOOTPRINT` / `↑ INT-BODY-SIZE` 的尺寸回退**（灰盒方块按这两格放大，占位即正确体积）。

**为什么全是软引用（`FSoftObjectPath` / `TSoftObjectPtr`）**：硬引用会把全部资产拉进启动加载与 cook 依赖，且替换资产要重编译引用方。软引用让"换资产"成为纯数据改动 —— 这是绑定契约能成立的引擎前提。

### `RUN-ASSET-LEDGER` **`struct FAnjiaoAssetLedgerSnapshot`**  `[设计中]`

只读快照，由进程级 Subsystem 在启动时从绑定表聚合（不参与 GC、不持久化）。

| 字段 | 类型 | 谁写 | 谁读 | 用途 |
|---|---|---|---|---|
| `ByDomainTier` | `TMap<EAssetDomain, TMap<EAnjiaoAssetTier,int32>>` | 聚合 | 控制台命令 / `MOD-UI` 调试面板 | "还有多少方块"；`EAssetDomain` 由 `AssetId` 的域段解析，**不另存列** |
| `MissingSlots` | `TMap<EAssetDomain, TArray<FName>>` | 聚合 | 第 3 节判据 | 空槽清单（`Placeholder` 与 `Final` 双空） |
| `UnboundRows` | `TArray<FName>` | 聚合 | 校验脚本 | **有内容行、无绑定行** = 台账漏登记（对应需求层 `TAB-ASSETS.status=未绑`） |

## 3. 与需求层 `30-DATA` 的列映射（本文件的正题）

> **权威源 = 需求层 `TAB-ASSETS`（`ADR-0026`）**：本层不另立绑定表，`Content/Data/DT_AssetBinding` 由它逐行生成（一行进一行），因此需求层改一行绑定 = 引擎侧只改一行，代码不动。

| 需求层表 | 绑定键来源（= `TAB-ASSETS.row_ref` 的取值） | 需要呈现的槽（每槽一行） | 状态 |
|---|---|---|---|
| `TAB-ITEMS` | `item_id` | Mesh + Icon | ✅ `TAB-ASSETS` 承载（`ADR-0026`） |
| `TAB-EQUIPMENT` | `equip_id` | Mesh + Icon（+ 手持 socket） | ✅ 同上 |
| `TAB-FOOD` | `food_id` | Mesh + Icon | ✅ 同上 |
| `TAB-FACILITIES` | `facility_id` | Mesh（尺寸 `↑ INT-FOOTPRINT`）+ Sound | ✅ 同上 |
| `TAB-CREATURES` | `creature_id` | Mesh/Skeletal + Icon + Sound | ✅ 同上 |
| `TAB-RECIPES` | 不绑（无呈现） | — | 不适用（无需生成绑定行） |
| `TAB-SPELLS` | `spell_id` | Vfx + Sound | ✅ 同上 |
> **`OPEN-0219` 已闭（需求层同批回改完毕）**：`TAB-FACILITIES` 的 `exposure_delta` 已标 `[作废→INT-FACTION-DIPLOMACY 承担]`、`wear_layer` 取值域已收为 `L2`/`L3`。本层 B6 派生 RowStruct 时**仍跳过 `exposure_delta` 列**（作废留痕列，永不实现），`wear_layer` 只准出现 `L2`/`L3` 两值。

## 4. 持久化标记（第四层输入）

- **绑定表本身不进存档**：它是静态内容（随包 `.uasset`）。存档只需要 `TYP-ASSET-ID` / 行 ID（`ARC-OWNERSHIP` D-7、`ADR-S-0006` D-2）。
- 因此**替换资产不会使旧存档失效**，`schema_version` 不因美术改动递增（↑ `INV-07` 只在字段面变更时触发）。
- 唯一例外：若某行从"有 mesh"变成"永久移除"，属于内容变更 → 需求层改表，走 `TAB-*` 行 ID 不复用规则，本层不自行处理。

## 5. 缺口与不做

| 项 | 处理 |
|---|---|
| 绑定表的权威归属 | ✅ **已定**：需求层 `TAB-ASSETS` 第八类表（`OPEN-0218` 用户择 A · `ADR-0026`）→ 本层落点 `Content/Data/DT_AssetBinding`，**由它生成，不在本层维护第二份** |
| 图集（Icon Atlas）合并策略 | 留 B14（`MOD-UI`）；本层只定 `Icon` 槽存在 |
| LOD / Nanite 逐资产预算 | 首版一律用引擎默认；帧预算数字等 `ADR-S-0004` |
| 本地化文案（物品名） | 归需求层 `name` 列 + 引擎本地化表，本层不定义 |
| DLC/热更分包 | 明确不做（`ADR-S-0007` 影响面） |

## 6. 可验证断言

- **GWT-ABIND-01**：Given 任一 `TAB-*` 行，When 它的四行绑定（`Mesh`/`Icon`/`Sound`/`Vfx`）路径全空、甚至整组缺失，Then 游戏正常运行（回退生效，`10-ARCH/18` GWT-ASSET-01）。
- **GWT-ABIND-02**：Given 绑定表存在 `RowRef` 不在需求层任何表中，Then 校验脚本报 `UnboundRows` 非空并失败（防幽灵绑定；对应需求层 `TAB-ASSETS.row_ref` 闭合检查）。
- **GWT-ABIND-03**：Given 一次替换只改某个槽行的 `Final` + `Status` + `Tier` 三列，When 读旧存档，Then 一切照旧（证明第 4 节"资产不进存档"，`schema_version` 不变）。
- **GWT-ABIND-04**：Given 两个不同 `AssetId` 指向同一资产路径，When 跑校验，Then 报警（同物异名 = 呈现重复，`INV-06` 的呈现面版本）。
- **GWT-ABIND-05**：Given `TAB-ASSETS` 出现同一 `row_ref` + `kind` 的两行，When 生成 `DT_AssetBinding`，Then 导入失败并指出行号（需求层 `ADR-0026` 结论 3 的机械落点）。
