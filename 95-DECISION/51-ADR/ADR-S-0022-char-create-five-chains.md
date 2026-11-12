# ADR-S-0022 · 创建链与五链收口口径：创建五步与初始面注入 / 角色 Pawn 生成权威 / 休息链短休长休与三家清零 caller / 命中链按已决转正 / 生命骰落盘 SEC-CHR-ATTR 8→9 / 五条基础链贯通判据 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0022" kind="adr" status="已接受" max_lines="200"
  upstream="INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-SAVE INT-LEVEL-CAP INT-PROFICIENCY INT-SPELL-SLOT INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-AC INV-01 INV-02 INV-07 可运行必需"
  req_src="需/10-CORE/12-character.md 第 3.1.2d 节 第 3.5.1 节 第 3.5.2 节 需/10-CORE/13-combat.md 第 2.3.7 节 第 2.3.8 节 需/10-CORE/15-class.md 第 5.1 节 第 5.4 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.3 节"
  provides="ADR-S-0022"
  consumes="MOD-CHR MOD-CLS MOD-CHT MOD-ITEM MOD-MGC MOD-SAV MOD-WRL MOD-UI MOD-INP"
  load_with="00-ENTRY 50-SEQ/52-char-create.md 50-SEQ/57-rest-flow.md 50-SEQ/51-boot-load.md 30-CONTRACT/32-attributes.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/36-magic-facility.md 60-DATA-MODEL/62-structs.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0019 OPEN-0251"
-->

**状态**：已接受（用户 2026-11-13 批准 B15 施工清单「照单执行」＝授权按本层推荐推进；本 ADR 只定"创建链与休息链怎么长、五链如何判绿"，**不新增也不改动任何需求层数值**；创建五步/休息口径/暴击五条均为需求层已决，本层只写实） ｜ **日期**：2026-11-13 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

B14 收口后十四模块全数 `[契约已定]`，但需求层「可运行」判据是**五条基础链**（进游戏／建角色／采集／战斗／存档）跑通，其中两处仍是空洞：`SEQ-CHAR-CREATE`（`50-SEQ/52`）**整份空骨架**（`[未开工]`，B10 从 B10 改派 B15），休息链**全库无时序**（`API-CLS-011`／`API-MGC-005` 长休批量入口都标"caller 归 B15"）。开工取证另发现三处必须同批处理的问题：

- **命中链状态漂移**：`API-CHT-006 ResolveAttack` 与 `SEQ-ATTACK` 仍标 `[设计中]`（理由是 `OPEN-0224` 暴击六问未裁），但**需求库第二十七批 `ADR-0028` 第 4 条已裁决**（nat20 自动命中／范围是能力参数／骰数×2 且固定加值不翻／必定暴击仍过命中／nat1 仅失手，「大失误」已作废），`02-CONTRACT-REGISTRY` 亦已登记"解除阻塞、转 `[契约已定]`"。**不处理则战斗链无法判绿**，第二层收口不成立。
- **生命骰无落盘位**：需求层 `13-combat 第 2.3.8 节` 已定「HD 数量 = 等级、短休消耗、长休全部回满」，但全库 `RUN-*` **零 HD 字段** ⇒ 短休消耗后读档会凭空回满。这是**已定规则的落盘缺口**（非规则缺口），须补字段并递增版本。
- **创建期初始面注入无权威步序**：`API-CHR-015` 已写"B15 创建链注入初始 20 金"、`API-CHR-003` 前置写"创建时序（B14）"（**批次指针错写**，实际归 B15）、`API-CLS-005` 已写"创建时选风格"，但谁按什么顺序注入这些面没有定义体。

外部约束（不可选）：`ARC-TOPOLOGY` B-1/B-2（签名只在 `AnjiaoCore`、`AnjiaoSim` 不含 UMG/EnhancedInput）；`ARC-OWNERSHIP` D-5 writer 唯一、D-7 先建 World 再按行 ID 重建；`ADR-S-0013` D-3 字段面变更三件套；`INV-01` 随机唯一入口、`INV-02` 伤害唯一管线；`ADR-S-0016` D-3（Pawn 生成归 B15）；`ADR-S-0021` D-2（UI 意图通路）；引导内容 ⛔`OPEN-0251` 仍 `[待系统设计]`。

