# ADR-S-0020 · 地牢与撤离口径：实例 World 级一份 / 四路压力只组合 / 撤离权威与死亡三层容错 / 保险按实际带出结算 / 掉落消费唯一数值源 / SEC-UNIQUE+SEC-DUN 三件套 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0020" kind="adr" status="已接受" max_lines="200"
  upstream="INT-ZONE-DIFFICULTY INT-DIE-ROLL INT-RARITY-LADDER INT-GAME-DAY INT-WEIGHT-CAP INT-SANITY INT-SAVE INV-01 INV-02 INV-07 INV-08 可运行必需"
  req_src="需/20-SYSTEM/26-dungeon.md 第 2~8 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.3 节 需/20-SYSTEM/24-equip-item.md 第 4.6 节 第 6.4 节 需/10-CORE/15-class.md 第 5.3 节 需/40-INTERFACE.md INT-ZONE-DIFFICULTY INT-DIE-ROLL"
  provides="ADR-S-0020"
  consumes="MOD-DUN MOD-ITEM MOD-CHR MOD-CHT MOD-WRL MOD-CLS MOD-SAV MOD-INP MOD-ECO"
  load_with="00-ENTRY 30-CONTRACT/38-progression-dungeon.md 20-MODULE/31-dungeon.md 50-SEQ/56-extract-flow.md 60-DATA-MODEL/72-structs-dungeon.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 95-DECISION/51-ADR/ADR-S-0019-req-batch31-sync.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0221"
-->

**状态**：已接受（用户 2026-11-13 批准 B13 施工清单「开始执行」＝授权按本层推荐推进；本 ADR 只定"地牢系统怎么长"，**不新增也不改动任何需求层数值**；保险定价 200/300+13%·8%/15% 与掉落骰式均为需求库第三十一批 `ADR-0030` 已决，本层只写实） ｜ **日期**：2026-11-13 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

第三十一批同步收口后，`MOD-DUN` 是最后一个 `[未开工]` 的核心模拟模块（另一个 `MOD-UI` 归 B14 表现层）。需求层 `26-dungeon` 简约版已成稿（`OPEN-0094` 结），且第三十一批把两处关键锚点解除：`OPEN-0139`（逐层掉落概率，565 接缝转骰式 ✅）、`OPEN-0203`（保险定价，200/300+13%·8%/15% 按实际带出 ✅）。同时 `ADR-S-0019` D-4 把原 B13 交付件「袭击队 Actor 生成」**移除**（阵营袭击冻结，`EVT-ECON-003` 不再发布、⛔`OPEN-0137`/`0138` 失去宿主）。开工取证发现五处不裁就会各长一套的问题：

- **实例状态存哪、生成算法要不要现在定**：需求层 `26-dungeon 第 3 节` 明写"只定结构、不定随机算法实现"（房间拼装/种子滚法 `[待实装期]`）。本层若把房间图落盘，就把实装期算法提前固化；若不留种子，读档后实例无法复现。
- **四路压力谁算**：时间/光照理智/负重/口粮四路各有权威（`INT-GAME-DAY`/`INT-SANITY`/`INT-WEIGHT-CAP`/`22-food`），`MOD-DUN` 若自算任一路数值即第二事实源；但"四路如何累积成撤离逼迫"的组合是本稿独有职责（`26-dungeon 第 4 节`）。
- **死亡流程归谁、三层容错怎么落**：`EVT-CHT-002` 跨零沿早已把 `SEQ-EXTRACT`（B13）登记为订阅方（`33:128`）；防死结界（第一层）是法术效果、生命险（第二层）是地牢保险、第三层硬核禁用（`11-world 第 6.1 节`）。简单模式三选一（读档/原地继续扣 20% 金币+随机 1 件每次递增 10%/返回主菜单，`11-world 第 6.2.3 节`）的金币与物品扣除走谁，需要定死。
- **保险结算时点与基数**：`26-dungeon 第 6 节` 已决"入场收固定、出场按实际带出基准价值补收比例"。收益基数 = 实际带出战利品基准价值（非卖价），死亡未带出 = 0。保费比例与固定部分已决，但"带出价值怎么算、金币经谁扣"是本层工程问题。
- **掉落数值源与唯一性标记**：战利品件数/档位/逐层概率唯一源在 `24-equip-item 第 4.6 节`（`OPEN-0176` ✅），经 `TYP-CREATURE-ROW.Drops`（已转骰式）消费；`MOD-DUN` 不得建第二份。唯一性标记（唯一清单/鲸尸次数/层首通）数据层**尚无任何节点**，需新建一面，且唯一清单 writer 是 `MOD-ITEM`、首通/鲸尸 writer 是 `MOD-DUN`（一面两 writer）。

