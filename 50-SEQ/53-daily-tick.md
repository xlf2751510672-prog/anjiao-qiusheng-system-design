# 时序：每游戏日节拍：代谢/衰减/产出/再生 ｜ `SEQ-DAILY-TICK`

<!--HEAD id="SEQ-DAILY-TICK" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-GAME-DAY INT-HUNGER-RATE INT-SPOILAGE-MODEL INT-DURA-MODEL INT-FACTION-DIPLOMACY INT-DAILY-BALANCE INT-SAVE INV-01 INV-02 INV-04 可运行必需"
  req_src="需/10-CORE/11-world.md 第 6.2 节 需/20-SYSTEM/21-building.md 第 3.6 节 需/20-SYSTEM/22-food.md 需/20-SYSTEM/23-ecology.md"
  provides="SEQ-DAILY-TICK" consumes="MOD-WRL MOD-FOOD MOD-CHR MOD-BLD MOD-ECO MOD-ECON MOD-MGC MOD-SAV"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 60-DATA-MODEL/61-enums.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 30-CONTRACT/31-time-space.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B2；2026-11-11 · **B7 只写实 S8 与 I-7**；2026-11-11 · **B8 写实 S2 的 `MOD-FOOD` 半边、S3 与 S6 的输入面**——步序、顺序理由与 S0~S1/S4~S5/S7 **零改动**，S3 只按 `ADR-S-0014` D-3 收窄措辞（L3 推进按维度分行），不构成 I-8 的调序；2026-11-11 · **B9 写实 S5 的 `API-ECO-DAILY`**，定义体 = `30-CONTRACT/37`——步序与顺序理由仍**零改动**，不构成 I-8 调序）。**本文件是日结算顺序的唯一权威**：`JOB-DAILY-TICK` 的执行体就是这张步序表（`ARC-TICK` D-7）。
> 本文件**不含任何规则与数值**：每步"做什么"由该模块的权威契约决定，本处只锁定**谁在什么时候被调用**、以及**步骤之间不可调换的理由**。
> 各步的入口 `API-*-DAILY` 是**本时序对各模块提出的要求**（必须存在、必须可重入、必须只写自己的 `RUN-*`）；其定义体归对应批次，见第 2 节末列。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **发起**：`JOB-DAILY-TICK`（进程级，`ARC-TICK` 第 3 节）——它本身不含规则，只做顺序与幂等。
- **广播**：`EVT-WRL-001 OnDayAdvanced`（载荷 `TYP-DAY-ADVANCED`）。
- **被调用方（按步序）**：`MOD-WRL`、`MOD-FOOD`、`MOD-MGC`、`MOD-BLD`、`MOD-CHR`、`MOD-ECO`、`MOD-ECON`、`MOD-SAV`。
- **不在本链**：每游戏夜结算（袭击概率，↑ `需/21-building 第 3.6.4 节`）走相位档 `JOB-PHASE-TICK` / `JOB-RAID-ROLL`——**故意不放进来**，否则一个周期被算两次（第 4 节 I-9）。🧊 **第三十一批阵营袭击冻结**（需求库 `ADR-0030` D-8／本层 `ADR-S-0019`）：`JOB-RAID-ROLL` 停跑，本注记留痕（第三十六批同步）。