## 备选与否决

| 方案 | 否决/采纳理由 |
|---|---|
| A **命中链继续停 `[设计中]`，五链只判四链绿** | ❌ 否。`OPEN-0224` 已裁、注册表已声明解除，正文不改即**状态漂移**（本层最危险的病）；且需求层「可运行」判据明写五链，四链绿不构成第二层收口 |
| B **生命骰不落盘，读档后按等级回满** | ❌ 否。违需求层「短休消耗、长休回满」——短休花掉 2 颗后读档凭空回满 = 可刷 HP；HD 已用数是**玩家动作的事实**，与 `FeatureUses` 同型 |
| C **生命骰另立一面 `SEC-HD`** | ❌ 否。它属角色类存档范围（↑ `需/11-world 第 6.2.1 节`）、writer 同为 `MOD-CHR`，另立一面徒增清单行与版本递增；随 #3 `SEC-CHR-ATTR` 加字段即可（同 B12 `GoldBalance` 手法） |
| D **创建链自己写各面字段** | ❌ 否。违 writer 唯一（`ARC-OWNERSHIP` D-5）：属性经 `API-CHR-003`、金币经 `API-CHR-015`、物品经 `API-ITEM-001`、选定经 `API-CLS-005`/`010`；创建链只定**步序**，不持任何字段 |
| E **休息链自建节拍推进 HP/体力** | ❌ 否。休息恢复走既有 `API-WRL-008` 快进 + `JOB-PRESSURE-TICK` 批量补算（`ADR-S-0009` D-1），自建节拍即第二套结算、破快进等价（`GWT-TICK-04`） |
| F **长休三家全部由休息链直调** | ❌ 否。增益与专注清空**B11 已定为订阅 `EVT-CHR-002` LONG**（`36` `GWT-MGC-10`），改直调即造第二条路径（同 `GWT-ECO-03` 违例）；正解 = 能力次数与环位回满由本链按序**直调**（这两处 B10/B11 明写 caller 归 B15），增益/专注**沿用既有订阅**，本链只负责发沿一次 |
| G **本批把引导流程填实** | ❌ 否。⛔`OPEN-0251` `[待系统设计]`，填值即抢跑（L3）；本批只交主界面/建角色界面通路 |
| H **创建五步 + 休息链一家按序清零 + 命中链按已决转正 + HD 随 #3 落盘 8→9 + 五链判据**（本 ADR 采） | ✅ **采**。步序不持字段、恢复不旁路、状态漂移同批清、事实落盘、五链可机械判绿 |

## 结论（定案）

### D-1 · 创建五步与初始面注入：`SEQ-CHAR-CREATE` 只定步序，各面经既有写入口

- `SEQ-CHAR-CREATE`（`50-SEQ/52`）按需求层 `12-character 第 3.1.2d 节` 五步落步序（**数值一律 ↑、本层不重抄**）：① 属性点购（27 点／六项初始 8／单项上限 17，经 `API-CHR-003`）② 种族（仅人类纯白板，**零字段零加值**）③ 职业（首发战士，`ClassRowId` 经创建写入）④ 技能熟练选 2（经 `API-CLS-010 SetProficiencies`）⑤ 起始装备与资源（经 `API-ITEM-001` 入包、`API-CHR-015` 注入初始金币、三压力与等级经各 writer 初始化）。
- **难度落 header**：`TYP-DIFFICULTY` 创建时选定 → `RUN-SAVE-HEADER.Difficulty`（B7 D-8／B10 已定形状），**属进度面不进设置面**（`ADR-S-0021` D-6）。
- **初始面注入顺序**：先属性（`BaseScores`）→ 再职业/熟练/风格（`MOD-CLS`）→ 再 HP 上限现算与三压力初值（`MOD-CHT`/`MOD-CHR`）→ 再物品与金币（`MOD-ITEM`/`MOD-CHR`）→ 最后 Pawn 生成（D-2）。**理由**：HP 上限式依赖属性与职业，物品重量依赖属性，反过来做会拿到未初始化的分母（同 `SEQ-BOOT` B2 先于 B6 手法）。
- **创建链零字段**：不持任何 `RUN-*`，全部经既有写入口（否决 D）。服务：`INT-ATTR-MOD`/`INT-LEVEL-CAP`/`INT-PROFICIENCY`/`INT-SAVE`、`ARC-OWNERSHIP` D-5。

