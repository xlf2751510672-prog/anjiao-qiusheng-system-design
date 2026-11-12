# 模块卡：地牢实例生成与远征/撤离权威 ｜ `MOD-DUN`

<!--HEAD id="MOD-DUN" kind="module" status="契约已定" max_lines="300"
  upstream="INT-ZONE-DIFFICULTY INT-DIE-ROLL INT-RARITY-LADDER INT-GAME-DAY INT-WEIGHT-CAP INT-SANITY INT-SAVE INV-01 INV-02 INV-07 可运行必需"
  req_src="需/20-SYSTEM/26-dungeon.md 第 2~8 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.3 节 需/20-SYSTEM/24-equip-item.md 第 4.6 节 第 6.4 节"
  provides="API-DUN-001 API-DUN-002 API-DUN-003 API-DUN-004 API-DUN-005 API-DUN-006 API-DUN-007 API-DUN-008 EVT-DUN-001 EVT-DUN-002 EVT-DUN-003 RUN-DUN-INSTANCE RUN-DUN-INSURANCE RUN-UNIQUE-MARKS"
  consumes="API-WRL-001 API-WRL-007 API-WRL-009 API-CHR-006 API-CHR-015 API-CHT-DIE API-CHT-005 API-ITEM-001 API-ITEM-002 API-ITEM-005 API-INP-005 API-CLS-002 API-SAV-001 API-SAV-004 API-SAV-009 API-ECO-003"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/38-progression-dungeon.md 50-SEQ/56-extract-flow.md 60-DATA-MODEL/72-structs-dungeon.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0020-dungeon-extract.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0221"
-->

