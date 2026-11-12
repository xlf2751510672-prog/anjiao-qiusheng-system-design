# 时序：启动 → 读档 → 入世界 → 写盘 ｜ `SEQ-BOOT` `SEQ-LOAD` `SEQ-SAVE-WRITE`

<!--HEAD id="SEQ-BOOT" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-SAVE INT-GAME-DAY INV-07 INV-08 INV-01 可运行必需"
  req_src="需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.2 节 第 6.2.4 节 需/40-INTERFACE.md INT-SAVE 节"
  provides="SEQ-BOOT SEQ-LOAD SEQ-SAVE-WRITE" consumes="MOD-SAV MOD-WRL MOD-CHR MOD-CHT MOD-ITEM MOD-UI MOD-BLD MOD-ECO"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 10-ARCH/14-data-pipeline.md 10-ARCH/15-save-pipeline.md 10-ARCH/13-tick-scheduling.md 95-DECISION/51-ADR/ADR-S-0012-content-snapshot.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-11 · B7）。三条时序同住一文件，因为它们**共享同一个一致点定义**：`SEQ-BOOT` 决定"程序能开始跑"，`SEQ-LOAD` 决定"状态从哪来"，`SEQ-SAVE-WRITE` 决定"状态到哪去"——拆成三份就会各写一遍"什么时候算一致"。
> 本文件**不含任何规则与数值**（同 `53-daily-tick` 的纪律）：每步"做什么"由 `10-ARCH/14`（快照与断言）、`10-ARCH/15`（存档管线与 `API-SAV-*`）、`ADR-S-0013`（版本与迁移）决定，本处只锁**谁在什么时候被调用**与**为什么不能换序**。
> ⚠ **待交面已清零**（B13 交 `SEC-UNIQUE` #20／`SEC-DUN` #21）：`SEQ-LOAD` 的 L6 回填按 `10-ARCH/15` 第 2.1 节**已交 21 面**逐面回填，不再有"未交面只登记不断言"的情形（原 B7 列的七个待交面已逐批交清：`SEC-FACILITY` B8 #13／`SEC-FOOD` B8 #14／`SEC-WORLD` B9 #15／`SEC-CLS` B10 #16／`SEC-INP` B10 #17／`SEC-MGC` B11 #18／`SEC-ECON` B12 #19／`SEC-UNIQUE` B13 #20／`SEC-DUN` B13 #21）。**B14/B15 只加字段不新增面**（`SEC-INP` 两锚点字段 7→8、`SEC-CHR-ATTR` 生命骰 8→9），当前构建版本 = **9**。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **`SEQ-BOOT`**：`AnjiaoGame`（装配根，`GameInstance` 创建期）→ 数据管线（`ARC-DATAPIPELINE` D-3，writer = 本层管线）→ `MOD-SAV`（读 `RUN-SAVE-INDEX`，**只列不载**）→ `MOD-UI`（主菜单）。
- **`SEQ-LOAD`**：发起方 = `MOD-UI`（读档菜单）或 **B13** 的死亡流程（B10 改派，`ADR-S-0016` D-3 推论二）；执行方 = `MOD-SAV`（`API-SAV-004` → `API-SAV-008` 迁移 → `SEQ-LOAD` 三段）；回填目标 = 各面 writer 模块（`MOD-WRL`/`MOD-CHR`/`MOD-CHT`/`MOD-ITEM`/`MOD-CLS`/`MOD-INP`/…）。
- **`SEQ-SAVE-WRITE`**：发起方 = `JOB-PHASE-TICK`（昼夜）、`API-SAV-DAILY`（日结算链尾 S8）、`MOD-SAV` 自持实时计时器、`MOD-UI`（手动/退出）、B13（地牢进出）；执行方 = `MOD-SAV` 的 `API-SAV-002 Flush()`（全工程**唯一**写盘点，`10-ARCH/15` D-5 判定）。
- **不在本链**：任何 `JOB-*` 节拍（`ARC-TICK` 四个任务）——启动期不跑节拍，读档完成后才挂上；写盘也不进任何 `JOB-*`（实时计时器**不是** `JOB-*`，是 `10-ARCH/13` 的登记例外）。

