# 模块卡：法术位/专注/冷却/DC/升环 + 增益位（法术与料理共用） ｜ `MOD-MGC`

<!--HEAD id="MOD-MGC" kind="module" status="契约已定" max_lines="300"
  upstream="INT-SPELL-SLOT INT-SPELL-DC INT-CONCENTRATION INT-SPELL-COOLDOWN INT-HALF-CASTER INT-BUFF-SLOT INT-RING-TIER INT-DISEASE FORM-STACK-01 INV-01 INV-02 INV-07"
  req_src="需/10-CORE/14-magic.md 第 4.1~4.6 节 需/10-CORE/12-character.md 第 3.5.1 节 第 3.5.4 节 需/20-SYSTEM/22-food.md 第 4.1 节 需/20-SYSTEM/24-equip-item.md 第 7.2 节"
  provides="API-MGC-001 API-MGC-002 API-MGC-003 API-MGC-004 API-MGC-005 API-MGC-006 API-MGC-007 API-MGC-008 API-MGC-009 API-MGC-010 API-MGC-011 API-MGC-012 API-MGC-013 API-MGC-014 API-MGC-015 EVT-MGC-001 EVT-MGC-002 EVT-MGC-003 EVT-MGC-004 RUN-SPELL-SLOTS RUN-BUFF-SLOTS SM-CONCENTRATION"
  consumes="MOD-CLS MOD-CHR MOD-CHT MOD-FOOD MOD-ITEM MOD-BLD MOD-INP MOD-WRL MOD-SAV MOD-UI API-CLS-009 API-CHR-007 API-CHR-008 API-CHR-009 API-CHR-012 API-CHT-DIE API-CHT-DAMAGE API-CHT-003 API-CHT-005 API-CHT-006 API-INP-001 API-INP-005 API-FOOD-006 API-ITEM-016 JOB-EXPIRY-TICK EVT-CHT-001 EVT-CHT-002 EVT-CHR-002"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 60-DATA-MODEL/70-structs-magic.md 40-STATE/46-concentration.md 95-DECISION/51-ADR/ADR-S-0017-magic-buff-slots.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0021 OPEN-0030"
-->

> 一句话身份：**全工程唯一的"法术位/专注/冷却/DC/增益位"五问的权威**——别的模块可以决定"这道菜请求什么增益""这件消耗品给什么效果""这座设施要不要法术位激活"，只有本模块决定"法术位怎么扣怎么回、专注怎么互斥、冷却怎么计时、DC 怎么算、增益怎么共存与到期"。
> 状态：`[契约已定]`（2026-11-12 · B11；第三十六批同步三处已决）。✅ **准入范围更新**：原三处条目级接缝均已由需求库第三十一批 `ADR-0030` 裁决——① ✅`OPEN-0241` 专注受击中断**单次 ≥20% MaxHp 即触发、不累计、无窗口**（30%→20%）；② ✅`OPEN-0242` 恢复**串行按环位从低到高＋长休一次性回满全部环位（绕过阈值）**（caller 归 B15 已写实）；③ ✅`OPEN-0243` 记忆法术**随时可换**（非战斗态 ∧ 未维持专注，守卫读 `API-INP-005`/`008`）。~~原"三处 [待系统设计] 接缝"~~ 作废留痕。既有 ⛔`OPEN-0018`（反应触发）/`OPEN-0030`（沉默禁魔）/`OPEN-0021`（表校准）/`OPEN-0008`（行值）。其余全数可交实装。
> 契约正文一律在 `30-CONTRACT/36` 的 MGC 半边（号段 `API-MGC-001~099`／`EVT-MGC-001~099` 由 B11 自声明，L10），本卡只列 ID 与一句话（L1 层内版）。口径依据在 `ADR-S-0017`，字段名在 `70-structs-magic`，枚举在 `61-enums` 第 2.11 节。

## 1. 职责与禁止清单

