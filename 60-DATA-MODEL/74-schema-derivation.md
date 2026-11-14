# 数据模型：第四层派生视图：存档槽布局 / 21 面字段对账 / 索引与设置 / 存档闸门配置表

<!--HEAD id="TYP-SAVE-SLOT-LAYOUT" kind="model" status="契约已定" max_lines="300"
  upstream="INT-SAVE INV-07 INV-08 可运行必需"
  req_src="需/40-INTERFACE.md INT-SAVE 节 需/10-CORE/11-world.md 第 6.2.1 节 第 6.2.4 节"
  provides="TYP-SAVE-SLOT-LAYOUT TYP-SAVE-INDEX-LAYOUT TYP-SAVE-SETTINGS-LAYOUT TYP-SAVE-CFG-ROW"
  consumes="MOD-SAV MOD-WRL MOD-CHR MOD-CHT MOD-ITEM MOD-BLD MOD-FOOD MOD-ECO MOD-CLS MOD-INP MOD-MGC MOD-ECON MOD-DUN MOD-UI"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 10-ARCH/15-save-pipeline.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/65-structs-combat.md 60-DATA-MODEL/66-structs-container.md 60-DATA-MODEL/67-structs-facility.md 60-DATA-MODEL/68-structs-ecology.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/70-structs-magic.md 60-DATA-MODEL/71-structs-economy.md 60-DATA-MODEL/72-structs-dungeon.md 60-DATA-MODEL/73-structs-ui-settings.md 95-DECISION/51-ADR/ADR-S-0006-persistence.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 95-DECISION/51-ADR/ADR-S-0023-schema-derivation.md"
  blocks="OPEN-0008 OPEN-0066"
-->

> 状态：`[契约已定]`（2026-11-13 · B16）。本文件是**第四层（持久化表结构面）的唯一落点**，也是 `62`／`65`~`73` 的**同族第十一份**——但它与前十份**性质不同**：前十份是**字段权威**，本份是**派生视图**（`ADR-S-0023` D-1）。
> ⚠ **三条硬纪律**：① **不重抄类型与取值域**——每个字段只给"指回哪个分册哪一节"，类型/单位/取值域的权威永远在原分册（L1 层内版）；② **不新增任何字段**——本文件出现的字段必须在原分册已存在且标"持久化 = Y"；③ **不改名**——槽内字段名一律照抄 `FAnjiao*` 的 `UPROPERTY` 名（`63`/`71`/`72` 三处明写"字段名定死、代码与存档不得自造"）。
> ⚠ **节点 ID 与术语的分工**（L10）：本文件的**节点 ID** 用既有命名空间 `TYP-*`（`TYP-SAVE-SLOT-LAYOUT`／`TYP-SAVE-INDEX-LAYOUT`／`TYP-SAVE-SETTINGS-LAYOUT`／`TYP-SAVE-CFG-ROW`）；**`DB-SLOT`／`DB-INDEX`／`DB-SETTINGS`／`DB-*` 是术语层的第四层泛称**（B7 起 `91-GLOSSARY` 已如此用），**不是新增 ID 命名空间**——L10 白名单一次锁死，本批不改宪法。
> ⚠ **"表"是逻辑布局称谓，不是数据库表**：首版**无数据库**（`ADR-S-0006` D-1/D-4），载体是 `USaveGame` 子类 → **二进制槽**、一槽一文件；**本文件不含 SQL DDL**。SQLite 只是预留升级路径，届时物理表由本视图派生（`ADR-S-0023` D-6）。
> ⚠ **本批零字段增删 ⇒ `schema_version` 保持 9**（`ADR-S-0013` D-3：文档派生不递增；`DT_SaveCfg` 是静态内容表、不进存档，补它同样不递增）。

## 1. 三类载体与文件布局（`ADR-S-0006` D-1 / `ARC-SAVEPIPELINE` D-4）

