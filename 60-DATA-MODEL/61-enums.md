# 数据模型：枚举全集：时间相位/季/区域难度 + 属性压力/伤害类型与随机域 + 槽位/物品大类/品质稀有度材质/耐久与负重档

<!--HEAD id="TYP-*" kind="model" status="设计中" max_lines="490"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INV-07 INV-08 INT-DAMAGE-TYPE INT-BODY-SIZE INT-DRIVE INT-RARITY-LADDER INT-TIER INT-HALF-CASTER INT-HUNGER INT-ATTR-MOD INT-VIGOR INT-SANITY INT-HUNGER-RATE INT-SANITY-POOL INT-DIE-ROLL INT-DAMAGE-PIPELINE FORM-STACK-01 INT-STAND-STILL INT-WEIGHT-CAP INT-SLOT INT-STACK INT-INVENTORY INT-DURA-MODEL INT-QUALITY-TIER INT-SPOILAGE-MODEL INT-SC-TRAILEFFECT INT-PROJECTILE INT-CRAFT-MULT INT-SPELL-DC INT-SPELL-SLOT INT-CONCENTRATION INT-SPELL-COOLDOWN INT-BUFF-SLOT INT-HOSTILITY INT-LEVEL-CAP INT-PROFICIENCY INT-ACTION-SPEED TAB-ITEMS TAB-FACILITIES TAB-CREATURES TAB-SPELLS TAB-FOOD TAB-EQUIPMENT"
  req_src="需/40-INTERFACE.md 需/30-DATA/30-SCHEMA.md 需/20-SYSTEM/24-equip-item.md 第 1 节 第 2.6 节 第 3 节 第 5 节 第 7.1 节 需/20-SYSTEM/21-building.md 第 91.1.1 节 第 1.2 节 第 1.3 节 第 3.5 节 需/20-SYSTEM/22-food.md 第 1.2 节 第 1.4 节 第 2.4 节 第 2.5 节 第 2.6 节 第 3.2 节 第 3.3 节 第 3.5 节 第 5.4 节"
  provides="TYP-* RUN-*" consumes="MOD-SAV MOD-WRL MOD-CHR MOD-ITEM MOD-BLD MOD-FOOD MOD-ECO MOD-CLS MOD-INP MOD-MGC"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/34-container-item.md 30-CONTRACT/36-magic-facility.md 60-DATA-MODEL/63-table-mapping.md 60-DATA-MODEL/70-structs-magic.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md 95-DECISION/51-ADR/ADR-S-0010-dice-damage-pipeline.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md 95-DECISION/51-ADR/ADR-S-0012-content-snapshot.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 95-DECISION/51-ADR/ADR-S-0017-magic-buff-slots.md 60-DATA-MODEL/65-structs-combat.md 60-DATA-MODEL/66-structs-container.md 60-DATA-MODEL/69-structs-progression-input.md 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/40-input-action.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md"
  blocks="OPEN-0008 OPEN-0010 OPEN-0016 OPEN-0019 OPEN-0024 OPEN-0026 OPEN-0066 OPEN-0133 OPEN-0205"
-->

> 本目录是第三层（代码）与第四层（持久化）的**唯一交接面**。字段命名在此定，代码与存档都不得自造字段。
> 状态：`[设计中]`（2026-11-10 · B2 填**时间空间子集**＝第 2.1 节；B3 填**属性与三大压力子集**＝第 2.2 节；B4 填**战斗与随机子集**＝第 2.4 节；B5 填**物品与容器子集**＝第 2.5 节；**B6（2026-11-11）填内容表派生子集＝第 2.6 节**（域归属不变：本层只切成员名，值与语义仍在需求层原节，实装归各内容批次）；**B7（2026-11-11）填存档管线子集＝第 2.7 节**（三条枚举的**定义体在 `10-ARCH/15`**，本层只切 UE 符号与持久化标记）；**B8（2026-11-11）填设施与食物子集＝第 2.8 节**（十条，**全部是派生读数或调用参数，无一落盘**）；**B9（2026-11-11）填生态子集＝第 2.9 节**（`TYP-CARCASS-STAGE` 四阶段派生不落盘；`TYP-HOSTILITY` 保持零成员、采集六路径以 `FName` 占位不冻结、失温后果不建枚举；并校正 B8 遗漏的 `TYP-EXPIRY-CATEGORY` 五→七）；**B10（2026-11-12）填成长与输入子集＝第 2.10 节**（四条：`TYP-DIFFICULTY` 两档**落盘**、`TYP-CASTER-KIND` 四类行标签、`TYP-COMBAT-STATE` 两成员**判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`**、`TYP-ACTION-LOCK-STATE` 两态派生；职业／子职／经验来源／等级**不建枚举**、先攻**零枚举**）；**第二十八批（2026-11-12）同步需求层 v2.1 补列**：第 2.6 节补切 `TYP-OBTAIN` 两成员（`TAB-EQUIPMENT.obtain` 列的字段类型，↑ 需求库 `ADR-0029`）；**B11（2026-11-12）填法术与增益子集＝第 2.11 节**（三条：`TYP-BUFF-SLOT-KIND` 三独立槽、`TYP-BUFF-SOURCE` 四来源、`TYP-CONCENTRATION-STATE` 两态派生；并补 `TYP-EXPIRY-CATEGORY` 七→八 `RECOVERY`；法术/增益/环位**不建枚举**、先攻**零枚举**）；其余子集仍 `[未开工]`，逐批补）。
> **取值域纪律**：凡需求层给出取值域的枚举，本文件只写**成员名与 UE 类型**，不重列语义与数值（L1）——语义一律 `↑ INT-*`。
> 本文件的 `blocks` 分布：`TYP-CHUNK-KEY`（`OPEN-0221`，键形状可用、边长待需求层）· `TYP-SEASON` 的推进（`OPEN-0222`）· `TYP-VOLUME-TRACK` 的第二个取值（`OPEN-0133`）· `TYP-DAMAGE-TYPE` 的第 14 成员（`OPEN-0228`）· 第 2.5 节的 `TYP-SLOT` 三义消歧词条（`OPEN-0010`）、投射物上限（`OPEN-0026`）、堆叠键组成（`OPEN-0066`）、CW/WP 结算侧（`OPEN-0229`）与工具次数轴（`OPEN-0230`）。`OPEN-0223` 的取整口径不进本文件（它是表列取值，不是枚举成员）；`OPEN-0226`/`0227` 卡的是 `DT_CombatCfg` 列组、不卡本文件成员。**B8 追加**：第 2.8 节的 `TYP-RISK-TIER` 挂 `OPEN-0233`（饮水风险的**后果**无落点 ⇒ 成员照需求层六档切、后果不实现）；十条的成员集**不受 `OPEN-0008` 影响**（行值留空不改成员名），把 `OPEN-0008` 记进 `blocks` 只为批次追溯，不构成任何成员的接缝。**B9 追加**：第 2.9 节只切 `TYP-CARCASS-STAGE`（四阶段派生不落盘）；`TYP-HOSTILITY` 保持零成员、采集六路径以 `FName` 占位不冻结、失温后果不建枚举（✅已解除〔`ADR-0028`〕`OPEN-0229`）；基地卫生经用户 2026-11-11 裁定取消 ⇒ 新立 ⛔`OPEN-0234`（✅已决·执行未开工，L4 回流），本层不建任何卫生相关成员；并校正 B8 遗漏的 `TYP-EXPIRY-CATEGORY` 五→七（与 `13` 第 3.1 节对齐）。**B10 追加**：第 2.10 节的 `TYP-COMBAT-STATE` 挂 `OPEN-0238`（**整条级**：成员照需求层两态切、**进入/退出判据不实现**，`API-INP-005` 整条停 `[设计中]`、首版只交下界口径）；`OPEN-0237`（攻击间隔基准值与合成式）与 `OPEN-0236`（武器专精档位序）卡的是 `DT_ActionCfg`／`DT_ClassCfg` 的**空列组**、**不卡本节任何成员集**；`OPEN-0016`/`OPEN-0019`/`OPEN-0008` 是行值、同样不改成员名；`OPEN-0024`（站定成立边界）与 `OPEN-0205`（三段拆分）只影响判定与将来加态，**本批不建第三态**；`OPEN-0235`（✅已决·用户裁定取消先攻）⇒ 本节**零先攻成员**，记进 `blocks` 只为批次追溯。

## 1. 清单

| 节点 | 类型 | 定义位置 | 持久化 | 上游 | 状态 |
|---|---|---|---|---|---|
| `TYP-DAY-PHASE` | 枚举 | 本文件 第 2.1 节 | **N**（派生） | ↑ `INT-GAME-DAY` | `[契约已定]` |
| `TYP-SEASON` | 枚举 | 本文件 第 2.1 节 | **N**（派生） | ↑ `需/23-ecology 第 1.8 节`（两季制 `[已定]`） | `[设计中]`（推进 ✅已解除〔`ADR-0028`〕`OPEN-0222`） |
| `TYP-REGION-DIFFICULTY` | 枚举 | 本文件 第 2.1 节 | N | ↑ `INT-ZONE-DIFFICULTY` | `[契约已定]` |
| `TYP-EXPIRY-CATEGORY` | 枚举 | 本文件 第 2.1 节 | **Y**（队列项需要它分派） | ↑ `可运行必需` + `ARC-TICK` 第 3.1 节 | `[契约已定]` |
| `TYP-ABILITY` | 枚举 | 本文件 第 2.2 节 | **Y**（作字段索引，非独立载荷） | ↑ `INT-ATTR-MOD` | `[契约已定]` |
| `TYP-PRESSURE-ID` | 枚举 | 本文件 第 2.2 节 | N（作查询参数） | ↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY` | `[契约已定]` |
| `TYP-PRESSURE-BAND` | 枚举 | 本文件 第 2.2 节 | **N**（派生，`ADR-S-0009` D-2） | ↑ 三条压力接口 + `需/12-character 第 3.5 节` | `[契约已定]` |
| `TYP-SANITY-POOL` | 枚举 | 本文件 第 2.2 节 | **Y**（随池贡献项落盘） | ⛔ `INT-SANITY-POOL` `[待立项]`（成员名 ↑ 已定四池） | `[契约已定]`（成员）／数值 ⛔ |
| `TYP-CONTRIBUTION-MODE` | 枚举 | 本文件 第 2.2 节 | **Y** | ⛔ 同上（本层表示选择 `[技术值]`） | `[契约已定]` |
| `TYP-REST-KIND` | 枚举 | 本文件 第 2.2 节 | N（只进事件载荷） | ↑ `需/13-combat 第 2.3.8 节` | `[契约已定]` |
| `TYP-RING-BLOCK-TIER` / `TYP-REGEN-RATE-TIER` / `TYP-VOLUME-TRACK` / `TYP-CFG-KIND` / `TYP-ROUNDING-MODE` | 枚举（辅助） | 本文件 第 2.3 节 | N | ↑ 三压力接口 + 本层 `[技术值]` | `[契约已定]`；后两条的第二个取值 ⛔`OPEN-0133`/`OPEN-0223` |
| `TYP-DAMAGE-TYPE` / `TYP-RNG-DOMAIN` / `TYP-ADVANTAGE` / `TYP-ADVANTAGE-SOURCE` / `TYP-MITIGATION-KIND` / `TYP-MITIGATION-CHANNEL` / `TYP-DAMAGE-SOURCE-KIND` / `TYP-STACK-KIND` / `TYP-DAMAGE-RESULT-KIND` / `TYP-HP-CROSS-DIRECTION` | 枚举（战斗与随机面） | 本文件 第 2.4 节 | 见该节逐条 | ↑ `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `INT-DAMAGE-TYPE` `INT-STAND-STILL` `FORM-STACK-01` | `[契约已定]`；`FLAT_REDUCE` 成员首版无来源（第 2.4 节纪律） |
| `TYP-SLOT` / `TYP-ITEM-KIND` / `TYP-CONSUMABLE-KIND` / `TYP-QUALITY` / `TYP-RARITY` / `TYP-MATERIAL-TIER` / `TYP-DURA-BAND` / `TYP-ENCUMBRANCE-BAND` / `TYP-WEAR-CAUSE` / `TYP-MAINT-ACTION` | 枚举（物品与容器面） | 本文件 第 2.5 节 | 见该节逐条（**只有 `TYP-SLOT`、`TYP-QUALITY`、`TYP-ITEM-KIND` 随实例/穿戴面落盘**） | ↑ `INT-SLOT` `INT-STACK` `INT-INVENTORY` `INT-DURA-MODEL` `INT-QUALITY-TIER` `INT-RARITY-LADDER` `INT-WEIGHT-CAP` `INT-PROJECTILE` `INT-SC-TRAILEFFECT` + ↑ `需/24-equip-item 第 1 节`/`第 3 节`/`第 5 节`/`第 7.1 节` | `[契约已定]`；`TYP-QUALITY` 的堆叠合并 ⛔`OPEN-0066`、投射物上限 ⛔`OPEN-0026`、体积轨 ⛔`OPEN-0133`、工具次数轴 ✅已解除〔`ADR-0028`〕`OPEN-0230` |
| `TYP-ITEM-CATEGORY` / `TYP-FACILITY-CATEGORY` / `TYP-FACILITY-TIER` / `TYP-CRAFT-TIER` / `TYP-DRIVE` / `TYP-BODY-SIZE` / `TYP-DURA-LAYER` / `TYP-SPELL-RESOLUTION` / `TYP-IP-STATUS` / `TYP-HOSTILITY` / **`TYP-OBTAIN`** | 枚举（**内容表派生面**，B6；**`TYP-OBTAIN` 第二十八批补切**） | 本文件 第 2.6 节 | 全 **N**（行标签或调用参数，由 `RowId` 查得） | ↑ `TAB-ITEMS` `TAB-FACILITIES` `TAB-FOOD` `TAB-SPELLS` `TAB-CREATURES` `TAB-EQUIPMENT` `INT-TIER` `INT-DRIVE` `INT-CRAFT-MULT` `INT-BODY-SIZE` `INT-DURA-MODEL` `INT-SPELL-DC` `INT-HOSTILITY` ↑ `OPEN-0017` | `[契约已定]`（十条成员）；`TYP-HOSTILITY` **零成员**（`INT-HOSTILITY` 需求层 `[待立项]`） |
| `TYP-SAVE-SLOT-KIND` / `TYP-SAVE-TRIGGER` / `TYP-MIGRATE-OUTCOME` | 枚举（**存档管线面**，B7） | 本文件 第 2.7 节（**定义体在 `10-ARCH/15`**，本节只切符号） | `TYP-SAVE-SLOT-KIND` = **Y**；另两条 **N**（请求参数与返回值） | ↑ `INT-SAVE` `INV-07` ↑ `需/11-world 第 6.2.2 节`/`第 6.2.3 节` · `ADR-S-0006` `ADR-S-0013` | `[契约已定]`（三条共 17 成员）；⚠ `OPEN-0227` 的读档侧处置已定为"只断言不截断"⇒ 不建截断类成员 |
| `TYP-FOOD-LAYER` / `TYP-RISK-TIER` / `TYP-INGEST-SIZE` / `TYP-FLAVOR-TAG` / `TYP-PREPROCESS-KIND` / `TYP-CRAFT-HIGHLIGHT` / `TYP-MONOTONY-TIER` / `TYP-TEARDOWN-MODE` / `TYP-FACILITY-STATE` / `TYP-WEAR-TRIGGER` | 枚举（**设施与食物面**，B8） | 本文件 第 2.8 节 | 全 **N**（派生读数或调用参数；落盘的只有 `67` 的 `ConsecutiveCount`／`CurrentValue`／`CycleCount` 等**整数事实**，档一律现算） | ↑ `INT-SPOILAGE-MODEL` `INT-HUNGER-RATE` `INT-CRAFT-MULT` `INT-DURA-MODEL` `INT-DRIVE` `INT-TIER` ↑ `需/22-food 第 1.4 节`/`第 2.4 节`/`第 2.5 节`/`第 2.6 节`/`第 3.2 节`/`第 3.3 节`/`第 3.5 节` ↑ `需/21-building 第 1.3 节`/`第 3.5 节` · `ADR-S-0014` | `[契约已定]`（十条共 44 成员）；`TYP-RISK-TIER` 的饮水风险后果 ✅已解除〔`ADR-0028`〕`OPEN-0233` |
| `TYP-CARCASS-STAGE` | 枚举（**生态面**，B9） | 本文件 第 2.9 节 | **N**（阶段 = `f(now, Deadline, span)` 派生，`ADR-S-0015` D-1/D-2） | ↑ `INT-SPOILAGE-MODEL` ① 层（`[已定]`，尸体四阶段内容已并入）· `INT-BODY-SIZE` · `ADR-S-0015` | `[契约已定]`（四成员）；日阈值走 `DT_EcoCfg` 的 `CORPSE-STAGE-*` 行 ⛔`OPEN-0008`；`TYP-HOSTILITY` 仍**零成员**（第 2.6 节）、采集六路径 `FName` 占位不冻结、失温后果**不建枚举** ✅已解除〔`ADR-0028`〕`OPEN-0229` |
| `TYP-DIFFICULTY` / `TYP-CASTER-KIND` / `TYP-COMBAT-STATE` / `TYP-ACTION-LOCK-STATE` | 枚举（**成长与输入面**，B10） | 本文件 第 2.10 节 | **只有 `TYP-DIFFICULTY` = Y**（作 `RUN-SAVE-HEADER.Difficulty`）；另三条 **N**（行标签／派生） | ↑ `INT-LEVEL-CAP` `INT-PROFICIENCY` `INT-HALF-CASTER` `INT-ACTION-SPEED` `INT-STAND-STILL` `INT-SAVE` ↑ `需/11-world 第 6.1 节`/`第 6.2.2 节`/`第 6.2.3 节` ↑ `需/15-class 第 5.1 节`/`第 5.3 节`/`第 5.4 节` · `ADR-S-0016` `ADR-S-0003` | `[契约已定]`（三条）；`TYP-COMBAT-STATE` `[设计中]`（**判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`**，整条级）；职业／子职／经验来源／等级**不建枚举**、先攻**零枚举**（⛔`OPEN-0235` ✅已决） |
| `TYP-BUFF-SLOT-KIND` / `TYP-BUFF-SOURCE` / `TYP-CONCENTRATION-STATE` | 枚举（**法术与增益面**，B11） | 本文件 第 2.11 节 | `TYP-BUFF-SLOT-KIND`/`TYP-BUFF-SOURCE` = **Y**（作键/随增益项）；`TYP-CONCENTRATION-STATE` = **N**（派生） | ↑ `INT-BUFF-SLOT` `INT-CONCENTRATION` ↑ `需/24-equip-item 第 7.2 节` · `ADR-S-0017` | `[契约已定]`（三条）；专注窗口 ⛔`OPEN-0241` 不卡成员集；法术/增益/环位**不建枚举**、先攻**零枚举** |
| `TYP-PRICE-KIND` / `TYP-MERCHANT-KIND` / `TYP-RAID-TIER` | 枚举（**经济与聚落关系面**，B12） | 本文件 第 2.12 节 | 全 **N**（调用参数与事件载荷，不落盘） | ↑ `INT-PRICE` `INT-FACTION-DIPLOMACY` ↑ `需/25-economy 第 3/4/5 节` `需/21-building 第 3.6.5 节` · `ADR-S-0018` | `[契约已定]`（三条）；级别映射 ⛔`OPEN-0245` 不卡成员集；好感档/F 档/阵营/商人/任务**不建枚举**、先攻**零枚举** |
| `TYP-DUN-ROOM-KIND` / `TYP-DUN-EXIT-KIND` / `TYP-DEATH-CHOICE` | 枚举（**地牢与撤离子集**，B13） | 本文件 第 2.13 节 | 前两条 **Y**（随房间/撤离点落 `SEC-DUN`）；`TYP-DEATH-CHOICE` **N**（调用参数与事件载荷） | ↑ `INT-ZONE-DIFFICULTY` `INT-SAVE` ↑ `需/26-dungeon 第 3/5 节` `需/11-world 第 6.2.3 节` · `ADR-S-0020` | `[契约已定]`（三条）；生成规模 ⛔`OPEN-0008` 不卡成员集；层序/保险种类/唯一装备**不建枚举**、先攻**零枚举** |
| `TYP-*` 其余（生物敌意取值域…） | 枚举 | 待填（生物敌意取值域随 `INT-HOSTILITY` 立项） | — | 各 `INT-*` | `[未开工]`（B6 只切**内容表逐列映射需要**的九条，B7 只切**存档管线需要**的三条，B9 只切**生态派生需要**的 `TYP-CARCASS-STAGE`，B10 只切**成长与输入需要**的四条，B11 只切**法术与增益需要**的三条，B12 只切**经济与聚落关系需要**的三条，B13 只切**地牢与撤离需要**的三条，域归属不变） |
| 结构体全集 | `USTRUCT` | `62-structs.md`（时间空间 + 属性压力）· `65-structs-combat.md`（战斗与随机）· `66-structs-container.md`（物品与容器）· **`67-structs-facility.md`（设施与食物，B8）**· **`68-structs-ecology.md`（生态，B9）**· **`69-structs-progression-input.md`（成长与输入，B10）**· **`70-structs-magic.md`（法术与增益，B11）**· **`71-structs-economy.md`（经济与聚落关系，B12）**· **`72-structs-dungeon.md`（地牢与唯一性，B13）** | 见各文件 | — | `62`/`65` `[契约已定]`；`66` `[设计中]`（B5）；`67` `[设计中]`（B8）；`68` `[设计中]`（B9）；`69` `[设计中]`（B10）；`70` `[设计中]`（B11）；`71` `[设计中]`（B12，关系面冻结）；`72` `[设计中]`（B13） |