外部约束（不可选）：零第三方 C++ 依赖；`ADR-S-0013` D-3 新面三件套；`INV-01` 随机唯一入口；`INV-02` 伤害唯一管线（扣减唯一 `API-CHT-DAMAGE`、治疗经 `API-CHT-005`）；`ARC-OWNERSHIP` D-5 writer 唯一；B12 交下口径（`SEC-ECON` #19 冻结保留 schema_version=6、金币经 `API-CHR-015`、死亡三选一时序归 B13）；`ADR-S-0019` D-4（袭击队 Actor 移除、不消费 `EVT-ECON-003`、不复活已冻结机制）。

## 备选与否决

| 方案 | 否决/采纳理由 |
|---|---|
| A **房间图整图落盘** | ❌ 否。需求层 `26-dungeon 第 3 节` 明写生成算法 `[待实装期]`，整图落盘等于提前固化拼装方案；只存种子 + 层序 + 房间装配状态（结构事实），读档后由实装期算法按种子复现 |
| B **MOD-DUN 自算四路压力数值** | ❌ 否。时间/理智/负重/口粮各有权威模块，自算即第二事实源；本模块只做"四路累积成撤离逼迫"的组合（读各单路读数派生撤离窗口），不重列任一路数值 |
| C **MOD-DUN 自持金币 / 自扣 HP** | ❌ 否。金币是角色资源（`MOD-CHR` 唯一 writer，经 `API-CHR-015`）；HP 扣减唯一 `API-CHT-DAMAGE`、治疗经 `API-CHT-005`（`INV-02`）；死亡回满走治疗侧、扣金币走 `API-CHR-015`、丢物品走 `API-ITEM-002` |
| D **MOD-DUN 建第二份掉落概率/件数表** | ❌ 否。唯一数值源 `24-equip-item 第 4.6 节`（`OPEN-0176` ✅），经 `TYP-CREATURE-ROW.Drops` 消费（`63` 第 2.4 节已登记 `API-DUN-LOOT` 为消费方）；本模块只定义掉落位结构映射 + 经 `API-CHT-DIE`（`LOOT` 域）掷骰消费 |
| E **保险按"入场预估收益"或"卖价"结算** | ❌ 否。需求层 `26-dungeon 第 6.1 节` 已决"按实际带出基准价值（非卖价）、出场结算"；入场预估会多收/少收，卖价受好感折扣（已冻结）影响 ⇒ 一律实际带出基准价值 |
| F **唯一清单与首通/鲸尸分两面** | ❌ 否。三项同属需求层「唯一性标记」类（`11-world 第 6.2.1 节`），同 #15 `SEC-WORLD` 一面两 writer 手法合为 `SEC-UNIQUE` 一面；分两面徒增版本递增与清单行 |
| G **本层自定生成规模/房间/撤离点数值、自造袭击队 Actor** | ❌ 否。生成规模 `[初值]` 留 ⛔`OPEN-0008`、拼装算法 `[待实装期]`；袭击队 Actor 已随阵营冻结移除（`ADR-S-0019` D-4），不消费 `EVT-ECON-003`、不复活 ⛔`OPEN-0137`/`0138` |
| H **实例 World 级一份 + 四路只组合 + 撤离权威与死亡三层容错 + 保险按实际带出 + 掉落消费唯一源 + SEC-UNIQUE/SEC-DUN 三件套**（本 ADR 采） | ✅ **采**。种子复现不固化算法、压力不旁路、死亡分工明确、保险单一基数、掉落不建第二源、唯一性一面两 writer |

## 结论（定案）