| 节点 | 载体 | 文件 | 内容 | 在迁移链上 | 权威 |
|---|---|---|---|---|---|
| **`TYP-SAVE-SLOT-LAYOUT`**（术语 `DB-SLOT`） | `USaveGame` 子类 → 二进制 | 一槽一文件（`AUTO_1~3` / `MANUAL` / `TERMINATED_READ_ONLY`） | `RUN-SAVE-HEADER` + **21 个面**（第 2 节） | **Y**（唯一版本键在 header） | `10-ARCH/15` 第 2.1/2.3 节 |
| **`TYP-SAVE-INDEX-LAYOUT`**（术语 `DB-INDEX`） | 独立小文件 | 索引一份 | `RUN-SAVE-INDEX`（槽列表 + 轮转指针） | **N**（"有哪些槽"的唯一事实源，`GWT-SAV-04`） | `10-ARCH/15` 第 2.3 节 |
| **`TYP-SAVE-SETTINGS-LAYOUT`**（术语 `DB-SETTINGS`） | 独立文件、独立小版本 | 设置一份（跨存档共用） | `RUN-SETTINGS`（键位/音量/UI 偏好） | **N**（`ADR-S-0003` D-5／`ADR-S-0021` D-6） | `73` 第 2.1 节 |
| （画质等引擎级项） | `GameUserSettings.ini` | 引擎自管 | 分辨率/画质档等 | N | **引擎自带、本层不建字段**（`ADR-S-0023` D-3） |

- **槽内顺序锁死**：`RUN-SAVE-HEADER` **永远第一个**（`ADR-S-0006` D-3），其后 21 面按 **面 ID #1~#21 升序**（稳定序便于二进制比对与迁移单测，`ADR-S-0023` D-2）。
- **面与节点是一对多**：#13 四节点／#14·#15·#18·#21 各两节点／#20 一面两 writer——**面按 writer 分册、不按 `RUN-*` 分册**（B8 起既定手法），第四层照此布局、**不拆面**。
- **载荷纯数据**：零 `AActor` 派生类型、零 `TObjectPtr<AActor>`（`ARC-OWNERSHIP` D-3／`GWT-OWN-03`）；身份一律 `FName` 行 ID + `int64` 实例号 + 格键/区块键。
- **序列化**：UE 原生 `USTRUCT` tagged property，**零自定义编码、零第三方库**（`ADR-S-0005`）；JSON 只作**单向调试导出**（`API-SAV-010`），**不作读入源**。

## 2. `TYP-SAVE-SLOT-LAYOUT` 逐面布局（术语 `DB-SLOT`）（21 面 · 唯一输入面 = `10-ARCH/15` 第 2.1 节）

> 列义：**面 ID / 面名 / 槽内载荷节点 / 字段权威落点 / 唯一 writer / 交付批次**。字段逐项清单见第 3 节对账表；本表**不重抄字段名与类型**。