## 2. 字段模板（逐条复制）
```
### TYP-XXX / RUN-XXX  `<UE 类型名>`  [状态]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
```
- 取值域来自需求层枚举时，**只写 `↑ INT-*`**，不重列取值（L1）。

### 2.1 时间空间子集（B2 已定）

#### TYP-DAY-PHASE  `EAnjiaoDayPhase`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`DAY`、`NIGHT`（**二值、互斥、完备**——任一时刻恰属其一，无"黄昏"第三态；过渡只是呈现层插值，见 `ADR-S-0008` D-4 与 `MOD-UI` B14）
- 取值域语义：↑ `INT-GAME-DAY`（本层不重述昼/夜时长）
- 谁写：无（派生，不落存储）；谁读：全体只读经 `API-WRL-004`
- 持久化：**N**（存了就是第二事实源，违 `ARC-TICK` D-3）
- 判定：成员名不得增删；若 `OPEN-0220` 裁 B（季节可变日照），**成员不变**，只改边界表的行

#### TYP-SEASON  `EAnjiaoSeason`  [设计中]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`GROWING`、`BARREN`（↑ 需求层两季制：生长季 / 枯季）
- ⛔ 缺口：**`OPEN-0222`**——一季多少游戏日需求层未定义 ⇒ 本枚举**形状可定、推进不可算**
- 谁写：无（派生自日序 + 季表）；谁读：`MOD-ECO`/`MOD-FOOD`/`MOD-BLD`/`MOD-UI`（经 `API-WRL-005`）
- 持久化：**N**（同上）
- 禁止：为绕开 `OPEN-0222` 而加 `UNKNOWN`/`DEFAULT` 成员——那会让"永远是生长季"的静默失效合法化（见 `API-WRL-005` 失败语义）

#### TYP-REGION-DIFFICULTY  `EAnjiaoRegionDifficulty`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`ZONE_LV1_4`、`ZONE_LV5_8`、`ZONE_LV9_12`、`UNDEFINED`（三档的名称与加值一律 ↑ `INT-ZONE-DIFFICULTY`，本层**只给成员名**不重列其加值；`UNDEFINED` 用于"位置不在任何分区"，**不得**当作最低档使用——见 `API-WRL-009` 失败语义）
- 谁写：无（查表派生）；谁读：`MOD-ECO`/`MOD-DUN`/`MOD-CLS`
- 持久化：N（区域划分本身属 `RUN-WORLD-STATE` 的世界面，归 B9 的 `SEC-WORLD`／B16；**B7 零字段**）
- 纪律：需求层已定"敌人不随玩家等级缩放" ⇒ 本枚举**只能**由位置查得，禁止任何"按玩家等级动态升降档"的实现入口

#### TYP-EXPIRY-CATEGORY  `EAnjiaoExpiryCategory`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员 = `ARC-TICK` 第 3.1 节的队列类别：`SPOILAGE`、`COOLDOWN`、`BUFF`、`RESPAWN`、`BILL`、`BUILD`、`PRODUCTION`、`RECOVERY`（**八个**，一一对应那张表，**新增类别须同批改 `ARC-TICK`**）；**B9 校正**：B8 在 `13` 第 3.1 节增 `BUILD`／`PRODUCTION` 两类时漏改本行（原写"五个"），B9 补齐；**B11 补 `RECOVERY`**（法术位恢复完成，`MOD-MGC` 回调 `API-MGC-005`，`ADR-S-0017` D-2）；`EXP-SPOILAGE` 一类的权威处理方含 `MOD-FOOD`（②食材）／`MOD-ECO`（①尸体）／`MOD-ITEM`（持数据），三方共用同一队列（`ADR-S-0015` D-2）
- 谁写：各权威模块投递队列项时填；谁读：`JOB-EXPIRY-TICK`（仅用于分派回调，**不含规则**）
- 持久化：**Y**（队列项要能往返，否则读档后腐坏/冷却全丢 → `RUN-EXPIRY-ENTRY`，见 `62-structs`）
- 上游：↑ `可运行必需`（结构）、各类别的规则语义 ↑ 各 `INT-*`（`INT-SPOILAGE-MODEL` / `INT-SPELL-COOLDOWN` / `INT-SC-TRAILEFFECT` …）

### 2.2 属性与三大压力子集（B3 已定）

#### TYP-ABILITY  `EAnjiaoAbility`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`STR`、`DEX`、`CON`、`INT`、`WIS`、`CHA`（六项名称与语义 ↑ `INT-ATTR-MOD`；本层只给成员名，**不重列各自影响面**）
- 谁写：无（作枚举参数与数组下标，不是存储字段本身；基础值在 `RUN-CHR-ATTRIBUTES`）；谁读：`API-CHR-001`~`004` 与全部检定入口
- 持久化：**Y**（间接——修改器项与点购记录以它为键，见 `62-structs` 的 `TYP-ABILITY-MODIFIER`）
- 禁止：① 加 `NONE`/`ALL` 之类的第七成员（会让"哪个属性参与"变成可省略参数）；② 用 `int32` 裸下标代替本枚举传参（grep 得到 `int32 Attr` = 违例）

#### TYP-PRESSURE-ID  `EAnjiaoPressureId`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`HUNGER`、`VIGOR`、`SANITY`（↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY`；**恰三个**，与 `40-STATE/41` 三条 `SM-*` 一一对应）
- 谁写：无（作查询参数）；谁读：`API-CHR-006`/`007`、`EVT-CHR-001` 载荷
- 持久化：N（它只是 ID）
- 禁止：把"理智池"当第四种压力塞进来（池是 `TYP-SANITY-POOL`，属理智内部结构）

#### TYP-PRESSURE-BAND  `EAnjiaoPressureBand`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（前缀即归属，一条枚举覆盖三机，便于事件载荷与 UI 通用渲染）：
  - 饥饿：`HUNGER_SATED`、`HUNGER_STABLE`、`HUNGER_LOW`、`HUNGER_VERY_LOW`、`HUNGER_CRITICAL`、`HUNGER_EMPTY`
  - 体力：`VIGOR_READY`、`VIGOR_EXHAUSTED`
  - 理智：`SANITY_STABLE`、`SANITY_STRAINED`、`SANITY_UNNERVED`、`SANITY_FRAGILE`、`SANITY_BROKEN`
- 取值域语义：**成员 ↔ 阈值行的对应关系只写在 `DT_PressureCfg` 的 `PRS-BAND-*` 行**（↑ `需/12-character 第 3.5.1/3.5.2/3.5.3 节`）；本文件**不写任何边界数**（L1）
- 谁写：无（纯派生，`ADR-S-0009` D-2）；谁读：`API-CHR-006`/`007`、`MOD-MGC`/`MOD-BLD`/`MOD-CHT`/`MOD-ECO`/`MOD-UI`
- 持久化：**N**——存了即第二事实源，且读档后必须重算才对（`GWT-ATTR-09` grep 项之一）
- 判定：**成员数与命名 = `40-STATE/41` 第 1 节的三行态集**，两处必须同步改；**禁止**为"未定义档"加 `UNKNOWN`（那是配置未就绪，走 `SEQ-BOOT` 断言）；体力侧**不得**因玩测想加中间档而在此增员——先回需求层补阈值口径（L3）

#### TYP-SANITY-POOL  `EAnjiaoSanityPool`  [契约已定]（成员名已定 · 贡献值 ⛔）
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`ENVIRONMENT`（环境：黑暗／无光源）、`COMBAT`（战斗：受击）、`EVENT`（事件：地牢深层恐怖、邪教接触）、`PHYSIOLOGICAL`（生理：饥饿连锁）——四池的名称与归属 ↑ `需/12-character 第 3.5.3 节`，本层不重列各池条款
- 谁写：`API-CHR-010` 的投递方（`MOD-BLD`/`MOD-FOOD`/`MOD-ECO`/`MOD-DUN`/`MOD-CHT`/`MOD-MGC`）；谁读：净值重算与 `MOD-UI` 的解释面板
- 持久化：**Y**（每条池贡献项都带它，见 `62-structs` 的 `TYP-SANITY-CONTRIBUTION`）
- ⛔ 缺口：**`INT-SANITY-POOL` 需求层 `[待立项]`**——各池贡献值、恢复量与日增封顶的数**不在本层发明**；立项后只填 `DT_PressureCfg`，成员名不动
- 禁止：第五个池成员（新增来源须先在需求层改第 3.5.3 节）；用"池内累加"实现（口径是**池内取最高、池间相加**，↑ 同节 + `FORM-STACK-01`）

#### TYP-CONTRIBUTION-MODE  `EAnjiaoContributionMode`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`INSTANT`（应用即出列表，如受击一次）、`SUSTAINED`（持续存在直到条件撤销或被 `API-CHR-011` 撤销，如黑暗）
- 性质：**本层表示选择 `[技术值]`**（`ADR-S-0009` D-3）——需求层只说"独立计算 / 分池相加"，没说这两类要放在同一容器的哪一个字段里；本枚举把两句落到一个可重算的列表上，**不新增任何规则**
- 谁写：投递方；谁读：`MOD-CHR` 的重算与撤销逻辑、`MOD-SAV`（须落盘）
- 持久化：**Y**
- 判定：同一 `SourceId` 的 `Mode` 不得变化（变了说明两套系统抢同一身份 → Development 断言，见 `API-CHR-010` 失败语义）

#### TYP-REST-KIND  `EAnjiaoRestKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员：`SHORT`、`LONG`（↑ `需/13-combat 第 2.3.8 节` 的短休／长休定案；本层不重述时长）
- 谁写：`MOD-CHR` 的休息入口（经 `API-WRL-008` 快进后随返回值一并组载荷）；谁读：`EVT-CHR-002` 订阅方（`MOD-SAV`、`MOD-MGC`、`MOD-UI`）
- 持久化：N（只进事件载荷）
- 禁止：加"午睡／通宵"之类成员——那要求需求层先补休息档位（L3）

### 2.3 辅助枚举（B3：效果位与表列取值域）

> 这一组是**本层表示选择**（`[技术值]`，`ADR-S-0009` D-2/D-5/D-6）：它们把需求层的中文口径切成可判定的枚举，**本身不携带任何数值语义**；UE 类型一律 `UENUM(BlueprintType) : uint8`。

