# 存档/读档/版本迁移管线（第四层接口） ｜ `ARC-SAVEPIPELINE` 架构决定

<!--HEAD id="ARC-SAVEPIPELINE" kind="arch" status="契约已定" max_lines="400"
  upstream="INT-SAVE INT-GAME-DAY INT-DIE-ROLL INV-07 INV-08 可运行必需"
  req_src="需/40-INTERFACE.md INT-SAVE 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.1 节 第 6.2.2 节 第 6.2.3 节 第 6.2.4 节"
  provides="API-SAV-001 API-SAV-002 API-SAV-003 API-SAV-004 API-SAV-005 API-SAV-006 API-SAV-007 API-SAV-008 API-SAV-009 API-SAV-010 API-SAV-DAILY EVT-SAV-001 EVT-SAV-002 RUN-SAVE-SLOT RUN-SAVE-HEADER RUN-SAVE-INDEX RUN-SETTINGS TYP-SAVE-SLOT-KIND TYP-SAVE-TRIGGER TYP-MIGRATE-OUTCOME"
  consumes="MOD-SAV MOD-WRL MOD-CHR MOD-CHT MOD-ITEM MOD-UI MOD-CLS MOD-INP API-INP-005"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0006-persistence.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 50-SEQ/51-boot-load.md"
  blocks="OPEN-0066"
-->

> 状态：`[契约已定]`（2026-11-11 · B7）。分工：**载体与格式**（用什么存、原子写、JSON 只作调试导出、SQLite 触发条件）= `ADR-S-0006`；**版本与迁移口径**（几个版本键、逐级纯函数、四类变更是否迁移、失败语义）= `ADR-S-0013`；**本文件 = 现状契约 + `API-SAV-*` 的定义体**，两份 ADR 的表与论证**不重抄**（L1）。
> 号段声明（L10）：**`API-SAV-001~099` ｜ `EVT-SAV-001~099`**，本批已用 001~010 + `API-SAV-DAILY`（具名条）与 EVT 001~002；**本批不预占 `API-SAV-*`／`EVT-SAV-*` 之外的任何号段**，`API-FOOD-*` 的未建组缺口仍归 B8（`02-CONTRACT-REGISTRY` 第一节末登记行）。
> ⚠ **准入范围**：本组**没有整条不准入实装的契约条**；四处接缝按 L7 收窄到"字段宽度／校验口径／语义解释"三类，**签名与槽位模型一律可交实装**——① ✅已解除〔`ADR-0028`〕`OPEN-0227`：`API-SAV-004` 的读档不变式校验遇"上限下调使当前值越界"**只断言报号、不静默截断**（口径与 `API-CHT-005`／`API-CHR-008` 同源）；② ✅已解除〔`ADR-0028`〕`OPEN-0223`：`RegenAccumulators` 的分子宽度未定 ⇒ 该字段照落盘、宽度裁决后只改一列；③ ✅已解除〔`ADR-0028`〕`OPEN-0225`：`MaxHp` 上限式的"力量加成"项 ⇒ 上限不入档（现算），本管线不受影响，只影响 `RUN-CHT-VITALS.CurrentHp` 的越界校验；④ ⛔`OPEN-0066`：若裁"品质并入堆叠"，`RUN-ITEM-INSTANCE.Quantity` 的语义随之变 ⇒ **裁决那批必须同批交迁移函数**（`ADR-S-0011` 复判触发 2 的落地口）。
> 另有**一处跨批接缝，已由 B10 交下来源、B14 写实完整判据**（非需求层缺口，故不立 `OPEN-*`）：`API-SAV-007 CanSaveNow()` 需要的"当前是否战斗中"只读读数 = **`API-INP-005 GetCombatStateReadout()`**（`30-CONTRACT/40`，`TYP-COMBAT-STATE-READOUT.bBlocksSave`）。✅ **覆盖面完整（B14）**：进入/退出判据已按 `INT-COMBAT-STATE`（需求库第二十七批 `ADR-0028` 第 16 条）写实——三锚点进入 + 最后锚点后脱战（值走 `COMBAT-*` 行）；`SEC-INP` 加两锚点字段、`schema_version` 7→8（`ADR-S-0021` D-4）。原"首版只覆盖下界"的验收报告项**已关闭**，本管线闸门形状与失败语义**一字未动**（详见 D-7 与第 7 节）。

## 1. 决定（每条都可判定，并写明服务哪条 `INV-*`／`INT-*`）

### D-1 · 存档载荷 = 一份按"面"分册的 `RUN-SAVE-SLOT`；`MOD-SAV` 只序列化与迁移，不认识任何系统规则

- 一个槽 = 一个 header + 若干**面（section）**；每个面 = 一个 `RUN-*` 纯数据 `USTRUCT` 的值拷贝，**面的唯一 writer = 该面的权威模块**（`ARC-OWNERSHIP` D-5），`MOD-SAV` 只做三件事：收面、写盘、迁移。**禁止** `MOD-SAV` 解释任何一个字段的语义（读一个 `Band` 来算惩罚、改一个 `CurrentHp` 来"修正"都算解释）。
- 服务：`INT-SAVE`（下游五个系统的持久化字段全部以面形态接入）、`INV-07`（面级版本判定才有确定的迁移单元）。
- **判定**：`AnjiaoSave` 内 grep 任一 `RUN-*` 字段的赋值点，命中数 = 该面 writer 应有的数量，且**不含**"求和／比阈值／改档"字样（`ARC-TOPOLOGY` B-3：`AnjiaoSave` 依赖表只含 `AnjiaoCore`）。
- 载荷类型图**零 `AActor` 派生类型、零 `TObjectPtr<AActor>`**（`ARC-OWNERSHIP` D-3，其判据 GWT-OWN-03 在本管线是硬前置）。

### D-2 · 版本键**只有一个**：`RUN-SAVE-HEADER.schema_version`

- 迁移分派、逐级链、"只进不退"全部只认 header 里这一个 `int32`（↑ `ADR-S-0013` D-1；起始值与命名等价见 `ADR-S-0006` D-3）。
- 各面自带的 `SchemaVersion` 字段（`RUN-GAME-CLOCK`／`RUN-RNG-STREAMS`／`RUN-ITEM-INSTANCE`／`RUN-INVENTORY`／`RUN-EQUIPPED`／`RUN-SPOILAGE`／`RUN-ITEM-PRESET` 共七处，**B8 起加 `RUN-FACILITY-INSTANCE` 共八处**、**B9 起加 `RUN-WORLD-STATE`／`RUN-ECO-POPULATION` 共十处**、**B10 起加 `RUN-CLS-PROGRESSION`／`RUN-INP-ACTION-GATE` 共十二处**、**B11 起加 `RUN-SPELL-SLOTS`／`RUN-BUFF-SLOTS` 共十四处**、**B12 起加 `RUN-ECON-RELATION` 共十五处**、**B13 起加 `RUN-DUN-INSTANCE`／`RUN-DUN-INSURANCE`／`RUN-UNIQUE-MARKS` 共十八处**）自此**改语义为"写入时盖上的全局版本冗余副本"**：只用于读档校验（≠ header 即断言并报 `EVT-SAV-002`），**不参与任何迁移分派、不作为独立版本链**（writer 仍是 `MOD-SAV`，故 `62`／`65`／`66`／`67`／`68`／`69`／`70` 七处的 writer 列不变，只有语义列改写）。
- 服务：`INV-07`（迁移规则唯一）、`INT-SAVE` 硬规则③（新增持久化字段必须带版本迁移规则）。
- **判定**：全工程 grep `schema_version`／`SchemaVersion` 的比较点，**只有 `MOD-SAV` 的迁移分派一处**用 header 值；出现"按面版本号选迁移函数"即违例（`GWT-SAV-02`）。
- **18 处逐分册明细（B16 对账，`ADR-S-0023` D-5）**：`62`:1（`RUN-GAME-CLOCK`）／`65`:1（`RUN-RNG-STREAMS`；**`RUN-CHT-VITALS` 无副本**）／`66`:5（五个 `RUN-ITEM-*`）／`67`:1（`RUN-FACILITY-INSTANCE`，一面四节点只一处）／`68`:2／`69`:2／`70`:2／`71`:1／`72`:3 = **18**。逐字段对账表在 `60-DATA-MODEL/74` 第 3.1 节；`91-GLOSSARY` 原"15 处"与本文件第 210/314 行原"七处"均为历史口径，B16 统一为 18（原文留痕不删）。

### D-3 · 面清单（manifest）是第四层的唯一输入面；**新面三件套缺一即断言**

- 本文件第 2 节的清单表 = "存档里有哪些面、谁是 writer、哪批交、迁移函数谁写"的唯一权威；第四层（B16）与 `60-DATA-MODEL` 的对账表都指向它，不各写一份。
- **注册纪律（后续批次的硬要求）**：任何批次要新增持久化字段，必须同批交三件——① 在第 2 节清单加一行（面 ID、载荷节点、writer、批次）② 递增 `schema_version` ③ 交该级的 `Migrate_vN_to_vN+1` 纯函数。三件缺一 ⇒ `SEQ-LOAD` 启动断言失败并报错面名（`GWT-SAV-03`）。
- **反向断言**：存档文件里出现清单**未登记**的面 ⇒ 视为不认识的版本、拒绝载入并回退 `.bak`（`ADR-S-0006` D-5），报 `EVT-SAV-002`。
- 服务：`INV-07`（字段面变更是唯一迁移触发）、`INV-08`（数值只能来自表或公式 ⇒ 清单里**不得出现任何 `DT_*` 内容列**，`ADR-S-0012` D-4）。

### D-4 · 槽位模型：滚动 3 个自动槽 + 手动命名槽无限 + 退出写 Auto-1（↑ `需/11-world 第 6.2.2 节`）

- 槽种类 `TYP-SAVE-SLOT-KIND` = `AUTO_1`／`AUTO_2`／`AUTO_3`／`MANUAL`／`TERMINATED_READ_ONLY`（第五种是硬核终结后的只读纪念档，↑ `第 6.2.3 节`）。
- **一槽一文件**（`ADR-S-0006` D-1/D-5），自动档按 `AUTO_1 → AUTO_2 → AUTO_3 → AUTO_1` 轮转；轮转指针落在 `RUN-SAVE-INDEX` 里，**不在任何 `RUN-*` 游戏状态里**。
- 手动档无限、由玩家命名；槽名只进 `RUN-SAVE-INDEX`，**不进 header**（改槽名不该递增版本）。
- 设置面（难度／音量／按键）**不进进度槽**：独立文件 `RUN-SETTINGS`，自带一个独立小版本号，**不参与迁移链**（↑ `第 6.2.1 节`「与游戏进度分离，可跨存档共用」）。
- **判定**：`RUN-SAVE-INDEX` 之外不得出现第二个"有哪些槽"的事实源（`GWT-SAV-04`）。