**负责**（每条挂上游）：
1. **法术位的唯一权威**（存"已用"派生剩余）：消耗 `API-MGC-004`、恢复 `API-MGC-005`/`006`、读数 `API-MGC-003`；每环上限查 `DT_MgcCfg.SLOT-CAP-*` 按等级 + 施法者类别现算（半施法者逐环减半四舍五入、最高 3 环）—— ↑ `INT-SPELL-SLOT`、`INT-HALF-CASTER`。**建造侧不占法术位**（`OPEN-0075` ✅已决）。
2. **专注互斥唯一**（`SM-CONCENTRATION`）：同时仅一个、新专注替换、死亡/到期清空；受击中断**单次 ≥20% MaxHp 即触发、不累计、无窗口**（✅`OPEN-0241` 已决）—— ↑ `INT-CONCENTRATION`。
3. **单法术冷却与施法节奏**：戏法全局 2s／单法术独立 20s／反应类各自 20s 无动作速度；加速只缩冷却、执行窗口恒定 —— ↑ `INT-SPELL-COOLDOWN`。冷却走 `EXP-COOLDOWN`，**零新 `JOB-*`**。
4. **DC 与法术攻击纯函数**：`API-MGC-001`/`002`，熟练转调 `API-CHT-002`、施法属性经 `API-CHR-001`/`002`、类别读 `API-CLS-009` —— ↑ `INT-SPELL-DC`。
5. **增益位结构（法术与料理/消耗品共用）**：三独立来源槽 + 法术增益列表，唯一入料口 `API-MGC-012`，合算外包 `API-CHT-003` —— ↑ `INT-BUFF-SLOT`、`FORM-STACK-01`。
6. **解除类法术入口**：`API-MGC-011`（次级复原/治疗/纯洁光环一次即解；疫病术三次豁免专属）—— ↑ `INT-DISEASE`（疾病态本体归 B8/内容批次）。

**明确不负责**（写在这里是为了让"越界"成为可 grep 的违例）：
| 禁止 | 归谁 | 违例形态 |
|---|---|---|
| 掷骰与伤害结算 | `MOD-CHT`（`API-CHT-DIE`/`API-CHT-DAMAGE`/`API-CHT-006`，`INV-01`/`INV-02`） | 本模块出现 `FMath::Rand`/`FRandomStream` 或任何 HP 加减 |
| 叠加合算（池内取最高/池间相加/比率连乘） | `MOD-CHT`（`API-CHT-003` 全库唯一） | 本模块自己求和/比阈值/实现压制（`GWT-MGC-04`） |
| 三压力闸门与档位、压力值写入 | `MOD-CHR`（`API-CHR-007`/`008`/`009`/`010`） | 本模块自比阈值判"能不能施法/回环位"、自写压力值 |
| 施法者类别/等级/熟练/最高环位的定义 | `MOD-CLS`（`API-CLS-009`/`004`，B10） | 本模块反向被 `MOD-CLS` 依赖、或自算熟练加值（`GWT-MGC-09`） |
| 料理求值与增益请求的产生 | `MOD-FOOD`（`API-FOOD-006`） | 本模块自算"这道菜给什么增益"（只接收 `BuffRowId` 请求） |
| 消耗品使用与增益请求的产生 | `MOD-ITEM`（`API-ITEM-016`） | 本模块自判"这瓶药给什么"（只接收请求） |
| 疾病态本体（布尔+到期时刻） | B8 设施侧/内容批次（`INT-DISEASE` 定义体在建造稿） | 本模块自建第二处疾病定义（`API-MGC-011` 只调解除） |
| 动作锁定与输入门控、战斗态判定 | `MOD-INP`（`API-INP-001`/`005`） | 本模块自持战斗态、自定脱战延迟、自锁输入 |
| 法术内容行（逐法术数值） | 内容表 `DT_Spells`（`63` 第 2.5 节 `TYP-SPELL-ROW`） | 本模块新建业务表或硬编法术数值 |
| 经济定价、UI 呈现、存档落盘 | B12／`MOD-UI`（B14）／`MOD-SAV`（B7） | 本模块出现价格字段、写盘或操作控件 |

## 2. 对外 API 契约清单

