<!--HEAD id="DOC-CHANGELOG-S" kind="map" status="框架已定" max_lines="400"
  upstream="INT-SAVE"
  req_src="需/50-DECISION/53-CHANGELOG.md"
  provides="-" consumes="-"
  load_with="00-ENTRY" blocks="-"
-->

# 98-CHANGELOG-S · 本层变更流水（新行在上）

> 格式与需求层 `53-CHANGELOG` 同构：日期 ｜ 批次 ｜ 触碰节点 ｜ 改了啥 ｜ 上游锚点 ｜ 追溯回执。**三份回执缺一不可**（L8）。

| 日期 | 批次 | 触碰节点 | 改动 | 上游锚点 | 追溯回执 |
|---|---|---|---|---|---|
| 2026-11-10 | **B2 收工后修订 + 新建过程件** | `DOC-HANDOFF`（新）+ `DOC-ENTRY` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-CHANGELOG-S` `OPEN-0221` 证据行 | ① **新建 `05-HANDOFF.md`**（`kind=meta`）：过程快照（两库 HEAD/计数/`[契约已定]` 清单）+ 下一步任务清单（任务一 = `OPEN-0220` 的 A+C 落库；任务二 = B3）+ 六条红线 + **下次开场话术**（可直接复制）。它只指路不重抄，规则源仍是需求库、进度源仍是 `04-BACKLOG`。② `00-ENTRY` 开工第一步、文件地图、换设备行三处指过来；`04-BACKLOG` 第四章指针同步。③ **证据计数订正**：`OPEN-0221` 的「区块」引用其分布栏本就列了 5 份（`23-ecology` 65 处 / `11-world` / `24-equip-item` / `40-INTERFACE` 定义体内 / `01-IMPACT`），结论句误写"跨 4 份"→ 两库共 7 处统一改 **5 份**并注明构成。④ 记录用户裁决：`OPEN-0220` **已选 A+C**（时钟固定口径 + 呈现层表季节差），**状态词保持 ⏳ 直到下一会话落库**（`97-OPEN-S` 与需求库 `52-OPEN`/`00-INDEX`/`PROJECT-BRIEF` 同痕，防止重复提问）；顺带修需求库 `PROJECT-BRIEF` 第四章滞后的 179/✅142/⏳30 与"跑到 B1"两处旧值 | `需/50-DECISION/52-OPEN.md`（`OPEN-0220`~`0222`）· 用户 2026-11-10 指令（A+C + 建过程文档）· 本层 L5/L8 | **回执**：本层 5 份文件（新建 1 + 治理同步 4）、需求库 4 份（`00-INDEX`/`PROJECT-BRIEF`/`52-OPEN`/`53-CHANGELOG`）；**零游戏数值改动、零契约签名改动**；`python3 tools/check.py` 退出码 **0**（62 份文件、接口覆盖 51/51、追溯矩阵 62 节点） |
| 2026-11-10 | **B2：时间与空间基准 + 昼夜/游戏日调度** | `ADR-S-0004` `ADR-S-0008` `ARC-TICK` `CG-TIME`(`API-WRL-001~012` `EVT-WRL-001~004`) `MOD-WRL` `SEQ-DAILY-TICK` `TYP-DAY-PHASE` `TYP-SEASON` `TYP-REGION-DIFFICULTY` `TYP-EXPIRY-CATEGORY` `RUN-GAME-CLOCK` `RUN-EXPIRY-QUEUE` + `DOC-CONTRACT-REGISTRY` `DOC-MODULE-MAP` `DOC-BACKLOG` `DOC-ENTRY` `DOC-OPEN-S` `DOC-GLOSSARY` | ① 新建 `ADR-S-0004`（**已接受**）：频率档 T0 帧内 / T1 10Hz / T2 1Hz / T3 游戏节拍 / T4 事件驱动 + 各档 `[技术值]` 预算；每个 `JOB-*` 必须声明档位，节拍一律用游戏时间（禁 `GetRealTimeSeconds`）。② 新建 `ADR-S-0008`（**已接受**）：唯一真源 = 累计 `int64 SimSeconds`，日序/时刻/相位/季全部纯派生；快进（休息）与逐帧推进**共用同一条结算链**；周期任务一律**绝对截止时刻**不用倒计时；存档面只存一个数。③ `10-ARCH/13` 由骨架升 `[契约已定]`：四件 `JOB-*`（CLOCK-ADVANCE/PHASE-TICK/DAILY-TICK/EXPIRY-TICK）+ 3.1 节五类到期 `EXP-*` + 3.2 节他批 `JOB-*` 登记表 + GWT-TICK-01~08（**GWT-TICK-02 = B2 完成判据**）。④ `30-CONTRACT/31` `[契约已定]`：12 条 API + 4 条 EVT 逐条签名/前后置/幂等/失败语义/调用方，`API-WRL-005` `010` 两条**只留接缝**。⑤ `61-enums` / `62-structs` 填时间空间面（设计中）：相位二值无第三态、键结构 floor 取整 + `GetTypeHash`、禁字符串拼键。⑥ `50-SEQ/53` `[契约已定]`：S0~S8 日结算步序 + 顺序不可调换的理由 + I-1~I-10 不变量。⑦ `20-MODULE/21` `[契约已定]`：职责/禁止清单、16 行契约清单、四件技术对象与宿主、`consumes="-"` 边界声明、三条缺口。⑧ 治理件全部同步（注册表 31 组填实号 + 两个 `JOB-*` 改登记为 `EXP-*` 类别留痕） | `需/40-INTERFACE.md` `INT-GAME-DAY`/`INT-UNIT-SCALE`/`INT-FOOTPRINT`/`INT-ZONE-DIFFICULTY`/`INT-SAVE` · `需/11-world 第 6.2.1~6.2.2 节` · `需/21-building 第 3.6.2/3.6.4 节` · `需/13-combat 第 2.3.8 节` · `需/23-ecology 第 1.8 节` · `需/30-DATA/30-SCHEMA.md` · `INV-01/02/04/07` | 见下「B2 三份回执」 |
| 2026-11-10 | **B1 补批：`OPEN-0218`/`0219` 闭环对齐** | `TYP-ASSET-*` `ARC-ASSET` `ADR-S-0007` `DOC-ENTRY` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-GLOSSARY` | 需求层同用户裁决 → `ADR-0026` 新立第八类表 **`TAB-ASSETS`**（并回改三处幽灵列）。本层据此把"过渡实现"转**正式派生**：`64-asset-binding` 由 `[设计中]` 升 **`[契约已定]`**，绑定行改为**一行 = 一个业务行 × 一个呈现槽**（前 6 列与 `TAB-ASSETS` 一对一，后 8 列为本层 `[技术值]`），`TYP-ASSET-ID` 命名规则改从需求层 `ASSET_<域>_<row_ref>_<槽>`，第 3 节七行 `⛔OPEN-0218` **全部撤除**，新增 GWT-ABIND-05（重复槽行即导入失败）；`18-asset-pipeline` ⑤⑥ 环改为"改需求层那一行的 `final`/`status` → 重新生成 `DT_AssetBinding`"；`ADR-S-0007` 遗留前提清零；`97-OPEN-S`/`04-BACKLOG`/`00-ENTRY`/`91-GLOSSARY` 同步 | `需/ADR-0026` · `需/30-DATA/30-SCHEMA.md`（v2 `TAB-ASSETS`）· 用户 2026-11-10 授权（"按推荐处理，我给予你授权修"） | 见下「B1 补批三份回执」 |
| 2026-11-10 | **B1 架构 + 技术栈 + 资产** | `ARC-TOPOLOGY` `ARC-OWNERSHIP` `ARC-TOOLCHAIN` `ARC-ASSET` `TYP-ASSET-*` `ADR-S-0005` `ADR-S-0006` `ADR-S-0007` + `DOC-MODULE-MAP` `DOC-BACKLOG` `97-OPEN-S` `91-GLOSSARY` `DOC-ENTRY` | ① `11-process-topology` 由骨架升 `[契约已定]`：单进程、**6 个 C++ Module 的边界规则表 B-1…B-5**（含"`AnjiaoSim` 依赖表不含 UMG/Slate/EnhancedInput"）、3 个构建目标、World 切分与 `ULevelStreamingDynamic` 房间预制、插件白名单、World Partition 关闭 + 重开触发、唯一装配根。② `12-runtime-objects` `[契约已定]`：五级宿主表、GameInstance 只准放三样、GC 引用规则（`TObjectPtr`/`TWeakObjectPtr`/`TSoftObjectPtr`/行 ID+`TMap`）、生成权唯一写入方表、销毁与存档归属。③ 新增 `17-workstation-toolchain`：Mac 只管文档、Windows 只管代码，**Windows 技术栈钉值**（UE 5.8 / VS 2022 17.14+ / MSVC v14.50 / Win11 SDK 10.0.26100+）+ 装机校验命令 + 仓库初始化 + 日常命令。④ 新增 `18-asset-pipeline`：六阶段资产流水线、导入设置、**空槽兜底规则表（空槽永不崩）**、主材质 `M_AnjiaoStandard`、替换波次 W1–W6。⑤ 新增 `64-asset-binding` `[设计中]`：`TYP-ASSET-BINDING` 14 字段契约 + 7 类需求表→绑定键映射，每行标 `⛔OPEN-0218`。⑥ 三条 ADR 落 `已接受`：`0005` 工具链、`0006` 持久化（**无数据库**：`USaveGame` 版本化槽 + 逐级纯函数迁移 + 原子写 + `.bak`；SQLite 列为有触发条件的未来路径）、`0007` 资产策略（灰盒先行 + `asset_id` 绑定 + 台账驱动替换 + 9 项收货验收单） | `需/20-SYSTEM/21-building`（设施生成权）· `需/30-DATA/30-SCHEMA`（7 类表列契约）· `需/40-INTERFACE.md` `INT-SAVE`/`INT-SLOT`/`INT-BODY-SIZE` · `需/50-DECISION/52-OPEN.md`（`OPEN-0218`/`0219`）· 用户 2026-11-10 指令（Windows 技术栈 + 默认方块 + 后期逐个替换） | 见下「B1 三份回执」 |
| 2026-11-10 | **B0 建档** | `DOC-ENTRY` `DOC-MODULE-MAP` `DOC-CONTRACT-REGISTRY` `DOC-TRACEABILITY` `DOC-BACKLOG` `90-LAYER-RULES` `91-GLOSSARY` `ADR-S-0001` `ADR-S-0002` + 44 份骨架 | 建立系统设计层库：目录分区、L1–L10 派生规则、ID 命名空间、施工包预算、自足头格式、`tools/check.py`；模块清单从需求层 11 模块码派生并补 `UI/INP/SAV`；契约注册表覆盖需求层 41 个活接口（含 7 个 `[待立项]`） | `需/90-DOC-RULES.md`（R1/R3/R4/R11/R12/R13）· `需/01-IMPACT.md` 依赖图 · `需/40-INTERFACE.md` 接口全集 · `需/PROJECT-BRIEF.md` 方向三 | 本次**零数值写入**：本层不含任何需求值，只建锚点。已按 `01-MODULE-MAP` 依赖图复查 13 模块的上游 INT-*，逐个对照 `02-CONTRACT-REGISTRY` 分组，无遗漏、无重复定义。`⛔` 缺口 12 项已镜像进 `97-OPEN-S` |