### D-5 · 触发点全部折成"存档请求 + 幂等键"；写盘只发生在帧边界且链外

- ↑ `第 6.2.2 节` 四个自动点 + 手动 + 退出，一律经 `API-SAV-001 RequestSave(Trigger, Key)` 进入，`Trigger` = `TYP-SAVE-TRIGGER`：

| 触发 | 事件源（本层既有） | 幂等键 | 备注 |
|---|---|---|---|
| `PHASE_CHANGE` 昼夜切换 | `EVT-WRL-003`（拂晓）／`EVT-WRL-002`（黄昏），投递方 = `JOB-PHASE-TICK`（↑ `10-ARCH/13` 任务表已写明"向 `MOD-SAV` 投递存档请求"） | `BoundarySimSeconds` | — |
| `DAILY_ANCHOR` 日结算链尾 | `API-SAV-DAILY`（`SEQ-DAILY-TICK` S8） | `AnchorSimSeconds` | ⚠ **与拂晓同刻**（首版锚点 06:00 = 拂晓边界，↑ `ADR-S-0008` D-4）⇒ 两把键相等，**同刻只写一次、槽只轮转一次**（`GWT-SAV-01`） |
| `DUNGEON_ENTER` / `DUNGEON_LEAVE` | 地牢 World 的开／关（`ARC-TOPOLOGY` D-4）；离场时**结算必须先于卸载**（`ARC-OWNERSHIP` D-6） | 进出事件的 `SimSeconds` | 归 B13 接实，本批只出请求口 |
| `LONG_REST` 长休开始 | `API-WRL-008` 快进的发起点（`EVT-CHR-002` 的 `ArrivedSimSeconds` 侧是"到达"，请求在"开始"侧发） | 发起时刻的 `SimSeconds` | 快进链跑完后状态才一致 ⇒ 实际写盘在链尾之后（见下） |
| `REALTIME_INTERVAL` 每若干实时分钟 | `MOD-SAV` 自持的实时计时器 | 进程内单调写档序号（**不落盘**） | ⚠ 见 D-6 |
| `MANUAL` 手动 | 玩家操作 → `API-SAV-003` | 无（每次都是新手动槽） | 战斗中拒绝（D-7） |
| `ON_EXIT` 退出 | 进程退出／切后台 | 退出时刻的 `SimSeconds` | 写 `AUTO_1`（↑ 第 6.2.2 节） |

- **写盘时机红线**：`API-SAV-002 Flush()` 只准在**帧边界且没有任何 `SEQ-*` 链在执行中**时调用。若请求在 `SEQ-DAILY-TICK` 运行期间到达 ⇒ 挂起至 S8（这正是 `53-daily-tick` I-7「链内禁止调用存档写入口」的正面实现）；若在快进链中到达 ⇒ 挂起至链尾。**禁止**为存档打断链（那会打开"半条链被读档"的窗口）。
- 服务：`INT-SAVE`（何时存）、`INV-07`（一致点定义 = 上一次成功写盘）。
- **判定**：全工程 `Flush` 调用点 grep = 一处（在 `SEQ-SAVE-WRITE` 步序内，`50-SEQ/51` 第 2.3 节）。

### D-6 · "每若干实时分钟"是**实时**计时器：它永不写 `RUN-*`、永不参与任何结算

- ↑ `第 6.2.2 节` 的这一条用的是实时时间，与 `ADR-S-0008` D-3「模拟层禁读实时秒」表面冲突。**处置 = 分层，不改口径**：该计时器只准待在 `AnjiaoSave`／`AnjiaoPresentation`（进程级 `MOD-SAV` 的宿主侧），它**只能产生存档请求**，不得读写任何游戏状态字段，不得被任何 `SEQ-*`／`JOB-*` 依赖。
- 因此实时档**不影响确定性**：存档不是模拟状态的一部分（`ADR-S-0006` D-2「静态内容与进度分离」的同一条精神），两次相同操作产生的**游戏状态**逐项相等，只有"哪个自动槽装了什么"可能因实时时机不同而不同。
- 服务：`ADR-S-0008` D-3 与 `ARC-TICK` GWT-TICK-04（快进等价）不被破坏；`INV-07`（倒计时字段禁令不受影响——实时计时器**不入档**，重启即重算）。
- **判定**：`AnjiaoSim` 内 grep `GetRealTimeSeconds|GetTimeSeconds|FTimerManager` 命中 = 0（沿用 `ARC-TICK` D-3 的判据）；`AnjiaoSave` 内的实时读点**只出现在计时器一处**（`GWT-SAV-05`）。

### D-7 · 战斗中禁止存档：闸门在写入口，读数来源**已由 B10 交、B14 写实完整判据**

- ↑ `INT-SAVE` 硬规则①。`API-SAV-007 CanSaveNow()` 是**唯一**闸门出口：手动档拒绝、自动档**挂起至战斗结束后的第一个帧边界**（不是丢弃——丢弃会让"进出地牢"这类必存点静默失败）。
- **读数来源（B10 兑现、B14 完整）**：`API-INP-005 GetCombatStateReadout()` 的 `TYP-COMBAT-STATE-READOUT.bBlocksSave`（`30-CONTRACT/40`，载荷见 `69` 第 2.3 节）。本管线**只读该位**，不自持战斗态、不订阅 `EVT-INP-*` 另攒一份（那会造第二事实源）。
- ✅ **覆盖面完整（B14）**：`API-INP-005` 的进入/退出判据已按 `INT-COMBAT-STATE`（需求库第二十七批 `ADR-0028` 第 16 条）写实——三锚点进入（攻击/受击/索敌）+ 最后锚点后脱战秒数（值走 `COMBAT-*` 行）。"两次攻击动作之间"、"被怪追击但自己没出手"这些**也在战斗中**的情形，闸门**照常拒绝**。原"首版只覆盖下界"的验收报告项**已关闭**（`ADR-S-0021` D-4）；`SEC-INP` 加两锚点字段、`schema_version` 7→8，**本管线签名与调用方一字不动**。
- 读数缺失（`MOD-INP` 未装配／门控未初始化）时仍按**保守拒绝**处理并在 Development 断言，**禁止**默认"不在战斗中"（那会打开刷档规避死亡的口子，正是需求层这条硬规则要防的事）。
- 服务：`INT-SAVE` 硬规则①、`INV-02`（本管线零伤害／零 HP 写入）。
- **判定**：`MOD-SAV` 内不得出现任何 HP／压力／耐久的赋值点（D-1 的机械面）；`MOD-SAV` 内"是否战斗中"的判据 grep = **0**（只准调 `API-INP-005`）。

### D-8 · 硬核"已终结"标记落 header；简单模式死亡三选一只定落点，不定后果链

- ↑ `第 6.2.3 节` + `INT-SAVE` 硬规则②：`RUN-SAVE-HEADER.bTerminated`（硬核终结）+ `Difficulty`（难度属进度面，因为死亡后果随难度不同 ⇒ **不能**放进跨存档共用的设置面）。终结后该槽转 `TERMINATED_READ_ONLY`：**可列可读 header、拒绝 `API-SAV-004`**（`GWT-SAV-06`），原档保留作纪念。
- 简单模式三选一的**本层落点**：① 读最近存档 = `API-SAV-004`（最近自动槽）② 原地继续 = **不读档**，就地由 `MOD-ECON`／`MOD-ITEM` 执行惩罚（扣金币与随机丢 1 件的**数值与递增 ↑ `第 6.2.3 节`**，随机抽取只准经 `API-CHT-DIE`，↑ `INV-01`），执行后由本管线补写一个自动槽 ③ 返回主菜单 = 不落盘。**后果链的实装归 B13**（死亡流程的时序与 UI；B10 复核改派——`ADR-S-0016` D-3 推论二，命中链只发沿不判死亡），本批零字段、零数值（L3）。
- 服务：`INT-SAVE` 硬规则②、`INV-01`（随机唯一入口）。

### D-9 · 读档 = 先建 World、再按行 ID 重建、最后回填面；**派生量零入档**

- `SEQ-LOAD` 的三段固定（↑ `ARC-OWNERSHIP` D-7）：① `SEQ-BOOT` 的内容快照成型与三条断言先跑完（`ADR-S-0012` D-1/D-4，B6 交下）② 按面里的**行 ID**重建 Actor／Subsystem 内容 ③ 把面回填进各权威模块的 `RUN-*`，由各模块自己重算派生量（档、合计、上限、AC、堆叠键、`MaxHp`）。
- **禁止**：任何 `RUN-*` 里出现派生量字段（B2~B5 已逐面写明，本管线只做机械校验：面里出现清单未登记的字段名 ⇒ 断言）。
- 内容表**不进存档**（`RUN-CONTENT-SNAPSHOT` 不是存档槽，`ADR-S-0012` D-2/D-4 + `GWT-DATA-06`），`DT_*` 零存档列。
- 服务：`INV-07`（迁移面最小）、`INV-08`（数值不来自存档）。
- **判定**：`GWT-OWN-04`（读档前后行 ID 集合与三压力值完全一致）+ `GWT-SAV-07`（存档里 grep 不到任何档位／合计数）。

### D-10 · 实例号发号器必须入档，且 `MOD-SAV` 不得重算

- `RUN-ITEM-INSTANCE.NextInstanceId` 随面落盘（↑ `ADR-S-0011` D-7，B6 交下的第③条）。读档时**原样恢复**，`MOD-SAV` **禁止**用"当前实例数 + 1"之类的方式重算（`66-structs-container` 第 2.7 节的同名判据）——重算会让新件撞旧号，进而串腐坏、串耐久、串预设。
- 同型纪律：`RUN-RNG-STREAMS.DrawsUsed` 与各域种子恢复后**不重放历史**（↑ `ADR-S-0010` D-1，`65` 第 2.1 节），`RUN-EXPIRY-QUEUE` 恢复后按绝对时刻自然到期（↑ `ADR-S-0008` D-5）。
- 服务：`INV-01`（随机可续流）、`INV-07`（身份不复用，同需求层"行 ID 不复用"的精神）。

### D-11 · 写盘原子、失败不清空原槽；JSON 只作单向调试导出