| `API-*` / `EVT-*` | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| `API-MGC-001`/`002` | `SpellSaveDC`/`SpellAttackBonus`：DC 与法术攻击修正纯函数 | ↑ `INT-SPELL-DC` | `36` 第 2.1 节 |
| `API-MGC-003` | `GetSpellSlotReadout`：法术位/记忆/类别只读读数（全派生） | ↑ `INT-SPELL-SLOT` `INT-HALF-CASTER` | 同上 |
| `API-MGC-004` | `SpendSlot`：法术位消耗唯一写入口 | ↑ `INT-SPELL-SLOT` | 同上 |
| `API-MGC-005`/`006` | `SettleSlotRecovery`/`RequestSlotRecovery`：恢复完成回调 + 显式请求 | ↑ `INT-SPELL-SLOT` `INT-RING-TIER` | 同上（调度 ✅`OPEN-0242` 已决：串行低→高＋长休全环位） |
| `API-MGC-007` | `SetMemorizedSpells`：记忆法术容量校验＋更换窗口守卫（✅`OPEN-0243` 已决：非战斗 ∧ 未专注随时换） | ↑ `需/14-magic 第 4.1 节` | 同上 |
| `API-MGC-008` | `GetConcentrationReadout`：专注只读读数 | ↑ `INT-CONCENTRATION` | `36` 第 2.2 节 |
| `API-MGC-009`/`010` | `QuoteCast`/`CastSpell`：施法准入报价 + 编排唯一入口 | ↑ `INT-SPELL-COOLDOWN` | 同上 |
| `API-MGC-011` | `DispelDisease`：解除类法术入口 | ↑ `INT-DISEASE` | 同上 |
| `API-MGC-012`/`013` | `ApplyBuff`/`RevokeBuff`：增益唯一入料口 + 撤销 | ↑ `INT-BUFF-SLOT` | `36` 第 2.3 节 |
| `API-MGC-014`/`015` | `GetBuffReadout`/`GetBuffContributions`：增益读数 + 贡献项收集（不求值） | ↑ `FORM-STACK-01` | 同上 |
| `EVT-MGC-001`~`004` | 施放/专注变化/增益变化/恢复完成四条事实沿 | — | `36` 第 4 节 |

## 3. 消费的 `EVT-*` / 上游依赖

- **`API-CLS-009`（B10）**：施法者类别 + 最高环位 + 半施法者取整规则形状；**`MOD-MGC` 调 `MOD-CLS` 是下游消费，`MOD-CLS` 不反向依赖**（`ADR-S-0016` D-8）。
- **`API-CHR-007`（B3）**：施法允许位 + 环位恢复阻断档（唯一压力闸门）；**`API-CHR-008`/`009`**：恢复扣饥饿、施法扣体力；**`API-CHR-012`**：偏高/偏低阶划分。
- **`API-CHT-DIE`/`API-CHT-DAMAGE`/`API-CHT-006`/`API-CHT-005`（B4）**：专注豁免骰、法术伤害、法术攻击骰、治疗（`INV-01`/`INV-02`）。
- **`API-CHT-003`（B4）**：增益贡献项合算（全库唯一）；冷却比率合算亦经它。
- **`API-INP-001`/`005`（B10）**：施法动作锁定、战斗态只读（不自持）。
- **`API-FOOD-006`（B8）/`API-ITEM-016`（B5）**：料理/消耗品增益请求的来源（本模块只接收 `BuffRowId`）。
- **`JOB-EXPIRY-TICK`（B2）**：`EXP-COOLDOWN`/`EXP-RECOVERY`/`EXP-BUFF` 三类的唯一驱动方；本模块**零新 `JOB-*`**。
- **消费的 `EVT-*`（三条）**：`EVT-CHT-001`（受击 → 专注中断判定）、`EVT-CHT-002`（HP 跨零 → 清专注 + 清增益）、`EVT-CHR-002`（长休 → 清增益 + 清专注）。**除此之外不订阅任何事件**。
- **只读内容表**：`DT_Spells`（`TYP-SPELL-ROW`，逐法术内容）+ `DT_MgcCfg`（七组行：`SLOT-CAP-*`/`SLOT-RECOVERY-*`/`CONCENTRATION-*`/`BUFF-*`/`MEMORIZE-*`/`CD-*`/`SPELL-FLAG-*`；形状见 `70` 第 3 节）。
- **谁消费本模块**不在本文件维护（第二事实源）——查 `03-TRACEABILITY.md` 反向映射。

## 4. 内部组成（Subsystem / Service / Component）

| 技术对象（UE 类名建议） | 宿主级别（`ARC-OWNERSHIP` D-1） | 落哪个 Module（`ARC-TOPOLOGY` D-2） | 持有什么 | 负责哪些 `API-*` |
|---|---|---|---|---|
| `UAnjiaoMagicSubsystem : UWorldSubsystem` | **World 级**（单实例，随 World 生死） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | `RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS`（逐角色一份，以角色身份寻址） | 004、005、006、007、009、010、011、012、013 + 四条 `EVT-MGC-*` 唯一发布点 + `SM-CONCENTRATION` |
| `UAnjiaoMagicRules`（无 UObject 的纯函数集） | **纯数据级**（无状态） | `AnjiaoCore` 声明 + `AnjiaoSim` 实现 | 无状态 | 001、002、003、008、014、015（皆可静态单测） |
| （**不设** Actor 级组件） | — | — | — | — |