## B2 三份回执（L8）

**回执一 · 变更流水**：本层触碰 **15 份文件** = 内容件 8（新建 `ADR-S-0004`、`ADR-S-0008`；`10-ARCH/13`、`30-CONTRACT/31`、`50-SEQ/53`、`20-MODULE/21` 四件由 `[未开工]` 骨架转 **`[契约已定]`**；`60-DATA-MODEL/61`、`/62` 填时间空间面，状态 `[设计中]`——因为两文件还承载后续批次的枚举与结构体，不能整体转正）+ 治理件 7（`02-CONTRACT-REGISTRY`、`01-MODULE-MAP`、`04-BACKLOG`、`00-ENTRY`、`91-GLOSSARY`、`97-OPEN-S`、本文件）。**未删除任何节点**：两个旧 `JOB-*` 名称（腐坏、冷却）按 L10「号永不复用/不改派」原地留痕，改为 `JOB-EXPIRY-TICK` 的 `EXP-*` 类别。需求层侧本层**一字未改**，三条缺口以 L4 三步回需求库登记（见回执二）。

**回执二 · 待决状态迁移**：本批 **L4 新增 3 条**（提出方 = 系统设计层，已进需求库 `52-OPEN` 新立的 **Q 组**，需求层第十五批；计数 179→**182** / ✅142 / ❌7 / ⏳30→**33**，**需用户拍板由 1 项回到 2 项**）：
- `OPEN-0220` 两季日照表与"固定昼夜"口径不相容 → 本层**未择一**：按 `↑ INT-GAME-DAY` 出契约，边界全部落在 `DT_GameCalendar` 表行，用户若改口径 = 改表 + 重跑 `GWT-TICK-02`，签名不动。**不阻塞 B2**。
- `OPEN-0221` 「区块」**跨 5 份文档被引用**（内容/契约 4 份 + `01-IMPACT`；`需/23-ecology` 占 65 处，含 `INT-SC-TRAILEFFECT` 定义体本身），却无尺寸、未立项 → 本层只定**键的形状**，边长走表 + 启动断言（表空即失败并报号），**不准入实装**。**不阻塞 B2**（阻塞 B9 补刷、B13 地牢尺寸）。
- `OPEN-0222` 一季多少游戏日需求层从未定义 → `API-WRL-005`/`EVT-WRL-004`/`TYP-SEASON` 三处接缝，枚举**禁止加 `UNKNOWN` 成员**。**不阻塞 B2**。
本层决策件迁移：`ADR-S-0004` 未立 → **已接受**（解除 B2 的"帧预算无来源"阻塞）；`ADR-S-0008` **新增即已接受**；`ADR-S-0003` 仍 `未立`（B14 才需要）。