| 节点 | UE 名 | 成员 | 谁读 | 持久化 | 上游 / 状态 |
|---|---|---|---|---|---|
| `TYP-RING-BLOCK-TIER` | `EAnjiaoRingBlockTier` | `NONE`、`HIGH_ONLY`、`ALL`（"偏高阶"的划分来自 `API-CHR-012`，本枚举不含环位） | `API-CHR-007` 的环位阻断位 → `MOD-MGC` | N | ↑ `INT-HUNGER` `INT-SANITY` `[契约已定]` |
| `TYP-REGEN-RATE-TIER` | `EAnjiaoRegenRateTier` | `DOUBLED`、`NORMAL`、`HALVED`、`STOPPED` | `API-CHR-007` 的体力恢复位 → `JOB-PRESSURE-TICK` | N | ↑ `INT-VIGOR` `INT-HUNGER` `[契约已定]` |
| `TYP-VOLUME-TRACK` | `EAnjiaoVolumeTrack` | `NOT_IMPLEMENTED`（首版唯一取值） | `API-CHR-005` 载荷 | N | ⛔ `OPEN-0133`（体积轨随二版）；**禁止**为"能装 0 件"而加第二个取值 |
| `TYP-CFG-KIND` | `EAnjiaoCfgKind` | `BAND_EDGE`、`PERIOD`、`RATE`、`MULT`、`FLAG`、`CAP` | `DT_PressureCfg` 的 `Kind` 列（`62-structs` 第 2.11 节） | N（表随包静态） | 本层 `[技术值]` `[契约已定]` |
| `TYP-ROUNDING-MODE` | `EAnjiaoRoundingMode` | `FLOOR`、`CEIL`、`ACCUMULATE`（**三值只是 `OPEN-0223` 三个备选的形状，不是三种都合法**） | `DT_PressureCfg.RoundingMode` 列 → `JOB-PRESSURE-TICK` | N | ⛔ **`OPEN-0223`**：需求层未裁定 ⇒ 本列**留空**，启动期断言失败并报号（`GWT-ATTR-08`）。裁决后只填一行，成员名与签名不动 |

### 2.4 战斗与随机子集（B4 已定）

> 本节的共同纪律：**枚举成员只是把需求层已定的中文口径切成可判定的符号**，任何档位数值、倍率、骰面都不出现在本节（L1）；语义一律 `↑`。UE 类型一律 `UENUM(BlueprintType) : uint8`，除注明外**不持久化为独立字段**（只随所属载荷成员落盘）。

#### TYP-DAMAGE-TYPE  `EAnjiaoDamageType`  [契约已定]
- 成员（**14 个**，与需求层的 14 类**一一对应、顺序即口径**）：`BLUNT`、`PIERCE`、`SLASH`、`FIRE`、`COLD`、`LIGHTNING`、`ACID`、`POISON`、`FORCE`、`PSYCHIC`、`RADIANT`、`NECROTIC`、`THUNDER`、**`INTERNAL_FAILURE`**（内部衰竭，第 14 类；第三十六批按 ✅`OPEN-0228` 已决补入——需求层 `ADR-0028` 第 8 条已回写 `需/13-combat 第 3.4.1 节` 与 `INT-DAMAGE-PIPELINE` 第⑤条，非本层自创）
- 取值域语义：↑ `INT-DAMAGE-TYPE`（定义体 `需/13-combat 第 3.4 节`）；本文件**不写中文名对照**（那是内容表与 `MOD-UI` 的呈现映射，B6/B14）
- **`INTERNAL_FAILURE` 特殊口径**（↑ `需/13-combat 第 3.4.1 节` `[已定]`）：只为周期性状态扣血而设（饥饿归零、失温冻伤）；**免疫/抗性/易伤/固定减伤四步对其一律不适用**；**不可被 `API-CHT-004` 注入或赋予抗性**（注入该类型 ⇒ 断言）；不参与元素抗性四档阶梯
- 谁写：无（作字段与参数）；谁读：`API-CHT-004`/`API-CHT-DAMAGE`、`MOD-ITEM`（`36a` 逐件标注）、`MOD-ECO`（生物天然抗性）、`MOD-CHR`（归零扣血路径的类型实参）
- 持久化：**Y**（随 `TYP-MITIGATION-ENTRY` 落盘，见 `65-structs-combat` 第 2.4 节）
- 禁止：① 第 15 种类型（新增类型须先回需求层改 `INT-DAMAGE-TYPE`，L3/R6）；② 用 `FName` 或 `FString` 传伤害类型（grep 到即违例，`GWT-CHT-08`）；③ 把"无类型"当成员（`NONE`）——环境类伤害同样必须归一类
- ~~⚠ OPEN-0228 的落点就在本枚举：需求层没表态、既不加第 14 成员也不塞 NONE、该调用路径停 [设计中]~~ **✅已决**（需求层 `ADR-0028` 第 8 条：经统一入口、类型「内部衰竭」、四步减免不适用）；`MOD-CHR → API-CHT-DAMAGE` 归零扣血路径的类型实参 = `INTERNAL_FAILURE`，可交实装（第三十六批同步，原留痕不删）

#### TYP-RNG-DOMAIN  `EAnjiaoRngDomain`  [契约已定]
- 成员：`COMBAT`（命中与伤害骰）、`LOOT`（掉落）、`SPAWN`（刷怪与每日刷新）、`GENERATION`（世界与地牢生成）、`SAMPLING`（其余抽样：抽样、噪声、非玩法随机）
- 上游：↑ `INT-DIE-ROLL` 列举的用途分类（第①条的"命中、伤害骰、掉落、刷新、生成"）；五分为本层落地选择 `[技术值]`（`ARC-RNG` 1.2）
- 谁写：无（作参数与 `RUN-RNG-STREAMS.DrawsUsed` 的键）；谁读：`API-CHT-DIE`、`MOD-SAV`
- 持久化：**Y**（作 `TMap` 键）
- 判定：新增域 = `RUN-RNG-STREAMS` 迁移（补一条 `DrawsUsed = 0`，`65` 第 2.1 节）；**禁止**用域名字符串或 `int32` 裸下标代替本枚举

#### TYP-ADVANTAGE  `EAnjiaoAdvantage`  [契约已定]
- 成员：`NONE`、`ADVANTAGE`、`DISADVANTAGE`（三值**互斥完备**：同时存在时按抵消处理，结果即 `NONE`）
- 取值域语义：↑ `INT-DIE-ROLL` 第③条（双骰取高/取低，全工程仅 `API-CHT-DIE` 一处实现）；抵消规则 ↑ `需/13-combat 第 2.3.6 节`
- 谁写：调用方（`API-CHT-006` 的 `TYP-ATTACK-INTENT`）；谁读：`API-CHT-DIE`
- 持久化：N（只在结算链内瞬时存在）
- 禁止：① 第四值（"双重优势"之类）——需求层未定义，且会破坏"双骰"这一唯一实现；② 消费方自己掷两次再挑（那等于把唯一实现复制出去，↑ `INV-01`）

#### TYP-ADVANTAGE-SOURCE  `EAnjiaoAdvantageSource`  [契约已定]
- 成员 = **需求层已定来源**，逐个挂上游：`STAND_SHORT`（站定不足，↑ `INT-STAND-STILL`）、`VIGOR_ZERO`（体力归零强制劣势，经 `API-CHR-007` 的位）、`COVER`（掩护，↑ `需/13-combat 第 2.3.6 节`）、`SPELL_EFFECT`（法术造成的优劣势，↑ `需/14-magic`）
- 谁写：判定方（`STAND_SHORT` 的判定归 B10，⛔`OPEN-0024`；`VIGOR_ZERO` 归 `MOD-CHR`）；谁读：`API-CHT-006` 组装 `TYP-ADVANTAGE`
- 持久化：N
- 判定：本枚举是**解释与叠加用途**（哪几条来源同时成立），不携带倍率；成员增加须先在需求层找到该来源，禁止本层发明（L3）

#### TYP-MITIGATION-KIND  `EAnjiaoMitigationKind`  [契约已定]
- 成员：`RESIST`（抗性）、`IMMUNE`（免疫，管线里终止）、`VULNER`（易伤）、`FLAT_REDUCE`（固定减伤）
- 上游：↑ `INT-DAMAGE-PIPELINE` 第①②条 · ↑ `INT-DAMAGE-TYPE`（抗性四档与易伤 ×2）
- **档位不进枚举**：四档 25/50/75/100 是**表列取值**（`DT_CombatCfg` 的 `MULT`/`CAP` 行），本枚举只切"哪一类"——同 `OPEN-0223` 用表列而不造枚举成员的手法
- 谁写：`API-CHT-004` 的注入方；谁读：`API-CHT-DAMAGE`（互斥判定与顺序）
- 持久化：**Y**（随 `TYP-MITIGATION-ENTRY`）
- ⚠ `FLAT_REDUCE` 首版**无人注入**（需求层未指派数值 owner ✅已解除〔`ADR-0028`〕`OPEN-0226`）：成员保留是因为管线有这一步（↑ 第①条），空集是"无来源"的忠实表达，不是实现值（`20-MODULE/23` 第 8 节）

#### TYP-MITIGATION-CHANNEL  `EAnjiaoMitigationChannel`  [契约已定]
- 成员：`EQUIP`（装备／饰品词条）、`SPELL`（法术）、`CLASS_FEATURE`（职业能力——需求层"非装备非法术"的**唯一例外**，野蛮人狂暴一系）
- 上游：↑ `需/13-combat 第 3.4.3 节`「伤害抗性来源」
- 谁写：注入方；谁读：`API-CHT-004` 的注入校验
- 持久化：**Y**
- 禁止：**`FOOD` 与 `RACE` 不得成为成员**（需求层明确"食物不给元素抗性、玩家人类白板无种族抗性"，↑ 同节 + ↑ `OPEN-0115` 作废口径）；"装备最多 2 种类型抗性""不得堆出全类型 50% 以上"两条平衡红线是**注入校验**，owner 在 B8 装备批次，本枚举不含校验逻辑

#### TYP-DAMAGE-SOURCE-KIND  `EAnjiaoDamageSourceKind`  [契约已定]
- 成员：`WEAPON`（武器攻击）、`SPELL`（法术与戏法）、`ENVIRONMENT`（陷阱、失温、掉落伤害等）、`PRESSURE`（三大压力归零的连锁扣血，经 `API-CHR-007` 的位转交）
- 性质：本层**解释用分类** `[技术值]`（`ADR-S-0010` D-7）——战报、飘字、`MOD-UI` 需要知道"这滴血谁扣的"；需求层未给伤害来源分类，故本枚举不携带任何规则
- 谁写：管线调用方；谁读：`EVT-CHT-001` 载荷、`MOD-UI`
- 持久化：N（只进事件载荷）
- 禁止：用它区分"能不能减免"（减免只看抗性集合，↑ `INT-DAMAGE-PIPELINE` 第②条）
- ⚠ **`PRESSURE` 不是伤害类型**：它是"这滴血谁扣的"的解释分类，`TYP-DAMAGE-TYPE` 里对应那一档**需求层还没定** ✅已解除〔`ADR-0028`〕`OPEN-0228`（周期性状态扣血是否算"伤害"、类型填什么，`需/12-character 第 3.5.1 节` 只写"扣 HP"）。本枚举**不因此新增成员**，`MOD-CHR` → `API-CHT-DAMAGE` 的那条调用路径停在 `[设计中]`，缺值即断言并报号

#### TYP-STACK-KIND  `EAnjiaoStackKind`  [契约已定]
- 成员：`ADDITIVE`（加值型 → 池内取最高）、`RATIO`（比率型 → 千分比定点连乘）
- 上游：↑ `FORM-STACK-01` 第③条
- 谁写：各贡献项投递方；谁读：`API-CHT-003`
- 持久化：**Y**（随各 owner 的修改器／贡献项列表，见 `62` 的 `TYP-ABILITY-MODIFIER` 与 `65` 的第 2.5 节）
- 禁止：第三种合算方式（如"取最低""叠加求和"）——需求层只定这两类；新语义先回需求层（R6/L3）。**池名不在本节建枚举**：池的成员分类来自多处需求节，本层用 `FName` 承载（`65` 第 2.5 节），避免造出一套与需求层不同名的第二分类

#### TYP-DAMAGE-RESULT-KIND  `EAnjiaoDamageResultKind`  [契约已定]
- 成员：`DAMAGED`（正常扣血）、`IMMUNED`（免疫终止，未掷减免）、`MITIGATED_TO_ZERO`（减免后归零）
- 性质：本层**结算结果分类** `[技术值]`，供事件与面板解释；三者都不改变"HP 只能经 `API-CHT-005` 变"这条
- 谁写：`API-CHT-DAMAGE`；谁读：`EVT-CHT-001`、`MOD-UI`
- 持久化：N
- 禁止：加 `MISS`——失手在 `API-CHT-006` 的命中判定里已终止，根本不会进入管线（↑ 第①条的顺序契约）

#### TYP-HP-CROSS-DIRECTION  `EAnjiaoHpCrossDirection`  [契约已定]
- 成员：`TO_ZERO`（当前值跨到零）、`FROM_ZERO`（自零恢复为正）
- 谁写：`API-CHT-005` 的沿检测；谁读：`EVT-CHT-002` 订阅方
- 持久化：N（只进事件载荷）
- 禁止：加 `DOWNED`/`DEAD` 之类成员——归零的后果需求层**已在世界层定义**（↑ `需/11-world 第 6.1 节`「HP 归零即直接死亡，无濒死机制」），那不是枚举、也不由本管线播报；本层只给**沿**，死亡结论由消费方按该节判定（`30-CONTRACT/33` 第 3 节纪律②）。若将来需求层增设"倒下／重伤"档，先回 `40-INTERFACE` 立项再动本枚举（L3/R6）

### 2.5 物品与容器子集（B5 已定）

> 共同纪律（`ADR-S-0011` D-1/D-2/D-4/D-7）：① 成员名只把需求层已定的中文口径切成可判定符号，**任何系数、档边界、次数、倍率都不出现在本节**（L1，一律 `↑` 或走 `DT_ItemCfg`）；② UE 类型一律 `UENUM(BlueprintType) : uint8`；③ **档位类枚举一律不持久化**（派生量，存了即第二事实源）；④ **行标签类枚举一律不持久化**（由 `RowId` 查得且从不逐件变化）。