### D-2 · 角色 Pawn 的 SpawnActor 权威归 B15，逐类型权威表补齐

- **角色 Pawn** 由 `SEQ-CHAR-CREATE` 末步经 `AnjiaoGame` 装配根生成（`ADR-S-0016` D-3 推论二兑现）；`MOD-CHR` 只挂组件、**零 `SpawnActor`**（`20-MODULE/22` 第 4 节原判据不变）。
- 至此**逐类型权威表补齐**：设施 Actor = `MOD-BLD`（B8）／怪物与地牢物件 = `MOD-DUN`（B13）／**角色 Pawn = `SEQ-CHAR-CREATE`（B15）**；全域口径仍是"`AnjiaoSim` 内 grep `SpawnActor` = 0"（`ARC-TOPOLOGY`）。
- **读档路径不重复生成**：`SEQ-LOAD` L7 按行 ID 重建时走同一生成入口（不另写一套），避免"新档一条路、读档另一条路"。服务：`ARC-OWNERSHIP` D-3/D-7、`INV-07`。

### D-3 · 休息链 `SEQ-REST`：短休/长休一家按序清零，恢复走既有快进

- 新建 `SEQ-REST`（`50-SEQ/57`）：**短休**（↑ `需/13-combat 第 2.3.8 节`：恢复半量体力、可消耗 1 颗生命骰回 HP、持续时长 `[初值]`、受击中断）／**长休**（帐篷/睡袋可长休、**直接跨夜快进到次日清晨**、回大量 HP/理智、**全部法术环位绕过阈值**、睡眠期代谢 ×0.5，需求库第三十一批 `ADR-0030` D-2）。
- **恢复一律经 `API-WRL-008` 快进**（`MOD-CHR` 是发起方），体力/饥饿由 `JOB-PRESSURE-TICK` 批量补算（`ADR-S-0009` D-1）⇒ **本链零新 `JOB-*`、零自建结算**（否决 E）；快进与逐帧等价（`GWT-TICK-04`）。
- **长休完成后的清零分工**（否决 F）：① **本链按序直调**两处明写"caller 归 B15"的入口——`API-CLS-011 ResetFeatureUses(LONG)`（能力次数）+ `API-MGC-005` 长休批量（全环位回满、绕阈值）② **增益三槽与专注清空沿用 B11 既有订阅**（`36` `GWT-MGC-10`：长休 `EVT-CHR-002` LONG ⇒ 三槽与法术增益列表全清、专注一并清），本链**不直调、不另建第二条清空路径**，只保证 `EVT-CHR-002` **恰发一次**。随后 `MOD-SAV` 按 `INT-SAVE` 时机存档、`MOD-UI` 刷新。**短休**只调 `API-CLS-011(SHORT)` + 生命骰消耗。
- **生命骰消耗经 `API-CHR-016`**（本批新增，D-5）；**长休专注维持判定**读 `API-MGC-008`（`36` 已留"休息链判专注维持能否长休"）。服务：`INT-SPELL-SLOT`/`INT-HUNGER`/`INT-VIGOR`/`INT-SANITY`、`ADR-S-0009` D-1。

### D-4 · 主界面/建角色/休息界面经意图通路，引导留接缝