## 2. 主路径

### 2.1 `SEQ-BOOT`（进程启动 → 主菜单；**不载入任何进度**）

| # | 调用 | 归属 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **B1** | 创建进程级宿主（`GameInstanceSubsystem` 白名单三件 + `MOD-SAV`） | `AnjiaoGame` | 宿主数 ≤ 白名单，超出即断言 | ↑ `ARC-OWNERSHIP` D-2 |
| **B2** | 载入全部 `DT_*`（七类业务表 + `DT_AssetBinding` + **十三张**技术配置表，清单以 `60-DATA-MODEL/63` 第 30 行为准；B16 补 `DT_SaveCfg`）→ `RUN-CONTENT-SNAPSHOT` 一次成型 | 数据管线 | 快照不可变；此后无第二次加载 | ↑ `ADR-S-0012` D-1/D-2 · `ARC-DATAPIPELINE` D-3 |
| **B3** | 断言①：每张表 RowStruct 字段集 = `63` 第 2 节映射结果（多=幽灵列，少=漏派生） | 数据管线 | 命中 ≠ 0 即失败并报字段名，**不回落默认值** | ↑ `ARC-DATAPIPELINE` D-4 |
| **B4** | 断言②：每行首列行 ID 非空、唯一、改名后不复用 | 数据管线 | 同上 | ↑ 需求层 R3 |
| **B5** | 断言③：`API-*` 所需表行存在；`⛔` 组列缺值 → **报对应 `OPEN-*` 号** | 数据管线 | 报号清单可见（Development 面板），不得静默参与结算 | ↑ `ADR-S-0012` D-1；✅已解除〔`ADR-0028`〕`OPEN-0221` `0222` `0223` `0225` `0226` `0227` `0230` |
| **B6** | 存档面清单自检：`10-ARCH/15` 第 2.1 节每个"已交面"都有载荷节点 + writer + 迁移函数（**新面三件套**） | `MOD-SAV` | 缺一即断言并报面名 | ↑ `ARC-SAVEPIPELINE` D-3 · `ADR-S-0013` D-3 |
| **B7** | 读 `RUN-SETTINGS`（独立文件、独立小版本号，**不在迁移链上**） | `MOD-SAV` | **键位/音量/UI 偏好**就位（`73` 第 2.1 节）；损坏 ⇒ 重建为出厂值并记录（设置不是进度，可重建）。**画质等引擎级项走 `GameUserSettings.ini`、不在本步**（`ADR-S-0023` D-3 归一；原写"键位/画质/音量"是 B7 口径，B16 校正留痕） | ↑ `ARC-SAVEPIPELINE` D-4 · `ADR-S-0021` D-6 |
| **B8** | 读 `RUN-SAVE-INDEX`，**只列槽不载槽**（`API-SAV-005`） | `MOD-SAV` | 主菜单能显示"继续/新游戏"与槽列表；索引损坏 ⇒ 视为无槽，不扫盘重建 | ↑ `ARC-SAVEPIPELINE` D-4 |
| **B9** | 交回主菜单；**不创建 World、不跑节拍、不载入进度** | `MOD-UI` | 到主菜单为止，`RUN-*` 游戏状态面全为空 | ↑ `ARC-OWNERSHIP` D-4 |

- **B2 必须先于 B6**：面清单自检要按字段名比对，而字段名的合法性来自 B3 的映射断言；反过来做等于拿未校验的形状去校验存档。
- **B6~B8 必须在 B9 之前**：主菜单的"继续"按钮可用性依赖槽列表；先出菜单再读索引 = 按钮状态闪烁一次（且会诱使实现者在菜单里补一次读盘）。
- **新游戏不走本链的后半**：新档由 **`SEQ-CHAR-CREATE`（`50-SEQ/52`，B15 已交）** 在 B9 之后构造——`RUN-GAME-CLOCK.SimSeconds = 0`、`BaseSeed` 注入（↑ `ADR-S-0010`）、五步选定与各面经既有写入口注入、末步生成角色 Pawn 并首次写盘（`ADR-S-0022` D-1/D-2）。