| 节点 | UE 名 | 成员 | 谁写 / 谁读 | 持久化 | 上游 / 禁止 / ⚠缺口 |
|---|---|---|---|---|---|
| `TYP-SLOT` | `EAnjiaoSlot` | **13**：`HEAD` `NECK` `CLOAK` `BODY` `HANDS` `FEET` `WAIST` `RING_L` `RING_R` `AMULET` `MAIN` `OFF` `RANGED` | 写：`MOD-ITEM`（穿脱）／读：`RUN-EQUIPPED` 的键、`API-ITEM-*`、`MOD-UI` | **Y**（作 `RUN-EQUIPPED` 的键） | ↑ `需/24-equip-item 第 1.1 节` 十三槽。**禁止**：① 第 14 槽——同节明列"明确不做的五槽"（内衣/营地服装、变身、弹药槽、项链护符合并、宝石镶嵌），增员即推翻该节；② 用 `FName` 或 `int32` 裸下标传槽位；③ 把"内衬/改造位"当槽位成员（↑ `第 5.1 节`：**非槽位**，每件躯干甲各 1 个 ⇒ 属实例上的**计数**、不是键）。⚠ `OPEN-0010` 三义消歧落点：**`StackSlot`（堆叠位）↔ `TYP-CELL-KEY`（占地格）↔ 容器容积（首版无字段，`OPEN-0133`）**，`91-GLOSSARY` 须同批改词条 |
| `TYP-ITEM-KIND` | `EAnjiaoItemKind` | **10**：`ARMOR`（护甲）`ARMOR_PART`（防具配件）`TRINKET`（饰品）`WEAPON`（武器）`POTION`（药水）`ELIXIR`（灵药）`POISON`（毒药）`COATING`（涂层/油）`THROWABLE`（投掷物与弹药）`HAND_TOOL_DT`（取肉与剥皮工具 DT1–DT3） | 写：内容表行的 kind 列（行值归内容批次落表，`ARC-DATAPIPELINE` D-2）／读：`MOD-ITEM`（耐久与堆叠分派）、`MOD-CHT`（武器侧）、`MOD-FOOD`（消耗品侧） | **Y**（随 `RUN-ITEM-INSTANCE`） | ↑ `需/24-equip-item 第 1.2 节`（"四类装备与五类消耗品"= 九大类，**外加**同节第十行 DT1–DT3）。**禁止**：① 为"材料/食材/杂物"增员——那些类别的定义体在 ↑ `需/23-ecology 第 1.6 节` 与 ↑ `需/22-food`，本枚举只覆盖装备与消耗品两域的十类，其余一律以 `FName` 行 ID 承载（同 `TYP-STACK-KIND` 的"池名不建枚举"手法）；② 把 `HAND_TOOL_DT` 与 `WEAPON` 合并（↑ 同节：DT1–DT3 **不计入武器本体 85 条**，域归属不同）。⚠ `OPEN-0230`：手持工具（镐/斧/锯）的**次数轴**无定义体 ⇒ 本枚举**不因此增员**，`HAND_TOOL_DT` 只承载百分比轴 |
| `TYP-CONSUMABLE-KIND` | `EAnjiaoConsumableKind` | **4**（＝**生效方式**，不是物品大类的镜像）：`DRINK`（饮下——药水与灵药**同动作**）`APPLY_WEAPON`（涂武器）`APPLY_EQUIP`（涂装备）`THROW`（投掷） | 写：内容表行／读：`API-ITEM-*` 的使用入口、B10 的动作锁定（耗时走 `DT_ItemCfg` 的 `SWAP-*`/`USE-*` 行） | N（表内静态；实例只记 `RowId`，类别由行查得） | ↑ `需/24-equip-item 第 7.1 节` 五类消耗品的**使用动作**。与 `TYP-ITEM-KIND` **正交**：`POTION` 与 `ELIXIR` 同为 `DRINK`，差别只在持续时长档（走表）。**禁止**：① 把它当物品大类用（`TYP-ITEM-KIND` 才是）；② 把"增益位"塞进来——三个增益位（料理/药剂/灵药）是 `RUN-BUFF-SLOTS` 的键，归 B11（↑ `第 7.2 节`）；③ 加 `EAT`（进食归 `MOD-FOOD`，不经本模块的使用入口） |
| `TYP-QUALITY` | `EAnjiaoQuality` | **4**：`NORMAL`（普通）`FINE`（优良）`REFINED`（精制）`UNIQUE`（独特） | 写：制作判定或掉落源档位（↑ `第 1.3 节`：**品质不靠刷**）／读：`MOD-ITEM`（堆叠键第二段、耐久上限系数）、`MOD-ECON`（B12 原价值系数） | **Y**（随 `RUN-ITEM-INSTANCE`；↑ `需/11-world 第 6.2.1 节`「品质与耐久必须逐件存」） | ↑ `需/24-equip-item 第 1.3 节`（四档的耐久上限系数/词条数/AC 与伤害修正/原价值系数全表在那一节，本层**不重列**）。**禁止**：① 加 `POOR`/`DAMAGED` 之类第五档——"破损"是**耐久档**，属 `TYP-DURA-BAND`，两者不同轴，混用即 R7 同形异义；② 用 `int32` 传品质。⚠ `OPEN-0066`：优良/精制/独特是否允许**同品质合并堆叠**需求层未裁 ⇒ 工作口径直接引 ↑ `需/11-world 第 6.2.1 节`（逐件存 ⇒ 有品质者不合并），裁决后只改 `DT_ItemCfg` 的 `STACK-KEY-*` FLAG 行，成员与键形状不动 |
| `TYP-RARITY` | `EAnjiaoRarity` | **5**：`COMMON` `UNCOMMON` `RARE` `VERY_RARE` `UNIQUE` | 写：**无人写**——它是内容表行的固定标签（↑ `第 1.7 节`「稀有度是条目在设计表里的固定标签，**不随机**」）／读：`MOD-DUN`（B13 掉落权重）、`MOD-ECON`（B12 定价倍率） | **N**（**不落盘**：可由 `RowId` 查得且从不逐件变化 ⇒ 存了就是第二事实源） | ↑ `INT-RARITY-LADDER`（五档倍率与权重在那条接口与 `36a`/`36b`，本层不重抄）。**禁止**：① 把稀有度写进 `RUN-ITEM-INSTANCE`；② 让稀有度参与数值合成（↑ `第 1.7 节` 硬规则「稀有度不决定数值」⇒ 它只影响**投放与获取**）；③ 加第六档。⚠ **同名不同轴**：`UNIQUE` 在本枚举＝"唯一件（全存档限 1 件）"、在 `TYP-QUALITY` ＝"独特品质档" ⇒ 引用时必须带枚举名前缀（R7） |
| `TYP-MATERIAL-TIER` | `EAnjiaoMaterialTier` | **5**：`M0`（生料）`M1`（加工）`M2`（精炼）`M3`（特种）`M4`（奇物） | 写：内容表行／读：`MOD-ITEM`（耐久上限系数、维修材料口径）、`MOD-BLD`（B8：M2 以上成品装备不可制作、M4 维修需同种奇物） | **N**（同 `TYP-RARITY`：行标签，由 `RowId` 查得） | ↑ `需/24-equip-item 第 1.4 节`（五档的 AC 加值/耐久系数/保暖/SC 全表在那一节）。**禁止**：① 用 `FString` 写材质名——材质**族名**的权威源是 ↑ `需/21-building 第 2.2 节`（十二族 + 7 奇物），本层只给**档**不给族名；② 把"材质族"与"材质档"混为一谈（族 = 内容表列，档 = 本枚举） |
| `TYP-DURA-BAND` | `EAnjiaoDuraBand` | **5**：`GOOD`（良好）`WORN`（磨损）`DAMAGED`（破损）`FAILING`（濒毁）`BROKEN`（损毁） | 写：无（**纯派生**）／读：`SM-EQUIP-DURA`（`40-STATE/47`）的态集、`API-ITEM-011` 的损耗加倍判定、`MOD-UI` | **N**（派生 ⇒ 存了即第二事实源，`GWT-ITEM-03` grep 项） | ↑ `需/24-equip-item 第 3.3 节`（五档的百分比边界与各档后果在那一节；**边界数走 `DT_ItemCfg` 的 `DURA-BAND-*` 行**，本文件一个数都不写）。**禁止**：① 加 `UNKNOWN`（缺行是配置未就绪 ⇒ `SEQ-BOOT` 断言并报号，同 `TYP-PRESSURE-BAND` 纪律）；② 把 `BROKEN` 实现为"删除实例"——↑ 同节关键决定「**损毁不等于消失**」：仍占重量、仍可维修，只是停止注入贡献项（`ADR-S-0011` D-4）；③ 与设施侧共用本枚举（设施两层是 `SM-FACILITY-STATE`，归 B8，**两套不共用 HP**，`ADR-S-0011` D-3） |
| `TYP-ENCUMBRANCE-BAND` | `EAnjiaoEncumbranceBand` | **3**：`NORMAL` `OVERLOADED`（超重）`IMMOBILE`（达绝对上限，不能移动） | 写：无（**纯派生**）／读：`SM-ENCUMBRANCE`（`40-STATE/42`）的态集、`MOD-ITEM` 的贡献项注入、`MOD-UI`（重量条与百分比） | **N**（派生；占用合计与档都不落盘） | ↑ `INT-WEIGHT-CAP`（上限式）+ ↑ `需/24-equip-item 第 1.5 节`（超重惩罚与"绝对上限"在那一节；**两个边界走 `DT_ItemCfg` 的 `ENC-BAND-*` 行**）。**禁止**：① 在本层复算上限式——上限的唯一出口是 `API-CHR-005`（B3），`GWT-ITEM-01` grep 项；② 为 `IMMOBILE` 新开移速闸门——它只是**移速比率池里千分比为 0 的一条贡献项**，经 `API-CHT-003` 合算（`ADR-S-0011` D-1）；③ 加中间档（先回需求层补阈值，L3）；④ 建任何体积轨字段（`TYP-VOLUME-TRACK` 恒 `NOT_IMPLEMENTED`，`OPEN-0133`） |
| `TYP-WEAR-CAUSE` | `EAnjiaoWearCause` | **11 + 1**（前 11 个与 ↑ `第 3.2 节` 损耗事件表**逐行一一对应、顺序即行序**）：`HIT_DEALT` `CRIT_DEALT` `CHOP_HARD` `HIT_TAKEN` `CRIT_TAKEN` `TYPED_HIT` `BLOCK_SUCCESS` `FALL` `WATER_EXPOSURE` `COLD_EXPOSURE` `UNMAINTAINED`；另 `TOOL_USE`（工具动作，✅已解除〔`ADR-0028`〕`OPEN-0230`） | 写：**调用方只报原因**——`MOD-CHT`（战斗侧六项）、`MOD-WRL`（`FALL`）、`JOB-EXPIRY-TICK`（三条时间型）／读：`API-ITEM-011 ApplyWear`（**全工程唯一耐久 writer**） | N（只进调用参数与 `EVT-ITEM-*` 载荷） | ↑ `需/24-equip-item 第 3.2 节`（逐行损耗量在那一节，**走 `DT_ItemCfg` 的 `WEAR-*` 行**）。**纪律**：调用方**只报原因、不报数值**（`ADR-S-0011` D-3，`GWT-ITEM-02`）；`TYPED_HIT` 的"按伤害类型查材质抗性倍率"**复用 `TYP-DAMAGE-TYPE`**，不另建类型枚举（↑ `第 3.2.1 节`）。**禁止**：① 第二个耐久写入口（grep 耐久当前值赋值点 = 1）；② 在本枚举里携带倍率；③ 本模块自判环境——`WATER_EXPOSURE`/`COLD_EXPOSURE` 的**成立判定**属环境侧，✅已解除〔`ADR-0028`〕`OPEN-0229`（CW/WP 无结算 owner）⇒ 成员保留、判定不实现 |
| `TYP-MAINT-ACTION` | `EAnjiaoMaintAction` | **4**：`OIL`（上油）`SHARPEN`（磨刃）`WAX`（打蜡）`FUMIGATE`（熏香） | 写：`MOD-ITEM` 的保养入口／读：`API-ITEM-*`、B8（设施与耗材侧执行） | N | ↑ `需/24-equip-item 第 3.4.2 节` 保养四动作（材料、耗时与适用材质在那一节）。**禁止**：① 把 `REPAIR`（维修）塞进来——维修不是保养，它有独立公式（↑ `第 3.4.1 节`）与 `RepairCount` 计数，走独立入口；② 让这四个动作改耐久**上限**（保养只影响损耗速率或给临时效果；上限衰减只由维修次数触发，`ADR-S-0011` D-4）；③ 在本层实现"磨料延长间隔"——✅已解除〔`ADR-0028`〕`OPEN-0230`（磨料 +50% 作用于哪一轴，需求层两行各说一套） |

- **档位类一律派生不落盘**：`TYP-DURA-BAND` / `TYP-ENCUMBRANCE-BAND` 与 B3 的 `TYP-PRESSURE-BAND` 同理（`ADR-S-0009` D-2 → `ADR-S-0011` D-4/D-7）⇒ 改档边界只改表、**不产生存档迁移**（`INV-07`）。
- **行标签类一律不落盘**：`TYP-RARITY` / `TYP-MATERIAL-TIER` 由 `RowId` 查得且从不逐件变化——这是 B5 把存档面收窄的关键一刀（`ADR-S-0011` D-7）。
- **本节零 `INT-*` 新增**（L10）：全部取值域来自需求层既有小节或既有 `INT-*`，本层只切符号。**唯二真缺口已按 L4 回流**：`OPEN-0229`（CW/WP 无接口条目与结算 owner ⇒ 本节**不建** `TYP-CW-BAND`/`TYP-WETNESS`，只在 `DT_ItemCfg` 留空列组）与 `OPEN-0230`（工具次数轴 ⇒ `TOOL_USE` 成员保留但缺表行即断言报号）。

### 2.6 内容表派生子集（B6 已定）

> 纪律同本文件开头那条：成员名**只准**来自需求层某一列的取值列表或某一 `INT-*` 的取值域，**不重列语义与数值**（L1）。逐列 → 字段的落点在 `63-table-mapping.md` 第 2 节；本节只回答"这一列在 C++ 里是什么枚举、有哪几个值"。持久化一律 `N`：这些是**行标签**，由 `RowId` 查得（同 `TYP-RARITY`/`TYP-MATERIAL-TIER` 的关键一刀，`ADR-S-0011` D-7）。