| # | 面 ID | 槽内载荷节点 | 字段权威落点 | 唯一 writer | 批次 |
|---|---|---|---|---|---|
| 1 | `SEC-CLOCK` | `RUN-GAME-CLOCK` | `62` 第 2.1 节 | `MOD-WRL` | B2 |
| 2 | `SEC-EXPIRY` | `RUN-EXPIRY-QUEUE`（= `TArray<RUN-EXPIRY-ENTRY>` + 最小堆索引） | `62` 第 2.6 节 | `MOD-WRL`（条目由各权威投递） | B2 |
| 3 | `SEC-CHR-ATTR` | `RUN-CHR-ATTRIBUTES`（内含 `TYP-ABILITY-MODIFIER`） | `62` 第 2.8 节 | `MOD-CHR` | B3（B12 加金币／B15 加生命骰） |
| 4 | `SEC-CHR-PRESSURE` | `RUN-CHR-PRESSURES`（内含 `TYP-SANITY-CONTRIBUTION`） | `62` 第 2.9 节 | `MOD-CHR` | B3 |
| 5 | `SEC-RNG` | `RUN-RNG-STREAMS` | `65` 第 2.1 节 | `MOD-CHT` | B4 |
| 6 | `SEC-VITALS` | `RUN-CHT-VITALS`（**逐实体一份**） | `65` 第 2.3 节 | `MOD-CHT` | B4 |
| 7 | `SEC-MITIGATION` | `RUN-CHT-MITIGATIONS`（内含 `TYP-MITIGATION-ENTRY`，逐实体） | `65` 第 2.4 节 | `MOD-CHT` | B4 |
| 8 | `SEC-ITEM` | `RUN-ITEM-INSTANCE`（内含 `TYP-ITEM-ENTRY` + **发号器**） | `66` 第 2.1 节 | `MOD-ITEM` | B5 |
| 9 | `SEC-INVENTORY` | `RUN-INVENTORY`（内含 `TYP-INVENTORY-SLOT`） | `66` 第 2.2 节 | `MOD-ITEM` | B5 |
| 10 | `SEC-EQUIPPED` | `RUN-EQUIPPED` | `66` 第 2.3 节 | `MOD-ITEM` | B5 |
| 11 | `SEC-SPOILAGE` | `RUN-SPOILAGE`（内含 `TYP-SPOILAGE-BINDING`） | `66` 第 2.5 节 | `MOD-ITEM`（持数据；结算方 FOOD/ECO） | B5 |
| 12 | `SEC-PRESET` | `RUN-ITEM-PRESET`（内含 `TYP-PRESET-ENTRY`） | `66` 第 2.4 节 | `MOD-ITEM` | B5 |
| 13 | `SEC-FACILITY` | `RUN-FACILITY-INSTANCE` + `RUN-FACILITY-SLOTS` + `RUN-FACILITY-WEAR` + `RUN-FACILITY-STORAGE`（**一面四节点** + 设施发号器） | `67` 第 2.1/2.2/2.4/2.5 节 | `MOD-BLD` | B8 |
| 14 | `SEC-FOOD` | `RUN-CRAFT-SLOTS` + `RUN-FOOD-MONOTONY`（**一面两节点**） | `67` 第 2.3/2.6 节 | `MOD-FOOD` | B8 |
| 15 | `SEC-WORLD` | `RUN-WORLD-STATE` + `RUN-ECO-POPULATION`（**一面两节点两 writer**） | `68` 第 2.1/2.2 节 | `MOD-WRL`（已探索）／`MOD-ECO`（种群） | B9 |
| 16 | `SEC-CLS` | `RUN-CLS-PROGRESSION`（逐角色一份） | `69` 第 2.1 节 | `MOD-CLS` | B10 |
| 17 | `SEC-INP` | `RUN-INP-ACTION-GATE`（World 级一份） | `69` 第 2.2 节 | `MOD-INP` 门控侧 | B10（B14 加两锚点） |
| 18 | `SEC-MGC` | `RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS`（**一面两节点**） | `70` 第 2.1/2.2 节 | `MOD-MGC` | B11 |
| 19 | `SEC-ECON` 🧊 | `RUN-ECON-RELATION`（内含 `TYP-FACTION-RELATION`） | `71` 第 2.1 节 | `MOD-ECON` | B12〔🧊 冻结保留〕 |
| 20 | `SEC-UNIQUE` | `RUN-UNIQUE-MARKS`（**一面两 writer**） | `72` 第 2.3 节 | `MOD-ITEM`（唯一清单）／`MOD-DUN`（首通/鲸尸） | B13 |
| 21 | `SEC-DUN` | `RUN-DUN-INSTANCE` + `RUN-DUN-INSURANCE`（**一面两节点**） | `72` 第 2.1/2.2 节 | `MOD-DUN` | B13 |

- **header 与索引不在 21 面内**：`RUN-SAVE-HEADER`（7 字段）是槽首控制块、`RUN-SAVE-INDEX` 在独立文件（第 1 节）；二者的字段权威在 `10-ARCH/15` 第 2.3 节，**本文件不重抄**。
- 🧊 **`SEC-ECON` 冻结保留**（`ADR-S-0019`）：落盘值中立、**面与字段面不变**、不新增迁移；第四层照旧布局该面（冻结 ≠ 删面）。
- **待交面清零**（B13 起）：21 面全部已交，第四层无"预留空面"。