### D-1 · 实例 World 级一份：层序/房间装配/耗尽集落盘，生成算法留实装期

- `RUN-DUN-INSTANCE`（`72` 第 2.1 节）World 级一份，`bActive` 标记是否远征中。**落盘事实**：`InstanceSeed`（入场经 `API-CHT-DIE` `GENERATION` 域掷定）、`CurrentLayer`（int32 1–3）、`RoomAssembly`（房间行 ID + 类型 + 已清理）、`ExhaustedNodes`（不补刷耗尽集，只增不减）、`ExitPoints`、`ExpeditionStartSimSeconds`。
- **派生不落盘**：稀有度梯度、四路压力当前值、撤离窗口宽度、"是否可撤离"。**无发号器**——实例以种子为身份、战利品复用 `SEC-ITEM.NextInstanceId`。
- 生成算法（房间拼装/连通性）`[待实装期]`，本层只存种子与结构事实，读档后按种子复现（`GWT-DUN-01`）。服务：`INT-ZONE-DIFFICULTY`、`INV-01`、`ADR-S-0013` D-4。

### D-2 · 四路压力只组合不造数值

- 时间（`INT-GAME-DAY`）/光照理智（`INT-SANITY`）/负重（`INT-WEIGHT-CAP` 重量轨）/口粮（`22-food`）四路各由权威模块出读数；`MOD-DUN` 只读 `API-WRL-001`/`API-CHR-006`/`API-ITEM-005`/`MOD-FOOD` 读数，组合成"撤离逼迫"（任一路归零逼近死亡后果，`26-dungeon 第 4 节`）。
- **不设第五路**（地牢双重无保护区，`ADR-0016` ✅，压力只来自四路）；**不重列任一路数值**（`PRESS-*` 行只存组合阈值 `[初值]`）。服务：`INT-GAME-DAY`/`INT-SANITY`/`INT-WEIGHT-CAP`、R1。

### D-3 · 撤离权威与死亡流程：三层容错 + 简单三选一

- **撤离权威**（`26-dungeon 第 5 节`）：主动撤离（任一路耗尽前退出）保留全部已带出战利品、无额外损失；地牢内死亡未带出战利品全丢（贪婪代价）。`API-DUN-003` 是唯一撤离判定入口。
- **死亡流程**（`SEQ-EXTRACT`，消费 `EVT-CHT-002` 跨零沿）：① 第一层防死结界由**法术侧**在归零瞬间改 1 HP（`MOD-MGC`/`MOD-CHT`，本模块只处理"已确认死亡"，不自建防死）；② 已死亡 ⇒ 第二层生命险（已买 ⇒ 安全区魔法矩阵复活，经 `API-CHT-005` 治疗侧回满）；③ 硬核且生命险耗尽/未买 ⇒ `API-SAV-009 MarkTerminated`（第三层硬核禁用，`11-world 第 6.1 节`）。
- **简单模式三选一**（`11-world 第 6.2.3 节`，`TYP-DEATH-CHOICE`）：`LOAD_RECENT`（经 `API-SAV-004` 读最近自动档）／`CONTINUE_IN_PLACE`（HP 回满经 `API-CHT-005`、扣 20% 金币经 `API-CHR-015` + 随机 1 件背包物品经 `API-ITEM-002`，每次死亡递增 10%，递增计数事实落 `RUN-DUN-INSURANCE` 侧）／`RETURN_MENU`（回主菜单，存档点一致）。**死亡扣金币一律经 `API-CHR-015`**（B12 交下口径，`MOD-DUN` 不自持）。
- **内部衰竭同等待遇**（`11-world 第 6.1 节` `OPEN-0228` ✅）：饿死/冻死/战斗致死在容错上不作区分，死亡判定只看 HP 归零。服务：`INV-02`、`INT-SAVE` 硬规则②、`ADR-S-0016` D-3 推论二。

### D-4 · 保险按实际带出基准价值结算，金币经 API-CHR-015