- ↑ `ADR-S-0006` D-5：temp → rename + 每槽一个 `.bak`；写失败 ⇒ **原槽与 `.bak` 都保持可用**，报 `EVT-SAV-002`，绝不"先清空再写"。读档失败 ⇒ 回退 `.bak` 再试一次，仍失败则拒载并报号（**禁止**用默认值造一个新档冒充读档成功，与 `ADR-S-0012` D-1 的三档失败语义同一条令）。
- `API-SAV-010` 的 JSON 导出是**单向**的：只能由槽导出，**不得**从 JSON 导入（↑ `ADR-S-0006` D-2）。
- 服务：`INT-SAVE`（可运行必需）、`INV-07`（坏档不静默）。

## 2. 面清单（manifest）· 第四层的唯一输入面

### 2.1 已交形状的面（B2~B6 汇总 · B7 版本盖章 · **B8 新增 #13/#14** · **B9 新增 #15** · **B10 新增 #16/#17** · **B11 新增 #18** · **B12 新增 #19** · **B13 新增 #20/#21**）

| # | 面 ID | 载荷节点（定义处） | 唯一 writer | 交付批次 | 备注 |
|---|---|---|---|---|---|
| 1 | `SEC-CLOCK` | `RUN-GAME-CLOCK`（`62` 第 2.1 节） | `MOD-WRL` | B2 | 只存 `SimSeconds`；日序／相位／季全派生 |
| 2 | `SEC-EXPIRY` | `RUN-EXPIRY-QUEUE` + `RUN-EXPIRY-ENTRY`（`62` 第 2.6 节） | `MOD-WRL`（条目由各权威模块投递） | B2 | 绝对截止时刻，无倒计时字段 |
| 3 | `SEC-CHR-ATTR` | `RUN-CHR-ATTRIBUTES`（`62` 第 2.8 节） | `MOD-CHR` | B3（**B12 加 `GoldBalance`／B15 加 `HitDiceSpent`**） | 基础值 + 可分配点 + 修改器列表；**B12 加金币余额**（`ADR-S-0018` D-6）；**B15 加生命骰已用数 `HitDiceSpent`**（↑ `需/13-combat 第 2.3.8 节` HD 短休消耗/长休回满，`ADR-S-0022` D-5，`schema_version` 8→9）；**HD 总数/剩余派生不落盘** |
| 4 | `SEC-CHR-PRESSURE` | `RUN-CHR-PRESSURES`（`62` 第 2.9 节） | `MOD-CHR` | B3 | ✅已解除〔`ADR-0028`〕`OPEN-0223` 只影响 `RegenAccumulators` 的分子宽度 |
| 5 | `SEC-RNG` | `RUN-RNG-STREAMS`（`65` 第 2.1 节） | `MOD-CHT` | B4 | 新增随机域 ⇒ 迁移补 `DrawsUsed = 0`，不重放 |
| 6 | `SEC-VITALS` | `RUN-CHT-VITALS`（`65` 第 2.3 节，**逐实体一份**） | `MOD-CHT` | B4 | 只存 `CurrentHp`；✅已解除〔`ADR-0028`〕`OPEN-0225`/`0227` 只影响越界校验 |
| 7 | `SEC-MITIGATION` | `RUN-CHT-MITIGATIONS`（`65` 第 2.4 节，逐实体） | `MOD-CHT`（注入方经 `API-CHT-004`） | B4 | 含 `NextInjectionSeq` 决胜序号 |
| 8 | `SEC-ITEM` | `RUN-ITEM-INSTANCE`（`66` 第 2.1 节） | `MOD-ITEM` | B5 | **含发号器 `NextInstanceId`**（D-10）；⛔`OPEN-0066` 影响 `Quantity` 语义 |
| 9 | `SEC-INVENTORY` | `RUN-INVENTORY`（`66` 第 2.2 节） | `MOD-ITEM` | B5 | 容器 → 实例号列表 |
| 10 | `SEC-EQUIPPED` | `RUN-EQUIPPED`（`66` 第 2.3 节） | `MOD-ITEM` | B5 | 十三槽 → 实例号 |
| 11 | `SEC-SPOILAGE` | `RUN-SPOILAGE`（`66` 第 2.5 节） | `MOD-ITEM`（持数据）／结算方 `MOD-FOOD`·`MOD-ECO` | B5 | ↑ `第 6.2.1 节`「腐坏计时必须存，否则读档后肉会复活」 |
| 12 | `SEC-PRESET` | `RUN-ITEM-PRESET`（`66` 第 2.4 节） | `MOD-ITEM` | B5 | 只存选择，缺口每次现算 |
| 13 | `SEC-FACILITY` | `RUN-FACILITY-INSTANCE` + `RUN-FACILITY-SLOTS` + `RUN-FACILITY-WEAR` + `RUN-FACILITY-STORAGE`（`67` 第 2.1/2.2/2.4/2.5 节） | `MOD-BLD` | **B8** | **一面四节点**（面按 writer 分册，不按 `RUN-*` 分册，`ADR-S-0014` D-5）；含**设施发号器 `NextFacilityInstanceId`**（D-10）；**仓储内容不在此**（在 #9 `SEC-INVENTORY`）、**欠费期数不在此**（归 `SEC-ECON`，B12）、**L2 燃料不存物品本体**（只存实例号，本体在 #8 `SEC-ITEM`）；在建进度只存一条绝对截止秒 |
| 14 | `SEC-FOOD` | `RUN-CRAFT-SLOTS` + `RUN-FOOD-MONOTONY`（`67` 第 2.3/2.6 节） | `MOD-FOOD` | **B8** | 出锅槽与 #13 的生产槽**形状同族但互不共用**（writer 分家，`ADR-S-0014` D-5）；⚠ 需求层 `第 6.2.1 节` 的八类**未单列食物类**：出锅槽归"基地"类范围、单调计数归"角色"类范围，本层按 writer 独立成面（**已报用户，不因此立号**） |
| 15 | `SEC-WORLD` | `RUN-WORLD-STATE` + `RUN-ECO-POPULATION`（`68` 第 2.1/2.2 节） | `MOD-WRL`（已探索区块）／`MOD-ECO`（种群／补刷／枯竭／采集节点） | **B9** | **一面两节点**（按 writer 分册，`ADR-S-0015` D-5，同 #13 手法）；以 `TYP-CHUNK-KEY`／`TYP-CELL-KEY` 为主键，**边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`**（只影响键取值，不影响面形状）；**尸体腐化进度不在此**（在 #11 `SEC-SPOILAGE`，`RUN-SPOILAGE` writer `MOD-ITEM`）；种群上限／是否枯竭／补刷剩余／采集节点可采／尸体阶段**全派生不落盘**（`ADR-S-0015` D-1/D-2）；**无新发号器**（尸体复用 #8 `SEC-ITEM.NextInstanceId`，种群是计数、采集节点以格键为身份，`ADR-S-0015` D-3） |
| 16 | `SEC-CLS` | `RUN-CLS-PROGRESSION`（`69` 第 2.1 节，**逐角色一份**） | `MOD-CLS` | **B10** | ↑ `第 6.2.1 节` 角色类五项（等级与经验／技能熟练／职业与子职／战斗风格／已用能力次数）**全在此一面**；另含 `OnceXpKeys`（一次性经验已授予键集 = 四条一次性来源的幂等事实，`ADR-S-0016` D-8 推论五）；**可分配属性点不在此**（在 #3 `SEC-CHR-ATTR`，writer 本批改 `MOD-CHR`）、**HP 上限不在此**（现算 ✅已解除〔`ADR-0028`〕`OPEN-0225`）、**法术位不在此**（`SEC-MGC`，B11）；等级上限／距下一级 XP／熟练加值／剩余次数**全派生不落盘**；**无发号器**（逐角色一份、以角色身份寻址）；**零先攻字段**（⛔`OPEN-0235` ✅用户裁定取消）；✅已解除〔`ADR-0028`〕`OPEN-0236` 只影响 `WeaponMasteryRowId` 的**可选值域**，不影响面形状 |
| 17 | `SEC-INP` | `RUN-INP-ACTION-GATE`（`69` 第 2.2 节，**World 级一份**） | `MOD-INP`（门控侧，`AnjiaoSim`） | **B10**（**B14 加两锚点字段**） | **与 #16 同批交、共用一次 `schema_version` 递增**（`ADR-S-0016` D-6，同 B8 #13/#14 先例；两面 writer 分家故不并成一面）；只存当前动作行 ID + 四个**绝对 `SimSeconds`** 截止／起点 + **B14 新增 `LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds` 两战斗态锚点字段**，**零倒计时**；`SM-ACTION-LOCK` 两态由 `ActiveActionRowId` **派生**（`40-STATE/43` 零持久化字段）；✅已解除〔`ADR-0028`〕`OPEN-0237` ⇒ `CooldownEndByAction` **形状先交、本批仍不写入**（冷却段实现归后续批次）；✅已解除〔`ADR-0028`〕`OPEN-0238` ⇒ **B14 已写实完整战斗态判据**，两锚点字段落盘（受击/索敌锚点可在非持锁期间发生，此时可存档 ⇒ 必须落盘，`ADR-S-0021` D-4）；**B14 单独递增 `schema_version` 7→8**（`Migrate_v7_to_v8` 补两哨兵 −1）；⛔`OPEN-0205` ⇒ **执行／冷却／收招不拆三段**；**无发号器**（World 级单例、动作以行 ID 寻址） |
| 18 | `SEC-MGC` | `RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS`（`70` 第 2.1/2.2 节，**逐角色一份**） | `MOD-MGC` | **B11** | **一面两节点**（同 writer `MOD-MGC`，同 #15 `SEC-WORLD` 手法，`ADR-S-0017` D-6）；↑ `第 6.2.1 节`「法术与增益」类（法术位／单法术冷却绝对截止／增益位内容）；**法术位存"已用"`SpentSlots`**（剩余 = 上限 − 已用派生，迁移补空集即满）+ 记忆 `MemorizedSpellRowIds` + 专注 `ConcentrationSpellRowId`；增益 = 三独立来源槽 `SourceSlots` + 法术列表 `SpellBuffs`；**冷却/恢复/增益的到期项不在此**（在 #2 `SEC-EXPIRY`，`EXP-COOLDOWN`/`EXP-RECOVERY`/`EXP-BUFF`）；每环上限/剩余/记忆容量/专注态/增益剩余/贡献项数值**全派生不落盘**；**无发号器**（逐角色一份以身份寻址、增益以 `SourceId` 寻址）；**零先攻字段**（⛔`OPEN-0235`）；⛔`OPEN-0241`/`0242`/`0243` 只影响判定与调度，不影响面形状 |
| 19 | `SEC-ECON` 🧊冻结保留 | `RUN-ECON-RELATION`（`71` 第 2.1 节，**World 级一份，内含逐阵营条目**） | `MOD-ECON` | **B12**〔🧊 第三十一批冻结〕 | 🧊 **冻结保留**（需求库第三十一批 `ADR-0030` D-8 / 本层 `ADR-S-0019`）：阵营固定中立 ⇒ 关系面**落盘值冻结**（好感 2/欠费 0/账单哨兵/各键集空集），**面与 `schema_version=6` 不变、不新增迁移**；`API-ECON-003~007`/`DAILY`/`JOB-RAID-ROLL` 停。原文留痕：一面单节点（writer `MOD-ECON`，`ADR-S-0018` D-5）；**金币余额不在此**（在 #3 `GoldBalance`，writer `MOD-CHR`，**保留**）；F 档/倍率/概率/上限/金额全派生不落盘；恢复须另走 ADR |
| 20 | `SEC-UNIQUE` | `RUN-UNIQUE-MARKS`（`72` 第 2.3 节，**World 级一份，全存档唯一性事实**） | `MOD-DUN`（首通/鲸尸）／`MOD-ITEM`（唯一清单） | **B13** | **一面两 writer**（同 #15 `SEC-WORLD` 手法，`ADR-S-0020` D-6）：`AcquiredUniqueRowIds`（唯一稀有度已获取清单）writer `MOD-ITEM`、`WhaleEventCount`（鲸尸次数）/`DungeonFirstClearKeys`（层首通键）writer `MOD-DUN`；↑ `第 6.2.1 节`「唯一性标记」类（支撑"全存档限 1 件""单存档 2–3 次"）；三项**只增不减**、上限派生不落盘；**无发号器**（行 ID/键寻址）；与 #21 同批共用一次 `schema_version` 递增 |
| 21 | `SEC-DUN` | `RUN-DUN-INSTANCE` + `RUN-DUN-INSURANCE`（`72` 第 2.1/2.2 节，**World 级一份，当前实例 + 逐角色保险事实**） | `MOD-DUN` | **B13**（**C11 加 `SimpleDeathCount`**） | **一面两节点**（同 writer `MOD-DUN`，同 #18 `SEC-MGC` 手法，`ADR-S-0020` D-6）；↑ `26-dungeon` 远征进度（种子/层序/房间装配/不补刷耗尽集/撤离点/入场时刻）+ 保险事实（涨价窗口截止/装备险登记件/件数/**C11 加简单模式死亡递增计数 `SimpleDeathCount`**，`ADR-S-0020` D-3 已决补齐，`schema_version` 9→10 + `Migrate_v9_to_v10`）；**金币余额不在此**（在 #3 `GoldBalance`，writer `MOD-CHR`）、**战利品本体不在此**（在 #8/#9，writer `MOD-ITEM`）、**HP/理智当前值不在此**（在 #6/#4）；稀有度梯度/四路压力/撤离窗口/保费/收益基数/死亡惩罚千分比**全派生不落盘**；**无发号器**（实例以种子为身份、战利品复用 #8 `NextInstanceId`）；与 #20 同批共用一次递增 |