## 3. 逐字段对账（188 项 · 双向零差集）〔第三十六批更正：原"193"为含 `RUN-SETTINGS` 6 字段的旧口径，与本节"不含设置面"声明矛盾；逐分册实数 31+13+32+33+16+18+11+11+23=188（第五十六批 C11 补 SimpleDeathCount），`OPEN-0256` 体检 H2〕

> **口径**：统计各分册标"持久化 = Y"的字段行，**含内联结构成员**（它们随宿主字段一同落盘）与 **18 处版本冗余副本**；**不含** header/索引（在 `15` 第 2.3 节）与 `RUN-SETTINGS`（独立文件，见第 5 节）。

| 分册 | 面 | 字段数 | 构成要点 |
|---|---|---|---|
| `62` | #1 #2 #3 #4 | **31** | 时钟 2（含副本 1）+ 空间键 4（`TYP-CELL-KEY` 2／`TYP-CHUNK-KEY` 2，作主键）+ 到期项 5 + 属性 5（含副本 0）+ 修改器成员 4 + 压力 6 + 理智贡献成员 5 |
| `65` | #5 #6 #7 | **13** | 随机流 3（含副本 1）+ 生命体征 1（**`CurrentHp`，本面无副本**）+ 减伤集合 2 + 减伤条目成员 7 |
| `66` | #8~#12 | **32** | 实例面 3（含副本 1）+ 物品条目成员 9 + 背包 2（含副本 1）+ 槽成员 3 + 装备 3（含副本 1）+ 腐坏 2（含副本 1）+ 绑定成员 6 + 预设 2（含副本 1）+ 预设成员 2 |
| `67` | #13 #14 | **33** | 设施实例 3（含副本 1）+ 设施条目成员 7 + 生产槽集合 1 + 生产槽成员 4 + 出锅槽集合 1 + 出锅槽成员 4 + 损耗集合 1 + 损耗成员 4 + 仓储集合 1 + 仓储成员 3 + 单调集合 1 + 单调成员 3 |
| `68` | #15 | **16** | 世界 2（含副本 1）+ 生态 3（含副本 1）+ 区块种群成员 2 + 物种成员 6 + 采集节点成员 3 |
| `69` | #16 #17 | **18** | 成长 10（含副本 1）+ 门控 8（含副本 1；**B14 两锚点在内**） |
| `70` | #18 | **11** | 法术位 4（含副本 1）+ 增益 3（含副本 1）+ 增益条目成员 4 |
| `71` | #19 🧊 | **11** | 关系面 2（含副本 1）+ 阵营条目成员 9 |
| `72` | #20 #21 | **23** | 实例 8（含副本 1）+ 房间成员 3 + 撤离点成员 3 + 保险 5（含副本 1；**C11 补 SimpleDeathCount**）+ 唯一性 4（含副本 1） |
| **合计** | **21 面** | **188** | 其中 **18 处**为版本冗余副本（下表）〔第三十六批更正：原"193"含设置面 6 字段旧口径，实数 187；第五十六批 C11 补 SimpleDeathCount ⇒ 188〕 |

### 3.1 版本冗余副本逐分册明细（18 处，`ADR-S-0013` D-1）

| 分册 | 处数 | 所在节点 |
|---|---|---|
| `62` | 1 | `RUN-GAME-CLOCK` |
| `65` | 1 | `RUN-RNG-STREAMS`（**`RUN-CHT-VITALS` 无副本**，其第 2.3 节"不存"行已明示） |
| `66` | 5 | `RUN-ITEM-INSTANCE`／`RUN-INVENTORY`／`RUN-EQUIPPED`／`RUN-SPOILAGE`／`RUN-ITEM-PRESET` |
| `67` | 1 | `RUN-FACILITY-INSTANCE`（**一面四节点只一处副本**，随实例面盖章） |
| `68` | 2 | `RUN-WORLD-STATE`／`RUN-ECO-POPULATION` |
| `69` | 2 | `RUN-CLS-PROGRESSION`／`RUN-INP-ACTION-GATE` |
| `70` | 2 | `RUN-SPELL-SLOTS`／`RUN-BUFF-SLOTS` |
| `71` | 1 | `RUN-ECON-RELATION` |
| `72` | 3 | `RUN-DUN-INSTANCE`／`RUN-DUN-INSURANCE`／`RUN-UNIQUE-MARKS` |
| **合计** | **18** | 语义一律"写档时由 `MOD-SAV` 从 header 盖章、读档只做 ≠ header 即断言报号"，**不参与迁移分派** |