- **收益基数唯一口径**（`26-dungeon 第 6.1 节`）：= 该次探险实际带出战利品总价值（按物品**基准价值** `BaseValueGold`，非卖价；含金币直接计入）。**入场收固定部分**（生命险 200，涨价窗口内 300）；**出场（撤离或死亡复活）按实际带出补收比例部分**（round(基数 × 13%)，四舍五入到整数金币）。死亡未带出 = 0 ⇒ 比例部分 0、固定部分已收不退。
- **生命险**（强制）：固定 200/300 + 13%；涨价窗口 = 地牢死亡后 2 游戏日（`DeathSurchargeDeadlineSimSeconds`，经 `API-WRL-007`），窗口内再死刷新重置、窗口结束回落 200。
- **装备险**（可选最多 2 件）：1 件 8%／2 件 15%；入场按装备实例号登记（`InsuredEquipment`），参保装备死亡不丢失（保留带回）、未参保视为未带出丢失。
- **保费比例（13%/8%/15%）`[初值]` 交玩测、固定部分 200/300 用户拍板**（改须用户同意）；定价行写实 `DT_DunCfg.INS-*`（`OPEN-0203` ✅）。**金币变动一律经 `API-CHR-015`**，本模块零金币字段。服务：`INT-PRICE`（基准价值）、`ADR-S-0018` D-6。

### D-5 · 掉落消费唯一数值源，经 API-CHT-DIE（LOOT 域）

- 战利品件数/档位/逐层概率**唯一数值源** = `24-equip-item 第 4.6 节`（`OPEN-0176` ✅），经 `TYP-CREATURE-ROW.Drops`（`63` 第 2.4 节，`{行 ID, 数量, 概率}`，概率段是骰子表达式）消费；`OPEN-0139` ✅ 已转骰式（百分数 → d100≤N，100% 必掉）。
- `API-DUN-006`（兑现 `63:105` 占位名 `API-DUN-LOOT`）：读 `Drops` 行 → 经 `API-CHT-DIE`（`LOOT` 域）逐条掷骰 → 命中经 `API-ITEM-001 AcquireItem` 入包 → 推进 `ExhaustedNodes`（不补刷）。**8 件饰品分层落点** ↑ `24-equip-item 第 6.4 节`；唯一装备掉落经 `AcquiredUniqueRowIds` 去重（`MOD-ITEM` writer）。
- **击杀沿只调一次 `API-ECO-003`**（B10 已在 `SEQ-ATTACK` 调，B13 不建第二条）；本模块**零自掷骰**（`INV-01`）、**不建第二份概率/件数表**（R1）。层首通一次性 XP 经 `API-CLS-002 GrantXpOnce`（`API-DUN-007`，键落 `DungeonFirstClearKeys`）。服务：`INT-DIE-ROLL`、`INT-RARITY-LADDER`、`INV-01`。

### D-6 · SEC-UNIQUE + SEC-DUN 三件套：schema_version 6→7，两面共用一次递增

- **`SEC-DUN` #21**（`RUN-DUN-INSTANCE` + `RUN-DUN-INSURANCE`，writer `MOD-DUN`）+ **`SEC-UNIQUE` #20**（`RUN-UNIQUE-MARKS`，一面两 writer：唯一清单 `MOD-ITEM`／首通鲸尸 `MOD-DUN`，同 #15 `SEC-WORLD` 手法）。
- 三件套（`ADR-S-0013` D-3）：① `10-ARCH/15` 第 2.1 节加 #20/#21 两行 ② `schema_version` **6→7**（两面共用一次递增，同 B8 #13/#14、B10 #16/#17 先例）③ `Migrate_v6_to_v7` 纯函数（补实例 `bActive=false`/种子哨兵/层序 0/三集空/撤离点空/入场时刻 −1；保险窗口 −1/登记件空/件数 0；唯一性三集空/鲸尸 0；三处冗余副本写 7）。
- **`SEC-ECON` #19 冻结保留不动**（schema_version=6 的历史面，本级不改其值，`ADR-S-0019`）。**待交面清零**（B13 后无待交面）。**红线**：不得从 `DT_DunCfg`/`TYP-CREATURE-ROW` 反推任何实例/保险/唯一性条目（"用内容表补进度面"＝凭空造一次远征）；默认值只来自声明零值/空集（`ADR-S-0013` D-5）。服务：`INT-SAVE`、`INV-07`/`INV-08`。

