# 时序：角色创建五步（含起始装备）+ 五条基础链贯通判据 ｜ `SEQ-CHAR-CREATE`

<!--HEAD id="SEQ-CHAR-CREATE" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-LEVEL-CAP INT-PROFICIENCY INT-SAVE INV-01 INV-02 INV-07 可运行必需"
  req_src="需/10-CORE/12-character.md 第 3.1.2d 节 需/10-CORE/15-class.md 第 5.1 节 第 5.4 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.3 节"
  provides="SEQ-CHAR-CREATE" consumes="MOD-CHR MOD-CLS MOD-CHT MOD-ITEM MOD-SAV MOD-WRL MOD-UI API-CHR-003 API-CHR-015 API-CLS-005 API-CLS-010 API-ITEM-001 API-CHT-005"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/32-attributes.md 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/34-container-item.md 30-CONTRACT/41-ui-intent.md 50-SEQ/51-boot-load.md 50-SEQ/57-rest-flow.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0022-char-create-five-chains.md"
  blocks="OPEN-0008 OPEN-0251"
-->

> 状态：`[契约已定]`（2026-11-13 · B15）。本时序是**新档角色创建的唯一权威步序**：属性点购 → 种族 → 职业 → 技能熟练 → 起始装备与资源 → 初始面注入 → 难度落 header → 角色 Pawn 生成。口径在 `ADR-S-0022`，各步"做什么"由 `30-CONTRACT/32`（`API-CHR-*`）、`38`（`API-CLS-*`）、`34`（`API-ITEM-*`）决定。
> 本文件**不含任何规则与数值**：点购预算/消耗表/起始装备清单/初始金币/起始三压力一律 ↑ `需/12-character 第 3.1.2d 节`（`[已定]`、部分 `[初值]`），本处只锁**谁在什么时候被调用**与**为什么不能换序**（同 `51`/`54` 的分工）。
> ⚠ **本链零字段、零随机、零 HP 直写**：不持任何 `RUN-*`（各面经既有写入口，`ARC-OWNERSHIP` D-5）；不掷骰（创建期无随机项，`BaseSeed` 由会话创建期注入、不在链内掷，`INV-01`）；HP 初值经 `API-CHT-005`（`INV-02`）。
> ⚠ **引导内容不在本链**：⛔`OPEN-0251`（`[待系统设计]`）⇒ 本链只交步序与界面通路，引导流程/提示载体/可跳过性不实现（`ADR-S-0022` D-4）。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **发起**：玩家在主菜单点"新游戏" → `MOD-UI` 发 `EVT-UI-006 OnCreateIntent`（`30-CONTRACT/41`，B15 新增）→ `AnjiaoGame` 装配根启动本链。
- **主导**：`AnjiaoGame`（装配根，只做步序编排与 Pawn 生成，**不写业务规则**，`ARC-TOPOLOGY` B-4）。
- **各面 writer**：`MOD-CHR`（`API-CHR-003` 属性、`API-CHR-015` 金币、三压力初值）· `MOD-CLS`（`ClassRowId`、`API-CLS-010` 熟练、`API-CLS-005` 战斗风格）· `MOD-CHT`（`API-CHT-005` HP 初值）· `MOD-ITEM`（`API-ITEM-001` 起始装备入包）· `MOD-SAV`（`RUN-SAVE-HEADER` 难度与初始槽）· `MOD-WRL`（`RUN-GAME-CLOCK.SimSeconds = 0`）。
- **只读参与**：`API-CLS-001`（等级/上限）、`API-CLS-003`（每级固定 HP 值）、`API-CHR-002`（调整值）、`API-CHR-005`（负重上限）、`API-CHT-001`（AC 现算）。
- **不在本链**：① 读档（`SEQ-LOAD`，`50-SEQ/51`——新档不走读档后半）② 休息（`SEQ-REST`，`50-SEQ/57`）③ 升级加点（`MOD-CLS` 成长节点，B10 已交）④ 引导流程（⛔`OPEN-0251`）⑤ 队伍/随从（归后续批次）。

## 2. 主路径（编号步骤，每步标注调用与归属）

