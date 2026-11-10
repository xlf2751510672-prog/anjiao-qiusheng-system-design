# 数据模型：枚举全集：时间相位/季/区域难度 + 伤害类型/体型/驱动/稀有度/设施档/施法类型

<!--HEAD id="TYP-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INV-07 INT-DAMAGE-TYPE INT-BODY-SIZE INT-DRIVE INT-RARITY-LADDER INT-TIER INT-HALF-CASTER INT-HUNGER"
  req_src="需/40-INTERFACE.md 需/30-DATA/30-SCHEMA.md"
  provides="TYP-* RUN-*" consumes="MOD-SAV MOD-WRL"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md"
  blocks="OPEN-0221 OPEN-0222"
-->

> 本目录是第三层（代码）与第四层（持久化）的**唯一交接面**。字段命名在此定，代码与存档都不得自造字段。
> 状态：`[设计中]`（2026-11-10 · B2 只填**时间空间子集**，第 2.1 节；其余子集仍 `[未开工]`，逐批补）。
> **取值域纪律**：凡需求层给出取值域的枚举，本文件只写**成员名与 UE 类型**，不重列语义与数值（L1）——语义一律 `↑ INT-*`。
> 本文件的 `blocks` 只卡 `TYP-CHUNK-KEY`（`OPEN-0221`，键形状可用、边长待需求层）与 `TYP-SEASON` 的推进（`OPEN-0222`）；不卡本文件其余成员，也不卡 B2 契约的准入。

## 1. 清单

| 节点 | 类型 | 定义位置 | 持久化 | 上游 | 状态 |
|---|---|---|---|---|---|
| `TYP-DAY-PHASE` | 枚举 | 本文件 第 2.1 节 | **N**（派生） | ↑ `INT-GAME-DAY` | `[契约已定]` |
| `TYP-SEASON` | 枚举 | 本文件 第 2.1 节 | **N**（派生） | ↑ `需/23-ecology 第 1.8 节`（两季制 `[已定]`） | `[设计中]`（推进 ⛔`OPEN-0222`） |
| `TYP-REGION-DIFFICULTY` | 枚举 | 本文件 第 2.1 节 | N | ↑ `INT-ZONE-DIFFICULTY` | `[契约已定]` |
| `TYP-EXPIRY-CATEGORY` | 枚举 | 本文件 第 2.1 节 | **Y**（队列项需要它分派） | ↑ `可运行必需` + `ARC-TICK` 第 3.1 节 | `[契约已定]` |
| `TYP-*` 其余（伤害类型/体型/驱动/稀有度/设施档/施法类型…） | 枚举 | 待填（B3~B13） | — | 各 `INT-*` | `[未开工]` |
| 结构体全集 | `USTRUCT` | `62-structs.md` | 见该文件 | — | 时间空间子集 `[契约已定]` |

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
- 持久化：N（区域划分本身属 `RUN-WORLD-STATE` 的世界面，B7/B16）
- 纪律：需求层已定"敌人不随玩家等级缩放" ⇒ 本枚举**只能**由位置查得，禁止任何"按玩家等级动态升降档"的实现入口

#### TYP-EXPIRY-CATEGORY  `EAnjiaoExpiryCategory`  [契约已定]
- UE 类型：`UENUM(BlueprintType) : uint8`
- 成员 = `ARC-TICK` 第 3.1 节的队列类别：`SPOILAGE`、`COOLDOWN`、`BUFF`、`RESPAWN`、`BILL`（五个，一一对应那张表，**新增类别须同批改 `ARC-TICK`**）
- 谁写：各权威模块投递队列项时填；谁读：`JOB-EXPIRY-TICK`（仅用于分派回调，**不含规则**）
- 持久化：**Y**（队列项要能往返，否则读档后腐坏/冷却全丢 → `RUN-EXPIRY-ENTRY`，见 `62-structs`）
- 上游：↑ `可运行必需`（结构）、各类别的规则语义 ↑ 各 `INT-*`（`INT-SPOILAGE-MODEL` / `INT-SPELL-COOLDOWN` / `INT-SC-TRAILEFFECT` …）

### 2.2 其余子集（待填）
- 待填（B3 属性/压力、B4 伤害类型 13 种、B5 稀有度、B8 驱动与设施档、B11 施法类型…）。每批填时**沿用 第 2.1 节的六列格式**：UE 类型 / 成员 / 上游 `↑` / 谁写谁读 / 是否持久化 / 禁止事项。

## 3. 与需求层 `30-DATA` 的列映射
- 待填（B6：对照 `需/30-DATA/30-SCHEMA.md` 八类表逐列给 RowStruct 字段，落 `63-table-mapping.md`）。
- 本批只声明一条与本目录相关的既有事实：**日历与空间参数表 `DT_GameCalendar` / 空间参数行是本层自有的配置载体**（不是需求层 `30-DATA` 的业务表），其列见 `62-structs` 的 `RUN-*` 与 `63` 的映射节；需求层业务表的列名一律以 `30-SCHEMA` 为准，本层不得改名（需求层 `ADR-0026` 的同一条纪律）。

## 4. 持久化标记（第四层输入）
- 本批结论：**时间面只持久化一个 `int64`**（`RUN-GAME-CLOCK.SimSeconds`，见 `62-structs`）+ 到期队列项的绝对截止时刻；`TYP-DAY-PHASE`/`TYP-SEASON`/`TYP-REGION-DIFFICULTY` 一律**不持久化**。
- 理由：`INV-07` 要求"新增或改名必须带版本号与迁移规则"——派生量越少落盘，将来改日长/改季长时的迁移面越小（`ADR-S-0008` D-5/D-7）。
- 其余 `RUN-*` → 存档字段 + 版本号 + 迁移规则：待填（B7/B16）。
