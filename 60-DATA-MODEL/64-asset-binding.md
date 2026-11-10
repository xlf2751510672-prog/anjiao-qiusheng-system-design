# 数据模型：资产绑定与呈现台账（`TAB-*` 行 ↔ 引擎资产）

<!--HEAD id="TYP-ASSET-*" kind="model" status="设计中" max_lines="300"
  upstream="可运行必需 TAB-ITEMS TAB-FACILITIES TAB-CREATURES TAB-EQUIPMENT TAB-FOOD TAB-SPELLS INT-FOOTPRINT INT-BODY-SIZE"
  req_src="需/30-DATA/30-SCHEMA.md"
  provides="TYP-ASSET-BINDING TYP-VISUAL-SLOT TYP-ASSET-TIER RUN-ASSET-LEDGER" consumes="MOD-ITEM MOD-BLD MOD-ECO MOD-DUN MOD-UI"
  load_with="00-ENTRY 10-ARCH/18-asset-pipeline.md 95-DECISION/51-ADR/ADR-S-0007-asset-strategy.md 60-DATA-MODEL/63-table-mapping.md"
  blocks="OPEN-0218"
-->

> 状态：`[设计中]`（B1 · 2026-11-10）。**形状已定、权威归属未定**：绑定键要写进需求层 `30-SCHEMA` 的哪一列，是需求层 `OPEN-0218`（⛔ 待用户拍板）。本文件按推荐 A 的形状实现，拍板后**只搬位置不改字段**。
> 本文件与 `63-table-mapping` 一样，是第三层（代码）与第四层（持久化）的交接面：**呈现资产的字段名只准在这里出现。**

## 1. 清单

| 节点 | 类型 | 定义位置 | 持久化 | 上游 |
|---|---|---|---|---|
| `TYP-ASSET-ID` | 值类型（`FName` 语义键） | 本文 第 2 节 | Y（存档只存 ID，不存路径） | 各 `TAB-*` 行 ID |
| `TYP-VISUAL-SLOT` | 枚举 | 本文 第 2 节 | N（静态表，随包） | ↑`可运行必需` |
| `TYP-ASSET-TIER` | 枚举（灰盒档位 L0–L3） | 本文 第 2 节 | N | `ADR-S-0007` D-3 |
| `TYP-ASSET-BINDING` | 结构体（DataTable 行） | 本文 第 2 节 | N | 七类 `TAB-*` |
| `RUN-ASSET-LEDGER` | 运行时只读快照 + 统计 | 本文 第 2 节 | N | `TYP-ASSET-BINDING` |

## 2. 字段定义

### `TYP-ASSET-ID` —— 绑定键 **`FName AssetId`**  `[已定形状 · ⛔归属 OPEN-0218]`

- **不是**资产路径、**不是** `UObject` 引用。它是一个稳定字符串，命名规则：`ASSET_<域>_<行ID>`（例 `ASSET_EQ_EQ-SWORD-LONG`、`ASSET_BLD_TAB-FACILITIES.F07`）。
- 谁写：绑定表（导入时人工/脚本生成）。谁读：`MOD-*` 装配 Actor 时、`MOD-UI` 取图标时。
- 规则：行 ID 改名 → `AssetId` 不变（沿用需求层 R3「ID 永不复用」的同层约定）；一行内容**至多一份**绑定。

### `TYP-VISUAL-SLOT` **`enum class EAnjiaoVisualSlot : uint8`**  `[已定]`

| 值 | 含义 | 缺失回退 |
|---|---|---|
| `Mesh` | 世界内可见网格（物品/设施/生物/房间） | L1 灰盒（尺寸来自 `↑ INT-FOOTPRINT` / `↑ INT-BODY-SIZE`） |
| `Icon` | UI 图标（背包/提示/图鉴） | 纯色占位 |
| `Sound` | 交互音效（拾取/使用/受击/环境） | 静音不报错 |
| `Vfx` | 特效/材质表现（命中、法术、腐坏阶段） | 无特效，用 UI 反馈代替 |
回退列的判据即 `10-ARCH/18` 第 3 节 GWT-ASSET-01/04：**空槽永不崩**。