| # | 调用 | 归属模块 | 产出/断言 | 上游 |
|---|---|---|---|---|
| **C1** | 玩家点"新游戏" → `EVT-UI-006 OnCreateIntent` → 建空 World（`SimSeconds = 0`、`BaseSeed` 注入） | `MOD-UI` → `AnjiaoGame` → `MOD-WRL` | World 就位、时钟归零；**不载入任何既有槽**（新档与读档互斥） | ↑ `INT-SAVE` · `ADR-S-0010`（种子注入） |
| **C2** | **第 1 步 · 属性点购**：六项经 `API-CHR-003 SetBaseAbilityScore` 逐项写入 | `MOD-CHR` | 点购预算/初始值/单项上限/累计消耗表一律 ↑ 需求层；**超预算或越界 ⇒ 拒绝 + 零写入**（UI 只读余额预览，不自算消耗） | ↑ `需/12-character 第 3.1.2d 节 第 1 步`（`[初值]`） |
| **C3** | **第 2 步 · 种族**：仅人类纯白板 | — | **零字段、零属性加值、零特性注入**（↑ 需求层「玩家仅人类，纯白板」）⇒ 本步是**显式空步**，不得为它建 `RaceRowId` 字段 | ↑ `需/12-character 第 3.1.2d 节 第 2 步` · `需/11-world 第 0.2 节` |
| **C4** | **第 3 步 · 职业**：写 `ClassRowId`（首发战士）+ 自动获得熟练豁免/护甲/武器熟练 | `MOD-CLS` | 职业选定**终身不可改**（同 `API-CLS-005` 三条一次性入口口径）；熟练集经 `API-CLS-010` 写入 | ↑ `需/15-class 第 5.1 节` · `需/12-character 第 3.1.2d 节 第 3 步` |
| **C5** | **第 4 步 · 技能熟练选 2** + **Lv1 战斗风格三选一**：`API-CLS-010 SetProficiencies` + `API-CLS-005 SelectFightingStyle` | `MOD-CLS` | 选项集与项数 ↑ 需求层；风格选定即经 `API-CLS-007` 出贡献项 → `API-CHT-004`/`API-CHT-003` 注入（**本链不自实现叠加**） | ↑ `需/12-character 第 3.1.2d 节 第 4 步` · `需/15-class 第 5.4 节` |
| **C6** | **第 5 步 · 起始装备与资源**：`API-ITEM-001 AcquireItem` 逐件入包 + `API-CHR-015 ApplyGoldDelta`（初始金币，`CauseId` = 创建注入行） | `MOD-ITEM` / `MOD-CHR` | 装备清单/件数/初始金币一律 ↑ 需求层；**金币唯一写入口**（`MOD-ITEM`/装配根零金币字段）；入包即经 `MOD-ITEM` 发号器取实例号 | ↑ `需/12-character 第 3.1.2d 节 第 5 步` · `ADR-S-0018` D-6 |
| **C7** | **初始状态与派生量**：三压力初值经 `MOD-CHR` 写入口 + HP 初值经 `API-CHT-005`（治疗侧）+ 等级 1/经验 0（`RUN-CLS-PROGRESSION` 声明初值）+ `HitDiceSpent = 0` | `MOD-CHR` / `MOD-CHT` / `MOD-CLS` | 起始三压力与等级 ↑ 需求层；**HP 上限现算**（`API-CHT-005`，依赖 C2 属性 + C4 职业）、**AC 现算**（`API-CHT-001`，依赖皮甲与敏捷）⇒ 二者**不落盘** | ↑ `需/12-character 第 3.1.2d 节`（可实装验收）· `ADR-S-0010` D-3 |
| **C8** | **难度落 header + 角色 Pawn 生成 + 首次写盘**：`TYP-DIFFICULTY` 写 `RUN-SAVE-HEADER.Difficulty` → 生成角色 Pawn（挂 `MOD-CHR`/`MOD-CLS` 组件）→ `API-SAV-001 RequestSave` | `MOD-SAV` / `AnjiaoGame` | 难度**属进度面**（不进 `RUN-SETTINGS`，B7 D-8）；**Pawn 生成权威在本链**（`ADR-S-0016` D-3／`ADR-S-0022` D-2）；写盘由 `SEQ-SAVE-WRITE` 在链尾 flush | ↑ `需/11-world 第 6.1/6.2.3 节` · `INT-SAVE` |

**顺序为何不可调换**（每条都是"反了会怎样"）：

