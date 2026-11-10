# 数据模型：枚举全集：时间相位/季/区域难度 + 伤害类型/体型/驱动/稀有度/设施档/施法类型

<!--HEAD id="TYP-*" kind="model" status="设计中" max_lines="300"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-SAVE INV-07 INT-DAMAGE-TYPE INT-BODY-SIZE INT-DRIVE INT-RARITY-LADDER INT-TIER INT-HALF-CASTER INT-HUNGER INT-ATTR-MOD INT-VIGOR INT-SANITY INT-HUNGER-RATE INT-SANITY-POOL INT-DIE-ROLL INT-DAMAGE-PIPELINE FORM-STACK-01 INT-STAND-STILL"
  req_src="需/40-INTERFACE.md 需/30-DATA/30-SCHEMA.md"
  provides="TYP-* RUN-*" consumes="MOD-SAV MOD-WRL MOD-CHR"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/31-time-space.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md 95-DECISION/51-ADR/ADR-S-0010-dice-damage-pipeline.md 60-DATA-MODEL/65-structs-combat.md"
  blocks="OPEN-0221 OPEN-0222 OPEN-0226 OPEN-0227 OPEN-0228"
-->

> 本目录是第三层（代码）与第四层（持久化）的**唯一交接面**。字段命名在此定，代码与存档都不得自造字段。
> 状态：`[设计中]`（2026-11-10 · B2 填**时间空间子集**＝第 2.1 节；B3 填**属性与三大压力子集**＝第 2.2 节；其余子集仍 `[未开工]`，逐批补）。
> **取值域纪律**：凡需求层给出取值域的枚举，本文件只写**成员名与 UE 类型**，不重列语义与数值（L1）——语义一律 `↑ INT-*`。
> 本文件的 `blocks` 只卡 `TYP-CHUNK-KEY`（`OPEN-0221`，键形状可用、边长待需求层）与 `TYP-SEASON` 的推进（`OPEN-0222`）；不卡本文件其余成员，也不卡 B2 契约的准入。第 2.2 节的 `TYP-SANITY-POOL` 因 `INT-SANITY-POOL` 仍 `[待立项]` 而**只定成员名、值走表**；体力恢复的取整口径（`OPEN-0223`）不进本文件（它是表列取值，不是枚举成员）。

## 1. 清单

| 节点 | 类型 | 定义位置 | 持久化 | 上游 | 状态 |
|---|---|---|---|---|---|
| `TYP-DAY-PHASE` | 枚举 | 本文件 第 2.1 节 | **N**（派生） | ↑ `INT-GAME-DAY` | `[契约已定]` |
| `TYP-SEASON` | 枚举 | 本文件 第 2.1 节 | **N**（派生） | ↑ `需/23-ecology 第 1.8 节`（两季制 `[已定]`） | `[设计中]`（推进 ⛔`OPEN-0222`） |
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
| `TYP-*` 其余（体型/驱动/稀有度/设施档/施法类型…） | 枚举 | 待填（B5/B8/B11/B12） | — | 各 `INT-*` | `[未开工]` |
| 结构体全集 | `USTRUCT` | `62-structs.md` | 见该文件 | — | 时间空间子集 + 属性压力子集 `[契约已定]` |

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
- 成员（13 个，与需求层的 13 类**一一对应、顺序即口径**）：`BLUNT`、`PIERCE`、`SLASH`、`FIRE`、`COLD`、`LIGHTNING`、`ACID`、`POISON`、`FORCE`、`PSYCHIC`、`RADIANT`、`NECROTIC`、`THUNDER`
- 取值域语义：↑ `INT-DAMAGE-TYPE`（定义体 `需/13-combat 第 3.4 节`）；本文件**不写中文名对照**（那是内容表与 `MOD-UI` 的呈现映射，B6/B14）
- 谁写：无（作字段与参数）；谁读：`API-CHT-004`/`API-CHT-DAMAGE`、`MOD-ITEM`（`36a` 逐件标注）、`MOD-ECO`（生物天然抗性）
- 持久化：**Y**（随 `TYP-MITIGATION-ENTRY` 落盘，见 `65-structs-combat` 第 2.4 节）
- 禁止：① 第 14 种类型（新增类型须先回需求层改 `INT-DAMAGE-TYPE`，L3/R6）；② 用 `FName` 或 `FString` 传伤害类型（grep 到即违例，`GWT-CHT-08`）；③ 把"无类型"当成员（`NONE`）——环境类伤害同样必须归一类
- ⚠ **`OPEN-0228` 的落点就在本枚举**：周期性状态扣血（压力归零那类）该归 13 类中的哪一类，需求层没表态；本层**既不加第 14 成员、也不塞 `NONE`**，该调用路径停在 `[设计中]`、缺值即断言报号。若需求层最终裁"它不算伤害"，本枚举不受影响（改的是 `MOD-CHR` 侧入口）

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
- ⚠ `FLAT_REDUCE` 首版**无人注入**（需求层未指派数值 owner ⛔`OPEN-0226`）：成员保留是因为管线有这一步（↑ 第①条），空集是"无来源"的忠实表达，不是实现值（`20-MODULE/23` 第 8 节）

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
- ⚠ **`PRESSURE` 不是伤害类型**：它是"这滴血谁扣的"的解释分类，`TYP-DAMAGE-TYPE` 里对应那一档**需求层还没定** ⛔`OPEN-0228`（周期性状态扣血是否算"伤害"、类型填什么，`需/12-character 第 3.5.1 节` 只写"扣 HP"）。本枚举**不因此新增成员**，`MOD-CHR` → `API-CHT-DAMAGE` 的那条调用路径停在 `[设计中]`，缺值即断言并报号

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