### `TYP-ASSET-TIER` **`enum class EAnjiaoAssetTier : uint8`**  `[已定]`

`Placeholder_Engine`（L0） / `Placeholder_Sized`（L1） / `Formal_Mesh`（L2） / `Formal_Full`（L3） —— 语义与升档条件见 `ADR-S-0007` D-3。**这一列就是"还剩多少方块"的答案来源**。

### `TYP-ASSET-BINDING` **`struct FAnjiaoAssetBinding : FTableRowBase`**  `[已定形状]`

| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
| `AssetId` | `FName` | 唯一、非空 | 导入流程 | 装配层 | N | 本文 第 2 节 |
| `RowRef` | `FName` | `TAB-*.行ID` | 导入流程 | 校验工具 | N | ↑ 七类 `TAB-*` |
| `Domain` | `enum`（`Item`/`Facility`/`Creature`/`Food`/`Equipment`/`Spell`/`Dungeon`） | 七域 | 导入流程 | 队列统计 | N | ↑ `需/30-DATA/30-SCHEMA.md` 七表 |
| `Mesh` | `TSoftObjectPtr<UStaticMesh>`（角色走 Skeletal 变体） | 允许空 | 导入流程 | Actor 装配 | N | `ADR-S-0007` D-2 |
| `Icon` | `TSoftObjectPtr<UTexture2D>` | 允许空 | 导入流程 | `MOD-UI` | N | 同上 |
| `Sound` | `TSoftObjectPtr<USoundBase>` | 允许空 | 导入流程 | 交互反馈 | N | 同上 |
| `Vfx` | `TSoftObjectPtr<UMaterialInterface>` | 允许空 | 导入流程 | 表现层 | N | ↑ `INT-DAMAGE-TYPE`（命中色/特效分类） |
| `MatInstance` | `TSoftObjectPtr<UMaterialInterface>` | 母材质实例 | 导入流程 | 装配层 | N | `10-ARCH/18` 第 4 节 |
| `CollisionProfile` | `FName` | 引擎 profile 名，**灰盒期即须已配** | 导入流程 | 物理 | N | `ADR-S-0007` D-5 |
| `SocketHints` | `TArray<FName>` | 交互锚点/挂点名称，替换时**必须保持同名** | 导入流程 | 装配层/UI | N | `ARC-OWNERSHIP` D-4 |
| `Tier` | `EAnjiaoAssetTier` | L0–L3 | 台账流程 | 队列/统计 | N | `ADR-S-0007` D-3 |
| `SourceKind` | `enum`（`EngineDefault`/`Generated`/`Marketplace`/`Handmade`） | 单值 | 导入流程 | 许可留证 | N | `ADR-S-0007` D-5 许可项 |
| `SourceNote` | `FString` | 工具/模型/许可一句话 | 导入流程 | 台账 | N | 同上 |
| `Tris` / `TexSize` | `int32` / `int32` | 面数 / 贴图最长边 | 导入流程 | 预算守门 | N | `ADR-S-0007` D-5 `[技术值]` 上限 |

**为什么全是软引用（`TSoftObjectPtr`）**：硬引用会把全部资产拉进启动加载与 cook 依赖，且替换资产要重编译引用方。软引用让"换资产"成为纯数据改动 —— 这是 D-2 绑定契约能成立的引擎前提。

### `RUN-ASSET-LEDGER` **`struct FAnjiaoAssetLedgerSnapshot`**  `[设计中]`

只读快照，由进程级 Subsystem 在启动时从绑定表聚合（不参与 GC、不持久化）。

