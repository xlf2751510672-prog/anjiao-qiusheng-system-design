# 状态机：三大压力状态机 ｜ `SM-HUNGER SM-VIGOR SM-SANITY`

<!--HEAD id="SM-HUNGER SM-VIGOR SM-SANITY" kind="state" status="契约已定" max_lines="150"
  upstream="INT-HUNGER INT-VIGOR INT-SANITY INT-HUNGER-RATE INT-SANITY-POOL INV-05 FORM-STACK-01"
  req_src="需/10-CORE/12-character.md 第 3.5 节"
  provides="SM-HUNGER SM-VIGOR SM-SANITY" consumes="MOD-CHR MOD-WRL"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/32-attributes.md 60-DATA-MODEL/61-enums.md 95-DECISION/51-ADR/ADR-S-0009-pressure-tick.md"
  blocks="OPEN-0223"
-->

> 状态：`[契约已定]`（2026-11-10 · B3）。
> **本组三条是"派生档位机"，不是存储机**（`ADR-S-0009` D-2）：态 = `API-CHR-006` 查 `DT_PressureCfg` 阈值行算出的标签，**任何态都不落盘**；"迁移"的唯一意义是**沿**——它是 `EVT-CHR-001` 的发布点，也是全工程压力闸门的换档时刻。
> 表内**不写任何数字**（L1）：档边界一律以 `PRS-BAND-*` 行 ID 表达，语义 `↑` 需求层；实装时数值只在 `DT_PressureCfg` 出现一处（`ADR-S-0009` D-6）。
> 成员名（态名）在 `60-DATA-MODEL/61-enums.md` 的 `TYP-PRESSURE-BAND` 定死，本文件只定迁移与守卫；改态名 = 同时改两处，属违 L1 层内版。

## 1. 状态集与初态

| SM | 态数 | 态集（`TYP-PRESSURE-BAND` 成员） | 初态（新游戏） | 初态依据 |
|---|---|---|---|---|
| `SM-HUNGER` | 6 | `HUNGER_SATED` / `HUNGER_STABLE` / `HUNGER_LOW` / `HUNGER_VERY_LOW` / `HUNGER_CRITICAL` / `HUNGER_EMPTY` | `HUNGER_SATED` | ↑ `需/12-character 第 3.1.2d 节` 起始状态行（三项满值） |
| `SM-VIGOR` | 2 | `VIGOR_READY` / `VIGOR_EXHAUSTED` | `VIGOR_READY` | 同上。**需求层只给体力一个分档边界（归零）**——恢复倍率、劣势、建造阻断全部是 `API-CHR-007` 的效果位或别的压力机的态，**不在本机增设态** |
| `SM-SANITY` | 5 | `SANITY_STABLE` / `SANITY_STRAINED` / `SANITY_UNNERVED` / `SANITY_FRAGILE` / `SANITY_BROKEN` | `SANITY_STABLE` | 同上；四档阈值行 `PRS-BAND-SANITY-*` 语义 ↑ `需/12-character 第 3.5.3 节` |

- **完备且互斥**：三机的态集各自覆盖整个值域 `[0, 上限]`，任一时刻恰属一态（同 `TYP-DAY-PHASE` 的纪律）；边界归属写在 `DT_PressureCfg` 行里（区间开闭由 `Kind` 列表达），**不在本文件复述**。
- **无第三态、无 `UNKNOWN`**：查表缺行 = 配置未就绪 → `SEQ-BOOT` 断言失败（`GWT-ATTR-08` 同一条手法），**不得**默认最高档或"正常"。

## 2. 迁移表

**通用列口径**：`触发` 只允许三类源——`JOB-PRESSURE-TICK`（周期推进）、`API-CHR-*` 写入口（即时扣减／进食／池项增删）、`API-CHR-DAILY`（日结算）。`守卫` 必须是**可判定谓词**，写成"当前值落入某行"或"某写入口的增量符号"，禁止"玩家感觉饿了"这类不可判定条件（L3）。

### 2.1 SM-HUNGER