**回执三 · 影响检查**：
1. **数值面（L1）**：本批写入的技术数值全部落在两处 ADR 与 `ADR-S-0004` 表内并逐条标 `[技术值]`；对需求层的 48 分钟、2880 秒、06:00 锚点等一律以 `↑ INT-*` / `需/… 第 x 节` 引用形式出现，无第二事实源。**"06:00→21:00 为昼"是本层的表示选择**（`ADR-S-0008` D-4，三条对齐理由已列），不是对需求规则的重述。
2. **接口面（L10）**：**未新增任何 `INT-*`**；`OPEN-0221` 的缺口按规则回需求层建议立项，本层不自立 `INT-CHUNK`。`02-CONTRACT-REGISTRY` 覆盖度不变（需求层活接口 51 / 注册表覆盖 51），31 组由"号段"填实为 12 API + 4 EVT 的具体号。
3. **追溯面（L6）**：`tools/check.py --trace` 重生成 = **61 节点 / 81 条反向映射**。本批上游触碰 5 个 INT-*（`INT-GAME-DAY` 17、`INT-SAVE` 23、`INT-FOOTPRINT` 12、`INT-ZONE-DIFFICULTY` 10、`INT-UNIT-SCALE` 7 条下游），去重后**已检查 30 个下游节点**，其中 **7 处需同步（已同步）** = 注册表 31/34/36 组与横切件、模块地图 `MOD-WRL` 行、BACKLOG 第三章与第四、`00-ENTRY` 指针、`91-GLOSSARY`、`97-OPEN-S`；其余 23 处为尚未开工批次（`MOD-BLD`/`MOD-ECO`/`MOD-DUN`/`SEQ-BOOT`/`SEQ-EXTRACT` 及登记类通配行），**无需改动**：它们对本层的依赖是"有一个唯一时钟可查"，B2 正是提供该保证的一批。
4. **ownership 守恒**：`API-WRL-*` 全部落在 `UAnjiaoClockSubsystem`（进程级，`ARC-OWNERSHIP` D-2 白名单第①件）；`RUN-GAME-CLOCK.SimSeconds` 的 writer 唯一 = `MOD-WRL`。占地校验**移出**本模块（归 `API-BLD-*`，B8），使 D-4"只有 `MOD-BLD` 能 spawn 设施"与"占位判定在同处"保持单点。
5. **向下影响**：B7 存档面按 D-7 只存一个 `int64` + 一组绝对截止时刻，迁移面最小；B9/B11/B12 的周期任务改用 `API-WRL-007` 而非倒计时；B5 腐坏与 B11 冷却的 JOB 宿主已被统一到期队列吸收，各批只需登记 `EXP-*` 类别与权威入口，**不需要再各自定义节拍**。
6. **机械校验**：`tools/check.py --trace` 后 `tools/check.py` 退出码 **0**（61 份文件 / 需求层定位 OK / 51 接口全覆盖 / 提示项 0）。
7. **状态词（L7）**：本批转 `[契约已定]` 的 4 件（`ARC-TICK`、`CG-TIME`、`SEQ-DAILY-TICK`、`MOD-WRL`）**可交实装**；`61/62` 保持 `[设计中]` = **不准入实装**，因为其中 `TYP-SEASON`、`FAnjiaoChunkKey` 两条依赖 `⛔OPEN`。需求层的 R4 词只出现在 `↑` 标注列里。