### D-7 · 行 ID + int32 不冻结枚举，DT_DunCfg 第十二张

- 层序 = `int32` 1–3（**不建 `TYP-DUN-LAYER`**，值域包装零信息量，同 B10 等级先例）；房间/撤离点/唯一装备 = `FName` 行 ID（禁 `FString`、禁数组下标）。本批切三条枚举：`TYP-DUN-ROOM-KIND`（五成员）/`TYP-DUN-EXIT-KIND`（两成员）/`TYP-DEATH-CHOICE`（三成员），定义在 `61` 第 2.13 节。
- `DT_DunCfg` 是**本层技术配置表第十二张**（`63:30` 十一→十二，共二十张），只承载保险定价/生成规模/房间/撤离点/压力组合阈值；**不承载掉落数值**（唯一源 `24-equip-item 第 4.6 节`）。保险定价行写实、生成规模行 ⛔`OPEN-0008`。**先攻零枚举**（⛔`OPEN-0235` ✅）。服务：`ARC-OWNERSHIP` D-3、`ADR-S-0012` D-2/D-3。

## 复判触发

1. `OPEN-0008` 关闭（生成规模/房间/撤离点行值落表）⇒ 填 `DT_DunCfg.GEN-*`/`ROOM-*`/`EXIT-*`/`PRESS-*` 行，签名不动。
2. 实装期定下房间拼装算法 ⇒ 按 `InstanceSeed` 复现房间图，`RUN-DUN-INSTANCE` 字段不变（只增呈现侧）。
3. 保险比例玩测调整（13%/8%/15%）⇒ 改 `DT_DunCfg.INS-*` 行值；**固定部分 200/300 改须用户同意**。
4. 阵营机制恢复（需求层另走 ADR）⇒ 袭击队 Actor 是否回归本模块重新裁（本批已移除，`ADR-S-0019` D-4）；本 ADR 不预设。

## 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `20-MODULE/31`（`MOD-DUN`） | `[未开工]` → `[契约已定]` 整卡转正 | 本批已同步 |
| `30-CONTRACT/38` DUN 半边 | `API-DUN-001~008` + `EVT-DUN-001~003` 写实 ⇒ 整组转正（CLS 半边不动） | 本批已同步 |
| `50-SEQ/56`（`SEQ-EXTRACT`） | `[未开工]` → `[契约已定]`（入场→四路压力→撤离/死亡三层容错+三选一→保险结算→掉落消费→写盘） | 本批已同步 |
| `10-ARCH/15` | `SEC-UNIQUE` #20 + `SEC-DUN` #21 三件套（6→7 + `Migrate_v6_to_v7`）；待交面清零；`API-SAV-009` 调用方写实 | 本批已同步 |
| `60-DATA-MODEL/72`（新建） | 同族第九分册（实例/保险/唯一性三面 + `DT_DunCfg`） | 本批新建 |
| `60-DATA-MODEL/61` | 第 2.13 节三条枚举（`TYP-DUN-ROOM-KIND`/`TYP-DUN-EXIT-KIND`/`TYP-DEATH-CHOICE`） | 本批已同步 |
| `60-DATA-MODEL/63` | 技术配置表十一→十二张（`DT_DunCfg`）；`API-DUN-LOOT` 占位兑现为 `API-DUN-006` | 本批已同步 |
| `02-CONTRACT-REGISTRY` | 38 组转正 + §二补 `RUN-DUN-*`/`RUN-UNIQUE-MARKS`/`DT_DunCfg`/存档面行 | 本批已同步 |
| `01-MODULE-MAP` | `MOD-DUN` 行转正 + 模块计数 12 `[契约已定]` + `MOD-SAV` 21 面/7 | 本批已同步 |
| `30-CONTRACT/33` | `API-CHT-005` 治疗侧调用方补 `SEQ-EXTRACT`（死亡回满）；`EVT-CHT-002` 订阅方 B13 写实 | 本批已同步 |
| 需求层 | **零改动**（保险/掉落已决，本层只写实）；未发现新缺口 ⇒ 零 L4 回流 | 无 |