## 2. 主路径（编号步骤，每步标注调用与归属）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 | 入口定义处 |
|---|---|---|---|---|---|
| **S0** | 幂等守卫：`AnchorSimSeconds` 未被处理过？ | `MOD-WRL` | 已处理 → 整链跳过并返回（**不报错**，重放安全） | ↑ `ARC-TICK` D-5 | 本批（`10-ARCH/13`） |
| **S1** | 广播"新的一天"并锁定当期日序 | `MOD-WRL` | 发 `EVT-WRL-001`；**日序在日界 00:00 已由派生自动 +1**（锚点 06:00 时读数即新日，本步不"递增"任何东西，只是广播与定格当期），`EVT-WRL-004`（跨季时）在此之后发 | ↑ `INT-GAME-DAY`；✅已解除〔`ADR-0028`〕`OPEN-0222` | 本批（`30-CONTRACT/31`） |
| **S2** | `API-FOOD-DAILY`（到期队列的腐坏类）+ `API-MGC-DAILY`（冷却/增益时限） | `MOD-FOOD` / `MOD-MGC` | 到期的变质、冷却结束、效果移除；库存条目数可断言**只减不增** | ↑ `INT-SPOILAGE-MODEL` `INT-SPELL-COOLDOWN` `INT-BUFF-SLOT` | **B8 已写实**（`MOD-FOOD` 侧＝`30-CONTRACT/39` 的 `API-FOOD-DAILY`；原标 B5，2026-11-11 用户裁定改）/ B11（`API-MGC-DAILY` 半边） |
| **S3** | `API-BLD-DAILY`（对账补算 + 损耗层 L2 每日税 + **L3 里触发标签为 `PER_PERIOD_DAY` 的维度**；B8 收窄，见 `ADR-S-0014` D-3 与 `61-enums` 第 2.8 节的 `TYP-WEAR-TRIGGER`——**L3 推进节拍按维度分行，不是「每日一次」**，`PER_OUTPUT`／`PER_USE`／`PER_SEASON` 三类各挂自己的入口） | `MOD-BLD` | 产出入库、耗材税与衰减推进；`INV-04` 净产出等式在本步后可断言 | ↑ `INT-DURA-MODEL` `INT-DRIVE` `INT-TIER` `INV-04` | **B8 已写实**（`30-CONTRACT/36`） |
| **S4** | `API-CHR-DAILY`（三大压力日推进：代谢/口粮消耗） | `MOD-CHR` | 饥饿/体力/理智按日变化；本步只保证"按 `PeriodNextDueSimSeconds` 补算到当期"（`ADR-S-0009` D-1，幂等键 = S0 的 `AnchorSimSeconds`）；**缺粮惩罚档的数值归 `MOD-FOOD`**，`MOD-CHR` 只接受其调用参数 | ↑ `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-HUNGER-RATE` | 本批（`30-CONTRACT/32`） |
| **S5** | `API-ECO-DAILY`（区块再生 / 枯竭恢复 / 补刷计时） | `MOD-ECO` | 各区块种群恢复或维持枯竭；⛔ 分母待 `OPEN-0221` | ↑ `需/23-ecology 第 1.7 节` `INT-SC-TRAILEFFECT` | **B9 已写实**（`30-CONTRACT/37` 的 `API-ECO-DAILY`） |
| **S6** | `API-BLD-DAILY-ASSESS`（F0–F3 规模判定 + 住所品质） | `MOD-BLD` | 两因子同时达标才升档；结果写 `SM-SETTLEMENT-RELATION` 的输入面 | ↑ `需/21-building 第 3.6.2 节` `第 6.3 节` `INT-FOOTPRINT` | **B8 已写实（只出输入面读数）** / B12（结论与 `SM-SETTLEMENT-RELATION` 写入） |
| **S7** 🧊冻结 | ~~`API-ECON-DAILY`（账单到期判定 / 欠费推进 / 跨档问询触发 / 限购窗口刷新）~~ | `MOD-ECON` | 🧊 冻结：收税/好感/限购/任务全面取消（需求库第三十一批 `ADR-0030` D-8），**S7 整步停 `[设计中]`、零副作用**（`API-ECON-DAILY` 冻结）；S6 的 F 档输入面仍产出（住所品质照常），但不再驱动账单。原文留痕，恢复须另走 ADR | ↑ `INT-FACTION-DIPLOMACY` `INT-PRICE` | **B12 已写实**〔🧊 第三十一批冻结〕 |
| **S8** | `API-SAV-DAILY SettleDailySummary`（结算面板汇总 **只读** → 投递 `RequestSave(DAILY_ANCHOR, AnchorSimSeconds)`） | `MOD-SAV` | 汇总数据只读、零 `RUN-*` 写入；**写盘不在 S8 内部**，由链尾之后的 `SEQ-SAVE-WRITE` 执行（"汇总"与"落盘"两件事的失败可分开报）；⚠ 首版锚点 06:00 = 拂晓 ⇒ 与 `JOB-PHASE-TICK` 的 `PHASE_CHANGE` 同刻，幂等键相等 ⇒ **只写一次、槽只轮转一次** | ↑ `INT-SAVE` `INV-07` · `ADR-S-0008` D-4 | **本批已写实**（`10-ARCH/15` 第 3 节） |