- `MOD-UI` 侧新增三条意图（`30-CONTRACT/41` 补 `EVT-UI-006~008`）：`006` 创建意图（新游戏/五步提交 → `SEQ-CHAR-CREATE`）、`007` 休息意图（短休/长休 → `SEQ-REST`）、`008` 加点意图（属性分配 → `API-CHR-003`）。载荷零秒数、零判定结论（`ADR-S-0021` D-2 纪律不变）。
- **UI 仍纯只读**：点购余额、HP 预览、休息可用性一律读权威读数（`API-CHR-*`/`API-CLS-001`/`API-MGC-008`），**UI 不自算点购消耗、不自判能否长休**。
- **引导内容 ⛔`OPEN-0251`**（`[待系统设计]`）：本批只交界面通路与步序，引导流程/提示载体/可跳过性不实现（否决 G）。服务：`可运行必需`、`ADR-S-0003` D-2。

### D-5 · 生命骰落盘：随 #3 SEC-CHR-ATTR 加字段，schema_version 8→9

- **需求层已定**（↑ `需/13-combat 第 2.3.8 节`）：HD 数量 = 等级、短休消耗、长休全部回满、战士 d10 固定 6。**HD 总数派生**（= `API-CLS-001` 的 `Level`，不落盘）；**已用颗数是事实、落盘**：`RUN-CHR-ATTRIBUTES.HitDiceSpent`（`int32`，`62` 第 2.8 节）。
- **唯一写入口 `API-CHR-016 SpendHitDie`／`ResetHitDice`**（`30-CONTRACT/32` 新增）：短休消耗一颗（剩余 = 等级 − 已用，现算）、长休清零；剩余不足 ⇒ 拒绝 + 零副作用。**HD 恢复值 = 固定值 + 体质调整值、不掷骰**（↑ `需/15-class:42` `[已定]`「生命骰不掷骰、一律取固定值」；固定值经 `API-CLS-003 HpFixedPerLevel` 纯查表、体质调整值经 `API-CHR-002`）⇒ 本入口**零随机**（与回气治疗骰不同型，后者经 `API-CHT-DIE`）；**HP 投递经 `API-CHT-005` 治疗侧**（`INV-02`，不经伤害管线）。
- **三件套**（`ADR-S-0013` D-3）：① `10-ARCH/15` #3 行备注补该字段 ② `schema_version` **8→9** ③ `Migrate_v8_to_v9` 补 `HitDiceSpent = 0`（声明零值 = 一颗没用过；**不得**按等级反推已用数）。**不另立一面**（否决 C，同 B12 `GoldBalance` 手法）。服务：`INT-SAVE`、`INV-07`。

### D-6 · 命中链按已决转正：API-CHT-006 与 SEQ-ATTACK 解除，签名一字不动

- `OPEN-0224` 已由需求库第二十七批 `ADR-0028` 第 4 条裁决（五条合成：nat20 自动命中／暴击范围是能力参数／伤害骰数 ×2 且固定加值不翻／必定暴击仍过命中／nat1 仅失手，**「大失误」已作废**）⇒ `API-CHT-006`（`30-CONTRACT/33`）与 `SEQ-ATTACK`（`50-SEQ/54`）**转 `[契约已定]`**，暴击五问从 `DT_CombatCfg.CRIT-*` 行读入（**行值仍 ⛔`OPEN-0008`**，缺行断言报号）。
- **同批兑现 B10 预留的加列**：`TYP-ATTACK-INTENT` 加 `TargetInstanceId`（`int64`）+ `AttackerInstanceId`（`65` 第 2.6 节原写"与该号裁决同批做"）；**只加列、既有成员与调用方不动**。
- **这是"填表/补转交路径"，不是 ⛔ 填值**（同 B14 战斗态手法）；`API-CHT-DIE` 的自然值回传（B4 已预留）自此有消费方。服务：`INT-DIE-ROLL`/`INT-DAMAGE-PIPELINE`/`INT-AC`、`INV-01`/`INV-02`。

### D-7 · 五条基础链贯通判据与第二层收口