### 2.2 `SEQ-LOAD`（玩家选槽 → 入世界；三段固定，`ARC-SAVEPIPELINE` D-9）

| # | 调用 | 归属 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **L1** | `API-SAV-007 CanSaveNow()` 的对偶检查：目标槽 `bTerminated == false`（硬核终结档**拒载**） | `MOD-SAV` | 终结档可列可读 header、拒绝 `API-SAV-004` | ↑ `第 6.2.3 节` · `INT-SAVE` 硬规则② |
| **L2** | 反序列化槽 → 读 `RUN-SAVE-HEADER`；文件损坏 ⇒ 回退 `.bak` 重试一次 | `MOD-SAV` | 得到 `schema_version`；仍失败 ⇒ 拒载 + `EVT-SAV-002`，**不造新档** | ↑ `ADR-S-0006` D-5 · `ADR-S-0013` D-5 |
| **L3** | 版本判定：高于当前构建 ⇒ 拒载（**只进不退**）；相等 ⇒ 跳 L5 | `MOD-SAV` | `TYP-MIGRATE-OUTCOME::VERSION_TOO_NEW` | ↑ `ADR-S-0013` D-2 |
| **L4** | 逐级调 `API-SAV-008 Migrate`（`vN→vN+1`，纯字段操作：不掷骰、不结算、不发 `EVT-*`） | `MOD-SAV` | 升到当前版本；任一级失败 ⇒ Development 断言 / Shipping 拒载 + `.bak` 回退 | ↑ `ADR-S-0013` D-2/D-4 |
| **L5** | 面清单比对：文件里出现清单**未登记**的面 ⇒ 拒载；逐结构 `SchemaVersion` 副本 ≠ header ⇒ 断言报号 | `MOD-SAV` | 反向断言命中 = 0 | ↑ `ARC-SAVEPIPELINE` D-3 · `ADR-S-0013` D-1 |
| **L6** | **建 World**（主世界或地牢，按面里的世界标识；地牢 World 由 `MOD-DUN` 侧建，B13 接实） | `AnjiaoGame` | World 就位后才有宿主可回填 | ↑ `ARC-OWNERSHIP` D-7 |
| **L7** | 按面里的**行 ID** 重建 Actor／Subsystem 内容（`SpawnActor` 仍只出现在各权威 Subsystem 内） | 各面 writer | 行 ID 集合与档内一致；无悬空强引用 | ↑ `ARC-OWNERSHIP` D-3/D-4 · `GWT-OWN-01` |
| **L8** | 回填各面进 `RUN-*`（唯一 writer 各自写自己那份），随后**各模块自行重算派生量**（档、合计、上限、AC、堆叠键、`MaxHp`） | 各面 writer | 派生量字段在档里 grep = 0 | ↑ `ARC-SAVEPIPELINE` D-9 |
| **L9** | 逐字恢复 `RUN-ITEM-INSTANCE.NextInstanceId` 与 `RUN-RNG-STREAMS`（`BaseSeed` + 各域 `DrawsUsed`），**不重算、不重放历史** | `MOD-SAV` | 发号器不复用旧号；随机可续流 | ↑ `ADR-S-0011` D-7 · `ADR-S-0010` D-1 |
| **L10** | 读档后不变式校验：行 ID 不悬空、`CurrentHp` 与三压力在域内、`SimSeconds` 与到期队列绝对时刻自洽 | `MOD-SAV` + 各 writer | 越界 ⇒ **只断言报号，不静默截断、不造默认值** | ✅已解除〔`ADR-0028`〕`OPEN-0227`（上限下调越界无需求层条文） |
| **L11** | 挂上节拍（`ARC-TICK` 四个 `JOB-*` 开始生效），发 `EVT-WRL-001` 之外的**零**广播 | `AnjiaoSim` | 读档不触发日结算（否则读一次档扣一天口粮） | ↑ `SEQ-DAILY-TICK` I-5 |
| **L12** | `MOD-UI` 刷新面板；入世界完成 | `MOD-UI` | 面板读数 = 重算后的派生量 | ↑ `ARC-OWNERSHIP` D-5 |