**顺序为何不可调换**（每条都是"反了会怎样"，不是偏好）：
- **S2 先于 S3**：产出计算必须知道"昨天剩多少还能用"，否则腐坏掉的口粮仍被计入产出结余。
- **S3 先于 S4**：口粮消耗必须面对"今天已产出的部分"。若 S4 在前，玩家每天看到"缺粮"再看到"进粮"，`INV-04` 的净产出闭环在面板上不可自证。
- **S4 先于 S6**：住所品质与规模判定读的是"当前存在的设施"，但欠费/降级后果依赖当日压力状态（理智联动条款），必须晚于压力结算。
- **S6 先于 S7**：保护费按 F 档计，档位在 S6 才最终确定。
- **S5 独立**：生态只读世界状态、不与经济互相依赖，因此可与 S2~S4 换序而不改结果——但**不写进契约**（一旦声明"可换序"，实现就会依赖它，等价性测试 GWT-DAILY-03 会失去意义）。
- **S8 必须在链尾**：见第 3 节。

## 3. 失败与回滚路径

| 情形 | 处置 | 是否入档 |
|---|---|---|
| 某步的实现入口尚未定义（B3~B12 未完成） | 该步**注册为桩**并显式记"未结算"计数；桩不得静默返回成功 | 计数入内存，Development 下面板可见 |
| 某步内部错误（越界、缺行、断言失败） | **Development：直接断言失败**（崩在链内比错到第二天更好查）；**Shipping：跳过该步、记录、继续后续步**，S8 的汇总里带"N 项未完成"标记 | 错误码入日志；**不入存档** |
| 链执行中崩溃（进程级） | **不回滚、不重放**：`SimSeconds` 已在 S1 之前越过锚点，但 S0 的幂等键**只在链尾成功后写入** → 下次读档从上一个存档点重跑整条链 | 存档点是唯一一致点 |
| 链超帧预算（`ADR-S-0004` D-1 的 T3 份额） | 视为**设计违例**，回到 ADR 的处置顺序（`ADR-S-0004` D-5）；**禁止**改成异步/跨帧（那会打开"半条链被读档"的窗口，见 I-1） | — |

**一致点定义**：本层的"一致点"= 上一次 S8 完成的存档。链内（S1~S7）**禁止调用任何存档写入口**——这是 I-7 的全部意义：存档读到的永远是整链之后的状态。**B7 补写实**：S8 只"汇总 + 投递请求"，真正的 `API-SAV-002 Flush()` 发生在**链尾之后的第一个帧边界**、由 `SEQ-SAVE-WRITE`（`50-SEQ/51` 第 2.3 节）执行——它仍是"整链之后"，一致点定义不变；全工程写盘点只有那一处（`10-ARCH/15` D-5 判定）。

## 4. 时序不变量（红线）