- **C1 先于一切**：无 World 则各面 writer 无宿主可写（`ARC-OWNERSHIP` D-7）；`SimSeconds` 未归零则初始到期时刻算错。
- **C2 先于 C4/C7**：HP 上限式与负重上限都依赖属性；先写职业再补属性 = 拿未初始化的分母算上限（同 `SEQ-BOOT` B2 先于 B6）。
- **C4 先于 C5**：技能可选集与战斗风格可选集都由职业决定；先选风格再定职业 = 可能选到不属于本职业的行。
- **C5 先于 C6**：护甲/武器熟练影响穿戴前置判定（`API-ITEM-006`）；先入包再补熟练会让前置标记位闪一次。
- **C6 先于 C7**：AC 现算需要皮甲已在装备面（`API-CHR-013` 出来源）；先算 AC 再入包 = 首帧 AC 偏低。
- **C7 先于 C8**：Pawn 生成时组件要挂已初始化的面；先生成再回填 = 组件读到空 `BaseScores`（`API-CHR-002` 断言）。
- **C8 的写盘在链尾**：链内禁止 `Flush`（`SEQ-DAILY-TICK` I-7／`ARC-SAVEPIPELINE` D-5）；创建中途崩溃 ⇒ 无新档（一致点仍是上一次成功写盘）。

## 3. 失败与回滚路径

| 情形 | 处置 | 是否入档 |
|---|---|---|
| C2 点购超预算/单项越界 | `API-CHR-003` 拒绝 + 零写入；UI 停在点购步（**不静默钳到上限**，那会替玩家改分配） | 不入档 |
| C4/C5 选定行不属可选集/已选 | 返回 `false` + Development 断言（`API-CLS-005`/`010` 失败语义），**不静默改选** | 不入档 |
| C6 起始装备行缺失（`DT_Items` 缺行） | `SEQ-BOOT` B5 已在启动期断言报号（⛔`OPEN-0008`）；链内再遇 ⇒ 断言，**禁止**回退"少给一件" | 不入档 |
| C6 初始资源注入失败 | `API-CHR-015` 断言（创建注入是加值、不存在余额不足）；**不得**由装配根直写 `GoldBalance` | 不入档 |
| C7 HP/AC 现算缺表行（`HP-TERM-*`/`CRIT-*` 等） | 断言并报对应 `OPEN-*` 号（`OPEN-0008` 等），**不猜默认值**（L3） | 不入档 |
| C8 Pawn 生成失败 | 整链终止、**不产生半成品档**；已注入的面随 World 丢弃（新档尚无一致点） | 不入档 |
| 创建中途进程崩溃 | 不回滚、不重放：新档在 C8 写盘成功前**不存在**；玩家重新走创建链 | 存档是唯一一致点 |

## 4. 时序不变量（红线）

- **I-C1 · 本链零字段**：不建任何 `RUN-*`、不持任何状态；各面一律经既有写入口（`API-CHR-003`/`015`、`API-CLS-005`/`010`、`API-ITEM-001`、`API-CHT-005`）。链内出现对 `RUN-*` 的直接赋值 = 违 `ARC-OWNERSHIP` D-5。
- **I-C2 · 零随机**：创建期无随机项；`BaseSeed` 由会话创建期**注入**、不在链内掷（`INV-01`／`SEQ-BOOT` I-4 同口径）。链内 grep `API-CHT-DIE|FRand` = 0。
- **I-C3 · 零 HP 直写**：HP 初值经 `API-CHT-005` 治疗侧（`INV-02`）；链内对 `CurrentHp` 的赋值点 = 0。
- **I-C4 · 派生量零入档**：HP 上限/AC/负重上限/熟练加值/HD 总数**全现算**（`GWT-SAV-07`）；只有 `BaseScores`/`ClassRowId`/选择行/`HitDiceSpent`/金币等**事实**落盘。
- **I-C5 · 难度属进度面**：`Difficulty` 只写 `RUN-SAVE-HEADER`，**不进 `RUN-SETTINGS`**（B7 D-8／`ADR-S-0021` D-6）。
- **I-C6 · 种族零字段**：仅人类纯白板 ⇒ 不建 `RaceRowId`/种族特性表/种族加值注入（需求层新增种族时才动，`ADR-S-0022` 复判触发 3）。
- **I-C7 · Pawn 生成权威唯一**：角色 Pawn 只由本链 C8 生成（读档路径 `SEQ-LOAD` L7 走**同一入口**，不另写一套）；`MOD-CHR` 内 `SpawnActor` = 0；`AnjiaoSim` 内 `SpawnActor` = 0（全域口径）。
- **I-C8 · 链内不写盘**：`API-SAV-002` 调用点 = 0（写盘由 `SEQ-SAVE-WRITE` 在链尾执行，`ARC-SAVEPIPELINE` D-5）。
- **I-C9 · 顺序即契约**：调换 C1~C8 = 改本文件 + 出 L8 三份回执 + 更新 `98-CHANGELOG-S`（同 `54` I-A6）。
- **I-C10 · 本链不含游戏规则**：链内出现点购消耗值/起始件数/初始金币/起始三压力作为常量或分支 ⇒ 违 L1，应 ↑ 需求层或下沉到对应 `DT_*` 行。