## 3. 与需求层 `30-DATA` 的列映射
- 待填（B6：对照 `需/30-DATA/30-SCHEMA.md` 八类表逐列给 RowStruct 字段，落 `63-table-mapping.md`）。
- 本批只声明一条与本目录相关的既有事实：**日历与空间参数表 `DT_GameCalendar` / 空间参数行是本层自有的配置载体**（不是需求层 `30-DATA` 的业务表），其列见 `62-structs` 的 `RUN-*` 与 `63` 的映射节；需求层业务表的列名一律以 `30-SCHEMA` 为准，本层不得改名（需求层 `ADR-0026` 的同一条纪律）。

## 4. 持久化标记（第四层输入）
- 本批结论：**时间面只持久化一个 `int64`**（`RUN-GAME-CLOCK.SimSeconds`，见 `62-structs`）+ 到期队列项的绝对截止时刻；`TYP-DAY-PHASE`/`TYP-SEASON`/`TYP-REGION-DIFFICULTY` 一律**不持久化**。
- 理由：`INV-07` 要求"新增或改名必须带版本号与迁移规则"——派生量越少落盘，将来改日长/改季长时的迁移面越小（`ADR-S-0008` D-5/D-7）。
- 其余 `RUN-*` → 存档字段 + 版本号 + 迁移规则：待填（B7/B16）。
- **B4 补记（战斗与随机面）**：持久化的枚举只有 `TYP-DAMAGE-TYPE`（作抗性项字段）、`TYP-MITIGATION-KIND`、`TYP-MITIGATION-CHANNEL`（随 `TYP-MITIGATION-ENTRY`）与 `TYP-RNG-DOMAIN`（作 `TMap` 键）；`TYP-ADVANTAGE` / `TYP-ADVANTAGE-SOURCE` / `TYP-DAMAGE-SOURCE-KIND` / `TYP-DAMAGE-RESULT-KIND` / `TYP-HP-CROSS-DIRECTION` 一律**不持久化**——它们是结算链内的瞬时解释量（`ADR-S-0010` D-7）。`TYP-STACK-KIND` 随各 owner 的贡献项落盘，本身不单独成字段。
- **B3 补记（属性与压力面）**：持久化的枚举只有 `TYP-ABILITY`（作键）、`TYP-SANITY-POOL` 与 `TYP-CONTRIBUTION-MODE`（随池贡献项）；`TYP-PRESSURE-BAND` / `TYP-PRESSURE-ID` / `TYP-REST-KIND` **一律不持久化**——同一理由（`ADR-S-0009` D-2）：派生量与查询参数越少落盘，改阈值档位的迁移面越小（`INV-07`）。