- **L4 必须先于 L6**：迁移是纯字段操作、不需要 World；先建 World 再迁移 = 迁移期可能触发 L7 的重建，两份对象互相覆盖。
- **L6 必须先于 L7/L8**：`ARC-OWNERSHIP` D-7 的固定链路（先建 World，再按行 ID 重建，最后回填）。
- **L9 必须在 L8 之后**：发号器与随机流水属"面回填"的一部分，但它**不由 writer 重算**——放在 L8 之后是为了让"谁写"清晰：L8 是各 writer 写，L9 是 `MOD-SAV` 逐字恢复。
- **L11 必须在 L10 之后**：校验未过就挂节拍，等于让一个越界状态参与结算（`INV-02` 侧的风险）。

### 2.3 `SEQ-SAVE-WRITE`（存档请求 → 落盘；全工程唯一写盘步序）

| # | 调用 | 归属 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **W1** | `API-SAV-001 RequestSave(Trigger, Key)` 入队（队列在 `MOD-SAV` 进程级宿主内） | 投递方 | 请求带幂等键；同键重复投递 ⇒ 只保留一条 | ↑ `ARC-SAVEPIPELINE` D-5 |
| **W2** | 去重：同刻双触发（拂晓 `PHASE_CHANGE` + `DAILY_ANCHOR`，首版锚点 06:00 = 拂晓）⇒ 键相等 ⇒ 合并为一次写、一次槽轮转 | `MOD-SAV` | 一次拂晓只写一个槽 | ↑ `ADR-S-0008` D-4 · `GWT-SAV-01` |
| **W3** | 闸门：`API-SAV-007 CanSaveNow()`；战斗中 ⇒ 手动拒绝、自动**挂起**（不丢弃） | `MOD-SAV` | 读数来源 = **`API-INP-005`（B10 交、B14 写实完整判据）**；读数缺失 ⇒ 保守拒绝 + Development 断言。✅ **覆盖面完整**（三锚点进入 + 最后锚点后脱战，`ADR-S-0021` D-4；原"首版只覆盖下界"报告项已关闭） | ↑ `INT-SAVE` 硬规则① · `ARC-SAVEPIPELINE` D-7 · `GWT-SAV-11` |
| **W4** | 时机等待：只在**帧边界且没有任何 `SEQ-*` 链在执行中**才继续；链内到达的请求挂起至链尾 | `MOD-SAV` | 链内 `Flush` 调用点 = 0 | ↑ `SEQ-DAILY-TICK` I-7 · `ARC-SAVEPIPELINE` D-5 |
| **W5** | `API-SAV-002 Flush()`：汇总各面（只读快照式取数，**不写任何 `RUN-*`**）→ 写 `RUN-SAVE-HEADER`（`schema_version` = 当前） | `MOD-SAV` | 载荷类型图无 `AActor` 派生类型、无派生量字段名 | ↑ `ARC-OWNERSHIP` D-3 · `GWT-SAV-07` |
| **W6** | 原子落盘：temp → rename；旧文件转该槽 `.bak`（每槽一份）；轮转指针写 `RUN-SAVE-INDEX` | `MOD-SAV` | 写失败 ⇒ 原槽与 `.bak` 均不动 + `EVT-SAV-002` | ↑ `ADR-S-0006` D-5 · `ADR-S-0013` D-5 |
| **W7** | 发 `EVT-SAV-001 OnSlotWritten`（载荷含槽种类与 `SimSeconds`）；`MOD-UI` 据此提示 | `MOD-SAV` | 一次成功写盘恰发一次 | ↑ `ARC-SAVEPIPELINE` 第 3 节 |

- **W5 的汇总只读**：它是 `ARC-SAVEPIPELINE` D-1 的机械面——`MOD-SAV` 里不得出现任何 HP／压力／耐久／金币的赋值点。
- **W6 的索引写在盘写成功之后**：反过来会出现"索引说有槽、盘上没文件"（`GWT-SAV-04` 的第二事实源风险）。