- **I-1 · 同帧完成**：S0→S8 在一次 T3 触发内顺序跑完，不跨帧、不异步、不分片。理由：跨帧就要处理"半途存/读档"，而需求层的存档语义里没有"半日"这个概念。
- **I-2 · 随机唯一入口**：链内任何随机（补刷抽样、袭击骰）只准经 `API-CHT-DIE`；`AnjiaoSim` 内出现第二处随机源 = 违 `INV-01`（对齐 `ARC-TOPOLOGY` GWT-TOPO-02）。
- **I-3 · 伤害唯一管线**：日结算造成的任何生命/耐久损失（如欠费后果、饥饿惩罚）走 `API-CHT-DAMAGE` / `SM-FACILITY-STATE` 的权威入口，不得在步内自算（`INV-02`）。
- **I-4 · 一步一权威**：每步只写自己模块的 `RUN-*`（`ARC-OWNERSHIP` D-5）。`JOB-DAILY-TICK` 自身**零业务写入**。
- **I-5 · 幂等**：同一 `AnchorSimSeconds` 至多结算一次；重放安全（S0）。禁止用"今天跑过了吗"的布尔位（读档后不可靠）。
- **I-6 · 快进等价**：快进 N 日 = 本链顺序跑 N 次，且结果与逐帧自然推进逐项一致（`ARC-TICK` GWT-TICK-04）。**推论**：链内不得读实时时钟、不得依赖帧号。
- **I-7 · 存档只在 S8**：S1~S7 内不得出现存档写入口（第 3 节一致点的前提）。**B7 后的精确形态**：S8 内也不得出现 `API-SAV-002 Flush()`——它只汇总与投递请求；写盘统一由 `SEQ-SAVE-WRITE` 在链尾之后执行（`10-ARCH/15` D-5 的"写盘时机红线"）。⇒ 判据从"S1~S7 内 grep 写入口 = 0"收紧为"**全链 S0~S8 内 grep `Flush` = 0，全工程 = 1 处**"。
- **I-8 · 顺序即契约**：调换任一步 = 改本文件 + 出 L8 三份回执 + 更新 `98-CHANGELOG-S`；不得由配置开关或代码顺序决定。
- **I-9 · 一周期一处结算**：需求层的每游戏日项在本链，每游戏夜项在相位档，每 7 日／30 日项走 `API-WRL-007` 的绝对截止时刻（`EXP-BILL`）。**同一规则文本不得在两三处各算一遍**（这是需求层 R1 在运行时面的形态）。
- **I-10 · 本链不含游戏规则**：链内出现需求层规则词（"保护费""理智下降多少""枯竭阈值"）作为常量或分支 → 违 L1，应下沉到该模块的权威契约。

## 5. 可运行验收（Given/When/Then，对齐需求层 R11）

- **GWT-DAILY-01**：Given 新游戏（`SimSeconds = 0`），When 推进 `↑ INT-GAME-DAY` 的一日之长，Then S0→S8 各执行 1 次、顺序与第 2 节编号一致、`EVT-WRL-001` 恰发 1 次。
- **GWT-DAILY-02**（幂等）：Given 同一 `AnchorSimSeconds`，When 连续投递两次日结算（模拟重放/快进重叠），Then 第二次在 S0 短路，链内各步调用计数为 0，且**不产生错误**。
- **GWT-DAILY-03**（等价性）：Given 同一初始存档，When 分别以「逐帧推进 3 日」与「`API-WRL-008` 一次快进 3 日」结算，Then 每一步的产出/消耗/判定结果与调用序列逐项相等（I-6）。
- **GWT-DAILY-04**（一致点）：Given 链在 S5 处被注入错误（测试桩），When 读档，Then 状态等于**上一次 S8 完成时**的存档，S5~S7 的效果不残留、也不重复计入。
- **GWT-DAILY-05**（红线）：Given 链内任一实现体，When 静态扫描 `FRand`/`FMath::RandRange` 与直接写 `RUN-CHR-PRESSURES` 的赋值点，Then 命中 = 0（I-2/I-4）。
- **GWT-DAILY-06**（接缝不越界）：Given `OPEN-0221`/`0222` 未关闭，When 启动，Then S5 的区块再生与 S1 的跨季广播各自报"接缝未回填"，**不得**以默认参数静默参与结算（L3）。