> **计数校正留痕**：`91-GLOSSARY` 原写"15 处"（停在 B12）、`10-ARCH/15` 第 210/314 行原写"七处"（B7 当时口径），B16 统一为 **18** 并给出本明细（`ADR-S-0023` D-5）。

### 3.2 派生量零入档核对（`GWT-SCHEMA-04`）

21 面内**不得出现**下列派生量（各分册已逐面声明，本文件只做汇总核对）：档位（`Band`）／效果位／合计（负重/AC/CW·WP·SC）／上限（`MaxHp`/耐久上限/负重上限/法术位每环上限）／剩余比例／剩余次数／HD 总数与剩余／稀有度梯度／四路压力当前值／撤离窗口／保费与收益基数／F 档／尸体阶段／种群上限与枯竭判定／鲜度层／单调系数／战斗态与锁定态／专注态。

- **唯一"看似派生却必须落盘"的例外**：`NextInstanceId`／`NextFacilityInstanceId`（发号器）与 `DrawsUsed`（随机流水）——它们**必须逐字恢复、禁止重算**（`ADR-S-0011` D-7／`ADR-S-0010` D-1／`ARC-SAVEPIPELINE` D-10）。
- **`SchemaVersion` 18 处不是派生量**：它是 header 的冗余副本（控制信息），落在面内合法。

## 4. `DT_SaveCfg`（第十三张技术配置表 · B16 补形状，闭合 B7 遗留）

- **背景**：`API-SAV-007 CanSaveNow()` 的 `BlockReasonRowId` 引用 `DT_SaveCfg` 的 `SAVE-GATE-*` 行，但全库原无 RowStruct 形状（`63:31` 记为 B7 遗留报告项，明写"补形状归 `MOD-SAV` 的后续批次或 B16"）⇒ **本批补齐**（`ADR-S-0023` D-4）。
- **性质**：**本层技术配置表**（第十三张，`63:30` 同步），不是需求层八类表 ⇒ 不参与 `30-SCHEMA` 列名口径、不参与 `TAB-ASSETS` 绑定；**静态内容、不进存档** ⇒ **不递增 `schema_version`**。
- **审计列** `SourceRef`（指向需求层小节，`ADR-S-0012` D-2）；**行值一律留空** ⛔`OPEN-0008`，缺行即 `SEQ-BOOT` 断言报号、**禁止**回退默认值（`ADR-S-0012` D-1）。

### 4.1 `DT_SaveCfg`（RowStruct `FAnjiaoSaveCfgRow` = 节点 `TYP-SAVE-CFG-ROW`；行 ID `SAVE-<Kind>-<域>`）

| 行组 | 归谁读 | 列要点 | 状态 |
|---|---|---|---|
| `SAVE-GATE-*` | `API-SAV-007`（`10-ARCH/15` 第 3 节） | 闸门拒绝**理由行**：`ReasonRowId`（`FName`，行 ID 自身）+ `ReasonText`（`FText`，本地化文案键，**本层不定义文案**）+ `SourceRef`（审计） | `[契约已定]`（**形状**）；行值 ⛔`OPEN-0008`。**理由取值域已由契约确定**：战斗态拒绝（↑ `INT-SAVE` 硬规则①）／读数缺失保守拒绝（`ARC-SAVEPIPELINE` D-7）——**本表只承载"理由的行 ID 与文案键"，不承载判定逻辑**（判定唯一在 `API-INP-005`） |

> **不建**：`SAVE-TRIGGER-*`（触发种类是 `TYP-SAVE-TRIGGER` 枚举，`61` 第 2.7 节，不入表）／`SAVE-SLOT-*`（槽种类是 `TYP-SAVE-SLOT-KIND` 枚举）／任何"存档间隔分钟数"行（那是 `MOD-SAV` 自持实时计时器的 `[技术值]`，`ARC-SAVEPIPELINE` D-6，不是内容表值）。