> 一句话身份：**全工程唯一的"地牢实例怎么生成、远征怎么进怎么出、死亡怎么结算、保险怎么收、掉落怎么消费"的执行权威**——别的模块决定"该不该死/该不该掉"，只有本模块决定"实例第几层、撤离保留还是丢失、保费收多少、掉落掷没掷中"。
> 状态：`[契约已定]`（2026-11-13 · B13）。⚠ 准入范围见第 8 节：生成规模/房间/撤离点行值 ⛔`OPEN-0008`（`[初值]`）、生成算法 `[待实装期]`；保险定价与掉落骰式**已决写实**（`OPEN-0203`/`OPEN-0139` ✅）。其余条目可交实现。
> 🧊 **第三十一批口径**（`ADR-S-0019` D-4）：原交付件「袭击队 Actor 生成」**已移除**（阵营袭击冻结）——本模块**零 `SpawnActor`**、不消费 `EVT-ECON-003`、不复活 ⛔`OPEN-0137`/`0138`。
> 本文件**可以单独喂给 AI**：`load_with` 列出的就是它需要的其余文件（L5/第三章施工包）。契约正文一律在 `30-CONTRACT/38` DUN 半边，本卡只列 ID 与一句话（L1 层内版）。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. 生成并持有地牢实例（种子/层序/房间装配/不补刷耗尽集/撤离点），出实例读数 —— ↑ `INT-ZONE-DIFFICULTY` `INT-DIE-ROLL`（`ADR-S-0020` D-1）。
2. 组合四路压力成撤离逼迫（只读各单路读数，不造数值）—— ↑ `INT-GAME-DAY` `INT-SANITY` `INT-WEIGHT-CAP`（`ADR-S-0020` D-2）。
3. 撤离判定权威（主动撤离保留/死亡未带出丢失）—— ↑ `需/26-dungeon 第 5 节`（`ADR-S-0020` D-3）。
4. 死亡流程（消费 `EVT-CHT-002`，三层容错 + 简单三选一，金币/物品/HP 全转交）—— ↑ `INT-SAVE` `INV-02`（`ADR-S-0020` D-3）。
5. 保险结算（生命险 200/300+13%、装备险 8%/15% 最多 2 件，按实际带出基准价值）—— ↑ `需/26-dungeon 第 6 节` `OPEN-0203` ✅（`ADR-S-0020` D-4）。
6. 掉落消费（经 `API-CHT-DIE` `LOOT` 域消费 `TYP-CREATURE-ROW.Drops`，唯一数值源 `24-equip-item 第 4.6 节`）+ 层首通一次性 XP —— ↑ `INT-DIE-ROLL` `INT-RARITY-LADDER`（`ADR-S-0020` D-5）。
7. 持有唯一性标记面的首通/鲸尸事实（唯一清单 writer 归 `MOD-ITEM`）—— ↑ `需/11-world 第 6.2.1 节`（`ADR-S-0020` D-6）。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 金币余额的持有与写入 | `MOD-CHR`（经 `API-CHR-015`，`ADR-S-0018` D-6） | 本模块出现金币字段或余额赋值 |
| 掷骰（掉落/生成种子） | `API-CHT-DIE`（`INV-01`） | 本模块调 `FRand`/`FMath::RandRange` |
| HP 扣减 / 治疗执行 | 扣减唯一 `API-CHT-DAMAGE`、治疗经 `API-CHT-005`（`INV-02`） | 本模块直写 `RUN-CHT-VITALS.CurrentHp` |
| 防死结界（第一层）判定 | 法术侧（`MOD-MGC`/`MOD-CHT`，归零瞬间改 1 HP） | 本模块自建防死拦截 |
| 战利品本体入包/移除 | `API-ITEM-001`/`002`（`MOD-ITEM`） | 本模块写 `RUN-ITEM-*`/`RUN-INVENTORY` |
| 唯一装备已获取清单写入 | `MOD-ITEM`（`AcquiredUniqueRowIds`，D-6） | 本模块写该字段 |
| 四路压力单路数值 | `INT-GAME-DAY`/`INT-SANITY`/`INT-WEIGHT-CAP`/`22-food` 各权威 | 本模块自算任一路数值 |
| 掉落概率/件数第二数值源 | `24-equip-item 第 4.6 节`（经 `Drops` 行，R1） | 本模块建第二份概率/件数表 |
| 战斗态/叠加合算 | `API-INP-005`/`API-CHT-003` | 本模块自持战斗态/合算分支 |
| 袭击队 Actor 生成 | 🧊 已移除（阵营冻结，`ADR-S-0019` D-4） | 本模块 `SpawnActor`/消费 `EVT-ECON-003` |
| 存档写盘与迁移 | `MOD-SAV`（B7） | 本模块出现写盘调用 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-DUN-001` | 进入地牢（掷种子/生成实例/收固定保费/登记装备险） | ↑ `INT-DIE-ROLL` `需/26-dungeon 第 2/6 节` | `30-CONTRACT/38` 第 4 节 |
| `API-DUN-002` | 实例读数（层序/四路压力派生/可否撤离） | ↑ `INT-ZONE-DIFFICULTY` | 同上 |
| `API-DUN-003` | 主动撤离判定（保留已带出/无额外损失） | ↑ `需/26-dungeon 第 5 节` | 同上 |
| `API-DUN-004` | 死亡结算（三层容错 + 简单三选一，全转交） | ↑ `INT-SAVE` `INV-02` | 同上 |
| `API-DUN-005` | 保险结算（按实际带出基准价值补收比例） | ↑ `需/26-dungeon 第 6 节` `OPEN-0203` ✅ | 同上 |
| `API-DUN-006` | 掉落消费（兑现占位名 `API-DUN-LOOT`，经 `API-CHT-DIE` `LOOT` 域） | ↑ `INT-DIE-ROLL` `OPEN-0139` ✅ | 同上 |
| `API-DUN-007` | 层首通登记（一次性 XP 经 `API-CLS-002 GrantXpOnce`） | ↑ `需/15-class 第 5.3 节` | 同上 |
| `API-DUN-008` | 保险报价（固定 200/300 + 比例派生） | ↑ `需/26-dungeon 第 6 节` | 同上 |
| `EVT-DUN-001` | 进入地牢沿（只带身份 + 时刻） | ↑ `需/26-dungeon 第 2 节` | `30-CONTRACT/38` 第 5 节 |
| `EVT-DUN-002` | 撤离完成沿（保留事实） | ↑ `需/26-dungeon 第 5 节` | 同上 |
| `EVT-DUN-003` | 地牢死亡沿（死亡事实 + 选择，不带派生保费） | ↑ `需/11-world 第 6.1 节` | 同上 |

## 3. 消费的 EVT-* / 上游依赖

- **`EVT-CHT-002`（HP 跨零沿）**：死亡流程的唯一触发沿（`33:128` 早已登记 `SEQ-EXTRACT` 为订阅方）；**禁止**轮询 HP==0 做沿检测。第一层防死结界由法术侧在归零瞬间拦截，本模块只处理"已确认死亡"。
- **`API-WRL-001/007/009`**：时间真源、绝对截止时刻换算（涨价窗口 2 游戏日 ↑ `需/26-dungeon 第 6.2 节`）、区域难度映射（三层 → `INT-ZONE-DIFFICULTY` 档位）。
- **`API-CHR-006`**：理智/饥饿压力读数（光照理智路、口粮路组合输入）；**`API-CHR-015`**：金币唯一写入口（保费/死亡惩罚转交）。
- **`API-ITEM-005`**：负重读数（重量轨，负重路组合输入）；**`API-ITEM-001/002`**：战利品入包/死亡丢物品转交。
- **`API-CHT-DIE`**：生成种子（`GENERATION` 域）与掉落骰（`LOOT` 域，`INV-01`）；**`API-CHT-005`**：死亡回满 HP（治疗侧，`INV-02`）。
- **`API-INP-005`**：战斗态只读（撤离/存档闸门，不自持）；**`API-CLS-002 GrantXpOnce`**：层首通一次性 XP。
- **`API-SAV-001/004/009`**：进出地牢存档请求、简单三选一之读档、硬核终结标记。
- **`API-ECO-003`**：击杀沿**只读对账**（B10 已在 `SEQ-ATTACK` 调一次，本模块**不建第二条**击杀调用）。
- **只读内容表**：`DT_DunCfg`（保险/生成/房间/撤离点/压力组合行，形状见 `72` 第 3 节）+ `TYP-CREATURE-ROW.Drops`（掉落骰式，`63` 第 2.4 节）+ `63` 第 2.1 节 `BaseValueGold`（逐物基准价值，保险基数）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|---|
| `UAnjiaoDungeonSubsystem : UWorldSubsystem` | **World 级**（实例随 World；唯一性标记面跨地牢连续，宿主进程级缓存由 `MOD-SAV` 管） | `AnjiaoSim`（接口在 `AnjiaoCore`） | `RUN-DUN-INSTANCE`、`RUN-DUN-INSURANCE`、`RUN-UNIQUE-MARKS`（首通/鲸尸）、死亡流程入口 | 001~008 |
| `UAnjiaoDungeonRules : 无状态纯函数集（`AnjiaoCore` 头，`AnjiaoSim` 实现） | **纯数据级**（无 UObject） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态（保费/收益基数/压力组合/撤离判定派生即算即返） | 002/005/008 的求值体 |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1/D-7）。本模块**不提供** Actor。
- 判定：本模块内 `SpawnActor`/`DestroyActor` 调用点 = 0（袭击队已移除、生物 Actor 归表现侧/`MOD-ECO`）。
- 判定：本模块内 `FRand`/`FMath::RandRange` 命中 = 0（掷骰归 `API-CHT-DIE`）；`GoldBalance`/`RUN-CHT-VITALS.CurrentHp`/`RUN-ITEM-*` 赋值点 = 0（转交）；`AcquiredUniqueRowIds` 赋值点 = 0（writer `MOD-ITEM`）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-DUN-INSTANCE`（种子/层序/房间装配/耗尽集/撤离点/入场时刻） | `MOD-DUN`（唯一：`API-DUN-001`/`003`/`004`/`006`） | 本模块 `API-DUN-002`；他模块经 `API-*` 或订阅 `EVT-DUN-*` | **Y**（`SEC-DUN` #21，B13） | `[契约已定]`（规模值 ⛔`OPEN-0008`） |
| `RUN-DUN-INSURANCE`（涨价窗口截止/装备险登记件/件数） | `MOD-DUN`（唯一：`API-DUN-001`/`004`/`005`） | 本模块 `API-DUN-005`/`008` | **Y**（`SEC-DUN` #21，B13） | `[契约已定]`（定价已决 ✅） |
| `RUN-UNIQUE-MARKS`（唯一清单/鲸尸次数/层首通键） | `MOD-DUN`（首通/鲸尸：`API-DUN-007`）／`MOD-ITEM`（唯一清单） | 本模块 `API-DUN-006`/`007`；`MOD-ITEM`/`MOD-ECO`/`MOD-UI` | **Y**（`SEC-UNIQUE` #20，B13） | `[契约已定]`（形状） |
| 稀有度梯度/四路压力当前值/撤离窗口/保费金额/收益基数 | **无人写**（查表 + 各单路读数现算） | 同上 | **N**（`ADR-S-0020` D-1/D-2/D-4：派生量不落盘） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 的自检）：实例/保险面 writer 只有 `MOD-DUN`；唯一性面**一面两 writer 分字段**（唯一清单 `MOD-ITEM`、首通/鲸尸 `MOD-DUN`，D-6）；金币/HP/物品不在本表（转交）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **零新 `JOB-*`** | — | — | — |

- 地牢**无周期节拍**：实例生成是入场事件驱动、四路压力随各权威模块的既有 tick 推进（时间走 `JOB-WORLD-TICK`、压力走 `JOB-PRESSURE-TICK`）、掉落是击杀事件驱动、死亡是 `EVT-CHT-002` 事件驱动。**本模块零新 `JOB-*`、零新 `EXP-*`**（涨价窗口用绝对截止秒，不投到期项——窗口判定在报价时现算，无需到期回调）。
- 进出地牢存档走 `API-SAV-001 RequestSave`（`INT-SAVE` 自动存档②，B7 已交），**不在本模块写盘**。

## 7. 接缝与状态机 / 时序落点

- **时序**：`SEQ-EXTRACT`（`50-SEQ/56-extract-flow.md`）——入场买险→四路压力→撤离保留/死亡三层容错+三选一→保险结算→掉落消费→写盘。
- **架构**：`ARC-OWNERSHIP` D-2/D-5；`ARC-SAVEPIPELINE`（`10-ARCH/15`）`SEC-UNIQUE` #20 + `SEC-DUN` #21；`ARC-TICK`（`10-ARCH/13`）零新任务。
- **口径决策**：`ADR-S-0020`（D-1 实例 World 级 / D-2 四路只组合 / D-3 撤离权威与死亡三层容错 / D-4 保险按实际带出 / D-5 掉落消费唯一源 / D-6 两面三件套 6→7 / D-7 行 ID 与配置表）。
- **下游指针**：金币写入口 → `MOD-CHR`（`API-CHR-015`）；HP 治疗 → `API-CHT-005`；物品入包/丢失 → `MOD-ITEM`（`API-ITEM-001`/`002`）；层首通 XP → `MOD-CLS`（`API-CLS-002`）；存档面 → `MOD-SAV`（B7）；地牢面板 → `MOD-UI`（B14）；生物 Actor/刷新 → `MOD-ECO`（B9）/表现侧。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B13 |
|---|---|---|---|
| 每层房间数/撤离点数量/压力组合阈值（`[初值]`） | `OPEN-0008`（`[待玩测/实装期]`） | `DT_DunCfg.GEN-*`/`ROOM-*`/`EXIT-*`/`PRESS-*` 空列，缺行断言报号 | 不阻塞契约形状（保险/掉落已决可交） |
| 程序生成房间拼装细则 | `[待实装期]`（非缺口） | 只存 `InstanceSeed` + 结构事实，算法实装期定 | 不阻塞（种子复现契约已定） |
| 遭遇开始窗口起点 | `OPEN-0018`（既有号） | 不在本模块定义（战斗侧） | 不阻塞 |
| 区块边长 | `OPEN-0221`（✅已解除〔`ADR-0028`〕，只影响键取值） | 撤离点/房间键形状已定 | 不阻塞 |

> **保险定价（`OPEN-0203`）与掉落概率（`OPEN-0139`/`OPEN-0176`）已决写实**，不再是缺口（需求库第三十一批 `ADR-0030` D-9/D-12）。**袭击编成/后果（`OPEN-0137`/`0138`）随阵营冻结移除**（`ADR-S-0019` D-4），本模块不消费。**本层不代用户裁决、不代需求层立项**（L4）；本批未发现新需求层缺口 ⇒ 零 L4 回流。

## 9. 可运行验收

- **GWT-DUN-M1**（实例种子复现）：Given 同一 `InstanceSeed`，When 实装期算法分别在建实例与读档后复现，Then 层序/房间装配/撤离点逐项相等；全工程实例生成公式 grep = 1 处（`GWT-DUN-01`）。
- **GWT-DUN-M2**（唯一 writer）：Given 全工程，When 扫描 `RUN-DUN-INSTANCE`/`RUN-DUN-INSURANCE` 赋值点，Then 全部命中本模块写入口；`AcquiredUniqueRowIds` 赋值点全部命中 `MOD-ITEM`（本模块 = 0）。
- **GWT-DUN-M3**（零旁路）：Given 本模块实现体，When grep `FRand|GoldBalance 赋值|CurrentHp 赋值|RUN-ITEM-* 赋值|SpawnActor|EVT-ECON-003 订阅`，Then 六处命中均 = 0（掷骰/金币/HP/物品/生成/袭击全转交或移除）。
- **GWT-DUN-M4**（保险单一基数 + 三轨等价）：Given 同一次远征，When 分别走 ①逐帧推进 ②快进 ③存→读档，Then 收益基数（实际带出基准价值）与保费逐项相等；死亡未带出 ⇒ 比例部分 = 0、固定部分不退（`GWT-DUN-05`）。