## 3. 失败与回滚路径

| 情形 | 处置 | 是否入档 |
|---|---|---|
| `SEQ-BOOT` 任一步断言失败 | **不进主菜单**：Development 直接崩并报错表/字段名/`OPEN-*` 号；Shipping 显示"数据不完整"并退出。**禁止**跳过断言继续（那等于把 B6 交下的"缺行即报号"变成运行时随机崩） | 不入档（尚无进度） |
| `RUN-SETTINGS` 损坏 | 重建为出厂值 + 记一条日志（设置不是进度，可重建；`ARC-SAVEPIPELINE` D-4） | 独立文件，**不在迁移链上** |
| `RUN-SAVE-INDEX` 损坏 | 视为"无槽"，**不扫盘重建**（扫盘会把 `.bak` 与孤儿临时文件当成槽） | 索引文件重写 |
| `SEQ-LOAD` L2/L3/L5 失败 | 拒载该槽 + `EVT-SAV-002` + `.bak` 回退一次；仍失败 ⇒ 槽标记不可读，**不删除、不覆盖**（`ADR-S-0013` D-5） | 原槽只读保留 |
| `SEQ-LOAD` L4 迁移失败 | Development：断言（崩在迁移里比错进游戏可查）；Shipping：整槽拒载，**禁止**"跳过该面继续读" | 不入档 |
| `SEQ-LOAD` L10 不变式越界 | **只断言报号，不自动截断**（✅已解除〔`ADR-0028`〕`OPEN-0227`：五量同型无需求层条文，本层不代决） | 不入档 |
| `SEQ-SAVE-WRITE` W6 写失败 | 原槽与 `.bak` 均保持可用；请求**留在队列**（下个帧边界重试一次），仍失败 ⇒ 发 `EVT-SAV-002` 并丢弃该请求 | 不入档（一致点仍是上一次成功写盘） |
| 三链执行中进程崩溃 | 不回滚、不重放：进度侧一致点 = 上一次 W6 成功；内容侧一致点 = `RUN-CONTENT-SNAPSHOT`（不落盘，重启即重建） | 存档是唯一一致点 |

## 4. 时序不变量（红线）

- **I-1 · 三链不交叠**：`SEQ-BOOT` 内不得出现 `SEQ-LOAD`／`SEQ-SAVE-WRITE` 的任何一步（启动期无进度可载可存）；`SEQ-LOAD` 内不得调用 `API-SAV-002`（读档不写档）；`SEQ-SAVE-WRITE` 内不得调用 `API-SAV-004`。
- **I-2 · 快照先于一切**：`RUN-CONTENT-SNAPSHOT` 在 B2 成型后**永不重建**（`ADR-S-0012` D-2）；`SEQ-LOAD` 与逐帧／快进读同一份快照。链内出现第二次表加载 = 违例。
- **I-3 · 迁移是纯函数**：L4 内不得出现 `API-CHT-DIE`、任何结算 `API-*`、任何 `EVT-*`（`EVT-SAV-002` 由 `MOD-SAV` 在迁移**返回后**发）；同一旧档升级 N 次结果逐项相同（`ADR-S-0013` D-4）。
- **I-4 · 随机唯一入口**：三链内任何随机只准经 `API-CHT-DIE`。本层**不产生**随机（新档的 `BaseSeed` 由会话创建期注入，不是链内掷出）；简单模式"随机丢 1 件"的抽取归 **B13** 的后果链，**不在本链**（↑ `INV-01`）。
- **I-5 · 一步一权威**：L8 的每个面只由其 writer 模块写（`ARC-OWNERSHIP` D-5）；`MOD-SAV` 只搬运载荷、**零业务写入**（`ARC-SAVEPIPELINE` D-1 的时序形态）。
- **I-6 · 派生量零入档、零回填**：W5 不写派生量、L8 后由各模块现算；档里出现档位／合计／上限字段名 = 违例（`GWT-SAV-07`）。
- **I-7 · 写盘只有一处**：全工程 `API-SAV-002` 调用点 = W5→W6 一处；任何 `SEQ-*`／`JOB-*` 链内出现写盘 = 违例（`SEQ-DAILY-TICK` I-7 的正面实现）。
- **I-8 · 读档不结算**：L11 之前不得跑任何 `JOB-*`；读一次档不得推进 `SimSeconds`、不得扣口粮、不得触发到期队列以外的任何日项。
- **I-9 · 顺序即契约**：调换任一步 = 改本文件 + 出 L8 三份回执 + 更新 `98-CHANGELOG-S`；不得由配置开关或代码顺序决定（同 `SEQ-DAILY-TICK` I-8）。
- **I-10 · 本链不含游戏规则**：链内出现需求层规则（任何扣款比例、"读哪个档"的选择规则、终结档的判定条件）作为常量或分支 ⇒ 违 L1，应下沉到 `10-ARCH/15` 或对应模块契约；本文件只写步序与理由。