### 2.2 待交批次的面（↑ `需/11-world 第 6.2.1 节` 的八类范围；**B13 起待交面清零**）

| 需求层存档类别 | 本层待交面 | 权威模块 | 交付批次 |
|---|---|---|---|
| ~~世界状态（已探索区块／已采集节点与余量／种群与补刷计时／尸体腐化进度）~~ | **已由 B9 交**：已探索区块 → #15 `SEC-WORLD`（`RUN-WORLD-STATE`，`68` 第 2.1 节）；种群／补刷／枯竭／采集节点 → #15 `SEC-WORLD`（`RUN-ECO-POPULATION`，`68` 第 2.2 节）；**尸体腐化进度 → #11 `SEC-SPOILAGE`**（B5 已交，`RUN-SPOILAGE`，阶段全派生） | `MOD-WRL`（已探索）／`MOD-ECO`（种群与采集）／`MOD-ITEM`（尸体数据面） | **B9 已交**（本行留痕不删，R10 同型；✅已解除〔`ADR-0028`〕`OPEN-0221` 只影响键的**边长取值**，不影响面形状） |
| ~~基地（设施位置／占地／等级／两层损耗／L2 燃料／L3 地力／在建进度／仓储内容／欠费期数）~~ | **已由 B8 拆交**：设施本体与损耗 → #13 `SEC-FACILITY`；仓储内容 → #9 `SEC-INVENTORY`（B5 已交）；欠费期数与好感档 → `SEC-ECON`（B12） | `MOD-BLD`／`MOD-ITEM`／`MOD-ECON` | **B8 已交**（本行留痕不删，R10 同型） |
| ~~关系与经济（两阵营好感档／欠费期数／已接任务与进度／黑市限购已用）~~ | **已由 B12 交**：四项全在 #19 `SEC-ECON`（`RUN-ECON-RELATION`，`71` 第 2.1 节）；**金币余额 → #3 `SEC-CHR-ATTR` 的 `GoldBalance`**（writer `MOD-CHR`，同批一次递增）；**账单到期项 → #2 `SEC-EXPIRY` 的 `EXP-BILL`**（B2 已交）；任务键集空集接缝 ⛔`OPEN-0247` | `MOD-ECON`／`MOD-CHR`（金币） | **B12 已交**（本行留痕不删，R10 同型） |
| ~~角色（等级与经验／技能熟练／职业与子职／战斗风格／已用能力次数）~~ | **已由 B10 交**：五项全在 #16 `SEC-CLS`（`RUN-CLS-PROGRESSION`，`69` 第 2.1 节）；**可分配属性点 → #3 `SEC-CHR-ATTR`**（B3 已交，writer 本批改 `MOD-CHR`）；动作锁定与站定另立 #17 `SEC-INP`（需求层八类未单列"输入"类，本层按 writer 独立成面，**同 #14 手法、已报用户不因此立号**） | `MOD-CLS`／`MOD-CHR`（可分配点）／`MOD-INP`（门控） | **B10 已交**（本行留痕不删，R10 同型） |
| ~~法术与增益（法术位／单法术冷却的绝对截止／增益位内容）~~ | **已由 B11 交**：法术位（已用）/记忆/专注 + 增益三槽/法术列表 → #18 `SEC-MGC`（`RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS`，`70` 第 2.1/2.2 节）；**冷却/恢复/增益到期项 → #2 `SEC-EXPIRY`**（B2 已交） | `MOD-MGC` | **B11 已交**（本行留痕不删，R10 同型） |
| ~~唯一性标记（`唯一` 稀有度已获取清单／鲸尸事件次数／地牢层首通）~~ | **已由 B13 交**：三项全在 #20 `SEC-UNIQUE`（`RUN-UNIQUE-MARKS`，`72` 第 2.3 节，一面两 writer：清单 `MOD-ITEM`／首通鲸尸 `MOD-DUN`） | `MOD-ITEM`（清单）／`MOD-DUN`（首通/鲸尸） | **B13 已交**（本行留痕不删，R10 同型） |
| ~~地牢（远征中的层序与房间装配状态）~~ | **已由 B13 交**：实例 + 保险事实全在 #21 `SEC-DUN`（`RUN-DUN-INSTANCE` + `RUN-DUN-INSURANCE`，`72` 第 2.1/2.2 节）；**金币 → #3、战利品本体 → #8/#9、HP/理智 → #6/#4**（均前批已交） | `MOD-DUN` | **B13 已交**（本行留痕不删，R10 同型） |

- **为什么本批不建这些字段**：需求层已给"存什么"，但每一面的**字段形状属该面的权威模块**（`ARC-OWNERSHIP` D-5）；本管线越界造字段 = 替 B8~B13 发明状态（违 L3，且会与它们自己的 `RUN-*` 撞名）。
- 待交面在交付前**不出现在存档文件里**，`SEQ-LOAD` 也不断言其缺席——断言只针对"**文件里有、清单没有**"（D-3 的反向断言）与"**清单登记为已交、但迁移函数缺失**"两种。

### 2.3 header 与索引（本批新立的三个载荷节点，字段面 = 本层工程面，不含任何游戏数值）

| 节点 | 字段 | UE 类型 | 谁写 | 持久化 | 上游 |
|---|---|---|---|---|---|
| `RUN-SAVE-HEADER` | `SchemaVersion` | `int32` | `MOD-SAV`（**唯一迁移键**，D-2） | Y | ↑ `ADR-S-0006` D-3 |
| | `DocsBaseline` | `FString` | `MOD-SAV` | Y | ↑ `ADR-S-0006` D-3 |
| | `CreatedUtcSeconds` | `int64` | `MOD-SAV` | Y | 同上（**UTC 秒，不进任何规则判定**） |
| | `EngineVersion` | `FString` | `MOD-SAV` | Y | 同上 |
| | `Difficulty` | `TYP-DIFFICULTY`（**B10 已定义**：`61` 第 2.10 节两成员 `HARDCORE`／`SIMPLE`；B7 的 `FName` 行 ID 占位**就此兑现**，`69` 第 2.4 节） | `MOD-CHR`（创建时选定，`SEQ-CHAR-CREATE` 归 **B15**） | Y | ↑ `第 6.2.3 节`（死亡后果随难度不同 ⇒ 属进度面）· ↑ `第 6.1 节` 难度分级表 `[已定]`。⚠ **≠ `TYP-REGION-DIFFICULTY`**（B2 区域危险档，不落盘），禁止互填（R7） |
| | `bTerminated` | `bool` | `API-SAV-009` | Y | ↑ `INT-SAVE` 硬规则② |
| | `SlotKind` | `TYP-SAVE-SLOT-KIND` | `MOD-SAV` | Y（也在索引里，以 header 为准） | D-4 |
| `RUN-SAVE-INDEX` | `Slots` | `TArray<FAnjiaoSaveIndexEntry>`（`SlotId`／`Kind`／`DisplayName`／`SchemaVersion`／`DayIndex` 概要／`bTerminated`） | `MOD-SAV` | Y（独立小文件） | D-4 |
| | `NextAutoRotation` | `int32` | `MOD-SAV` | Y | D-4（轮转指针） |
| `RUN-SETTINGS` | 音量／按键／UI 偏好（**B14 已定字段形状**：`SettingsVersion`／`MasterVolume`／`KeyOverrides`／`UiPrefs`，`73` 第 2.1 节；具体项 ⛔`OPEN-0253`/`OPEN-0248`） | `MOD-UI` | Y（**独立文件、独立小版本号、不进迁移链**） | ↑ `第 6.2.1 节`「与游戏进度分离」· `ADR-S-0021` D-6。⚠ **难度不在此**（属进度面 `RUN-SAVE-HEADER.Difficulty`，D-8；需求层 `6.2.1` 设置行含"难度"按本口径处置、留痕报告，同 B8 #14 手法） |