**装配与边界**：
- 接口声明只在 `AnjiaoCore`、实现只在 `AnjiaoSim`、注入点唯一在装配根 `AnjiaoGame`（`ARC-TOPOLOGY` B-1／D-7）。
- **为什么是 World 级而不是 Actor 级**：法术位/增益是**玩家这一局**的资源账本（逐角色一份、以角色身份寻址），挂到角色 Actor 上会让"换角色/远征切 World 时账本"无处安放；首版单玩家角色，World 级一份即可（同 `MOD-FOOD` 的 World 级理由）。
- **为什么不设 Actor 级组件**：法术宿主是**角色身份 + 行 ID**，不是 Actor 引用（`ARC-OWNERSHIP` D-3）；本模块**不 `SpawnActor`**（法术视觉效果归表现层 B14，`AnjiaoSim` 内零 spawn）。
- **为什么"求值"与"写入"分两个对象**：DC、法术位读数、专注读数、增益读数、贡献项收集全是"表值 + 现算"的纯函数，分开才能不构造 World 就单测（同 B4/B5/B8/B10）；写入侧集中在 Subsystem 才能守住"`RUN-SPELL-SLOTS`/`RUN-BUFF-SLOTS` 的 writer 唯一"。
- **判定（可 grep）**：① 本模块 `SpawnActor|DestroyActor` 命中 = 0；② 随机函数调用点 = 0（`INV-01`）；③ HP 加减点 = 0（`INV-02`）；④ 对 `RUN-CHR-*`/`RUN-CHT-*`/`RUN-CLS-*` 的赋值点 = 0；⑤ "池内取最高/池间相加/比率连乘"实现 = 0（`GWT-MGC-04`）。

## 5. 持有的运行时状态

| `RUN-*` | 谁写 | 谁读 | 是否持久化（→ 第四层） | 状态 |
|---|---|---|---|---|
| `RUN-SPELL-SLOTS`（`SpentSlots` 已用 + `MemorizedSpellRowIds` 记忆 + `ConcentrationSpellRowId` 专注） | `MOD-MGC`（唯一：004/005/007 + `SM-CONCENTRATION`） | `API-MGC-003`/`008`、`MOD-UI`、`MOD-SAV` | **Y** | `[契约已定]` |
| `RUN-BUFF-SLOTS`（`SourceSlots` 三独立槽 + `SpellBuffs` 法术列表） | `MOD-MGC`（唯一：012/013/到期回调） | `API-MGC-014`/`015`、`MOD-UI`、`MOD-SAV` | **Y** | `[契约已定]` |
| 每环上限/剩余、记忆容量、施法者类别、专注态、冷却剩余、增益剩余、贡献项数值 | **无人写**（每次现算：内容表 + `now` + `API-CLS-009` + `API-CHR-*`） | 经 `API-MGC-*` 查询 | **N**（`ADR-S-0017` D-1/D-4；`GWT-MGC-03` grep 项） | `[契约已定]` |

**writer 唯一性**（`ARC-OWNERSHIP` D-5 自检）：上表前两行"谁写"各只有 `MOD-MGC`，第三行无 writer（派生量）。**冷却/恢复/增益到期项不在本模块持字段**——在 `MOD-WRL` 的 `RUN-EXPIRY-QUEUE`（随 `SEC-EXPIRY` 落盘）。
**存档面**：`SEC-MGC`（`10-ARCH/15` 第 2 节清单第 18 面，**一面两节点**，本批新增）；`schema_version` 自 **5** 起，v4 槽经 `Migrate_v4_to_v5` 补空集读回**满法术位、无记忆、无专注、无增益**的角色（**不得**从 `DT_MgcCfg`/`DT_ClassCfg` 反推）。

## 6. 调度（`JOB-*`）

| `JOB-*` | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| **无**（本模块零 `JOB-*`，`ADR-S-0017` D-2） | — | — | — |