## B1 补批三份回执（L8）

**回执一 · 变更流水**：本层触碰 **8 份文件** = 内容件 3（`60-DATA-MODEL/64` 升 `[契约已定]` 并改行形状、`10-ARCH/18` ⑤⑥ 环与影响面、`ADR-S-0007` 前提清零）+ 治理件 5（`00-ENTRY`、`04-BACKLOG`、`97-OPEN-S`、`91-GLOSSARY`、本文件）。**未新建任何文件、未删除任何文件**；需求层侧的 `TAB-ASSETS` 与三处幽灵列回改由**需求库会话**完成（`ADR-0026`），本层只承接、不代改需求库。

**回执二 · 待决状态迁移**：本层不自立待决编号（L10），故本批**零新增、零关闭**（本层视角）；镜像表 `97-OPEN-S` 第一章两行由 ⏳/待修复 → **✅已闭**（真源仍是需求层 `52-OPEN`：179 条 / ✅142 / ❌7 / ⏳30，需用户拍板仅剩 `OPEN-0179`）。`blocks` 字段本批从 `ADR-S-0007`、`ARC-ASSET`、`TYP-ASSET-*` 三处清零 → **本层当前无任何被 OPEN 卡住的已开工节点**。

**回执三 · 影响检查**：
1. **数值面**：零改动。本批未写任何 `[技术值]` 数字，`10-ARCH/17` 的"帧预算暂不定义（等 `ADR-S-0004`）"保持不变。
2. **接口面**：未新增 `INT-*`（L10）；`02-CONTRACT-REGISTRY` 覆盖度未动（需求层活接口 51 / 覆盖 51）。
3. **命名与形状**：`TYP-ASSET-BINDING` 行形状由"一行四槽列"改为"**一行一槽 + `SlotKind`**"，`AssetId` 命名规则改从需求层 `ASSET_<域>_<row_ref>_<槽>`，`Mesh`/`Icon`/`Sound`/`Vfx` 四个类型化列合并为一对 `FSoftObjectPath`（`Placeholder`/`Final`）+ 按槽 cast 的访问器，`Domain` 字段取消（由 `AssetId` 域段解析）。**影响面**：`18-asset-pipeline` ⑤⑥ 环（已同步）、B6 的 DataTable 生成器（尚未开工，无返工）、`GWT-ABIND-01~05`（已重写）。改形的唯一理由 = 与需求层权威表**一对一**，避免同一事实两种形状（L1）。
4. **追溯面**：`64-asset-binding` 的 `upstream` 新增 `TAB-ASSETS`（需求层已存在，`X-UNKNOWN` 通过），追溯矩阵重生成后 `TAB-ASSETS` 有唯一下游落点，无反复登记。
5. **状态词**：`TYP-ASSET-*` `设计中`→`契约已定`（L7 合法词），意味着该件**可交实装**；其余文件状态词不变。
6. **机械检查**：`tools/check.py --trace` 重生成 + `tools/check.py` 复跑，退出码 0（结果见提交说明）。
7. **边界守恒**：本批只引用需求层新表，未在本层复制 `TAB-ASSETS` 的行内容；`exposure_delta` 一类**作废留痕列仍不实现**（与需求层 `ADR-0006`/`0007`/`0012` 一致）。