- 概要列（`DayIndex`）只为列表显示：它是**读档时从 `SimSeconds` 派生后抄进索引**的读数，槽内真源仍是 `SEC-CLOCK`；两者不一致时以槽内为准（`GWT-SAV-08`）。

### 2.4 迁移级登记（D-3 三件套的第②③件在此逐级落地；起始值 1 见 `ADR-S-0006` D-3）

| 级 | 触发批次 | 字段级动作（**禁任何游戏结算**，`GWT-SAV-09`） |
|---|---|---|
| `v1`（起始） | B7 盖章 | #1~#12 十二面 + header／索引；**当前构建版本 = 1** 直到 B8 |
| `Migrate_v1_to_v2` | **B8** | ① 补 **#13 `SEC-FACILITY`**：四个容器一律补**空集**（`Instances` 空数组、三个 `TMap` 空）② 补 **#14 `SEC-FOOD`**：`SlotSets` 与 `Entries` 补空集 ③ 两台发号器补**声明初值**（`NextFacilityInstanceId`；`SEC-ITEM.NextInstanceId` 已在 v1）④ 把 header 与 **#13 的冗余 `SchemaVersion` 副本**（`67` 第 2.1 节，`RUN-FACILITY-INSTANCE` 一处）写成 2，返回 `OK`。**红线**：**不得**从 `DT_FacilityCfg`／`DT_FoodCfg` 的行数据反推任何设施或料理条目（那是"用内容表补进度面"，等于凭空造基地）；不得给 `Instances` 补任何默认设施（`ADR-S-0013` D-5：默认只来自声明过的零值／空集） |
| `Migrate_v2_to_v3` | **B9** | ① 补 **#15 `SEC-WORLD`**：`RUN-WORLD-STATE.ExploredChunks` 补**空集**、`RUN-ECO-POPULATION` 的 `ChunkPopulations`／`GatherNodes` 两个 `TMap` 补空集 ② **无新发号器**（尸体复用 `SEC-ITEM.NextInstanceId`，已在 v1；种群是计数、采集节点以格键为身份，`ADR-S-0015` D-3）③ 把 header 与 **#15 两处冗余 `SchemaVersion` 副本**（`68` 第 2.1/2.2 节，`RUN-WORLD-STATE`／`RUN-ECO-POPULATION` 各一处）写成 3，返回 `OK`。**红线**：**不得**从 `DT_EcoCfg` 的行数据反推任何种群／采集节点（"用内容表补进度面"＝凭空造生态）；不得给 `ExploredChunks` 补任何默认已探索区块（`ADR-S-0013` D-5）；**尸体腐化进度不在本级**（`SEC-SPOILAGE` #11 自 v1 已在，`RUN-SPOILAGE` 不因本面新增而迁移） |
| `Migrate_v3_to_v4` | **B10** | ① 补 **#16 `SEC-CLS`**（`RUN-CLS-PROGRESSION`）：`Level` 补 **1**、`XpTotal` 补 **0**（**声明过的零值/初值**，`ADR-S-0013` D-5）、`ClassRowId`／`SubclassRowId`／`FightingStyleRowId`／`WeaponMasteryRowId` 四个 `FName` 补**空**、`ProficiencyRowIds`／`OnceXpKeys` 两个数组补**空集**、`FeatureUses` 补**空 `TMap`** ② 补 **#17 `SEC-INP`**（`RUN-INP-ACTION-GATE`）：`ActiveActionRowId` 补**空**（⇒ 读档后态派生为 `IDLE`）、`ExecEndSimSeconds`／`StandStillSinceSimSeconds`／`ReactionCooldownEndSimSeconds` 三个 `int64` 补**哨兵**、`CooldownEndByAction` 补**空 `TMap`**（✅已解除〔`ADR-0028`〕`OPEN-0237` 本批永不写入，读档也恒空）③ **无新发号器**（成长面逐角色一份以身份寻址、门控是 World 级单例，`ADR-S-0016` D-6）④ 把 header 与 **#16/#17 两处冗余 `SchemaVersion` 副本**（`69` 第 2.1/2.2 节各一处）写成 4，返回 `OK`。**红线**：**不得**从 `DT_ClassCfg`／`DT_ActionCfg` 的行数据反推任何职业／子职／风格／熟练／能力次数（"用内容表补进度面"＝凭空造一个已选定职业的角色）；**不得**给 `ClassRowId` 补默认职业、**不得**给 `FeatureUses` 预填任何能力键（上限属派生、由 `API-CLS-006` 现算，空 `TMap` 即"一次没用过"）；**不得**在迁移里补 `DistributablePoints`（在 #3，writer `MOD-CHR`，本级不碰）；**不得**给 `Difficulty` 猜难度（v3 档已有该字段，本级不改其值） |

| `Migrate_v4_to_v5` | **B11** | ① 补 **#18 `SEC-MGC`**（`RUN-SPELL-SLOTS`）：`SpentSlots` 补**空 `TMap`**（= 零消耗 = 满法术位，剩余由"上限 − 已用"现算）、`MemorizedSpellRowIds` 补**空集**、`ConcentrationSpellRowId` 补**空**（⇒ 读档后专注态派生为 `NONE`）② 补 **#18 `SEC-MGC`**（`RUN-BUFF-SLOTS`）：`SourceSlots` 补**空 `TMap`**、`SpellBuffs` 补**空集** ③ **无新发号器**（法术位逐角色一份以身份寻址、增益以 `SourceId` 寻址，`ADR-S-0017` D-6）④ 把 header 与 **#18 两处冗余 `SchemaVersion` 副本**（`70` 第 2.1/2.2 节各一处）写成 5，返回 `OK`。**红线**：**不得**从 `DT_MgcCfg`／`DT_ClassCfg` 的行数据反推任何法术位/记忆/增益（"用内容表补进度面"＝凭空造一个已记忆法术的角色）；**不得**给 `SpentSlots` 预填任何已用数（空 `TMap` 即"满法术位"，上限属派生）；**不得**给 `MemorizedSpellRowIds` 补默认法术（选取窗口 ⛔`OPEN-0243` 未定）；**冷却/恢复/增益到期项不在本级**（`SEC-EXPIRY` #2 自 v1 已在，`RUN-EXPIRY-QUEUE` 不因本面新增而迁移） |

| `Migrate_v5_to_v6` | **B12** | ① 补 **#19 `SEC-ECON`**（`RUN-ECON-RELATION`）：逐阵营 `RelationTier` 补 **2**（中立 = 声明过的默认档，`ADR-S-0013` D-5）、`ArrearsPeriods` 补 **0**、`BillDeadlineSimSeconds` 补**哨兵 −1**（无账单）、`bAlertActive` 补 **false**、`InquiryDoneKeys`/`TaskKeys` 补**空集**、`AllianceBlockDeadlineSimSeconds` 补**哨兵 −1**（可用）、`QuotaUsed` 补**空 `TMap`**（零已用）、`QuotaWindowAnchorSimSeconds` 补**哨兵 −1**（窗口未初始化 ⛔`OPEN-0246`）② 补 **#3 `SEC-CHR-ATTR` 的 `GoldBalance`**（`62` 第 2.8 节）：补 **0**（声明零值；初始 20 金由创建链 B15 注入，**不在迁移里造**）③ **无新发号器**（关系面 World 级一份以阵营行 ID 寻址，`ADR-S-0018` D-5）④ 把 header 与 **#19 一处冗余 `SchemaVersion` 副本**（`71` 第 2.1 节）写成 6，返回 `OK`。**红线**：**不得**从 `DT_EconCfg` 的行数据反推任何好感档/账单/限购（"用内容表补进度面"＝凭空造一段外交关系）；**不得**给 `RelationTier` 补非 2 的档（中立是唯一声明默认）；**不得**给 `GoldBalance` 补初始 20 金（那是创建链的事）；**账单到期项不在本级**（`SEC-EXPIRY` #2 自 v1 已在，`RUN-EXPIRY-QUEUE` 不因本面新增而迁移） |

| `Migrate_v6_to_v7` | **B13** | ① 补 **#21 `SEC-DUN`**（`RUN-DUN-INSTANCE`）：`bActive` 补 **false**（无远征）、`InstanceSeed` 补**哨兵 0**、`CurrentLayer` 补 **0**、`RoomAssembly`/`ExhaustedNodes`/`ExitPoints` 补**空集**、`ExpeditionStartSimSeconds` 补**哨兵 −1** ② 补 **#21 `SEC-DUN`**（`RUN-DUN-INSURANCE`）：`DeathSurchargeDeadlineSimSeconds` 补**哨兵 −1**（无涨价 = 常态 200）、`InsuredEquipment` 补**空集**、`InsuredCount` 补 **0** ③ 补 **#20 `SEC-UNIQUE`**（`RUN-UNIQUE-MARKS`）：`AcquiredUniqueRowIds`/`DungeonFirstClearKeys` 补**空集**、`WhaleEventCount` 补 **0** ④ **无新发号器**（实例以种子为身份、战利品复用 #8 `NextInstanceId`，`ADR-S-0020` D-1/D-6）⑤ 把 header 与 **#20/#21 三处冗余 `SchemaVersion` 副本**（`72` 第 2.1/2.2/2.3 节各一处）写成 7，返回 `OK`。**红线**：**不得**从 `DT_DunCfg`/`TYP-CREATURE-ROW.Drops` 的行数据反推任何实例/保险/唯一性条目（"用内容表补进度面"＝凭空造一次远征或一件已获取唯一装备）；**不得**给 `bActive` 补 true、**不得**给 `AcquiredUniqueRowIds` 预填任何唯一装备（空集即"从未获取"）；**`SEC-ECON` #19 冻结保留不动**（本级不改其值，`ADR-S-0019`）；**金币/战利品本体/HP 不在本级**（#3/#8/#9/#6 自前批已在，不因本面新增而迁移） |

| `Migrate_v7_to_v8` | **B14** | ① 补 **#17 `SEC-INP`**（`RUN-INP-ACTION-GATE`）的两战斗态锚点字段：`LastCombatAnchorSimSeconds` 补**哨兵 −1**（无锚点 ⇒ 读档后态派生为 `OUT_OF_COMBAT`）、`CombatEntryAnchorSimSeconds` 补**哨兵 −1**（无进入锚点）② **无新发号器**（门控 World 级单例、动作以行 ID 寻址，`ADR-S-0021` D-4）③ 把 header 与 **#17 一处冗余 `SchemaVersion` 副本**（`69` 第 2.2 节）写成 8，返回 `OK`。**红线**：**不得**从 `DT_ActionCfg.COMBAT-*` 的行数据反推任何锚点时刻（"用内容表补进度面"＝凭空造一次战斗）；**不得**给两锚点补非 −1 的值（−1 是唯一声明哨兵，`ADR-S-0013` D-5）；**不得**在本级写 `CooldownEndByAction`（冷却段实现归后续批次，`OPEN-0237` 已决但本批不写）；**`RUN-SETTINGS` 不在本级**（独立文件、独立小版本、不进迁移链，`ADR-S-0003` D-5） |