- **本模块只向到期队列投三类**：`EXP-COOLDOWN`（单法术/戏法全局冷却）、`EXP-RECOVERY`（法术位恢复完成，**本批新增第八类**）、`EXP-BUFF`（增益时限）。三类都由 `JOB-EXPIRY-TICK`（B2，T2）回调本模块权威入口。
- **冷却"可用"是派生读数**：`now >= EXP-COOLDOWN 项截止` 即冷却好，不另存冷却字段、不开进度节拍。
- **专注/增益到期同理走队列**：专注法术到期经 `EXP-BUFF` 回调清专注；增益到期经 `EXP-BUFF` 回调清槽。
- S2~S8 日结算链**不含本模块步**（法术位恢复非日结算、是显式请求 + 到期回调）；链内**禁止**调任何存档写入口（I-7）。
- 施法动作速度（执行窗口 ↑ `需/14-magic 第 4.6 节`）归 B10 的 `API-INP-001`/`JOB-ACTION-TICK`，本模块只回报"这是一次施法动作"。

## 7. 接缝与状态机 / 时序落点

- **状态机**：`SM-CONCENTRATION`（`40-STATE/46`，本批转正）——专注互斥唯一，派生态（由 `ConcentrationSpellRowId` 派生，零持久化状态位）。**法术位/冷却/增益不是状态机**（剩余/冷却好/增益活跃都是 `f(now, 队列截止, 表值)` 的派生读数）。
- **时序**：施法编排 `API-MGC-010` 是本模块内部步序（起锁 → 扣位 → 扣体力 → 投冷却 → 替换专注 → 转交效果 → 发沿），**不另立 `SEQ-*`**（首版施法不构成跨模块长链）；休息链（B15）经 `EVT-CHR-002` 触发清增益/清专注。`SEQ-BOOT`（`50-SEQ/51`）是本批空列的断言落点。
- **架构**：`ARC-OWNERSHIP` D-1/D-3/D-5/D-7；`ARC-TOPOLOGY` D-2/D-7；`ARC-TICK` D-4/D-5（到期队列）；`ARC-SAVEPIPELINE`（B7 汇总 + B11 的 `SEC-MGC` 面）；`ARC-DATAPIPELINE` D-2（本层只定列与类型，行值归内容批次）。
- **口径决策**：`ADR-S-0017`（D-1~D-8，本批新建）；与 `ADR-S-0008`/`0010`/`0013`/`0016` 同构（真源最少、派生全算、比率千分比定点、缺行即断言）。
- **下游指针**：存档字段与迁移 → `MOD-SAV`（B7，`schema_version = 5`）；`DT_MgcCfg` 七组行落地 → 内容导入批次（⛔`OPEN-0008`/`OPEN-0021`）；**专注阈值/恢复调度/记忆窗口** → ✅已决（`OPEN-0241`/`0242`/`0243`，需求库第三十一批 `ADR-0030` D-1/D-2/D-3，本层只填表或补守卫）；反应类触发 → ⛔`OPEN-0018`；沉默禁魔 → ⛔`OPEN-0030`；增益图标/法术位条/DC 面板 → `MOD-UI`（B14）；施法动作锁定 → B10；疾病态本体 → B8/内容批次。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）

| 需求层缺口 | `OPEN` | 本层占位写法 | 卡住谁 / 是否阻塞 B11 |
|---|---|---|---|
| 专注受击中断「短时间内」窗口时长与单次/累计口径无定义体 | **`OPEN-0241`** ✅已决（需求库第三十一批 `ADR-0030` D-1：**单次 ≥20% MaxHp 即触发、不累计、无窗口**，30%→20%） | `SM-CONCENTRATION` 守卫按 20% 写实（`40-STATE/46` 已同步）；`CONCENTRATION-*` 窗口组不再需要（~~原"只交单次 ≥30% 下界、窗口组空列"~~ 作废留痕） | 已解除；互斥/替换/死亡清空照常可交（第三十六批同步） |
| 法术位恢复的并行/顺序、长休"部分环位"数量无定义体 | **`OPEN-0242`** ✅已决（需求库第三十一批 `ADR-0030` D-2：**串行按环位从低到高＋长休一次性回满全部环位（绕过阈值）**） | `API-MGC-006` 串行调度闸门＋`API-MGC-005` 长休批量入口（caller 归 B15 已写实，`50-SEQ/57`）；~~原"只交单次显式请求事务、长休批量不实现"~~ 作废留痕 | 已解除（第三十六批同步） |
| 记忆法术选取/更换窗口无定义体 | **`OPEN-0243`** ✅已决（需求库第三十一批 `ADR-0030` D-3：**随时可换**——非战斗态 ∧ 未维持专注时容量内自由更换） | `API-MGC-007` 窗口守卫＝非战斗 ∧ 未专注（读 `API-INP-005`/`008`），可接 B14/B15；~~原"只交容量校验、零调用方"~~ 作废留痕 | 已解除（第三十六批同步） |
| 反应类法术触发窗口 | `OPEN-0018`（既有 `[待玩测/实装期]`） | `SPELL-FLAG-*` 标反应类（无动作速度、独立冷却），触发判定不实现 | 不阻塞冷却口径 |
| 沉默术禁魔判定边界 | `OPEN-0030`（既有 `[待玩测/实装期]`） | `QuoteCast` 留禁魔校验位，边界不实现 | 不阻塞施法编排 |
| 法术位数量表校准 / 一切行值 | `OPEN-0021`／`OPEN-0008` | `DT_MgcCfg` 七组行**只定列与行 ID 形状**；缺行即 `SEQ-BOOT` 断言报号 | 不阻塞契约，阻塞**可玩** |