## 5. `TYP-SAVE-INDEX-LAYOUT` 与 `TYP-SAVE-SETTINGS-LAYOUT`（两个独立文件）

| 节点 | 载荷 | 字段权威 | 对账要点 |
|---|---|---|---|
| `TYP-SAVE-INDEX-LAYOUT` | `RUN-SAVE-INDEX`（`Slots` + `NextAutoRotation`） | `10-ARCH/15` 第 2.3 节 | **"有哪些槽"的唯一事实源**（`GWT-SAV-04`）；概要列 `DayIndex` 是读档时派生后抄入的**显示副本**，与槽内 `SEC-CLOCK` 不一致时**以槽内为准**（`GWT-SAV-08`）；索引损坏 ⇒ 视为无槽、**不扫盘重建** |
| `TYP-SAVE-SETTINGS-LAYOUT` | `RUN-SETTINGS`（`SettingsVersion`／`MasterVolume`／`KeyOverrides`／`UiPrefs`，4 字段 + `TYP-SETTINGS-KEY-OVERRIDE` 成员 2） | `73` 第 2.1 节 | **独立小版本 `SettingsVersion`**（≠ 槽 `schema_version`）、**不进迁移链**；损坏 ⇒ 重建出厂值 + 记日志（`SEQ-BOOT` B7）；**难度不在此**（属进度面 `RUN-SAVE-HEADER.Difficulty`）；**画质不在此**（走引擎设置，`ADR-S-0023` D-3）；具体项 ⛔`OPEN-0253`/`OPEN-0248` |

## 6. 迁移对账（v1→v10 · 与 `10-ARCH/15` 第 2.4 节逐行一致）

> **本文件不另写迁移规则**（权威在 `ADR-S-0013` D-2~D-5 与 `15` 第 2.4 节）；本表只做"哪一级动了哪些面"的对账，供第四层校验布局演进。

| 级 | 批次 | 动到的面/字段 | 第四层布局影响 |
|---|---|---|---|
| v1 | B7 | #1~#12 十二面 + header/索引 | 初始布局 |
| v1→v2 | B8 | 新增 #13（四节点 + 设施发号器）／#14（两节点） | 面数 12→14 |
| v2→v3 | B9 | 新增 #15（两节点两 writer） | 面数 14→15 |
| v3→v4 | B10 | 新增 #16／#17（两面共用一次递增） | 面数 15→17 |
| v4→v5 | B11 | 新增 #18（两节点） | 面数 17→18 |
| v5→v6 | B12 | 新增 #19；**#3 加 `GoldBalance`** | 面数 18→19 |
| v6→v7 | B13 | 新增 #20（一面两 writer）／#21（两节点） | 面数 19→**21**（待交面清零） |
| v7→v8 | B14 | **#17 加两锚点字段**（`LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds`） | 面数不变、字段 +2 |
| v8→v9 | B15 | **#3 加 `HitDiceSpent`** | 面数不变、字段 +1 |
| v9→v10 | C11 | **#21 保险加 `SimpleDeathCount`**（`ADR-S-0020` D-3 已决补齐） | 面数不变、字段 +1 |

- **当前构建版本 = 10**；**B16 本身不递增**（零字段增删，`ADR-S-0023` 否决 F）；**C11 递增 9→10**（补 SimpleDeathCount 已决字段）。
- **每级红线**（`ADR-S-0013` D-4/D-5）：纯字段操作、不掷骰、不结算、不发 `EVT-*`、不读内容表反推进度；默认值只来自各分册声明的零值/空集。

## 7. 可验收断言（GWT-SCHEMA-*，交实装转自动化测试）