| 节点 | UE 名 | 成员（只列名，语义 ↑ 需求层） | 谁写 / 谁读 | 上游 | 判定与禁止 |
|---|---|---|---|---|---|
| `TYP-ITEM-CATEGORY` | `EAnjiaoItemCategory` | **8**：`RAW_MATERIAL` `SEMI_FINISHED` `TOOL` `WEAPON` `ARMOR` `ATTACHMENT` `FOOD` `OTHER` | 写：导入流程（`63` 第 2.1 节）／读：`MOD-ITEM`（堆叠与容器分派）、`MOD-UI`（分类页） | ↑ `TAB-ITEMS.category` | **禁止**与 B5 的 `TYP-ITEM-KIND`（装备与消耗品十类）混用：KIND 驱动耐久与堆叠规则、CATEGORY 只是总表检索档，两轴不同名不同用（R7）；第 9 类先回需求层加值（L3）；不得用 `FString` 承载 |
| `TYP-FACILITY-CATEGORY` | `EAnjiaoFacilityCategory` | **6**：`STRUCTURE` `WORKBENCH` `STORAGE` `DEFENSE` `PRODUCTION` `LIVING` | 写：导入流程／读：`MOD-BLD`（建造菜单分组与占地分派） | ↑ `TAB-FACILITIES.category` ↑ `需/21-building 第 91.1.1 节` | 六类完备，第七类须先改 ↑ 节；**示例项不是成员**（陷阱/箭塔、农场/矿井在需求层仍 `[待定]` ⇒ 不进枚举）；不得据已作废的暴露度/夜袭给 `DEFENSE` 加字段（`OPEN-0219`、`INV-09`） |
| `TYP-FACILITY-TIER` | `EAnjiaoFacilityTier` | **6**：`T0` `T1` `T2` `T3` `T4` `T5` | 写：导入流程／读：`MOD-BLD`（解锁节奏）、`MOD-ITEM`（M2 以上成品不可制作的门槛侧） | ↑ `INT-TIER`（`TAB-RECIPES.tier` 的取值域） | 这是**科技档**，与设施耐久两层 `TYP-DURA-LAYER`（L2/L3）**两轴不得互填**；档位对应的材料门槛与解锁链数值 ↑ 需求层，本层零重抄 |
| `TYP-CRAFT-TIER` | `EAnjiaoCraftTier` | **4**：`RAW`（生食）`SIMPLE`（简单烹饪）`COMPLEX`（复杂烹饪）`PRESERVED`（保存加工） | 写：导入流程（`63` 第 2.6 节 `Tier`）／读：`MOD-FOOD`（B8 恢复公式） | ↑ `INT-CRAFT-MULT`（四档倍率的定义体在 `需/22-food 第 1.2 节`） | **禁止**在本层重列四个倍率；**禁止**与 `TYP-FACILITY-TIER` 合并（工艺档 ≠ 科技档，同 `61` 第 1 节"行标签"纪律） |
| `TYP-DRIVE` | `EAnjiaoDrive` | **5**：`MANPOWER`（人力）`FUEL`（燃料）`CONSUMABLE`（耗材）`SELF_RUN`（时间自走）`SPELL_SLOT`（法术位） | 写：导入流程（`63` 第 2.2/2.3 节）／读：`SM-FACILITY-STATE`（B8）、`API-BLD-*` | ↑ `INT-DRIVE` 五类（定义体 `需/21-building 第 1.2 节`） | 全库 `drive` 列的**唯一**取值域（需求层已明令"禁止各表自造"）；加第六类须先回需求层；`SPELL_SLOT` 档的驱动消耗走 `RUN-SPELL-SLOTS`（B11），本枚举只给档名 |
| `TYP-BODY-SIZE` | `EAnjiaoBodySize` | **5**：`TINY` `SMALL` `MEDIUM` `LARGE` `HUGE` | 写：导入流程（`63` 第 2.4 节）／读：`API-CHT-001`（AC 输入）、`API-CHT-DAMAGE`（伤害骰侧）、灰盒尺寸回退（`64` 第 2 节） | ↑ `INT-BODY-SIZE` 五档（数值表 `需/23-ecology 第 1.3 节`/`第 1.3.1 节`） | **禁止**在本层重列五档的 HP/AC/移速基准；具名生物数值 = 体型基准 × 危险等级修正（↑ `INT-ZONE-DIFFICULTY`），本层不实现该乘法（`INV-02` 侧） |
| `TYP-DURA-LAYER` | `EAnjiaoDuraLayer` | **2**：`L2_CONSUMABLE`（耗材税）`L3_DECAY`（状态衰减） | 写：导入流程（`63` 第 2.3 节 `WearLayer`）／读：`SM-FACILITY-STATE`（B8） | ↑ `INT-DURA-MODEL`（设施两层）+ ↑ `ADR-0006` | **不建 `L1` 成员**（结构耐久已取消 ⇒ 建了就是给一个永不填的值留路径）；不与装备侧 `TYP-DURA-BAND`（五档派生）混用，两套不共用 HP／公式／状态机（`ADR-S-0011` D-3） |
| `TYP-SPELL-RESOLUTION` | `EAnjiaoSpellResolution` | **2**：`SAVE`（豁免）`ATTACK`（攻击骰） | 写：导入流程（`63` 第 2.5 节）／读：`API-MGC-DC`（B11）、`API-CHT-*` | ↑ `TAB-SPELLS.save_or_attack` ↑ `INT-SPELL-DC` ↑ `INT-SAVE` | 二值即列名"save **or** attack"；要"两者皆可"须先回需求层改列（L3）；**禁止**在枚举里携带 DC 数值（DC 是纯函数） |
| `TYP-IP-STATUS` | `EAnjiaoIpStatus` | **3**：`SRD` `NEEDS_RENAME` `RENAMED` | 写：导入流程（`63` 第 2.5 节）／读：`MOD-UI`（名称呈现）、许可留证 | ↑ `TAB-SPELLS.ip_status` ↑ `OPEN-0017` | 它只是内容表标签，**不替代任何法务结论**；不建 `UNKNOWN`（缺值即 `SEQ-BOOT` 断言） |
| `TYP-HOSTILITY` | **不建** | **零成员**（接缝） | 写：—／读：— | ⛔ `INT-HOSTILITY`（需求层 `[待立项]`：原列七类，其中"夜袭"一类已随暴露度作废 ⇒ 取值域待重列；需求库第二十八批把措辞"夜袭"改"夜行敌对"，仍待立项，本层零成员不变） | 本层**不裁取值域、不删那一类**（L3/L4）；`63` 第 2.4 节 `hostility` 字段以 `FName` 行 ID 占位映射；`INT-HOSTILITY` 立项后成员照需求层新建、字段类型随之改（`ADR-S-0012` 复判触发 3） |
| `TYP-OBTAIN` | `EAnjiaoObtain` | **2**：`CRAFT`（制作）`LOOT_SHOP`（战利品·商店） | 写：导入流程（`63` 第 2.7 节 `Obtain`）／读：`MOD-ECON`（B12 定价渠道）、`MOD-UI`（图鉴获取途径页）、B13 掉落配额核对 | ↑ `TAB-EQUIPMENT.obtain`（需求层 v2.1 补列，`ADR-0029` A1；取值列表 = 需求层补列说明两值，配额口径 ↑ `OPEN-0185`~`0188` ✅） | **第二十八批新切**（因需求层补列而生，是本节第十一条）；行标签不落盘（同 `TYP-RARITY` 纪律）；第三值须先回需求层改列（L3）；**不得**与制作收缩白名单混用——本枚举只答"这一件从哪来"，不答"能不能做" |

- **本节零新增 `INT-*`**（L10），且**不新立 `OPEN-*`**：`hostility` 的取值域缺口需求层已记在 `INT-HOSTILITY` `[待立项]` 行内，本层只留接缝。
- **为什么这九条由 B6 切而不是等内容批次**：`63` 的逐列映射要给每个字段一个 UE 类型，类型名不能悬空；本层切的只是**成员名**，语义与数值仍在需求层原节（L1），域归属与后续批次不变（`MOD-FOOD`/`MOD-BLD`/`MOD-ECO` 仍各自负责把值实装）。**第二十八批补一条**：`TYP-OBTAIN` 同理由（补列 `obtain` 的字段类型不能悬空），成员名只取需求层补列说明的两值。

### 2.7 存档管线子集（B7 已定）

> 纪律同前：成员名只准来自需求层某一小节或既有 `INT-*`／`ADR-S-*` 的取值域，**不重列语义与数值**（L1）。三条枚举的**定义体在 `10-ARCH/15-save-pipeline.md`**（D-4/D-5 与第 3 节签名），本节只切 UE 符号与持久化标记——这是本文件第一次出现"成员表在架构文件、符号在本文件"的分法，理由：存档面的成员集与 `API-SAV-*` 签名同生同灭，拆开会造两处真相。

| 节点 | UE 名 | 成员（只列名，语义 ↑ 定义体） | 谁写 / 谁读 | 上游 | 判定与禁止 |
|---|---|---|---|---|---|
| `TYP-SAVE-SLOT-KIND` | `EAnjiaoSaveSlotKind` | **5**：`AUTO_1` `AUTO_2` `AUTO_3` `MANUAL` `TERMINATED_READ_ONLY` | 写：`MOD-SAV`（唯一）／读：`MOD-UI`（槽列表）、`API-SAV-004/005/009` | ↑ `需/11-world 第 6.2.2 节`（滚动三自动档 + 手动无限）`第 6.2.3 节`（硬核终结只读纪念）· `ADR-S-0006` D-1 | **持久化 Y**（在 `RUN-SAVE-HEADER.SlotKind` 与 `RUN-SAVE-INDEX` 两处，**以 header 为准**，索引是冗余）；加第六种槽须先回需求层（L3）；**禁止**把"轮转指针"做成成员（它是索引里的整数，不是槽种类）；不得用 `FString` 承载槽名以外的槽身份 |
| `TYP-SAVE-TRIGGER` | `EAnjiaoSaveTrigger` | **8**：`PHASE_CHANGE` `DAILY_ANCHOR` `DUNGEON_ENTER` `DUNGEON_LEAVE` `LONG_REST` `REALTIME_INTERVAL` `MANUAL` `ON_EXIT` | 写：投递方（`JOB-PHASE-TICK`／`API-SAV-DAILY`／B13 地牢进出／`MOD-SAV` 实时计时器／`MOD-UI`／进程退出）／读：`MOD-SAV`（去重与闸门分派） | ↑ `需/11-world 第 6.2.2 节` 四个自动点 + 手动 + 退出 · `INT-SAVE` 硬规则① · `ADR-S-0008` D-4 | **持久化 N**（它是一次请求的参数，请求队列不入档；重启即清空）；`PHASE_CHANGE` 与 `DAILY_ANCHOR` 首版**同刻**（锚点 06:00 = 拂晓）⇒ 靠幂等键相等去重，**不得**合并成一个成员（合并就把"为什么只写一次"的理由抹掉了，`GWT-SAV-01` 失去意义）；`REALTIME_INTERVAL` 是**唯一**跑在实时时钟上的成员，其计时器不是 `JOB-*`（`10-ARCH/13` 第 3.2 节末例外登记） |
| `TYP-MIGRATE-OUTCOME` | `EAnjiaoMigrateOutcome` | **4**：`OK` `FAILED` `VERSION_TOO_NEW` `CORRUPT` | 写：`MOD-SAV`（`API-SAV-002/004/008` 的返回值）／读：调用方与 `MOD-UI`（`EVT-SAV-002` 载荷） | ↑ `ADR-S-0013` D-5 失败语义三档 · `ADR-S-0006` D-5 | **持久化 N**（它是迁移调用的出参，不是状态；写进档就成了"上次读档结果"这个第二真相）；**禁止**加 `PARTIAL` 成员——"跳过该面继续读"是被明令否决的方案（`ADR-S-0013` 备选 D／D-5 第三行）；不得在本层给它配任何数值阈值 |

- **本节零 `INT-*` 新增**（L10），且**不新立 `OPEN-*`**：`API-SAV-007` 需要的"是否战斗中"读数缺口不属取值域问题（需求层 `INT-SAVE` 硬规则① 已 `[已定]`），归 B10 交付，登记在 `04-BACKLOG` B10 行。
- ⚠ 与本节相邻的接缝：`OPEN-0227`（上限下调使当前值越界，五量同型无需求层条文）在**读档侧**的处置已由 `ADR-S-0013` D-5 定为"只断言报号、不自动截断"⇒ 本层**不建** `TYP-CLAMP-MODE` 之类成员（建了就是给一个未裁的处置留路径）。

### 2.8 设施与食物子集（B8 已定）

> 纪律同前：成员名**只准**来自需求层某一小节的取值列表，**不重列语义与数值**（L1）。本节的十条有一个共同点——**全部是派生读数或调用参数，无一落盘**：落盘的只有 `67-structs-facility.md` 里的整数事实（`ConsecutiveCount`／`CurrentValue`／`CycleCount`／`LastIngestSimSeconds`），档与系数一律按行现算（`ADR-S-0014` D-2、`ADR-S-0009` D-2 同型）。定义体（谁在什么条件下取哪个成员）在 `30-CONTRACT/39`（食物侧）与 `30-CONTRACT/36`（设施侧），本节只切 UE 符号。

| 节点 | UE 名 | 成员（只列名，语义 ↑ 需求层） | 谁写 / 谁读 | 上游 | 判定与禁止 |
|---|---|---|---|---|---|
| `TYP-FOOD-LAYER` | `EAnjiaoFoodLayer` | **3**：`FRESH`（新鲜）`NEAR_EXPIRY`（临期）`ROTTEN`（腐败） | 写：`API-FOOD-013`/`014` 的现算结果／读：`API-FOOD-010`（可否入膳）、`MOD-UI`、`EVT-FOOD-002` 载荷 | ↑ `需/22-food 第 2.4 节`（三层已定案 2026-11-05）· `INT-SPOILAGE-MODEL` | **持久化 N**（层 = `f(now, Deadline, span)`，`ADR-S-0014` D-2）；**不建 `NORMAL`**（原议「正常」层已去掉）；**不建 `TOXIC`**——↑ 同节明写「剧毒**不占层位**，它是摄入判定」⇒ 剧毒是派生 `bool`，建成员就会有人拿它当第四层；**不与尸体四阶段共用枚举**（↑ 同节 v2.2 统一腐坏链：「此三层与生态稿的尸体四阶段是两套东西」，后者归 B9） |
| `TYP-RISK-TIER` | `EAnjiaoRiskTier` | **6**：`SAFE`（安全）`LOW`（低）`MEDIUM`（中）`HIGH`（高）`EXTREME`（极高）`FORBIDDEN_RAW`（禁止生食） | 写：`RISK-*` 行（导入）／读：`API-FOOD-009`（报价）、`API-FOOD-010`（掷骰经 `API-CHT-DIE`）、`EVT-FOOD-003` 载荷 | ↑ `需/22-food 第 3.3 节`（六档 + 饮水风险条） | **持久化 N**；**禁止**重列六档概率（值归 `RISK-*` 行，⛔`OPEN-0008`）；**饮水风险不是第七成员**——↑ 同节把它写成独立一条（储水与容器污染口径），本层落在 `RISK-*` 的独立行上，其**后果**「患病」✅已解除〔`ADR-0028`〕`OPEN-0233` 无落点 ⇒ `API-FOOD-010` 该分支**只掷骰不投递后果**（`[设计中]`） |
| `TYP-INGEST-SIZE` | `EAnjiaoIngestSize` | **3**：`SMALL`（小口）`NORMAL`（普通）`FEAST`（大餐） | 写：`API-FOOD-012` 的建议档／读：`API-FOOD-009`/`010`/`011`、`MOD-UI` | ↑ `需/22-food 第 3.2 节`（三档动作时长，阈值 15／25 点）· 第 3.5 节（胃容量软限制） | **持久化 N**（调用参数）；**不得携带秒数**（三档时长值归 `INGEST-*` 行）；**撑胀不是成员**——↑ 第 3.5 节把它定义为「30 s 内连续进食 ≥3 次」的派生态 ⇒ 派生 `bool`，窗口与次数归 `SATIETY-*` 行；加第四档须先回需求层（L3） |
| `TYP-FLAVOR-TAG` | `EAnjiaoFlavorTag` | **6**：`MUTTONY`（膻）`GAMEY`（腥）`HEAVY_CRAFT`（重加工）`EARTHY`（土苦）`PSYCHOACTIVE`（致幻）`RICH`（罪恶） | 写：导入流程（`63` 第 2.6 节）／读：`API-FOOD-006`（求值时的去腥／工艺门槛判定）、`MOD-UI`（文案） | ↑ `需/22-food 第 2.5 节`（标题即写明「只改文案与去腥需求，**不改系统**」） | **持久化 N**（行标签，由 `RowId` 查得）；**禁止**据标签给任何 `RUN-*` 加字段或开分支（↑ 同节标题的硬约束）；「需杜松浆果」「必须走工艺 2 或 3」一类处理要求 = `FLAVOR-*` 行 × `TYP-CRAFT-TIER` 的**组合判定**，不是标签自带后果；一件食材可挂多标签 ⇒ 表列是**集合**，本枚举只给单值符号 |
| `TYP-PREPROCESS-KIND` | `EAnjiaoPreprocessKind` | **7**：`RINSE`（漂洗）`PEEL`（去泥／削根）`FLUSH`（翻洗）`DESCALE`（去鳞）`TENDERIZE`（拍松）`BLEED`（放血）`DETANNIN`（去单宁） | 写：导入流程（`PREPROC-*` 行）／读：`API-FOOD-008`（就绪度）、`API-FOOD-002`（配方前置校验） | ↑ `需/22-food 第 2.6 节`（七项，表内第八行「熏／腌／干／罐」明写「属工艺 3」⇒ **不是第八成员**） | **持久化 N**；**「已做」不是实例上的标志位**——↑ `需/22-food 第 3.3 节` 把「根茎（去泥后）」列为独立食材 ⇒ 预处理的结果是**换成另一个行 ID**（一条配方，`product_item_id` 指向处理后的行），`API-FOOD-008` 的 `bool 已做` 由实例 `RowId` 现算；**未做的后果**（剧毒态／恢复 −30%／理智 −2）一律归 `PREPROC-*` 行，本层不实现 |
| `TYP-CRAFT-HIGHLIGHT` | `EAnjiaoCraftHighlight` | **3**：`READY`（料齐可做）`MISSING`（有缺项）`BLOCKED`（设施或前置不可用） | 写：`API-FOOD-001`（扫描结果的分类）／读：`MOD-UI`（B14） | ↑ `需/22-food 第 5.4 节`（烹饪动作规则）+ **本层工程面**（需求层未列取值域：它是扫描结果的**三分划**，不承载任何游戏数值） | **持久化 N**；三成员**互斥且完备**（一次扫描每个食谱恰落一档）⇒ 加第四档 = 改 `API-FOOD-001` 的后置条件，属 B14 的 UI 需求，**不是需求层缺口、不立号**；**禁止**在成员上挂任何颜色／排序权重（那是 UI 资产侧，归 `64-asset-binding`） |
| `TYP-MONOTONY-TIER` | `EAnjiaoMonotonyTier` | **5**：`N1`（第 1 次）`N2` `N3` `N4` `N5_FLOOR`（第 5 次及以后，下限） | 写：`API-FOOD-007`（纯函数）／读：`TYP-MEAL-VALUE`、`MOD-UI`（「吃腻 ×N」角标）、`EVT-FOOD-004` 载荷 | ↑ `需/22-food 第 1.4 节`（五行系数表 + 滑动 48 小时窗口 + 三条重置／不计入规则） | **持久化 N**（落盘的只有 `ConsecutiveCount` 与 `LastIngestSimSeconds` 两个整数事实，档与系数现算）；**禁止**重列五个系数与下限（值归 `MONOTONY-*` 行）；**不建 `EXEMPT` 成员**——「不计入项」（纯调味料／饮用水／生食浆果与野果）由 `MONOTONY-*` 行的 FLAG 列表达，建成员就会有人拿它当第六档用；窗口值「48 小时」按 `ADR-S-0014` D-1 读作**游戏内刻度**并经 `API-WRL-007` 换算 |
| `TYP-TEARDOWN-MODE` | `EAnjiaoTeardownMode` | **3**：`DEMOLISH`（拆除完好件）`CLEAR_RUBBLE`（清理砸毁残骸）`DOWNGRADE`（降级） | 写：调用方（`MOD-UI`／B12 的袭击后清理）／读：`API-BLD-006`/`007` | ↑ `需/21-building 第 3.5 节`（四行：拆除／清理残骸／**搬迁**／降级） | **持久化 N**（调用参数）；**搬迁不是第四成员**——↑ 同节明写「拆 + 建两段，无折扣」⇒ 它是 `API-BLD-007(DEMOLISH)` + `API-BLD-003` 的两次调用，加成员即造第二条同语义路径（违 `ADR-S-0014` D-3 的分界口径）；**不携带工时与回收率**（三档各自的值归 `DEMOLISH-*` 行）；「失修 ≤30」那一行在需求层已 `[作废→L1 失修档位取消]` ⇒ **不建 `DEMOLISH_DAMAGED`** |
| `TYP-FACILITY-STATE` | `EAnjiaoFacilityState` | **4**：`UNDER_CONSTRUCTION`（在建）`OPERATIONAL`（运行）`HALTED`（停产）`RUBBLE`（砸毁残骸） | 写：`SM-FACILITY-STATE` 的守卫现算（`40-STATE/44`）／读：`API-BLD-008`、`API-FOOD-001`/`003`（设施可用性）、`MOD-UI`、`EVT-BLD-001` 载荷 | ↑ `需/21-building 第 1.3 节`（两层损耗：「槽空了就不出活」）· 第 3.1 节（在建）· 第 3.6.4 节（袭击后果只有两类离散结算）· `ADR-S-0014` D-3/D-4 | **持久化 N**（守卫读 `BuildDeadlineSimSeconds`／`IsRubble`／燃料实例的 `Quantity`／`CurrentValue`）；**`HALTED` 不得落盘成状态位**（`ADR-S-0014` D-3：停产是派生态）；**预览不是成员**——预览期零实例号、零占格（↑ 第 3.1 节「预览免费且可撤销」）⇒ `RUN-FACILITY-INSTANCE` 里没有处于预览的条目；**已拆除不是成员**——拆除与清理残骸后**整条实例移除**（发号器不回退，`API-BLD-007`）；**不建 `DAMAGED`／`DISREPAIR`／`DEACTIVATED`**（↑ `ADR-0006`：无损耗层 L1、无失修档） |
| `TYP-WEAR-TRIGGER` | `EAnjiaoWearTrigger` | **4**：`PER_PERIOD_DAY`（按游戏日周期，含「每游戏日」与「每 N 游戏日」）`PER_OUTPUT`（每次产出／每批）`PER_USE`（每次使用／每次动作）`PER_SEASON`（每季） | 写：`WEAR-L3-*` 行的**触发标签列**（导入）／读：`API-BLD-014`（校验调用方是否用对入口）、`API-BLD-DAILY`（只推进 `PER_PERIOD_DAY`）、`EVT-WRL-004` 订阅（只推进 `PER_SEASON`） | ↑ `需/21-building 第 1.3 节`（「每个衰减维度独立数值」）+ 第 4.2 节各设施条目（窑壁按批、滤芯按次、菌种 3 批后重养、地力 8–14 游戏日）· `ADR-S-0014` D-3 | **持久化 N**（行标签）；**这是「L3 推进节拍按维度分行、不是每日一次」这条口径的落点**——`53-daily-tick` 的 S3 只准推进 `PER_PERIOD_DAY` 一类；`NextDueSimSeconds`（`67` 第 2.4 节）**只对 `PER_PERIOD_DAY` 有效**，另三类一律哨兵（前两类按事件推进、`PER_SEASON` 挂 `EVT-WRL-004`）；**不得**与 `TYP-DURA-LAYER`（损耗层 L2/L3 两轴）互填；加第五类须先回需求层（L3） |