| 现态 | 触发 | 守卫 | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 任一态 | `API-CHR-DAILY`（S4） | ↑ `INT-HUNGER-RATE` 的当日额度尚未用完"单日总消耗封顶"行 | 按日代谢扣值 | 按新值重查档 → 发 `EVT-CHR-001` | ↑ `INT-HUNGER` `INT-HUNGER-RATE` |
| 任一态 | `JOB-PRESSURE-TICK` | ↑ `PRS-PERIOD-HUNGER-METABOLISM` 行到期（n 次批量补算，`ADR-S-0009` D-1） | 均摊扣值 | 同上 | ↑ `INT-HUNGER` |
| 任一态 | `API-CHR-008`（`CauseId` = 建造） | ↑ `需/21-building 第 3.3 节` 的额外消耗（数值 owner 在 `MOD-BLD`，B8） | 即时扣值 | 同上 | ↑ `INT-HUNGER` |
| 任一态 | `API-CHR-008`（`CauseId` = 进食） | `Delta > 0`（回复量 ↑ `MOD-FOOD`，**B8**） | 加值并钳在 `[0, 上限]` | 同上（**跨多档只发一次沿**，见第 3 节禁区②） | ↑ `INT-HUNGER` |
| `HUNGER_EMPTY` | `JOB-PRESSURE-TICK` | 处于归零档 **且** 已过 `PRS-PERIOD-HUNGER-HP` 行的下次到期时刻 | **只转投** `API-CHT-DAMAGE`（本机不扣 HP，↑ `INV-02` 唯一管线） | 保持 `HUNGER_EMPTY` | ↑ `INT-HUNGER` `INV-02` |
| `HUNGER_CRITICAL` 及以下 | `JOB-PRESSURE-TICK` | 处档且 `PRS-FLAG-SANITY-DECAY` 行为真 | 向理智的**生理池**投递一条 `SUSTAINED` 贡献项（经 `API-CHR-010`，`SourceId` = 本档行 ID） | 本态不变（改的是理智） | ↑ `INT-SANITY` `FORM-STACK-01` |

### 2.2 SM-VIGOR

| 现态 | 触发 | 守卫 | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 任一态 | `API-CHR-009` | 动作发起（攻击／施法／戏法／挖矿／伐木，逐条 `↑`）或 `PRS-FLAG-OVERLOAD-DRAIN` 行到期 | 即时扣值；**体力不足不阻断动作** | 按新值重查档 | ↑ `INT-VIGOR` |
| `VIGOR_READY` | `JOB-PRESSURE-TICK` | `PRS-PERIOD-VIGOR-REGEN` 行到期 **且** `API-CHR-007` 的恢复倍率位非"全阻" | 定点累加器进位后加值（⛔ 取整口径 `OPEN-0223`） | 同上 | ↑ `INT-VIGOR` |
| 任一态 | `API-CHR-006` 重查 | 值 == 上限 | 无副作用（只停止恢复投递） | 保持 `VIGOR_READY` | ↑ `INT-VIGOR` |
| `VIGOR_EXHAUSTED` | `API-CHR-009` 恢复进位 | 值 > 0 | 撤除"建造阻断位 + 动作强制劣势位"的消费含义（效果位由 `API-CHR-007` 重算，本机不存位） | `VIGOR_READY` | ↑ `INT-VIGOR` `OPEN-0033` ✅ 口径 |

### 2.3 SM-SANITY