| `Migrate_v8_to_v9` | **B15** | ① 补 **#3 `SEC-CHR-ATTR`**（`RUN-CHR-ATTRIBUTES`）的 `HitDiceSpent`：补 **0**（声明零值 = 一颗没用过，`ADR-S-0013` D-5）② **无新发号器**（生命骰以角色为宿主、总数派生自等级，`ADR-S-0022` D-5）③ 把 header 的 `SchemaVersion` 写成 9，返回 `OK`（**#3 `SEC-CHR-ATTR` 无版本副本**——`62` 唯一副本在 §2.1 `RUN-GAME-CLOCK`，`74` 第 3.1 节明细同口径；~~原"与 #3 一处冗余副本（62 第 2.8 节）"~~ 作废留痕，第三十六批体检 H3 更正）。**红线**：**不得**按等级反推已用颗数（"用等级补进度面"＝凭空消耗玩家的 HD）；**不得**给 `HitDiceSpent` 补非 0 值；**HD 总数不入档**（派生 = `API-CLS-001` 的 `Level`）；**金币不在本级**（`GoldBalance` 自 v6 已在，初始 20 金由创建链注入、不在迁移里造） |

| `Migrate_v9_to_v10` | **C11** | ① 补 **#21 `SEC-DUN`**（`RUN-DUN-INSURANCE`）的 `SimpleDeathCount`：补 **0**（声明零值 = 一次没死过，`ADR-S-0013` D-5；`ADR-S-0020` D-3 已决「递增计数事实落 RUN-DUN-INSURANCE 侧」，原 `72`/`74` 漏列，C11 按已决 ADR 补齐）② **无新发号器**（死亡计数是事实计数、以角色保险面为宿主）③ 把 header 与 **#21 保险一处冗余 `SchemaVersion` 副本**（`72` 第 2.2 节）写成 10，返回 `OK`。**红线**：**不得**按金币/物品反推死亡次数（"用资源补进度面"＝凭空造死亡）；**不得**给 `SimpleDeathCount` 补非 0 值；**死亡惩罚千分比不入档**（派生 = 基础 20% + 步长 10% × 计数，经 `AnjiaoDunRules::DeathPenaltyPermilleOf` 现算）；**金币不在本级**（`GoldBalance` 自 v6 已在） |

- **当前构建版本 = 10**（C11 起）。旧档（v1）读入后是一个**没有任何设施的基地**、旧档（v2）读入后是一个**没有任何已探索区块与野生种群的世界**、旧档（v3）读入后是一个**1 级 0 经验、未选职业与风格、能力一次没用过、门控空闲**的角色、旧档（v4）读入后是一个**满法术位、无记忆法术、无专注、无增益**的角色、旧档（v5）读入后是一个**两阵营中立、零欠费、无账单、零金币**的世界、旧档（v6）读入后是一个**无远征、无保险涨价、无任何唯一性标记**的世界、旧档（v7）读入后是一个**战斗态锚点为空（非战斗）**的世界、旧档（v8）读入后是一个**生命骰一颗没用过**的角色、旧档（v9）读入后是一个**简单模式死亡计数为零**的角色——这是正确的：v1~v9 存档分别产生于建造/生态/成长门控/法术/经济/地牢/战斗态完整判据/生命骰/死亡递增计数交付之前。**"未选职业""无记忆法术""中立零金币""无远征无唯一标记""非战斗""HD 未消耗""死亡计数零"不是坏档**：`ClassRowId` 空（`69` 第 2.1 节）、`MemorizedSpellRowIds` 空（`70` 第 2.1 节）、`RelationTier=2`/`GoldBalance=0`（`71`/`62`）、`bActive=false`/`AcquiredUniqueRowIds` 空（`72` 第 2.1/2.3 节）、`LastCombatAnchorSimSeconds=−1`/`HitDiceSpent=0`/`SimpleDeathCount=0`（`69` 第 2.2 节／`62` 第 2.8 节／`72` 第 2.2 节）都是声明过的合法取值（创建链 `SEQ-CHAR-CREATE` **B15 已交**、记忆窗口 ✅`OPEN-0243` 已决、初始金币由创建链注入），`API-CLS-001`/`API-MGC-003`/`API-ECON-003`/`API-DUN-002`/`API-INP-005`/`API-CHR-016`/`API-DUN-004` 照常返回读数、不断言。
- 后续每批新增持久化字段 ⇒ 本表加一行 + 递增当前构建版本（D-3）；**只进不退**（`ADR-S-0013` D-1）。

## 3. 契约定义体（`API-SAV-*`｜格式同 `30-CONTRACT/34`：签名／前置／后置／幂等／失败／调用方）

**通用约定**（本组共守，逐条不再重复）：
- 本组**零 `JOB-*`**：写盘一律同步（在帧边界），唯一"节拍"是 D-6 的实时计时器，它只产生请求、不产生结算，因此不进 `ARC-TICK` 第 3 节任务表（登记为例外见第 5 节）。
- 本组**零随机**（唯一例外是 D-8 的"随机丢 1 件"，且它必须经 `API-CHT-DIE`，本组不自持随机源，↑ `INV-01`）。
- 本组**零游戏数值**：正文不出现任何点数、倍率、阈值、时长（grep 到裸数字 = 违 L1）；所有"存什么"一律 ↑ `60-DATA-MODEL` 的面定义，所有"何时存"一律 ↑ `第 6.2.2 节`。

### API-SAV-001 `RequestSave`  [契约已定]
- 上游：↑ `INT-SAVE`（何时存）· ↑ `需/11-world 第 6.2.2 节`
- 签名：`bool RequestSave(TYP-SAVE-TRIGGER Trigger, int64 IdempotencyKey)` → 是否**新接受**了一个请求（`false` = 同键短路或闸门拒绝）
- 前置条件：`IdempotencyKey` 按 D-5 的表取值（实时档取进程内序号）；调用方**不得**自己决定写哪个槽
- 后置条件：只改 `MOD-SAV` 的挂起请求集，**不改任何游戏状态、不写盘**；请求在下一个合法帧边界被 `API-SAV-002` 消费
- 幂等 / 副作用：同 `(Trigger, Key)` 重复投递**只算一次**（D-5 的拂晓双触发即靠它）；副作用 = 无（写盘在 002）
- 失败语义：闸门拒绝（战斗中，D-7）⇒ 返回 `false` 并**保留请求**至战斗结束；写失败在 002 报，不在这里
- 调用方清单：`JOB-PHASE-TICK`（拂晓／黄昏）、`API-SAV-DAILY`（S8）、`MOD-DUN`（进出地牢，B13）、`MOD-CHR`（长休开始，经 `API-WRL-008` 发起点）、`MOD-SAV` 自持实时计时器、`MOD-UI`（退出与手动，经 003）

### API-SAV-002 `Flush`  [契约已定]
- 上游：↑ `INT-SAVE` · `ADR-S-0006` D-5（原子写）
- 签名：`TYP-MIGRATE-OUTCOME Flush()` → 实际写盘的槽与结果码
- 前置条件：当前在帧边界且**无任何 `SEQ-*` 链在执行**（D-5 红线）；`API-SAV-007` 通过
- 后置条件：按 D-4 轮转选自动槽 → 收面（各权威模块交出值拷贝）→ 盖 `RUN-SAVE-HEADER`（含 D-2 的**18 处**冗余副本；原写"七处"是 B7 当时口径，B16 校正留痕）→ temp → rename → 更新 `RUN-SAVE-INDEX` → 发 `EVT-SAV-001`
- 幂等 / 副作用：非幂等（每次真的写盘）；副作用 = 一个槽文件 + 一个 `.bak` + 索引一行 + 一个事件
- 失败语义：写失败 ⇒ **原槽与 `.bak` 均不动**（D-11），发 `EVT-SAV-002` 并返回失败码；Development 下同时断言
- 调用方清单：**只有一处**——`SEQ-SAVE-WRITE` 步序（`50-SEQ/51` 第 2.3 节）；`API-SAV-DAILY` 与 `API-SAV-003` 都经它，不得各自写盘

### API-SAV-003 `SaveManual`  [契约已定]
- 上游：↑ `第 6.2.2 节`（手动：无限槽位、命名保存；战斗中按钮置灰）
- 签名：`bool SaveManual(FString DisplayName)` → 新手动槽 ID
- 前置条件：`API-SAV-007` 通过（**手动档在战斗中直接拒绝，不挂起**——按钮置灰的语义）；槽名非空
- 后置条件：新建一个 `MANUAL` 槽（不占用自动槽轮转），随后走 `API-SAV-002`
- 幂等 / 副作用：非幂等；每次都是新槽（同名允许并存，靠槽 ID 区分）
- 失败语义：闸门拒绝 ⇒ 返回 `false` 且**不产生任何文件**；写失败同 002
- 调用方清单：`MOD-UI`（存档菜单）

### API-SAV-004 `LoadSlot`  [契约已定]
- 上游：↑ `INT-SAVE` · ↑ `第 6.2.3 节`（简单模式"读最近存档"）· `ADR-S-0006` D-3（逐级迁移）
- 签名：`TYP-MIGRATE-OUTCOME LoadSlot(int32 SlotId)`
- 前置条件：槽存在且 `bTerminated == false`（硬核终结档**拒载**，D-8）；`SEQ-BOOT` 的内容快照已成型（B6 的 D-1：读档路径同样只读那份快照）
- 后置条件：读 header → 若 `SchemaVersion < 当前` ⇒ 逐级调 `API-SAV-008` → 按 `SEQ-LOAD` 三段回填各面（D-9）→ 恢复发号器与随机流水（D-10）→ 各模块自行重算派生量
- 幂等 / 副作用：非幂等（改变整个世界的运行时状态）；副作用 = 重建 Actor + 回填 `RUN-*` + 发 `EVT-SAV-001`（载入完成也用同一事件，载荷区分方向）
- 失败语义：① 版本高于当前构建 ⇒ 拒载并报号（**只进不退**，↑ `ADR-S-0013` D-2）② 迁移函数缺失 ⇒ 断言并报出面名与版本号 ③ 读档后不变式校验失败（行 ID 悬空、`CurrentHp` 越界 ✅已解除〔`ADR-0028`〕`OPEN-0227`、面里出现未登记字段）⇒ **只断言报号、不静默截断、不造默认值** ④ 文件损坏 ⇒ 回退 `.bak` 重试一次，仍失败则拒载（D-11）
- 调用方清单：`MOD-UI`（读档菜单）、`SEQ-LOAD`、**B13** 的死亡流程（简单模式三选一之①）