- **本节零 `INT-*` 新增**（L10）。**只挂一个既有 ⛔**：`OPEN-0233`（饮水风险 → 患病的后果无落点）⇒ 只影响 `API-FOOD-010` 的一条分支，**不影响本节任何成员集**（成员照 ↑ `需/22-food 第 3.3 节` 六档切）。
- **为什么这十条由 B8 切**：`39` 与 `36` 的定义体要给每个签名一个 UE 类型，类型名不能悬空（L2）；本层切的只是**成员名**，语义与数值仍在需求层原节与各 `DT_*` 行（L1），域归属不变（`MOD-FOOD`/`MOD-BLD` 各自负责实装）。
- ⚠ **本节与既有枚举的三处消歧**（R7）：① `TYP-FOOD-LAYER`（食材三层）≠ B9 的尸体四阶段 ≠ 装备侧 `TYP-DURA-BAND`（五档），**三套不得互填**；② `TYP-CRAFT-TIER`（工艺四档，B6 已切）≠ `TYP-FACILITY-TIER`（科技六档）≠ `TYP-MONOTONY-TIER`（单调五档），三者都叫「档」但轴不同；③ `TYP-WEAR-TRIGGER`（L3 的**节拍**）≠ `TYP-DURA-LAYER`（损耗的**层**）≠ `TYP-WEAR-CAUSE`（B5 的装备侧**原因**），**禁止**把触发标签当原因传。

### 2.9 生态子集（B9 已定）

> 纪律同前：成员名**只准**来自需求层某一小节的取值列表或既有 `INT-*` 的取值域，**不重列语义与数值**（L1）。本节只切**一条**新枚举（`TYP-CARCASS-STAGE`）；其余三项（生物敌意、采集路径、失温后果）需求层未 `[已定]` ⇒ **只留接缝、不建成员**（L3/L4）。定义体（谁在什么条件下取哪个成员、如何结算）在 `30-CONTRACT/37`，字段在 `68-structs-ecology`，口径在 `ADR-S-0015`，本节只切 UE 符号。

#### TYP-CARCASS-STAGE  `EAnjiaoCarcassStage`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**四阶段**）：`FRESH`（新鲜）、`PENDING_ROT`（待腐）、`ROTTEN`（腐坏）、`BONES`（白骨）
- 取值域语义：↑ `INT-SPOILAGE-MODEL` ① 层（尸体四阶段内容**已并入** ① 层、`[已定]`；`INT-CARCASS-SPOIL` 独立条目待并链立项，本层不重述各阶段后果与 day-thresholds）；阶段与阈值行的对应只写在 `DT_EcoCfg` 的 `CORPSE-STAGE-*` 行，本文件**一个数都不写**（L1）
- 谁写：无（**纯派生**，`ADR-S-0015` D-1/D-2：阶段 = `f(now, Deadline, span)`）；谁读：`API-ECO-005`/`CARCASS`、`API-ECO-GATHER`（处理时读判定）、`MOD-UI`、`EVT-ECO-001` 载荷
- 持久化：**N**——阶段是派生读数，落盘即第二事实源（同 `TYP-FOOD-LAYER`／`TYP-DURA-BAND`／`TYP-PRESSURE-BAND`，`GWT-ECO-04` grep 项）；尸体本体的持久化在 `66` 的 `RUN-ITEM-INSTANCE` + `RUN-SPOILAGE`（writer `MOD-ITEM`），本枚举不随实例落盘
- ⛔ 缺口：`CORPSE-STAGE-*`／`CORPSE-SPAN-*` 行值 ⛔`OPEN-0008`（缺行即 `SEQ-BOOT` 断言报号，**禁止**回退默认阶段）
- 禁止：① **不与 `TYP-FOOD-LAYER`（食材三层）共用枚举**——↑ `需/22-food 第 2.4 节` v2.2 明写「此三层与生态稿的尸体四阶段是两套东西」（R7，第 2.8 节消歧①）；② 把「肉类标签食材 → 污物」实现为第五阶段——那是 `API-ECO-GATHER` **处理时的读判定**、不是阶段字段（`ADR-S-0015` D-1 推论二）；③ 把 `BONES` 实现为「删除实例」——尸体到白骨**仍持久**（同 `66` 装备「损毁不删实例」，`ADR-S-0015` 否决项 F）；④ 加 `UNKNOWN`（缺行是配置未就绪 ⇒ 断言，同 `TYP-PRESSURE-BAND` 纪律）

- **`TYP-HOSTILITY` 保持零成员**（第 2.6 节已声明）：`INT-HOSTILITY` 需求层 `[待立项]`（原七类中「夜袭」已随暴露度作废 ⇒ 取值域待重列）⇒ 本层**不裁取值域、不补成员**（L3/L4）；`API-ECO-TRAIL` 的掠食者筛选以 `FName` 行 ID 占位读 `hostility` 列，立项后照需求层新建成员、字段类型随之改（`ADR-S-0012` 复判触发 3）。
- **采集六路径不冻结枚举**：`INT-GATHER-METHOD` 需求层 `[待立项]`（↑ `OPEN-0210` ✅已决体检降级）⇒ `API-ECO-GATHER` 的 `GatherPath` 以 `FName` 占位，本层**不建** `TYP-GATHER-METHOD`（建了就是给一个未立项的取值域留第二真相）；基础链只交**植物采集**（`NodeCell` 寻址）与**尸体处理**（`TargetInstanceId` 寻址）两路径，非伤害产出／陷阱等需活体生物个体身份的路径留接缝（生物个体实例化 + 养殖归后续批次）。
- **失温后果不建枚举**：`API-ECO-THERMAL` **只交一半**（消费 `API-ITEM-010` 的 CW/WP 合计 + 环境需求档比较形状）；失温四档后果需求层未裁 ⇒ ✅已解除〔`ADR-0028`〕`OPEN-0229`（owner = B9 `MOD-ECO`，用户 2026-11-11 指派），本层**不建** `TYP-THERMAL-BAND`／`TYP-CW-BAND`／`TYP-WETNESS`，`DT_EcoCfg` 的 `THERMAL-*` 组留空列（同第 2.5 节 CW/WP 手法）。
- **基地卫生已取消**：用户 2026-11-11 裁定「本作不采用卫生机制」⇒ ⛔`OPEN-0234`（✅已决·执行未开工，L4 回流）；本层**不建**任何「腐坏尸体每晚扣理智」相关枚举或字段，`MOD-ECO` **零每游戏夜相位档结算**（`ADR-S-0015` 否决项 D）。

### 2.10 成长与输入子集（B10 已定）

> 纪律同前：成员名**只准**来自需求层某一小节的取值列表或既有 `INT-*` 的取值域，**不重列语义与数值**（L1）。本节切**四条**；职业／子职／经验来源／等级**不建枚举**（需求层未立项取值域，`ADR-S-0016` D-8）。定义体（谁在什么条件下取哪个成员、如何结算）在 `30-CONTRACT/38`／`40`，字段在 `69-structs-progression-input`，口径在 `ADR-S-0016`／`ADR-S-0003`，本节只切 UE 符号。

#### TYP-DIFFICULTY  `EAnjiaoDifficulty`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**两档**）：`HARDCORE`（硬核：死亡即游戏结束、不可继续）、`SIMPLE`（简单：死亡后可直接选择继续游戏）
- 取值域语义：↑ `需/11-world 第 6.1 节` 难度分级表（`[已定]`，两行）· `第 6.2.3 节`（死亡后果随难度不同 ⇒ 属进度面）；**本文件不重列后果**（三层容错与「简单模式三选一」仍在需求层原节）
- 谁写：`MOD-CHR`（创建时选定／设置变更，`10-ARCH/15` 第 2.3 节 `RUN-SAVE-HEADER.Difficulty` 的 writer）；谁读：`API-SAV-009`（终结判定）、`MOD-UI`（设置与死亡界面）、`SEQ-LOAD`
- 持久化：**Y**——作 `RUN-SAVE-HEADER.Difficulty` 一个字段；`10-ARCH/15` 第 151 行原以 `FName` 行 ID 占位（同 `ADR-S-0012` D-5 对 `hostility` 的处置），**本批兑现为该枚举**
- ⛔ 缺口：无（取值域需求层已 `[已定]`；「简单模式三选一」的具体选项属需求层原节，本层不建第三成员）
- 禁止：① **不与 `TYP-REGION-DIFFICULTY`（B2，区域危险档，↑ `INT-ZONE-DIFFICULTY`）互填**——前者是玩家选的游戏模式（落盘）、后者是位置查得的区域档（不落盘），R7；② 加 `NORMAL`／`CUSTOM`／`UNKNOWN`（需求层只有两档，缺行是配置未就绪 ⇒ 断言）；③ 把难度实现成 `FString` 或 `int32` 序数直传

#### TYP-CASTER-KIND  `EAnjiaoCasterKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**四类**）：`NONE`（否）、`HALF`（半施法者）、`FULL`（满施法者）、`PACT`（特殊施法者／契约魔法）
- 取值域语义：↑ `需/15-class 第 5.1 节` 十二职业表「**是否施法者**」列（`[已定]`，四种基础取值）· ↑ `INT-HALF-CASTER`（`[已定]`：减半后四舍五入、至少 0、12 级内最高 3 环）；**各职业的具体环位上限不在此**（走 `DT_ClassCfg` 的 `CLASS-*` 行，值 ⛔`OPEN-0008`）
- 谁写：无（**行标签**，由 `ClassRowId` 查快照得）；谁读：`API-CLS-009`（出 `TYP-CASTER-READOUT`）、B11 `MOD-MGC`（法术位）、`MOD-UI`
- 持久化：**N**——行标签，由 `RowId` 查得且从不逐件变化（同第 2.6 节九条纪律）⇒ 改某职业的施法者类别**不产生存档迁移**（`INV-07`）
- ⛔ 缺口：无（成员集需求层已 `[已定]`）；`CLASS-*` 行值 ⛔`OPEN-0008`
- 禁止：① 把「否（可选子职获得）」「否（气非法术）」「否（子职施法者为 3 环）」三种括注**切成三个成员**——它们是 `NONE` 的逐职业注记，落点是 `DT_ClassCfg.CLASS-*` 行的 `bSubclassGrantsCasting` 列与环位列（R7：同一取值不得有第二套符号）；② 加 `UNKNOWN`；③ 在本枚举里承载环位数值（那是表列，不是成员）