## 5. 可运行验收（Given/When/Then）

- **GWT-BOOT-01**：Given 一次干净启动，When 跑到主菜单，Then B1→B9 各执行 1 次、顺序如第 2.1 节，且 `RUN-*` 游戏状态面全为空、World 未创建。
- **GWT-BOOT-02**（缺行报号）：Given 某 `⛔` 组列缺值，When 跑 B5，Then 报出对应 `OPEN-*` 号并断言失败，**不得**以默认参数继续（L3 同 `SEQ-DAILY-TICK` GWT-DAILY-06）。
- **GWT-BOOT-03**（三件套）：Given 某已交面缺迁移函数，When 跑 B6，Then 断言失败并报出面名与版本号（`GWT-SAV-03` 的启动侧）。
- **GWT-LOAD-01**：Given 一个 `schema_version = 1` 的样例槽，When 用当前构建读入，Then L4 逐级升到当前版、L8 回填、L10 校验通过，并能再存回（`ADR-S-0006` D-3 判定）。
- **GWT-LOAD-02**（等价）：Given 存档 → 读档，When 比对行 ID 集合、三压力当前值、`SimSeconds`、`NextInstanceId`、各域 `DrawsUsed`，Then 逐项相等（对齐 `GWT-OWN-04`／`GWT-SAV-08`）。
- **GWT-LOAD-03**（终结档）：Given 一个 `bTerminated == true` 的槽，When 在菜单里选它，Then L1 拒载、槽仍出现在列表里且 header 可读（`GWT-SAV-06`）。
- **GWT-LOAD-04**（读档不结算）：Given 读档完成，When 检查 `JOB-DAILY-TICK` 与到期队列的调用计数，Then 均为 0，`SimSeconds` 与档内相等（I-8）。
- **GWT-WRITE-01**（同刻双触发）：Given 拂晓 06:00 同时到达 `PHASE_CHANGE` 与 `DAILY_ANCHOR`，When 跑 W2，Then 只写一个槽、轮转指针只前进一格（`GWT-SAV-01`）。
- **GWT-WRITE-02**（链内不写盘）：Given `SEQ-DAILY-TICK` 正在 S3，When 一个自动存档请求到达，Then 它挂起至链尾之后的第一个帧边界，S1~S8 内 `API-SAV-002` 调用计数 = 0（I-7）。
- **GWT-WRITE-03**（坏档不静默）：Given 一个被截断的槽文件，When 读档，Then 先回退 `.bak`，仍失败则拒载并发 `EVT-SAV-002`，**不产生任何新档**（`GWT-SAV-10`）。
- **GWT-WRITE-04**（红线扫描）：Given 三链的全部实现体，When 静态扫描 `FRand`/`FMath::RandRange`、`MOD-SAV` 内对 HP／压力／耐久／金币的赋值点、以及 `AnjiaoSim` 内的实时时钟读点，Then 三处命中均 = 0（I-4／I-5／`ARC-SAVEPIPELINE` D-6）。