| 字段 | 类型 | 谁写 | 谁读 | 用途 |
|---|---|---|---|---|
| `ByDomainTier` | `TMap<Domain, TMap<Tier,int32>>` | 聚合 | 控制台命令 / `MOD-UI` 调试面板 | "还有多少方块" |
| `MissingSlots` | `TMap<Domain, TArray<FName>>` | 聚合 | 第 3 节判据 | 空槽清单 |
| `UnboundRows` | `TArray<FName>` | 聚合 | 校验脚本 | **有内容行、无绑定行** = 台账漏登记 |

## 3. 与需求层 `30-DATA` 的列映射（本文件的正题）

| 需求层表 | 绑定键来源 | 需要呈现的槽 | 状态 |
|---|---|---|---|
| `TAB-ITEMS` | `item_id` | Mesh + Icon | ⛔ 无列承载（`OPEN-0218`） |
| `TAB-EQUIPMENT` | `equip_id` | Mesh + Icon（+ 手持 socket） | ⛔ 同上 |
| `TAB-FOOD` | `food_id` | Mesh + Icon | ⛔ 同上 |
| `TAB-FACILITIES` | `facility_id` | Mesh（尺寸 `↑ INT-FOOTPRINT`）+ Sound | ⛔ 同上 |
| `TAB-CREATURES` | `creature_id` | Mesh/Skeletal + Icon + Sound | ⛔ 同上 |
| `TAB-RECIPES` | 不绑（无呈现） | — | 不适用 |
| `TAB-SPELLS` | `spell_id` | Vfx + Sound | ⛔ 同上 |
> **另有 `OPEN-0219`**：`TAB-FACILITIES` 现带 `exposure_delta` 与 `wear_layer` 的 L1 取值（两者所属决策已作废）。本层在 B6 派生 RowStruct 时**跳过这两项**并标 `⛔`，不据其实现任何管线。

## 4. 持久化标记（第四层输入）

- **绑定表本身不进存档**：它是静态内容（随包 `.uasset`）。存档只需要 `TYP-ASSET-ID` / 行 ID（`ARC-OWNERSHIP` D-7、`ADR-S-0006` D-2）。
- 因此**替换资产不会使旧存档失效**，`schema_version` 不因美术改动递增（↑ `INV-07` 只在字段面变更时触发）。
- 唯一例外：若某行从"有 mesh"变成"永久移除"，属于内容变更 → 需求层改表，走 `TAB-*` 行 ID 不复用规则，本层不自行处理。

## 5. 缺口与不做

| 项 | 处理 |
|---|---|
| 绑定表的权威归属 | ⛔ `OPEN-0218`（推荐 A：需求层新增 `TAB-ASSETS` 第八类表）。过渡落点 = `Content/Data/DT_AssetBinding` |
| 图集（Icon Atlas）合并策略 | 留 B14（`MOD-UI`）；本层只定 `Icon` 槽存在 |
| LOD / Nanite 逐资产预算 | 首版一律用引擎默认；帧预算数字等 `ADR-S-0004` |
| 本地化文案（物品名） | 归需求层 `name` 列 + 引擎本地化表，本层不定义 |
| DLC/热更分包 | 明确不做（`ADR-S-0007` 影响面） |

## 6. 可验证断言

- **GWT-ABIND-01**：Given 任一 `TAB-*` 行，When 其绑定行的四槽全空，Then 游戏正常运行（回退生效，`10-ARCH/18` GWT-ASSET-01）。
- **GWT-ABIND-02**：Given 绑定表存在 `RowRef` 不在需求层任何表中，Then 校验脚本报 `UnboundRows` 非空并失败（防幽灵绑定）。
- **GWT-ABIND-03**：Given 一次替换仅改 `Mesh` 与 `Tier` 两列，When 读旧存档，Then 一切照旧（证明第 4 节"资产不进存档"）。
- **GWT-ABIND-04**：Given 两个不同 `AssetId` 指向同一 `Mesh`，When 跑校验，Then 报警（同物异名 = 呈现重复，`INV-06` 的呈现面版本）。