- **GWT-SCHEMA-01**（正向可溯源）：Given 第四层 21 面的每一字段，When 逐项查其"字段权威落点"，Then **每项都能指到** `60-DATA-MODEL` 某分册某节的一个已存在字段，且该字段标"持久化 = Y"；指不到的项数 = **0**。
- **GWT-SCHEMA-02**（反向零遗漏）：Given 各分册全部"持久化 = Y"字段（含内联成员与版本副本），When 与第四层布局求差集，Then **双向差集均为空**；总数 = **188**（第 3 节明细；第三十六批更正原"193"为含设置面旧口径，第五十六批 C11 补 SimpleDeathCount ⇒ 188），版本副本 = **18**（第 3.1 节）。
- **GWT-SCHEMA-03**（迁移对账一致）：Given 第 6 节十级表与 `10-ARCH/15` 第 2.4 节，When 逐行比对"动到的面/字段"，Then **逐行一致**；当前构建版本两处均为 **10**。
- **GWT-SCHEMA-04**（派生量零入档）：Given 槽载荷类型图，When grep 第 3.2 节列出的派生量字段名，Then 命中 = **0**；发号器与 `DrawsUsed` **在档内**且读档后逐字相等（`GWT-SAV-08`）。
- **GWT-SCHEMA-05**（设置载体分工）：Given 全工程，When grep ① `RUN-SETTINGS` 内的画质字段 ② 键位/音量字段出现在引擎设置读写路径 ③ `RUN-SETTINGS` 在迁移链的出现点 ④ 槽内的键位/音量字段，Then 四者命中均 = **0**（`ADR-S-0023` D-3）。
- **GWT-SCHEMA-06**（零第二事实源）：Given 本文件，When 检查是否出现字段的**类型/单位/取值域定义**（而非指回指针），Then 命中 = **0**；When 检查槽内字段名与 `FAnjiao*` 的 `UPROPERTY` 名，Then **逐项相同**（零重命名）。
- **GWT-SCHEMA-07**（`DT_SaveCfg` 形状就位）：Given `SEQ-BOOT` 的技术配置表自检，When 校验 `DT_SaveCfg`，Then RowStruct 存在且行组为 `SAVE-GATE-*`；**行值缺行 ⇒ 断言报 `OPEN-0008`**（不得回退默认理由）；技术配置表计数 = **十三张**。
- **GWT-SCHEMA-08**（无数据库、无 SQL）：Given 全工程，When grep `CREATE TABLE|SQLite|sqlite3` 与任何 DB 文件读写路径，Then 命中 = **0**（首版无数据库，`ADR-S-0006` D-1/D-4）；存档读写只经 `USaveGame` 与 `API-SAV-*`。

## 8. 不许出现的写法

- **在本文件定义字段的类型/单位/取值域**（那是各分册的权威，本文件只给指回指针）；**新增任何字段**或**重命名槽内字段**（`63`/`71`/`72` 明写字段名定死）。
- 写 **SQL DDL** 或引入任何数据库/第三方序列化库（首版无数据库，`ADR-S-0006`／`ADR-S-0005`）；把 JSON 当读入源（单向调试导出）。
- 把**派生量**塞进任何面（第 3.2 节清单）；把 `SchemaVersion` 当独立版本链使用（`ADR-S-0013` D-1）；由 `MOD-SAV` **重算**发号器或随机流水（`ARC-SAVEPIPELINE` D-10）。
- 把 header/索引/设置**塞进 21 面**（三者各有载体，第 1 节）；把**难度**放进 `DB-SETTINGS`（属进度面）；把**键位/音量**放进引擎设置或槽内（`ADR-S-0023` D-3）。
- 因"新增第四层文档"或"补 `DT_SaveCfg` 形状"而**递增 `schema_version`**（`ADR-S-0013` D-3：两者都不改字段面）。
- 给 `DT_SaveCfg` **填任何行值**（⛔`OPEN-0008`）；在本表承载**闸门判定逻辑**（判定唯一在 `API-INP-005`）；新建 `SAVE-TRIGGER-*`／`SAVE-SLOT-*` 行组（那是枚举，不入表）。
- 拆面或并面（面按 writer 分册，#13 四节点／#20 两 writer 等既定布局不得改）；删 🧊 `SEC-ECON` 面（冻结 ≠ 删面）。
- 在本文件写迁移规则正文（权威在 `ADR-S-0013` 与 `15` 第 2.4 节，本文件只做对账）。