## B1 三份回执（L8）

**回执一 · 变更流水**：上表 B1 行即完整流水（4 份 `10-ARCH` + 1 份 `60-DATA-MODEL` + 3 份 ADR 新建或升档，5 份治理/入口文件同步）。触碰节点全部为**架构与工程侧**，未写任何模块契约正文（`20-MODULE`/`30-CONTRACT`/`40-STATE`/`50-SEQ` 一律留 `[未开工]`，交 B2 起）。

**回执二 · 待决状态迁移**：本批**未关闭任何 OPEN**，也未在本层自创裁决。L4 三步回流 **2 条**（提出方 = 系统设计层，已登记进需求层 `52-OPEN` P 组，需求层计数 177→**179** / 开放 30→**32**）：
- `OPEN-0218` 内容表缺"资产绑定列"归属 → 需求层 `30-SCHEMA` 七表无承载列，本层 `64-asset-binding` 只能以 `⛔` 接缝过渡。**状态 ⏳需用户拍板**（推荐 A：新立 `TAB-ASSETS`）。
- `OPEN-0219` `TAB-FACILITIES` 幽灵列 `exposure_delta`（`INT-EXPOSURE` ❌作废）与 `wear_layer`（`ADR-0006` 已取消 L1）。**状态 `[待修复 · 非拍板]`**，等授权后回需求层改表头。
本层 `97-OPEN-S` 镜像同步，两条均标"不阻塞 B2"。`ADR-S-0003`（UI/INP 开工前提）、`ADR-S-0004`（帧预算/性能门槛）仍 `未立`，属后续批次。