### API-SAV-005 `ListSlots` ｜ API-SAV-006 `GetHeader`  [契约已定]
- 签名：`TArray<FAnjiaoSaveIndexEntry> ListSlots()`；`RUN-SAVE-HEADER GetHeader(int32 SlotId)`
- 前置条件：只读；**终结档也在列表里**（↑ `第 6.2.3 节`「原档保留为只读纪念」），由 `bTerminated` 与 `SlotKind` 表达
- 后置条件：不改任何状态；概要列以索引为准，槽内真源以 `SEC-CLOCK` 为准（第 2.3 节末）
- 幂等 / 副作用：幂等，无副作用
- 失败语义：槽文件缺失但索引有行 ⇒ 报 `EVT-SAV-002` 并把该索引行标为不可用（**不静默删行**——删行等于替玩家丢档）
- 调用方清单：`MOD-UI`（存档／读档列表）、`API-SAV-004` 的前置校验

### API-SAV-007 `CanSaveNow`  [契约已定]（形状 B7 定，**读数来源 B10 已交、B14 写实完整判据** ✅已解除〔`ADR-0028`〕`OPEN-0238`）
- 上游：↑ `INT-SAVE` 硬规则①
- 签名：`TYP-SAVE-GATE CanSaveNow()` → `{bAllowed, BlockReasonRowId}`
- 前置条件：只读；闸门理由走 `DT_SaveCfg` 的 `SAVE-GATE-*` 行 ID（本层自有技术配置表，同 `DT_PressureCfg`／`DT_GameCalendar` 的地位）。战斗态**只经 `API-INP-005 GetCombatStateReadout()` 读 `bBlocksSave` 一位**，本组不自持战斗态、不订阅 `EVT-INP-*`（D-7）
- 后置条件：全工程**唯一**的"能不能存档"出口；消费方（`MOD-UI` 置灰按钮）不得自己判战斗态
- 幂等 / 副作用：幂等，无副作用
- 失败语义：战斗态读数缺失（`MOD-INP` 未装配／门控未初始化）⇒ Development 断言 + **保守拒绝**（D-7，禁止默认放行）
- 调用方清单：`API-SAV-001`／`002`／`003` 的前置、`MOD-UI`（按钮态）
- ⛔ 跨批接缝（**已由 B10 交下来源、B14 写实完整判据**）：`API-INP-005` 的进入/退出判据已按 `INT-COMBAT-STATE`（`ADR-0028` 第 16 条）写实——三锚点进入 + 最后锚点后脱战，`bBlocksSave` 覆盖面**完整**（含"两次攻击之间""被怪追击但自己没出手"）。原"首版只覆盖下界"验收报告项**已关闭**（`ADR-S-0021` D-4）。本管线**形状与失败语义一字未动**。**不另立 `OPEN-*`**（缺口已由 `OPEN-0238` 承载并裁决）

### API-SAV-008 `Migrate`  [契约已定]
- 上游：↑ `INV-07` · ↑ `第 6.2.4 节`（缺字段按默认值补齐、类型变更写迁移函数）· `ADR-S-0006` D-3 · `ADR-S-0013` D-1/D-2
- 签名：`TYP-MIGRATE-OUTCOME Migrate(FAnjiaoSaveSlot& InOut, int32 FromVersion)`
- 前置条件：`FromVersion <= 当前构建版本`（高于即拒，只进不退）；每一级都有已注册的纯函数
- 后置条件：逐级 `Migrate_vN_to_vN+1` 顺序执行到当前版本；每级**只做字段级增删改**（缺字段补默认、多字段忽略、改类型写转换），**不得**在迁移里跑任何游戏结算（不掷骰、不算腐坏、不补日结算）
- 幂等 / 副作用：对同一输入幂等；副作用 = 就地改载荷 + 把 header 与各面冗余副本写成当前版本
- 失败语义：某级函数缺失 ⇒ 断言并报出"从 vN 到 vN+1 缺迁移"；迁移中途异常 ⇒ **不写回原槽**（在副本上做，成功才落盘）
- 调用方清单：`API-SAV-004`（唯一）；`SEQ-LOAD` 不直接调它
- 判据：`GWT-SAV-02`（版本键只有一个）、`GWT-SAV-09`（迁移里 grep 不到随机与结算入口）

### API-SAV-009 `MarkTerminated`  [契约已定]
- 上游：↑ `INT-SAVE` 硬规则② · ↑ `第 6.2.3 节`（硬核：标记"已终结"、不可读档继续、可开新档）
- 签名：`bool MarkTerminated(int32 SlotId)`
- 前置条件：该槽难度为硬核；调用方 = 死亡流程（**B13 已写实**，`50-SEQ/56` E9 / `API-DUN-004`），**本组不判死亡**（`EVT-CHT-002` 只发跨零沿，结论归死亡流程）
- 后置条件：写 `bTerminated = true`、`SlotKind` 转 `TERMINATED_READ_ONLY`，此后 `API-SAV-004` 对该槽恒拒
- 幂等 / 副作用：幂等（重复标记结果相同）；副作用 = 改 header + 索引行
- 失败语义：对简单档调用 ⇒ 断言（简单档的处置是"三选一"，不是终结）
- 调用方清单：**B13** 的死亡流程、`MOD-UI`（新档入口的可用性判定）

### API-SAV-010 `ExportDebugJson`  [契约已定]
- 上游：↑ `ADR-S-0006` D-2（JSON 只作调试导出，**单向**）
- 签名：`FString ExportDebugJson(int32 SlotId)`
- 前置条件：仅 Development 构建可用（Shipping 下为空实现）
- 后置条件：把槽序列化成可读 JSON；**不存在**任何"从 JSON 导入"的入口（grep 命中即违例）
- 幂等 / 副作用：幂等；副作用 = 只产字符串，不写盘（写盘由调试命令自己决定）
- 失败语义：槽损坏 ⇒ 返回错误标记串，不抛异常（调试工具不得因坏档崩）
- 调用方清单：`AnjiaoEditor` 的调试命令、开发期人工比对

### API-SAV-DAILY `SettleDailySummary`（= `SEQ-DAILY-TICK` 的 **S8**）  [契约已定]
- 上游：↑ `INT-SAVE` · ↑ `需/11-world 第 6.2.2 节`（自动存档①）· `50-SEQ/53` S8 行（本批把"入口定义处 = B7"写实）
- 签名：`void SettleDailySummary(int64 AnchorSimSeconds)`
- 前置条件：S0~S7 已按 `53-daily-tick` 第 2 节跑完（本步是链尾，`I-7` 允许在此写盘）
- 后置条件：① **只读**地汇总当日结算面板数据（不写任何 `RUN-*`，符合 `53` 的 I-4「一步一权威」）② 投递 `RequestSave(DAILY_ANCHOR, AnchorSimSeconds)` ③ 由 `SEQ-SAVE-WRITE` 在链尾之后 flush（**不在 S8 内部直接写盘**，这样"S8 汇总"与"写盘"两件事的失败可分开报）
- 幂等 / 副作用：幂等键 = `AnchorSimSeconds`（与 `53` 的 S0／I-5 同一把键）⇒ 重放安全；拂晓相位档若已在同刻投过请求，本步的投递**被 001 短路**（D-5）
- 失败语义：汇总里带"N 项未完成"标记（`53` 第 3 节的桩计数）；写失败 ⇒ 链**不回滚**（`53` 第 3 节「存档点是唯一一致点」），报 `EVT-SAV-002`
- 调用方清单：`JOB-DAILY-TICK`（唯一，经 `53` 的步序）

### EVT-SAV-001 `OnSlotWritten` ｜ EVT-SAV-002 `OnSaveFault`  [契约已定]
- `EVT-SAV-001` 载荷：`{SlotId, SlotKind, Direction（WRITE/LOAD）, SchemaVersion, AtSimSeconds}` —— **只带身份与时刻**，不带"该怎么反应"（同 `62` 第 2.5 节的事件载荷纪律）；订阅方 `MOD-UI`（提示"已保存"）。
- `EVT-SAV-002` 载荷：`{SlotId, FaultKind（WRITE_FAILED/READ_FAILED/MIGRATE_MISSING/INVARIANT_VIOLATION/UNKNOWN_SECTION）, ReasonRowId}`；订阅方 `MOD-UI`（告警）与开发期日志。**禁止**任何模块据此改游戏状态（存档故障不是游戏事件）。

## 4. 备选与否决（详细比较见 `ADR-S-0013`，此处只留判定用的结论）

| 备选 | 否决代价 |
|---|---|
| 每个面自带独立版本链（七套 `SchemaVersion` 各自迁移） | 版本组合爆炸 + 两个事实源；`INV-07` 的"逐级只进不退"失去单一入口 → 否（D-2） |
| 存档直接序列化 UObject 图 | 引擎官方不推荐；引用重建不可控（`ARC-OWNERSHIP` D-7 备选表同条） |
| 增量／差分存档（只写变化的面） | 读档要先重放基线，坏一处即全链不可读；首版槽体积不构成瓶颈 → 否 |
| 每帧或每次结算后自动写盘 | 与 `I-7`／一致点定义直接冲突，且打开"半条链被读档"的窗口 → 否（D-5） |
| 实时计时器放进 `AnjiaoSim` 复用 `JOB-*` | 违 `ADR-S-0008` D-3 的实时秒禁令与 `GWT-TICK-04` 等价性 → 否（D-6） |
| 设置面（音量／按键）随进度槽存 | ↑ `第 6.2.1 节` 明写"与游戏进度分离，可跨存档共用"；随槽存会让每个档各自一套按键 → 否（D-4） |
| 读档时用默认值补齐一切错误（含坏档） | 静默造出一个"看起来成功"的新档 = 玩家丢档且无告警；与 `ADR-S-0012` D-1 的"禁默认值"同一条令 → 否（D-11） |
| 用 SQLite 承载槽 | `ADR-S-0006` D-4 的四个触发条件均未成立；零第三方依赖 → 否 |