| 现态 | 触发 | 守卫 | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 任一态 | `API-CHR-010`（`Mode = INSTANT`） | 受击类贡献项入池即应用并出列表（↑ `需/12-character 第 3.5.3 节` 战斗池） | 按"池内取最高、池间相加"重算净值后扣值 | 按新值重查档 → 发沿 | ↑ `INT-SANITY` `FORM-STACK-01` |
| 任一态 | `API-CHR-010`/`011`（`Mode = SUSTAINED`） | 环境／事件／生理池的某条项新增或撤销 → 列表重算（**不是加减一个固定的数**） | 同上 | 同上 | ↑ `INT-SANITY` `INT-SANITY-POOL` ⛔ |
| 任一态 | `JOB-PRESSURE-TICK` | `PRS-PERIOD-SANITY-DARK` 行到期且黑暗中无光源（条件由 `MOD-ECO` 判定后经 010 投递，本机不判环境） | 环境池 `SUSTAINED` 项照常重算并扣 | 同上 | ↑ `INT-SANITY` |
| 任一态 | `API-CHR-010`（正向项） | 净恢复的**当期已用量**未达 ↑ `INV-05` 封顶行 | 恢复并累加当期用量；已达封顶 → 恢复量为 0、扣除不受限 | 同上 | ↑ `INV-05` |
| 任一态 | `API-CHR-DAILY`（S4） | 跨过日界（`EVT-WRL-001` 之后，同链顺序见 `SEQ-DAILY-TICK`） | 当期日增封顶用量清零 | 本态不变 | ↑ `INV-05` `INT-GAME-DAY` |
| `SANITY_STRAINED` 及以下 | `API-CHR-007` 消费侧 | `PRS-FLAG-SPAWN-ROLL` 行为真 | **只发沿**；刷哪种、概率、数量全归 `MOD-ECO`（B9/B13，需求层 `[待定]`） | 本态不变 | ↑ `INT-SANITY` |

## 3. 禁区（不允许的迁移及理由）

1. **禁止任何迁移把"态"写进存储**——态是派生标签；`RUN-CHR-PRESSURES` 出现 `Band`/`State`/`Effects` 字段即违 `ADR-S-0009` D-2（`GWT-ATTR-09` 的 grep 项之一）。
2. **禁止逐级爬行**：一次写入口（进食、日结算快进补算）可使值跨过多档。沿检测的定义是**首末档比较**（`前档 != 现档` → 发一条 `EVT-CHR-001`），中间档不发事件。违例后果＝睡一觉产生十条理智事件、UI 连播提示（同 `30-CONTRACT/32` 第 3 节发布纪律③）。
3. **禁止在无守卫处迁移**：守卫写不出来的迁移 = 需求层未定 → 转 `⛔OPEN`，不得在本表留空让实装猜（L3）。本组现有一条这样的接缝：**体力恢复的取整口径**（`OPEN-0223`）——它不改变迁移的拓扑，只改变进位时机，故本表照写、口径走 `DT_PressureCfg.RoundingMode` 列。
4. **禁止 `SM-HUNGER` 直接改理智、`SM-SANITY` 直接改 HP**：跨压力与跨系统的后果一律经"贡献项入口"或"伤害管线"（↑ `INV-02`），否则 3.5.4 交互总览的连线会在代码里变成第二套规则。
5. **禁止把"体力 = 0 能不能开工"写成本机的动作**：本机的动作只有"发沿 + 重算效果位"；阻断判定归 `MOD-BLD` 读 `API-CHR-007`（一周期一处结算，`SEQ-DAILY-TICK` I-9）。
6. **禁止用帧或实时秒驱动任何迁移**（`ADR-S-0009` D-1 备选 A 的否决理由）：只有 `JOB-PRESSURE-TICK` 与 `API-CHR-*` 三个源能触发。

## 4. 存档面

- 本机**零持久化字段**（态不落盘）。读档后首个 `JOB-PRESSURE-TICK` 之前，任何消费方查 `API-CHR-006` 得到的档即为正确档——这是 D-2 换来的"读档即自洽"。
- 支撑本机迁移的存储全在 `60-DATA-MODEL/62-structs.md`：`RUN-CHR-PRESSURES`（三压力当前值、定点余数、理智池贡献项集合、各周期 `NextDueSimSeconds`、当期日增封顶已用量与所属日序）。
- 各周期 next-due 是**绝对模拟秒**（↑ `INT-SAVE`、`INV-07`）：读档后按 `SimSeconds` 自然补算（n 可能很大），**不需要**"重算剩余时间"字段，也不产生迁移规则。
- ⛔ 未定：理智池各池贡献值与日增封顶的具体数值（`INT-SANITY-POOL` `[待立项]`）→ 本组只定迁移与容器，值走 `DT_PressureCfg` 且逐行标 `⛔`，不准入实装。