#### TYP-COMBAT-STATE  `EAnjiaoCombatState`  [契约已定]（完整判据 B14 已交 ✅已解除〔`ADR-0028`〕`OPEN-0238`）
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**只两个**）：`OUT_OF_COMBAT`（非战斗）、`IN_COMBAT`（战斗中）
- 取值域语义：↑ `INT-SAVE` 硬规则①「战斗中禁止存档」· ↑ `INT-COMBAT-STATE`（需求库第二十七批 `ADR-0028` 第 16 条）· ↑ `需/13-combat 第 2.3.9 节`；**进入/退出判据已裁决**：三锚点进入（攻击/受击/索敌）+ 最后锚点后脱战秒数（值走 `COMBAT-*` 行）
- 谁写：无（**纯派生**，由 `MOD-INP` 门控侧现算，`ADR-S-0016` D-2／`ADR-S-0021` D-4）；谁读：`API-INP-005 GetCombatStateReadout()`（**全工程唯一出口**）→ **`API-SAV-007 CanSaveNow()` 唯一闸门消费方**、`MOD-UI`（存档按钮）、撤离守卫/换装/回气/记忆窗口
- 持久化：**N**——派生读数，落盘即第二事实源（同 `TYP-PRESSURE-BAND`／`TYP-CARCASS-STAGE`）；**锚点事实字段**（`LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds`）落盘在 `RUN-INP-ACTION-GATE`，但态本身不存
- ⛔ 缺口：脱战秒数 `[初值]` 待校准（`OPEN-0008`，值走 `COMBAT-*` 行）；锚点②③「敌对」筛选 ⛔`INT-HOSTILITY` 占位。**完整判据已交**（原"整条级接缝、首版只交下界"留痕不删，R10）
- 禁止：① **本层不得自创锚点**（判据已由需求层裁决，本层只写实）；② 加 `UNKNOWN`／`PENDING`／`POST_COMBAT` 等第三成员（需求层只有两态）；③ 让 `MOD-UI` 自造脱战计时器来点亮存档按钮（`ADR-S-0003` D-2 推论四：按钮亮不亮**只**取决于 `API-SAV-007` 的返回）；④ 把本枚举落盘成状态位

#### TYP-ACTION-LOCK-STATE  `EAnjiaoActionLockState`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**两态**）：`IDLE`（空闲）、`LOCKED`（持锁执行中）
- 取值域语义：↑ `INT-ACTION-SPEED` · `需/13-combat 第 2.3.4 节`（攻击动作一律锁移动 `[已定]`）；**态 = `f(ActiveActionRowId, now, ExecEndSimSeconds)` 纯派生**（`ADR-S-0016` D-1，`SM-ACTION-LOCK` 零持久化字段）
- 谁写：无（派生）；谁读：`API-INP-003`（出 `TYP-ACTION-LOCK-READOUT`）、`MOD-UI`（进度条与按钮禁用）、`MOD-INP` 采集侧（B14 IMC 上下文切换）、`EVT-INP-001` 载荷
- 持久化：**N**——`40-STATE/43` 的存档面为空；落盘的只有 `69` 第 2.2 节的 `ActiveActionRowId` + 两个绝对截止秒
- ⛔ 缺口：`ACTION-EXEC-*` 行值 ⛔`OPEN-0008`/`OPEN-0016`；**三段拆分（执行／冷却／收招）⛔`OPEN-0205`** ⇒ 本批只有单段执行窗口，**不建第三态**
- 禁止：① 加 `COOLDOWN`／`RECOVERY` 态（⛔`OPEN-0205` 未裁；且冷却是**独立计时**、不是锁定态，↑ `需/13-combat:78`）；② 把态落盘成字段（grep `ActionLockState` 出现在 `RUN-*` 即违例）；③ 让采集侧（`AnjiaoPresentation`）持锁（`ADR-S-0003` D-1：门控只有一份，在 `AnjiaoSim`）

- **本节零 `INT-*` 新增**（L10）。**接缝**：`OPEN-0238`（`TYP-COMBAT-STATE` 判据 ✅已决，B14 完整判据已交，脱战秒数 `[初值]` 待校准）· `OPEN-0237`（攻击间隔 ✅已决 ⇒ 冷却段写入归后续批次，**不卡本节任何成员集**）· `OPEN-0236`（武器专精档位序 ⇒ 卡 `DT_ClassCfg.MASTERY-*`，**不卡本节**）· `OPEN-0016`/`OPEN-0008`（行值，**不卡成员名**）。
- **`TYP-REST-KIND` B3 已建**（第 2.2 节），本批 `API-CLS-011 ResetFeatureUses` **只引用不新建**。
- **不建四条枚举**：`TYP-CLASS`／`TYP-SUBCLASS`／`TYP-XP-SOURCE`／`TYP-LEVEL`——需求层未立项取值域，冻结即抢跑（L3/R6，同 `TYP-HOSTILITY` 零成员先例）；`TYP-LEVEL` 更是把 `int32` 值域包装成枚举、零信息量（`ADR-S-0016` D-8）。职业／子职／风格／能力／经验来源／动作类型一律 **`FName` 行 ID**。
- **先攻零枚举**：用户 2026-11-12 裁定「本作没有先攻概念」⇒ ⛔`OPEN-0235`（✅已决，L4 回流）；本层**不建** `TYP-INITIATIVE`／任何先攻成员，`91-GLOSSARY` 记「先攻（已作废）」词条（`ADR-S-0016` D-7）。
- ⚠ **本节与既有枚举的两处消歧**（R7）：① `TYP-DIFFICULTY`（游戏模式两档，落盘）≠ `TYP-REGION-DIFFICULTY`（区域危险档，B2，不落盘）；② `TYP-ACTION-LOCK-STATE`（动作**能不能做**）≠ `TYP-COMBAT-STATE`（**能不能存档**）——前者由执行窗口派生、后者由三锚点 + 脱战派生（完整判据 B14 已交），**两者不得互填**，也不得把「持锁」直接当「战斗中」的唯一判据写死（受击/索敌锚点可在非持锁期间进入战斗）。

### 2.11 法术与增益子集（B11 已定）

> 纪律同前：成员名**只准**来自需求层某一小节的取值列表或既有 `INT-*` 的取值域，**不重列语义与数值**（L1）。本节切**三条**；法术/增益/记忆/环位**不建枚举**（`FName` 行 ID + `int32`，`ADR-S-0017` D-8）。定义体在 `30-CONTRACT/36` MGC 半边，字段在 `70-structs-magic`，口径在 `ADR-S-0017`，本节只切 UE 符号。

#### TYP-BUFF-SLOT-KIND  `EAnjiaoBuffSlotKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**三独立槽**）：`MEAL`（料理增益位）、`POTION`（药剂位）、`ELIXIR`（灵药位）
- 取值域语义：↑ `需/24-equip-item 第 7.2 节`（三个独立槽，各 1，互不顶替、同类顶替）· `INT-BUFF-SLOT`（料理单槽）；**法术增益不占这三槽**（落 `SpellBuffs` 列表，无固定槽数，`ADR-S-0017` D-4 推论一）
- 谁写：`MOD-MGC`（`API-MGC-012` 按 `SourceKind` 分派槽）；谁读：`RUN-BUFF-SLOTS.SourceSlots` 的键、`API-MGC-014`、`MOD-UI`
- 持久化：**Y**（作 `SourceSlots` 的 `TMap` 键）
- 禁止：① 加第四槽（法术增益是列表不是槽）；② 把三槽合并成一个（违"互不顶替"）；③ 用 `FString`/`int32` 传槽

#### TYP-BUFF-SOURCE  `EAnjiaoBuffSource`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**四来源**）：`MEAL`（料理）、`POTION`（药剂）、`ELIXIR`（灵药）、`SPELL`（法术）
- 取值域语义：↑ `INT-BUFF-SLOT` · `需/22-food 第 4.1 节` · `需/24-equip-item 第 7.2 节`；前三类落对应独立槽、`SPELL` 落列表；**`MEAL` 不给抗性/免疫/易伤**（↑ FB7，`API-MGC-012` 拒绝）
- 谁写：投递方经 `API-MGC-012`；谁读：槽分派、抗性渠道校验、`TYP-BUFF-ENTRY.SourceKind`
- 持久化：**Y**（随 `TYP-BUFF-ENTRY`）
- 禁止：① 加 `EQUIP`/`RACE`（装备词条走 `API-CHT-004` 不经增益位、种族无抗性，↑ `OPEN-0115`）；② 与 `TYP-BUFF-SLOT-KIND` 互填（来源四类 ≠ 槽三类，`SPELL` 无槽）

#### TYP-CONCENTRATION-STATE  `EAnjiaoConcentrationState`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**两态**）：`NONE`（无专注）、`CONCENTRATING`（专注中）
- 取值域语义：↑ `INT-CONCENTRATION`（同时仅一个）；**态 = `f(ConcentrationSpellRowId)` 纯派生**（空 ⇒ `NONE`，`ADR-S-0017` D-3，`SM-CONCENTRATION` 零持久化状态位）
- 谁写：无（派生）；谁读：`API-MGC-008`、`MOD-UI`、休息链（B15）
- 持久化：**N**——派生读数，落盘即第二事实源（落盘的只有 `ConcentrationSpellRowId` 行 ID 事实）
- ⛔ 缺口：受击中断窗口 ⛔`OPEN-0241`（**不卡成员集**，两态照切；累计窗口判定不实现、首版只交单次下界）
- 禁止：① 加 `BROKEN`/`PENDING` 第三态（中断是迁移不是态）；② 把态落盘成字段；③ 自定窗口 N 秒（⛔`OPEN-0241`）

- **本节零 `INT-*` 新增**（L10）。**挂一个 ⛔**：`OPEN-0241`（专注窗口，**不卡本节成员集**）；`OPEN-0242`（恢复调度）/`OPEN-0243`（记忆窗口）卡的是 `36` 的判定与 `DT_MgcCfg` 列组、**不卡本节**；`OPEN-0008`/`OPEN-0021` 是行值、不改成员名。
- **不建枚举**：`TYP-SPELL-LEVEL`（环位 = `int32` 0–6）／`TYP-BUFF-ID`（增益 = `FName` 行 ID）——值域包装零信息量（`ADR-S-0017` D-8）；**先攻零枚举**（⛔`OPEN-0235` ✅已决）。
- **复用既有枚举**：`TYP-CASTER-KIND`（B10 第 2.10 节）／`TYP-SPELL-RESOLUTION`（B6 第 2.6 节）／`TYP-RING-BLOCK-TIER`（B3 第 2.3 节）／`TYP-EXPIRY-CATEGORY`（第 2.1 节，本批补 `RECOVERY`）——本批**只引用不新建**。
- ⚠ **消歧**（R7）：`TYP-BUFF-SLOT-KIND`（三独立槽）≠ `TYP-BUFF-SOURCE`（四来源，`SPELL` 无槽）≠ `TYP-CONCENTRATION-STATE`（专注两态）——三者轴不同，不得互填。

### 2.12 经济与聚落关系子集（B12 已定）

> 纪律同前：成员名**只准**来自需求层某一小节的取值列表或既有 `INT-*` 的取值域，**不重列语义与数值**（L1）。本节切**三条**；好感档/F 档/阵营/商人/任务**不建枚举**（`int32` + `FName` 行 ID，`ADR-S-0018` D-8）。定义体在 `30-CONTRACT/35`，字段在 `71-structs-economy`，口径在 `ADR-S-0018`，本节只切 UE 符号。

#### TYP-PRICE-KIND  `EAnjiaoPriceKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**三口径**）：`BUY`（买入）、`SELL`（卖出）、`BLACK_MARKET`（黑市）
- 取值域语义：↑ `需/25-economy 第 3/5 节`（买/卖/黑市三口径同函数，`API-ECON-001`）；黑市不受好感约束（作用域单点，`ADR-S-0018` D-1）
- 谁写：调用方（作 `API-ECON-001`/`002` 入参）；谁读：定价分派、`MOD-UI`
- 持久化：**N**（调用参数，不落盘）
- 禁止：① 加第四口径（需求层只三口径）；② 用 `FString`/`int32` 传口径

#### TYP-MERCHANT-KIND  `EAnjiaoMerchantKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**四类商人**）：`REGISTERED`（注册行商）、`SETTLEMENT`（阵营聚落交易点）、`BLACK_MARKET`（黑市）、`RESTAURANT`（餐馆/代加工）
- 取值域语义：↑ `需/25-economy 第 4 节`（四类商人）；前三类受好感/限购约束的作用域判别在 `API-ECON-001` 内一处完成
- 谁写：调用方（作入参）；谁读：定价作用域判别、`MOD-UI`
- 持久化：**N**（调用参数）
- 禁止：① 与 `TYP-PRICE-KIND` 互填（商人类型 ≠ 定价口径，黑市商人只配黑市口径）；② 加第五类（需求层只四类）

#### TYP-RAID-TIER  `EAnjiaoRaidTier`  🧊[冻结]（需求库第三十一批 `ADR-0030` D-8，袭击取消）
> 🧊 冻结：袭击机制全面取消，本枚举三成员保留留痕、零消费（`TYP-PRICE-KIND`/`TYP-MERCHANT-KIND` 保留）；恢复须另走 ADR（`ADR-S-0019`）。
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**三级**）：`ALERT`（警戒队）、`TAX`（征税队）、`PILLAGE`（洗劫队）
- 取值域语义：↑ `需/21-building 第 3.6.5 节`（三级编成）；**级别↔触发映射 ⛔`OPEN-0245`**（两稿冲突，不卡成员集）
- 谁写：~~`MOD-ECON`（`JOB-RAID-ROLL` 命中后出候选级）~~ 🧊 冻结停跑；谁读：~~`EVT-ECON-003` 载荷、B13（袭击队生成）、`MOD-UI`~~ 🧊 冻结期零消费（第三十一批 `ADR-S-0019`，第三十六批同步）
- 持久化：**N**（事件载荷与调用参数，不落盘）
- ⛔ 缺口：`OPEN-0245`（级别映射，**不卡成员集**，三级照切）；`OPEN-0137`（编成数值，走 `RAID-COMP-*` 空列）
- 禁止：① 加第四级；② 自择级别↔触发映射（⛔`OPEN-0245`）

- **本节零 `INT-*` 新增**（L10）。**挂三个 ⛔**：`OPEN-0245`（级别映射，不卡成员集）；`OPEN-0244`（归属判定）/`OPEN-0246`（月度窗口）/`OPEN-0247`（任务系统）卡的是 `35` 的判定与 `DT_EconCfg` 列组、**不卡本节**；`OPEN-0008` 是行值、不改成员名。
- **不建枚举**：`TYP-RELATION-TIER`（好感档 = `int32` 0–4）／`TYP-SCALE-TIER`（F 档 = `int32` 0–3）／`TYP-FACTION-ID`（阵营 = `FName` 行 ID）／`TYP-TASK-REWARD-KIND`／`TYP-INQUIRY-CHOICE`（奖励/问询选择 = `FName` 行 ID）——值域包装零信息量（`ADR-S-0018` D-8）；**先攻零枚举**（⛔`OPEN-0235` ✅已决）。
- ⚠ **消歧**（R7）：`TYP-PRICE-KIND`（定价三口径）≠ `TYP-MERCHANT-KIND`（商人四类）≠ `TYP-RAID-TIER`（袭击三级）——三者轴不同，不得互填。

### 2.13 地牢与撤离子集（B13 已定）

> 纪律同前：成员名**只准**来自需求层某一小节的取值列表或既有 `INT-*` 的取值域，**不重列语义与数值**（L1）。本节切**三条**；层序/房间行 ID/撤离点行 ID/唯一装备**不建枚举**（`int32` + `FName` 行 ID，`ADR-S-0020` D-7）。定义体在 `30-CONTRACT/38` 第 4/5 节，字段在 `72-structs-dungeon`，口径在 `ADR-S-0020`，本节只切 UE 符号。

#### TYP-DUN-ROOM-KIND  `EAnjiaoDunRoomKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**五类房间**）：`ROOM`（普通房间）、`CORRIDOR`（走廊）、`CHEST`（宝箱点）、`ENEMY`（敌人点）、`GATEKEEPER`（层底顶级者守门）
- 取值域语义：↑ `需/26-dungeon 第 3 节`（房间＋走廊＋宝箱点＋敌人点＋层底守门人结构位）；顶级者数值留 `23-ecology 第 10 节`，本枚举只切结构类型
- 谁写：`MOD-DUN`（`API-DUN-001` 生成房间装配）；谁读：`API-DUN-002`/`006`/`007`、`MOD-UI`
- 持久化：**Y**（作 `TYP-DUN-ROOM.RoomKind`，随 `RoomAssembly` 落 `SEC-DUN`）
- 禁止：① 加第六类（需求层只五类结构位）；② 用 `FString`/`int32` 传房间类型