## 5. 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `ADR-S-0006`（B1） | D-1~D-5 是它的**执行面**；本批未改其结论，只把"版本键只有一个"写实（其 D-3 的 header 自此是唯一迁移键） | 本批已在 `ADR-S-0013` 记等价说明 |
| `50-SEQ/51`（`SEQ-BOOT`／`SEQ-LOAD`／`SEQ-SAVE-WRITE`） | 本批把三条时序写实：启动断言（B6 交下的 D-1/D-4）+ 读档三段 + 写盘步序 | 本批已写实 |
| `50-SEQ/53` S8 | `API-SAV-DAILY` 由"入口定义处 = B7"转**写实**；`I-7` 补一句"flush 在链尾之后、由 `SEQ-SAVE-WRITE` 执行" | 本批已同步 |
| `01-MODULE-MAP` `MOD-SAV` 行 | `[未开工]` → `[契约已定]`；UE 形态列补进程级 Subsystem 与实时计时器归属 | 本批已同步 |
| `02-CONTRACT-REGISTRY` 第二节 | `API-SAV-*` 行填具体号 + 补 `RUN-SAVE-*`／面清单一行 | 本批已同步 |
| `60-DATA-MODEL/62`／`65`／`66` | 七处 `SchemaVersion`（**B7 当时计数；现为 18 处**，见 D-2 明细）的**语义列**改为"全局版本冗余副本、只用于校验"（字段、类型、writer、行数**全部不变**）；`62` 第 4 节「全局迁移脚本口径待 B7」改为指向本文件 D-2 与 `ADR-S-0013`；`61` 第 4 节「其余 `RUN-*` → 存档字段 + 版本号 + 迁移规则：待填」改为指向第 2 节面清单 | 本批已同步 |
| `60-DATA-MODEL/61` | 新增第 2.7 节 SAV 子集三条枚举（`TYP-SAVE-SLOT-KIND`／`TYP-SAVE-TRIGGER`／`TYP-MIGRATE-OUTCOME`）；**B10 补第 2.10 节的 `TYP-DIFFICULTY`**，第 2.3 节 header 的 `FName` 占位就此兑现 | 本批已同步；`TYP-DIFFICULTY` **B10 已同步** |
| `10-ARCH/12` D-2 | `MOD-SAV` 在 GameInstance 白名单里的地位由本批写实（存档会话状态 = 挂起请求集 + 索引缓存） | 已对齐，未改文 |
| `10-ARCH/13` 第 3 节 | **零新 `JOB-*`**：D-6 的实时计时器**不登记为 `JOB-*`**（它不产生结算、不进任务表），本批在该表加一行例外说明 | 本批已同步 |
| `10-ARCH/14`／`ADR-S-0012` | 兑现 B6 交下的三条：快照不是存档槽、填数值不递增版本、发号器必须落盘（D-9／D-3／D-10） | 已对齐 |
| B11/B12/B13 | 第 2.2 节的待交面（B8 已交 #13/#14、B9 已交 #15、B10 已交 #16/#17、B11 已交 #18、B12 已交 #19、**B13 已交 #20/#21，待交面清零**）：各自"加一行清单 + 递增版本 + 交迁移函数"（D-3 三件套）；**B13 的 `SEC-UNIQUE` #20（一面两 writer）+ `SEC-DUN` #21（一面两节点）+ `schema_version` 6→7 + `Migrate_v6_to_v7` 已交**（`ADR-S-0020` D-6，两面共用一次递增）；**死亡三选一时序 B13 已写实**（`50-SEQ/56`，`ADR-S-0016` D-3 推论二）；`SEC-ECON` #19 冻结保留不动 | 已在 `04-BACKLOG` 第二章逐行登记 |
| B16（第四层） | 唯一输入面 = 本文件第 2 节清单 + `60-DATA-MODEL` 各面的"持久化 = Y"列；**不得**从内容表字段派生存档列（`ADR-S-0012` D-4） | 本批已定 |
| 需求层 | **零改动**。本批未发现新的需求层缺口：`INT-SAVE` 已 `[已定]`，`6.2.1~6.2.4` 四节齐备；`save_version`（需求层词）与本层 `schema_version`（实现名）按**等价**处理并登记进 `91-GLOSSARY`，**不因此立号**（R7 消歧在本层内可完成，非跨库冲突） | 无 |

## 6. 可验证断言（交实装时转成自动化测试）

- **GWT-SAV-01**（拂晓双触发去重）：Given 首版日结算锚点与拂晓边界同刻（↑ `ADR-S-0008` D-4），When 一次跨日推进同时产生 `PHASE_CHANGE` 与 `DAILY_ANCHOR` 两个请求，Then **只写一次盘、自动槽只轮转一格**，`EVT-SAV-001` 恰发一次（D-5）。
- **GWT-SAV-02**（版本键唯一）：Given 任一存档，When 静态扫描迁移分派点，Then 只有 `RUN-SAVE-HEADER.SchemaVersion` 参与选函数；**18 处**面级 `SchemaVersion`（B13 起；原写"十五处"是 B12 口径，B16 校正留痕，逐分册明细见 D-2 与 `74` 第 3.1 节）只出现在校验分支（D-2）。
- **GWT-SAV-03**（三件套）：Given 某批次新增一个持久化字段，When 启动，Then 若第 2 节清单缺该行／版本未递增／该级迁移函数缺失，任一成立即断言失败并报出面名（D-3）。
- **GWT-SAV-04**（槽事实源唯一）：Given 列槽与轮转，When 静态扫描"有哪些槽"的存储点，Then 只有 `RUN-SAVE-INDEX` 一处（D-4）。
- **GWT-SAV-05**（实时秒隔离）：Given 全部模块，When grep `GetRealTimeSeconds|GetTimeSeconds|FTimerManager`，Then `AnjiaoSim` 命中 = 0，`AnjiaoSave` 命中 = 1（仅 D-6 的计时器）；且该计时器体内无任何 `RUN-*` 赋值（D-6）。
- **GWT-SAV-06**（硬核终结）：Given 一个 `bTerminated` 的硬核档，When 调 `API-SAV-004`，Then 拒绝载入并给出理由行 ID；`API-SAV-005` 仍列出它（只读纪念，D-8）。
- **GWT-SAV-07**（派生量零入档）：Given 一次写盘，When 检查载荷类型图与字段名集合，Then 不含任何 `AActor` 派生类型（对齐 `GWT-OWN-03`）、不含档位／合计／上限类字段名（D-9）。
- **GWT-SAV-08**（读档等价）：Given 存档 → 读档，When 比对读档前后的行 ID 集合、三压力当前值、`SimSeconds`、`NextInstanceId`、各域 `DrawsUsed`，Then 逐项相等（对齐 `GWT-OWN-04`；发号器不重算，D-10）。
- **GWT-SAV-09**（迁移是纯字段操作）：Given 任一 `Migrate_vN_to_vN+1`，When 静态扫描其体，Then 不含随机入口（`API-CHT-DIE`）、不含结算入口（`API-*-DAILY`／`API-CHT-DAMAGE`）、不含写盘（`API-SAV-002`）（`API-SAV-008`，↑ `INV-01`／`INV-02`）。
- **GWT-SAV-10**（坏档不静默）：Given 一个被截断的槽文件，When 读档，Then 先回退 `.bak`，仍失败则拒载并发 `EVT-SAV-002`，**不产生任何新档**（D-11）。
- **GWT-SAV-11**（战斗闸门单一读数 + 保守拒绝 + 完整判据，**B10 补、B14 完整**）：Given ① 门控持锁且当前动作 `bIsAttack` 为真 ② 门控空闲且无战斗锚点 ③ `MOD-INP` 未装配，When 分别调 `API-SAV-007`，Then ① 拒绝并给出理由行 ID、手动档不落盘、自动档挂起到下一个帧边界 ② 放行 ③ **拒绝 + Development 断言**（不得放行）；且全工程 grep "是否战斗中"的判据只出现在 `API-INP-005` 一处，`MOD-SAV` 内命中 = 0（D-7）。Given 玩家受敌对生物伤害（非持锁）经 `API-INP-007` 报锚点，When 调 `API-SAV-007`，Then 拒绝（完整判据含受击/索敌锚点，`ADR-S-0021` D-4）；Given 最后锚点后经过 `COMBAT-*` 脱战秒数且无新锚点，Then 放行。

## 7. 缺口与接缝（本批不越的部分）

| 项 | 处置 | 为什么不立号 |
|---|---|---|
| ✅已解除〔`ADR-0028`〕`OPEN-0227` 上限下调使当前值越界 | `API-SAV-004` 的读档校验**只断言报号、不截断**（与 `API-CHT-005`／`API-CHR-008` 同一口径） | 既有号，需求层未定"越界怎么处置"；本层择最保守的不动作 |
| ✅已解除〔`ADR-0028`〕`OPEN-0223` `RegenAccumulators` 分子宽度 | 字段照落盘（`int32` 定点分子），裁决后**只改该列宽度**，不触发迁移（值域含义不变，↑ `62` 第 4 节 B3 补记） | 既有号 |
| ✅已解除〔`ADR-0028`〕`OPEN-0225` `MaxHp` 上限式的"力量加成"项 | 上限**不入档**（现算），故本管线零影响；只影响读档后 `CurrentHp` 的越界校验能否成立 | 既有号 |
| ⛔`OPEN-0066` 品质是否并入堆叠 | 若裁"合并"，`Quantity` 语义变 ⇒ **裁决那批必须同批交 `Migrate_vN_to_vN+1`**（D-3 三件套的第③件在此的具体形态） | 既有号；本批只把"迁移义务落在谁身上"写死 |
| 战斗态读数（`API-SAV-007` 的来源） | **B10 已交、B14 写实完整判据**：`API-INP-005` 的 `bBlocksSave` 按 `INT-COMBAT-STATE` 三锚点 + 脱战现算，覆盖面**完整**（含"两次攻击之间""被怪追击"）；原"首版只覆盖下界"验收报告项**已关闭**（`ADR-S-0021` D-4）；读数缺失仍保守拒绝 + Development 断言 | 缺口已由 ✅已解除〔`ADR-0028`〕`OPEN-0238` 承载并裁决（需求库第二十七批第 16 条）⇒ 本文件**不另立号**；本层分工与判据均已闭合 |
| 简单模式"原地继续"的惩罚后果链 | 本批只定落点（走 `MOD-ECON`／`API-ITEM-002`，随机经 `API-CHT-DIE`）；**数值与递增 ↑ `第 6.2.3 节`**，一行不抄 | 需求层已给值 ⇒ 登记即造假缺口（同 `ADR-S-0010`/`0011` 的取证纪律） |
| 云存档／多设备同步／存档加密 | **首版不做**（`ADR-S-0006` 影响面同型）；若要做须新立 `ADR-S-*` | 需求层未要求 |