## 5. 可运行验收（Given/When/Then）

### 5.1 创建链判据

- **GWT-CREATE-01**（五步产出对齐需求层验收）：Given 一次新开存档，When 走完 C1~C8，Then 角色 HP/AC/背包物品/金币与 ↑ `需/12-character 第 3.1.2d 节`「可实装验收」逐项一致，且可立即进入世界（该行是本判据的唯一数值来源，本层不重抄）。
- **GWT-CREATE-02**（零字段零随机零 HP 直写）：Given 本链实现，When grep ① 对 `RUN-*` 的直接赋值点 ② `API-CHT-DIE|FRand` ③ 对 `CurrentHp` 的赋值点，Then 三者命中均 = 0（I-C1/C2/C3）。
- **GWT-CREATE-03**（点购越界拒绝）：Given 一次超预算或单项越界的点购提交，When 调 `API-CHR-003`，Then 拒绝 + `BaseScores` 零变化，UI 停在点购步（**不静默钳值**）。
- **GWT-CREATE-04**（派生量零入档 + 难度归属）：Given 创建完成后的首个槽，When 检查载荷，Then 不含 HP 上限/AC/负重上限/熟练加值/HD 总数字段；`Difficulty` 在 header、**不在 `RUN-SETTINGS`**（I-C4/C5）。
- **GWT-CREATE-05**（Pawn 生成单入口 + 读档同路）：Given 全工程，When grep 角色 Pawn 的 `SpawnActor` 调用点，Then 只有一处（本链 C8 的生成入口）；Given 一次读档，When 追 `SEQ-LOAD` L7，Then 走**同一入口**、不另写一套（I-C7）。
- **GWT-CREATE-06**（创建幂等与崩溃安全）：Given 创建中途崩溃（C8 写盘前），When 重启，Then **不存在半成品新档**、槽列表不变；Given 同一创建输入两次，Then 两次产出的事实字段逐项相等（零随机，I-C2）。

### 5.2 五条基础链贯通判据（第二层收口，`ADR-S-0022` D-7）

> **判绿的含义**：需求层「可运行」目标在系统设计层**有完整技术契约支撑**，≠ 已实装（`[已实现]` 由 Windows 侧回填、`[已验证]` 由用户验收，L7）。**行值仍留空**（⛔`OPEN-0008` 等）⇒ 判据是"契约齐备且可机械校验"，不是"能玩"。

| 链 | 判绿条件（可机械判定） | 落点 |
|---|---|---|
| **① 进游戏** | `SEQ-BOOT` B1~B9 + `SEQ-LOAD` L1~L12 全步有契约与断言，`GWT-BOOT-01~03`/`GWT-LOAD-01~04` 齐备 | `50-SEQ/51`（B7） |
| **② 建角色** | `SEQ-CHAR-CREATE` C1~C8 全步有写入口与失败语义，`GWT-CREATE-01~06` 齐备 | 本文件（B15） |
| **③ 采集** | `API-ECO-GATHER` 经 `API-INP-001` 起锁 → 产出经 `API-ITEM-001` 入包，三段签名齐备且 writer 唯一 | `30-CONTRACT/37`（B9）+ `40`（B10）+ `34`（B5） |
| **④ 战斗** | `SEQ-ATTACK` A1~A8 全链 `[契约已定]`（`API-CHT-006` 按 `OPEN-0224` 已决转正，`ADR-S-0022` D-6），`GWT-ATTACK-01~08` 齐备 | `50-SEQ/54`（B10/B15） |
| **⑤ 存档** | `SEQ-SAVE-WRITE` W1~W7 + 战斗闸门**完整判据**（`API-INP-005` 三锚点 + 脱战，B14），`GWT-SAV-01~11` 齐备 | `50-SEQ/51`（B7）+ `10-ARCH/15`（B14） |

- **GWT-FIVE-CHAINS-01**（五链齐备）：Given 本层全部文件，When 逐链核对上表"判绿条件"，Then 五条**全部满足**；任一条不满足即第二层未收口，**不得**声称可交第三层实装。
- **GWT-FIVE-CHAINS-02**（无悬空 caller）：Given 全库标"caller 归 B15"的入口（`API-CLS-011`／`API-MGC-005` 长休批量／`API-CHR-015` 创建注入／`API-CLS-005` 创建选风格），When grep 其调用方清单，Then **均已写实**、不再有"零调用方"悬空项（引导 ⛔`OPEN-0251` 除外，它是需求层缺口不是本层分工）。