#### TYP-DUN-EXIT-KIND  `EAnjiaoDunExitKind`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**两类撤离点**）：`ENTRY_RETURN`（入口原路撤离）、`DEEP_ONEWAY`（深层单向撤离点）
- 取值域语义：↑ `需/26-dungeon 第 5 节`（首版每实例入口原路 + 深层单向各一处，结构 `[初值]`）
- 谁写：`MOD-DUN`（`API-DUN-001`）；谁读：`API-DUN-003`（撤离判定）、`MOD-UI`
- 持久化：**Y**（作 `TYP-DUN-EXIT.ExitKind`，随 `ExitPoints` 落 `SEC-DUN`）
- 禁止：① 加第三类；② 自定撤离点数量/开闭规则（⛔`OPEN-0008` `[初值]`）

#### TYP-DEATH-CHOICE  `EAnjiaoDeathChoice`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员（**简单模式三选一**，数值 ↑ `需/11-world 第 6.2.3 节`）：`LOAD_RECENT`（读最近存档）、`CONTINUE_IN_PLACE`（原地继续：HP 回满、扣 20% 金币与随机 1 件背包物品，每次死亡递增 10%）、`RETURN_MENU`（返回主菜单）
- 取值域语义：↑ `需/11-world 第 6.2.3 节`（简单模式死亡三选一）；**硬核模式忽略本枚举**（走终结链，`API-SAV-009`）
- 谁写：调用方（`MOD-UI` B14 三选一界面经意图回模拟层，作 `API-DUN-004` 入参）；谁读：`API-DUN-004`、`EVT-DUN-003` 载荷
- 持久化：**N**（调用参数与事件载荷，不落盘）
- 禁止：① 加第四选择（需求层只三选一）；② 硬核模式消费本枚举（硬核走终结，不弹三选一）；③ 自定扣金币比例/递增步长（20%/10% ↑ `需/11-world 第 6.2.3 节` 已定）

- **本节零 `INT-*` 新增**（L10）。**挂一个 ⛔**：`OPEN-0008`（生成规模/房间/撤离点行值，**不卡本节成员集**）；`OPEN-0018`（遭遇窗口起点）/`OPEN-0221`（区块边长 ✅已解除）卡的是战斗侧与键取值、**不卡本节**。
- **不建枚举**：`TYP-DUN-LAYER`（层序 = `int32` 1–3）／`TYP-INSURANCE-KIND`（生命险强制/装备险可选是规则不是枚举轴）／`TYP-UNIQUE-ID`（唯一装备 = `FName` 行 ID）——值域包装零信息量（`ADR-S-0020` D-7）；**先攻零枚举**（⛔`OPEN-0235` ✅已决）。
- ⚠ **消歧**（R7）：`TYP-DUN-ROOM-KIND`（房间结构五类）≠ `TYP-DUN-EXIT-KIND`（撤离点两类）≠ `TYP-DEATH-CHOICE`（死亡三选一）——三者轴不同，不得互填；`TYP-DEATH-CHOICE` ≠ `TYP-DIFFICULTY`（难度两档，B10），死亡选择只在简单模式消费。

## 3. 与需求层 `30-DATA` 的列映射（B6 定口径）

- **本文件不承载列映射**：需求层八类表 = 七类业务表 + `TAB-ASSETS`；七类业务表逐列 → RowStruct 字段的唯一落点是 `63-table-mapping.md`（B6 已定），`TAB-ASSETS` 的逐列映射唯一落点是 `64-asset-binding.md`（权威在需求层 `ADR-0026`，本层不建第二张绑定表）。
- **列侧的枚举对齐三条**：① 需求层直接给出取值列表的列（`TAB-ITEMS.category`、`TAB-FACILITIES.category`、`TAB-SPELLS.ip_status`、`TAB-SPELLS.save_or_attack`）⇒ 成员在本文件第 2.6 节切符号，列值与语义不回抄；② 需求层写 `↑ INT-*` 的列（`rarity`、`quality_tier`、`tier`、`drive`、`size`、`danger`、`damage_type`、`slot`、`wear_layer`）⇒ **复用既有枚举**，不建同义第二套：`TYP-RARITY`/`TYP-QUALITY`/`TYP-MATERIAL-TIER`/`TYP-SLOT`（B5）· `TYP-DAMAGE-TYPE`（B4）· `TYP-REGION-DIFFICULTY`（B2）· `TYP-FACILITY-TIER`/`TYP-CRAFT-TIER`/`TYP-DRIVE`/`TYP-BODY-SIZE`/`TYP-DURA-LAYER`（本节）；③ 需求层作废或未立项的列 ⇒ **不建字段、不建成员**，处置行写在 `63` 第 2 节与第 3.2 节。
- **既有事实声明（与 B6 无关但常被误读）**：日历与空间参数表 `DT_GameCalendar` 与本层**十三张**技术配置表都是**本层自有的配置载体**，不是需求层 `30-DATA` 的业务表，不参与八类表口径，也不参与 `TAB-ASSETS` 绑定口径；需求层业务表的列名一律以 `30-SCHEMA` 为准，本层不得改名（需求层 `ADR-0026` 的同一条纪律）。**十三张的清单（B16 校正）**：`DT_GameCalendar`（B2）· `DT_PressureCfg`（B3）· `DT_CombatCfg`（B4）· `DT_ItemCfg`（B5）· `DT_FacilityCfg`／`DT_FoodCfg`（B8）· `DT_EcoCfg`（B9）· `DT_ClassCfg`／`DT_ActionCfg`（B10，形状在 `69` 第 3 节）· `DT_MgcCfg`（B11，形状在 `70` 第 3 节）· `DT_EconCfg`（B12，形状在 `71` 第 3 节）· **`DT_DunCfg`（B13，形状在 `72` 第 3 节）**· **`DT_SaveCfg`（B16，形状在 `74` 第 4 节）**。✅ **原 B7 遗留报告项已由 B16 闭合**（原文留痕：~~`DT_SaveCfg` 只在 `10-ARCH/15` 第 225 行被引用、全库无 RowStruct 形状 ⇒ 属 B7 遗留，本批只报不造~~）：形状已补于 `74` 第 4 节（`ADR-S-0023` D-4），行值仍 ⛔`OPEN-0008`。

## 4. 持久化标记（第四层输入）
- 本批结论：**时间面只持久化一个 `int64`**（`RUN-GAME-CLOCK.SimSeconds`，见 `62-structs`）+ 到期队列项的绝对截止时刻；`TYP-DAY-PHASE`/`TYP-SEASON`/`TYP-REGION-DIFFICULTY` 一律**不持久化**。
- 理由：`INV-07` 要求"新增或改名必须带版本号与迁移规则"——派生量越少落盘，将来改日长/改季长时的迁移面越小（`ADR-S-0008` D-5/D-7）。
- **B7 已收口"版本号"这一半**：全局唯一版本键 = `RUN-SAVE-HEADER.schema_version`（`ADR-S-0013` D-1），`62`/`65`/`66` 里 7 处逐结构 `SchemaVersion` **字段保留、语义改为"全局版本的冗余校验副本"**（只用于读档自检，不参与迁移分派）。余下的"`RUN-*` → 存档字段清单"已由 `10-ARCH/15-save-pipeline.md` 第 2 节的**面清单（manifest）**承载 ⇒ 本文件不再另列一份；第四层（B16）的唯一输入面 = 那张清单 + 各 `RUN-*` 的持久化列。
- **B4 补记（战斗与随机面）**：持久化的枚举只有 `TYP-DAMAGE-TYPE`（作抗性项字段）、`TYP-MITIGATION-KIND`、`TYP-MITIGATION-CHANNEL`（随 `TYP-MITIGATION-ENTRY`）与 `TYP-RNG-DOMAIN`（作 `TMap` 键）；`TYP-ADVANTAGE` / `TYP-ADVANTAGE-SOURCE` / `TYP-DAMAGE-SOURCE-KIND` / `TYP-DAMAGE-RESULT-KIND` / `TYP-HP-CROSS-DIRECTION` 一律**不持久化**——它们是结算链内的瞬时解释量（`ADR-S-0010` D-7）。`TYP-STACK-KIND` 随各 owner 的贡献项落盘，本身不单独成字段。
- **B5 补记（物品与容器面）**：持久化的枚举只有三个——`TYP-SLOT`（作 `RUN-EQUIPPED` 与预设行的键）、`TYP-ITEM-KIND` 与 `TYP-QUALITY`（随 `RUN-ITEM-INSTANCE`，↑ `需/11-world 第 6.2.1 节` 要求逐件存）；`TYP-DURA-BAND` / `TYP-ENCUMBRANCE-BAND`（派生档）、`TYP-RARITY` / `TYP-MATERIAL-TIER`（行标签）、`TYP-CONSUMABLE-KIND` / `TYP-WEAR-CAUSE` / `TYP-MAINT-ACTION`（表列与调用参数）**一律不持久化**。⇒ 改档边界、改系数表、改稀有度权重**都不产生存档迁移**（`INV-07`），迁移面只剩"实例字段增删"。**耐久当前值不是枚举**（它是实例上的整数，见 `66-structs-container`），本文件不承载。
- **B3 补记（属性与压力面）**：持久化的枚举只有 `TYP-ABILITY`（作键）、`TYP-SANITY-POOL` 与 `TYP-CONTRIBUTION-MODE`（随池贡献项）；`TYP-PRESSURE-BAND` / `TYP-PRESSURE-ID` / `TYP-REST-KIND` **一律不持久化**——同一理由（`ADR-S-0009` D-2）：派生量与查询参数越少落盘，改阈值档位的迁移面越小（`INV-07`）。
- **B6 补记（内容表派生面）**：第 2.6 节九条枚举**全部不持久化**（`TYP-ITEM-CATEGORY`/`TYP-FACILITY-CATEGORY`/`TYP-FACILITY-TIER`/`TYP-CRAFT-TIER`/`TYP-DRIVE`/`TYP-BODY-SIZE`/`TYP-DURA-LAYER`/`TYP-SPELL-RESOLUTION`/`TYP-IP-STATUS`）——它们是内容表行的标签，由 `RowId` 查得且从不逐件变化；⇒ **给某件物品换分类、换工艺档、换驱动都不产生存档迁移**（`INV-07`），第四层（B16）在本节**零输入**。运行时若需要"这一件的驱动是什么"，只能查快照（`63` 第 2.9 节），不得写进 `RUN-*`（`ADR-S-0012` D-2/D-4）。
- **B7 补记（存档管线面）**：持久化的枚举只有 `TYP-SAVE-SLOT-KIND` 一个（作 `RUN-SAVE-HEADER.SlotKind`，`RUN-SAVE-INDEX` 里那份是冗余）；`TYP-SAVE-TRIGGER` / `TYP-MIGRATE-OUTCOME` **一律不持久化**（请求参数与返回值）。⇒ **改自动存档触发点、改失败码分档、改槽轮转顺序都不产生存档迁移**（`INV-07`）；`ADR-S-0013` D-3 第四行另定一条反向纪律：**改任何枚举的成员名 = 递增 `schema_version`**（成员名以 `FName`／整型序数进档，改名等于换语义）。本节的三条枚举**零游戏数值**，第四层（B16）在本节的输入只有一个字段。
- **B9 补记（生态面）**：第 2.9 节只切 `TYP-CARCASS-STAGE` 一条，**不持久化**（阶段 = `f(now, Deadline, span)` 派生，`ADR-S-0015` D-1/D-2）；`TYP-HOSTILITY` 零成员、采集六路径 `FName` 占位、失温后果不建枚举 ⇒ 三者**第四层零输入**。⇒ **改尸体阶段日阈值、改腐坏 span、改生物敌意取值域都不产生存档迁移**（`INV-07`）；生态侧的持久化事实只有 `68` 的 `RUN-WORLD-STATE`（已探索区块集）与 `RUN-ECO-POPULATION`（种群计数／补刷截止秒／枯竭窗口／采集节点再生秒），存档面归 `SEC-WORLD`（`10-ARCH/15` 第 2 节第 15 面，`schema_version` 2→3）。**校正 B8 遗漏**：第 2.1 节 `TYP-EXPIRY-CATEGORY` 由「五个」补为「七个」（`BUILD`／`PRODUCTION`），与 `13` 第 3.1 节对齐——该枚举随 `RUN-EXPIRY-ENTRY` 落盘，成员名变更属 `schema_version` 递增事项，但本次是**补齐既有定义**（`13` 早已是七类）、非新增语义。
- **B10 补记（成长与输入面）**：第 2.10 节四条里**持久化的只有 `TYP-DIFFICULTY` 一个**（作 `RUN-SAVE-HEADER.Difficulty`，`10-ARCH/15` 第 151 行的 `FName` 占位就此兑现）；`TYP-CASTER-KIND`（行标签，由 `ClassRowId` 查得）、`TYP-COMBAT-STATE`／`TYP-ACTION-LOCK-STATE`（纯派生）**一律不持久化**。⇒ **改某职业的施法者类别、改战斗态判据、改动作锁定态都不产生存档迁移**（`INV-07`）；成长与输入侧的持久化事实只有 `69` 的 `RUN-CLS-PROGRESSION`（职业/等级/经验/子职/风格/专精选择/熟练集/能力已用次数）与 `RUN-INP-ACTION-GATE`（持锁动作行 ID + 执行截止秒 + 站定起点秒 + 两张冷却表），存档面归 **`SEC-CLS`（#16）+ `SEC-INP`（#17）**，两面**同批一次递增** `schema_version` **3→4** + `Migrate_v3_to_v4`（`ADR-S-0016` D-6，同 B8 两面一递增先例）。**`TYP-DIFFICULTY` 由 `FName` 占位改枚举属"补齐既有定义"**（需求层两档早已 `[已定]`、B7 只是占位），随本次递增一并落，**不另立版本号**。⚠ `CooldownEndByAction` 字段形状本批交、**值本批永不写入**（✅已解除〔`ADR-0028`〕`OPEN-0237`）⇒ 裁决后**只填表与该字段，不产生第二次迁移**（`ADR-S-0013` D-3 同型）。
- **B11 补记（法术与增益面）**：第 2.11 节三条里**持久化的有 `TYP-BUFF-SLOT-KIND`（作 `SourceSlots` 键）与 `TYP-BUFF-SOURCE`（随 `TYP-BUFF-ENTRY`）**；`TYP-CONCENTRATION-STATE`（纯派生）**不持久化**（落盘的只有 `ConcentrationSpellRowId` 行 ID 事实）。⇒ **改专注窗口判据、改增益来源分类都不产生存档迁移**（`INV-07`）；法术与增益侧的持久化事实只有 `70` 的 `RUN-SPELL-SLOTS`（已用法术位/记忆/专注）与 `RUN-BUFF-SLOTS`（三槽/法术列表），存档面归 **`SEC-MGC`（#18，一面两节点）**，`schema_version` **4→5** + `Migrate_v4_to_v5`（`ADR-S-0017` D-6）。**`TYP-EXPIRY-CATEGORY` 七→八（补 `RECOVERY`）属新增成员**，随本次递增一并落（成员名以序数进档，`ADR-S-0013` D-3）；冷却/恢复/增益到期项随 `SEC-EXPIRY`（#2）落盘、不在 `SEC-MGC`。
- **B12 补记（经济与聚落关系面）**：第 2.12 节三条（`TYP-PRICE-KIND`/`TYP-MERCHANT-KIND`/`TYP-RAID-TIER`）**全部不持久化**（调用参数与事件载荷）；好感档/F 档/阵营/商人/任务**不建枚举**（`int32` + `FName` 行 ID）。⇒ **改定价口径分类、改商人类型、改袭击级别都不产生存档迁移**（`INV-07`）；经济与聚落关系侧的持久化事实只有 `71` 的 `RUN-ECON-RELATION`（好感档/欠费/账单截止/戒备期/问询键/同盟挡袭/限购/任务键），存档面归 **`SEC-ECON`（#19，一面单节点）**，`schema_version` **5→6** + `Migrate_v5_to_v6`（`ADR-S-0018` D-5）；**金币余额 `GoldBalance` 随 `SEC-CHR-ATTR`（#3）落盘**（writer `MOD-CHR`，同批一次递增）；账单到期项随 `SEC-EXPIRY`（#2）的 `EXP-BILL` 落盘、不在 `SEC-ECON`。