**回执三 · 影响检查**：
1. **数值面**：本批零需求数值复述（L1）。技术栈版本号（5.8 / 17.14 / v14.50 / 10.0.26100+）是**工程选型事实**，不属需求层数值；`RUN-SAVE-HEADER.schema_version` 起始 1 标 `[技术值]`；帧预算**故意不写数字**（依赖 `ADR-S-0004`）。
2. **接口面**：本层**未新增任何 `INT-*`**（L10），`02-CONTRACT-REGISTRY` 覆盖度未动。
3. **引用面**：`18-asset-pipeline` / `64-asset-binding` 对 `TAB-ITEMS`/`TAB-RECIPES` 等只引行 ID 与列名，不复制内容；`10-ARCH/12` 的生成权条款全部指向 `MOD-BLD`/`MOD-ECO`/`MOD-DUN`/`MOD-ITEM` 现有模块码。
4. **实物面**：MacBook 侧只落文档，未安装 UE、未触碰任何 `.uasset`；装机清单与仓库初始化为 Windows 侧待办（批次 B18），交由用户在 Windows 执行并回填实测版本。
5. **向下影响**：`ADR-S-0006`（无数据库）与 `ADR-S-0007`（灰盒 + `asset_id`）会决定第四层存档 schema 与实装期的目录结构，二者已 `[契约已定]`，B2 起所有模块契约必须按 6-Module 边界与两词引用规则书写；违反视为编译期错误，不需再开评审。
6. **机械校验**：`tools/check.py --trace` 重生成追溯矩阵，`tools/check.py` 退出码 0（见提交前实测输出）。

## 沿革注记（不是变更，是决策留痕）

- **为什么不并入需求库**：需求库 18365 行、39 份文件，是"规则事实源"。本层是它的**派生物**，混库会让"规则"与"程序怎么长"互相污染，且需求库已有自己的 R 系列宪法与批次记账（`ADR-0002` 文档体系 v1）。分库 = 分层，两库各守一条派生方向。
- **为什么不复用需求层的 `INT-*` 当本层契约 ID**：`INT-*` 是**字段级语义**（负重上限是多少），`API-*` 是**调用级契约**（谁能查、返回什么、失败怎样）。混用会让 L3（不许在需求缺口处自创）失去机械可判定性。
- **为什么模块清单是 13 而不是 11**：`MOD-UI` / `MOD-INP` 需求层无系统稿，但"可运行"离不开输入与反馈 → 标 `↑可运行必需`（L2 例外档），且必须补 `ADR-S-0003` 才准开工。`MOD-SAV` 从 `INT-SAVE` 独立成模块，因为它是第四层的接口方。
- **本层唯一"框架已定"的东西是结构与规则**；44 份骨架文件全部 `[未开工]`，`[契约已定]` 为 0 —— 这是有意的：**结构先定，内容按批次填**，避免一次写完再返工。