- **五链判绿**（每链一条可机械判定的 GWT，落 `50-SEQ/52` 第 5 节）：① **进游戏** = `SEQ-BOOT` B1~B9 + `SEQ-LOAD` L1~L12 全跑通（`GWT-BOOT/LOAD-*` 既有）② **建角色** = `SEQ-CHAR-CREATE` C1~C8 跑通且五步产出与需求层验收一致（`GWT-CREATE-01~06`）③ **采集** = `API-ECO-GATHER` 经 `API-INP-001` 起锁 → 产出经 `API-ITEM-001` 入包（B9/B5/B10 既有契约）④ **战斗** = `SEQ-ATTACK` A1~A8 全链可交（D-6 解除后）⑤ **存档** = `SEQ-SAVE-WRITE` W1~W7 + 战斗闸门完整判据（B14 已交）。
- **第二层收口的含义**：需求层「可运行」目标在系统设计层**有完整技术契约支撑**，≠ 已实装（`[已实现]` 由 Windows 侧回填、`[已验证]` 由用户验收，L7）。**行值仍留空**（⛔`OPEN-0008` 等）⇒ 判据是"契约齐备且可机械校验"，不是"能玩"。
- **收口后转第三层**：B16（第四层派生）/B17（资产替换）/B18（Windows 落地）按 `04-BACKLOG` 既有排期。服务：`可运行必需`、L7。

## 复判触发

1. ⛔`OPEN-0251` 关闭（引导定义体）⇒ 填引导流程与提示载体，`EVT-UI-006` 签名与创建步序不动。
2. ⛔`OPEN-0008`/`OPEN-0016`/`OPEN-0019` 关闭 ⇒ 填 `DT_*` 行值（点购表/起始装备/暴击参数/时长/XP），签名与步序不动。
3. 需求层新增种族或职业（现仅人类/战士）⇒ 创建第 2/3 步加选择面，`SEQ-CHAR-CREATE` 步序骨架不变（只加行 ID 取值域）。
4. 队伍/随从系统立项 ⇒ 角色 Pawn 生成入口按多角色扩展，`MOD-CHR` 逐角色一份的形态已支持（`20-MODULE/22` 第 4 节）。
5. 休息档位新增（午睡/通宵等）⇒ 需求层先补 `TYP-REST-KIND` 取值域，本层不擅自加成员（`61` 第 2.2 节禁止项）。

## 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `50-SEQ/52`（`SEQ-CHAR-CREATE`） | `[未开工]` → `[契约已定]`（五步 + 初始面注入 + Pawn 生成 + 五链判据） | 本批已同步 |
| `50-SEQ/57`（`SEQ-REST`，新建） | 休息时序（短休/长休 + 三家按序清零 + 快进恢复） | 本批新建 |
| `30-CONTRACT/33` + `50-SEQ/54` | `API-CHT-006` 与 `SEQ-ATTACK` 按已决转正（D-6）；`TYP-ATTACK-INTENT` 加两列 | 本批已同步 |
| `30-CONTRACT/32` + `60-DATA-MODEL/62` | 新增 `API-CHR-016`（生命骰唯一写入口）+ `HitDiceSpent` 字段；`API-CHR-003` 批次指针纠正（B14→B15） | 本批已同步 |
| `10-ARCH/15` | #3 `SEC-CHR-ATTR` 加字段三件套（**8→9** + `Migrate_v8_to_v9`） | 本批已同步 |
| `30-CONTRACT/41` + `60-DATA-MODEL/73` | 补 `EVT-UI-006~008`（创建/休息/加点意图）+ 载荷 | 本批已同步 |
| `30-CONTRACT/38`/`36` | `API-CLS-011` 与 `API-MGC-005` 长休 caller 写实（不再"零调用方"） | 本批已同步 |
| `20-MODULE/22`/`32` | `MOD-CHR` 休息与创建期职责写实；`MOD-UI` 补三条意图 | 本批已同步 |
| `50-SEQ/51` | 陈旧表述同步（技术配置表十二张、待交面清零、W3 完整判据） | 本批已同步 |
| `02`/`01`/`04`/`00`/`05`/`97`/`98`/`91`/`03` | 治理面同步（五链判绿、第二层收口、版本 9、回执、脚本重生成） | 本批已同步 |
| 需求层 | **零改动**（创建/休息/暴击均已决，本层只写实）；未发现新缺口 ⇒ 零 L4 回流 | 无 |