> 本层不代用户裁决、不代需求层立项（L4）。`OPEN-0241`/`0242`/`0243` 三号已由需求库第三十一批 `ADR-0030` D-1/D-2/D-3 裁决（✅），镜像见 `95-DECISION/97-OPEN-S.md`；~~原"三号均 [待系统设计]"~~ 作废留痕（第三十六批同步）。
>
> **B11 复核后"不登记"的项**（取证发现需求层**已定**或属**本层工程自决**，登记即造假缺口）：
> ① **升环机制** —— ↑ `需/14-magic 第 4.6 节` 已取消（`OPEN-0240` 承载 `upcast_note` 空列），本层零升环入口；
> ② **建造侧法术位归属** —— `OPEN-0075` ✅已决（定义归 `14-magic`、建造只引用），本层 `MOD-BLD` 零法术位赋值；
> ③ **戏法全局冷却/单法术冷却/反应类冷却** —— ↑ `第 4.5 节` `[已定]`，本层只引用；
> ④ **法术增益无固定槽数** —— ↑ `INT-BUFF-SLOT`"与法术 buff 可共存"＋ `FORM-STACK-01` 同类取最高自然约束，设槽数是发明规则 ⇒ 工程自决（`ADR-S-0017` D-4 推论一）；
> ⑤ **疾病定义体** —— `OPEN-0233` ✅已解除（`INT-DISEASE` 已立项），本层只交解除入口、不定义疾病态本体。

## 9. 可运行验收

**本卡不重抄 `GWT-MGC-01`~`10`**（唯一落点在 `30-CONTRACT/36` 第 8 节，两处并存即第二事实源，L1 层内版）。本卡只补**模块卡层**的四条装配与归属判据：

- **GWT-MGC-M1**（装配边界）：Given 全工程，When grep ① `AnjiaoSim` 的 `.Build.cs` 依赖列表 ② `MOD-MGC` 内的 `SpawnActor|DestroyActor` ③ `UAnjiaoMagicSubsystem` 的注入点，Then ① 不含 UMG／Slate ② 命中 = 0 ③ 唯一命中装配根 `AnjiaoGame`。
- **GWT-MGC-M2**（World 级理由可测）：Given 一局存档，When 读档 → 再存 → 再读档，Then `SpentSlots`/`MemorizedSpellRowIds`/`ConcentrationSpellRowId`/`SourceSlots`/`SpellBuffs` 逐项不回退、不撞号；法术位剩余由"上限 − 已用"重算后与读档前相等（派生量零入档）。
- **GWT-MGC-M3**（五问分家、增益唯一入料口）：Given 全工程，When grep ① `MOD-MGC` 内对 `RUN-CHR-*`/`RUN-CHT-*`/`RUN-CLS-*` 的赋值点 ② `MOD-FOOD`/`MOD-ITEM`/`MOD-BLD` 内对 `RUN-BUFF-SLOTS`/`RUN-SPELL-SLOTS` 的赋值点 ③ `MOD-CLS` 内对 `MOD-MGC` 的依赖，Then 三处命中均 = 0；料理/消耗品增益只以 `BuffRowId` 转交 `API-MGC-012`。
- **GWT-MGC-M4**（数值 owner 与合算方分家）：Given 一组活跃增益，When 追合算调用栈，Then `API-MGC-015` **只返回贡献项**、合算点只有 `API-CHT-003` 一处；grep `MOD-MGC` 内的"池内取最高/池间相加/比率连乘"实现命中 = 0（同一规则算两遍即违 `FORM-STACK-01`）。