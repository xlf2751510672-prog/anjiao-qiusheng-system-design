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
| 2026-11-10 | **B3：角色与三大压力（属性契约 + 三条派生档位状态机 + 快照结构）+ L4 回流新立 `OPEN-0223`（需求层第十七批）** | 新 `ADR-S-0009` · `CG-ATTR`(`API-CHR-001~013` `API-CHR-DAILY` `EVT-CHR-001~002`) · `SM-HUNGER` `SM-VIGOR` `SM-SANITY` · `MOD-CHR` · `ARC-TICK`(第 3.2/4 节 `JOB-PRESSURE-TICK`) · `SEQ-DAILY-TICK`(S4) · `TYP-ABILITY` `TYP-PRESSURE-*` `TYP-SANITY-POOL` `TYP-CONTRIBUTION-MODE` `TYP-REST-KIND` `TYP-ROUNDING-MODE`（`61` 第 2.2/2.3 节） · `RUN-CHR-ATTRIBUTES` `RUN-CHR-PRESSURES` `DT_PressureCfg`（`62` 第 2.8~2.11 节） + `DOC-CONTRACT-REGISTRY` `DOC-MODULE-MAP` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-ENTRY` `DOC-HANDOFF` `DOC-CHANGELOG-S` `DOC-TRACEABILITY`(脚本) | ① **新建 `ADR-S-0009`（已接受，98 行）**：`D-1` 节拍 = `JOB-PRESSURE-TICK`（T2）+ 每条周期只存**一个 next-due 绝对模拟秒**，`n = floor((SimSeconds − LastApplied)/Period)` **批量补算**（掉帧不丢、快进等价、读档免重建余数）；`D-2` 档位与效果**全派生不落盘**；`D-3` 理智以**贡献项列表为事实源**、"每池最优"只是可重算缓存（`Mode=INSTANT/SUSTAINED` 是本层 `[技术值]`）；`D-4` 属性实时值 = 基础值 + 修改器，**叠加求值外包 `MOD-CHT`**（本层零求值规则）、调整值**不钳上界**；`D-5` 恢复量走**定点累加器**，取整口径进表列；`D-6` 阈值/周期集中 `DT_PressureCfg`（每行带 `SourceRef`）；`D-7` 存档面只存"值 + 修改器 + 池项 + 绝对 next-due"。否决项：帧计数／每帧判档／档位入存储／`float` 余数／"先把取整拍成向下"。② `30-CONTRACT/32`（180 行）转 `[契约已定]`：14 条 API + 2 条 EVT 逐条签名／前后置／幂等／失败语义／调用方清单，`API-CHR-007` 定为**全工程唯一压力闸门**，`009`/`010`/`011` 三条留 `⛔`。③ `40-STATE/41`（76 行）转 `[契约已定]`：三机态集（6/2/5）+ 迁移表，触发源只有三类、守卫全部写成 `PRS-BAND-*`/`PRS-PERIOD-*` 行 ID + `↑`（**表内零数字**），六条禁区（态不落盘、跨多档只发一次沿、无守卫不迁移、禁跨压力直改、开工判定归 `MOD-BLD` 读 007、禁帧/实时秒驱动）。④ `20-MODULE/22`（132 行）转 `[契约已定]`：职责 6 条 + 禁止清单 8 条、16 行契约表、三件技术对象与宿主（数值归 Actor 组件、节拍归 World 服务、纯函数归 `AnjiaoCore`）、两个 `RUN-*` 的 writer 唯一、`JOB-PRESSURE-TICK` 调度表、`GWT-CHR-01~07`。⑤ `61-enums`（147 行）/`62-structs`（264 行）填 B3 子集（仍 `[设计中]`）：六条压力/属性枚举 + 五条辅助枚举（`TYP-ROUNDING-MODE` **只给三种备选形状、不择一**）、`TYP-ABILITY-MODIFIER`（禁加 `Order`/`StackRule`）、`TYP-SANITY-CONTRIBUTION`（`ExpireSimSeconds` 用 −1 表"无到期"）、`DT_PressureCfg` 六列；新增第 3b 节**逐条对账需求层角色存档八项**（本批承接 3 项，HP→B4，等级/经验/技能/职业/风格/能力次数→B4/B10）。⑥ `10-ARCH/13` 第 3.2 节登记 `JOB-PRESSURE-TICK`（T2 / World 级 / 定义处 `ADR-S-0009`），第 4 节加 `20-MODULE/22` 影响行。⑦ `50-SEQ/53` S4 的"入口定义处"由 `B3` 改指 `30-CONTRACT/32` 并写明幂等键 = S0 的 `AnchorSimSeconds`、**缺粮惩罚档数值归 `MOD-FOOD`（B5）**。⑧ **L4 回流**：`需/12-character 第 3.5.2 节` 的"取整 **[待定]**"与 `需/40-INTERFACE.md:85` 的"无接口级待定"相冲（需求层 R12），本层**不择一** → 需求库新立 `OPEN-0223`（Q 组第四项，四选项 A 定点累加／B 向下／C 向上／D 改公式，推荐 A），本层镜像 `97-OPEN-S` + 四处 `blocks` | `需/40-INTERFACE.md` 第二节 `INT-ATTR-MOD`/`INT-HUNGER`/`INT-VIGOR`/`INT-SANITY`/`INT-HUNGER-RATE`/`INT-SANITY-POOL`/`INT-WEIGHT-CAP`/`INT-RING-TIER`/`INT-AC` · `需/10-CORE/12-character.md` 第 3.1.2 节·第 3.5 节 · `需/11-world 第 6.2.1 节`（角色存档行） · `需/22-food 第 3.1 节`（日代谢 owner） · `需/21-building 第 3.3 节`（施工消耗 owner） · `INV-02` `INV-05` `INV-07` `FORM-STACK-01` · 用户 2026-11-10 批准 B3 施工清单 · 需求库第十七批（`52-OPEN` 新行） | 见下「B3 三份回执」 |
| 2026-11-10 | **`OPEN-0220` 裁决 A+C 落库（两库同批 · 需求层第十六批）** | `ADR-S-0008` `CG-TIME`（`API-WRL-004` `API-WRL-006`）`MOD-WRL`（第 8 节）`DOC-CONTRACT-REGISTRY` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-ENTRY` `DOC-HANDOFF` `DOC-CHANGELOG-S` | 用户 2026-11-10 对需求层 `OPEN-0220`（`需/23-ecology` 第 1.8 节两季"昼夜日照时长"vs `↑ INT-GAME-DAY` 固定昼夜口径）**选定 A+C**，本批把裁决写进两库并**解除本层全部 `⛔OPEN-0220`**：① 需求层新立 `ADR-0027`（含翻案路径）、`52-OPEN` 该号 ⏳→✅、`23-ecology` 第 1.8 节加**口径归属一句**（原数值行逐字保留 = R10）→ 计数 **182 / ✅143 / ❌7 / ⏳32**，需拍板回落 **1 项**（`OPEN-0179`）。② 本层**零签名改动**：`ADR-S-0008` 的 `blocks` 撤 `OPEN-0220`（仍留 `OPEN-0222`），其背景段的 `⚠ 待裁决` 改写成 `✅ 已裁决`、D-4 从"过渡实现"升为**正式口径**、复判第 1 条结案留痕；`30-CONTRACT/31` 的 `API-WRL-004`/`006` 两行 `⛔ 缺口` 转"**缺口已闭 ✅**"（翻案路径＝只给 `DT_GameCalendar` 加季列）；`20-MODULE/21` 第 8 节该行同步转正；`97-OPEN-S` 该号转 ✅（原文保留）、`ADR-S-0008` 行的 ⛔ 残留收为仅 `OPEN-0222`；`02-REGISTRY`/`04-BACKLOG` 的 `blocks` 与第三章缺口行去 `⛔`、第四章"等待用户"队列由 3 条收为 2 条并新增「已结案」栏；`00-ENTRY` 第 37 行与 `05-HANDOFF` 快照同步。**选项 C 的落点**（呈现层表现季节差）不在本层新增任何契约——它复用 `ADR-S-0007` 已接受的母材质参数通道，属 B17 资产波次的表现层工作 | `需/50-DECISION/51-ADR/ADR-0027.md`（新）· `需/50-DECISION/52-OPEN.md`（`OPEN-0220` ✅）· `需/20-SYSTEM/23-ecology.md` 第 1.8 节 · `需/40-INTERFACE.md` `INT-GAME-DAY` · 用户 2026-11-10 裁决指令 · 本层 L3/L4/L8 | 见下「`OPEN-0220` 落库三份回执」 |
| 2026-11-10 | **B2 收工后修订 + 新建过程件** | `DOC-HANDOFF`（新）+ `DOC-ENTRY` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-CHANGELOG-S` `OPEN-0221` 证据行 | ① **新建 `05-HANDOFF.md`**（`kind=meta`）：过程快照（两库 HEAD/计数/`[契约已定]` 清单）+ 下一步任务清单（任务一 = `OPEN-0220` 的 A+C 落库；任务二 = B3）+ 六条红线 + **下次开场话术**（可直接复制）。它只指路不重抄，规则源仍是需求库、进度源仍是 `04-BACKLOG`。② `00-ENTRY` 开工第一步、文件地图、换设备行三处指过来；`04-BACKLOG` 第四章指针同步。③ **证据计数订正**：`OPEN-0221` 的「区块」引用其分布栏本就列了 5 份（`23-ecology` 65 处 / `11-world` / `24-equip-item` / `40-INTERFACE` 定义体内 / `01-IMPACT`），结论句误写"跨 4 份"→ 两库共 7 处统一改 **5 份**并注明构成。④ 记录用户裁决：`OPEN-0220` **已选 A+C**（时钟固定口径 + 呈现层表季节差），**状态词保持 ⏳ 直到下一会话落库**（`97-OPEN-S` 与需求库 `52-OPEN`/`00-INDEX`/`PROJECT-BRIEF` 同痕，防止重复提问）；顺带修需求库 `PROJECT-BRIEF` 第四章滞后的 179/✅142/⏳30 与"跑到 B1"两处旧值 | `需/50-DECISION/52-OPEN.md`（`OPEN-0220`~`0222`）· 用户 2026-11-10 指令（A+C + 建过程文档）· 本层 L5/L8 | **回执**：本层 5 份文件（新建 1 + 治理同步 4）、需求库 4 份（`00-INDEX`/`PROJECT-BRIEF`/`52-OPEN`/`53-CHANGELOG`）；**零游戏数值改动、零契约签名改动**；`python3 tools/check.py` 退出码 **0**（62 份文件、接口覆盖 51/51、追溯矩阵 62 节点） |
| 2026-11-10 | **B2：时间与空间基准 + 昼夜/游戏日调度** | `ADR-S-0004` `ADR-S-0008` `ARC-TICK` `CG-TIME`(`API-WRL-001~012` `EVT-WRL-001~004`) `MOD-WRL` `SEQ-DAILY-TICK` `TYP-DAY-PHASE` `TYP-SEASON` `TYP-REGION-DIFFICULTY` `TYP-EXPIRY-CATEGORY` `RUN-GAME-CLOCK` `RUN-EXPIRY-QUEUE` + `DOC-CONTRACT-REGISTRY` `DOC-MODULE-MAP` `DOC-BACKLOG` `DOC-ENTRY` `DOC-OPEN-S` `DOC-GLOSSARY` | ① 新建 `ADR-S-0004`（**已接受**）：频率档 T0 帧内 / T1 10Hz / T2 1Hz / T3 游戏节拍 / T4 事件驱动 + 各档 `[技术值]` 预算；每个 `JOB-*` 必须声明档位，节拍一律用游戏时间（禁 `GetRealTimeSeconds`）。② 新建 `ADR-S-0008`（**已接受**）：唯一真源 = 累计 `int64 SimSeconds`，日序/时刻/相位/季全部纯派生；快进（休息）与逐帧推进**共用同一条结算链**；周期任务一律**绝对截止时刻**不用倒计时；存档面只存一个数。③ `10-ARCH/13` 由骨架升 `[契约已定]`：四件 `JOB-*`（CLOCK-ADVANCE/PHASE-TICK/DAILY-TICK/EXPIRY-TICK）+ 3.1 节五类到期 `EXP-*` + 3.2 节他批 `JOB-*` 登记表 + GWT-TICK-01~08（**GWT-TICK-02 = B2 完成判据**）。④ `30-CONTRACT/31` `[契约已定]`：12 条 API + 4 条 EVT 逐条签名/前后置/幂等/失败语义/调用方，`API-WRL-005` `010` 两条**只留接缝**。⑤ `61-enums` / `62-structs` 填时间空间面（设计中）：相位二值无第三态、键结构 floor 取整 + `GetTypeHash`、禁字符串拼键。⑥ `50-SEQ/53` `[契约已定]`：S0~S8 日结算步序 + 顺序不可调换的理由 + I-1~I-10 不变量。⑦ `20-MODULE/21` `[契约已定]`：职责/禁止清单、16 行契约清单、四件技术对象与宿主、`consumes="-"` 边界声明、三条缺口。⑧ 治理件全部同步（注册表 31 组填实号 + 两个 `JOB-*` 改登记为 `EXP-*` 类别留痕） | `需/40-INTERFACE.md` `INT-GAME-DAY`/`INT-UNIT-SCALE`/`INT-FOOTPRINT`/`INT-ZONE-DIFFICULTY`/`INT-SAVE` · `需/11-world 第 6.2.1~6.2.2 节` · `需/21-building 第 3.6.2/3.6.4 节` · `需/13-combat 第 2.3.8 节` · `需/23-ecology 第 1.8 节` · `需/30-DATA/30-SCHEMA.md` · `INV-01/02/04/07` | 见下「B2 三份回执」 |
| 2026-11-10 | **B1 补批：`OPEN-0218`/`0219` 闭环对齐** | `TYP-ASSET-*` `ARC-ASSET` `ADR-S-0007` `DOC-ENTRY` `DOC-BACKLOG` `DOC-OPEN-S` `DOC-GLOSSARY` | 需求层同用户裁决 → `ADR-0026` 新立第八类表 **`TAB-ASSETS`**（并回改三处幽灵列）。本层据此把"过渡实现"转**正式派生**：`64-asset-binding` 由 `[设计中]` 升 **`[契约已定]`**，绑定行改为**一行 = 一个业务行 × 一个呈现槽**（前 6 列与 `TAB-ASSETS` 一对一，后 8 列为本层 `[技术值]`），`TYP-ASSET-ID` 命名规则改从需求层 `ASSET_<域>_<row_ref>_<槽>`，第 3 节七行 `⛔OPEN-0218` **全部撤除**，新增 GWT-ABIND-05（重复槽行即导入失败）；`18-asset-pipeline` ⑤⑥ 环改为"改需求层那一行的 `final`/`status` → 重新生成 `DT_AssetBinding`"；`ADR-S-0007` 遗留前提清零；`97-OPEN-S`/`04-BACKLOG`/`00-ENTRY`/`91-GLOSSARY` 同步 | `需/ADR-0026` · `需/30-DATA/30-SCHEMA.md`（v2 `TAB-ASSETS`）· 用户 2026-11-10 授权（"按推荐处理，我给予你授权修"） | 见下「B1 补批三份回执」 |
| 2026-11-10 | **B1 架构 + 技术栈 + 资产** | `ARC-TOPOLOGY` `ARC-OWNERSHIP` `ARC-TOOLCHAIN` `ARC-ASSET` `TYP-ASSET-*` `ADR-S-0005` `ADR-S-0006` `ADR-S-0007` + `DOC-MODULE-MAP` `DOC-BACKLOG` `97-OPEN-S` `91-GLOSSARY` `DOC-ENTRY` | ① `11-process-topology` 由骨架升 `[契约已定]`：单进程、**6 个 C++ Module 的边界规则表 B-1…B-5**（含"`AnjiaoSim` 依赖表不含 UMG/Slate/EnhancedInput"）、3 个构建目标、World 切分与 `ULevelStreamingDynamic` 房间预制、插件白名单、World Partition 关闭 + 重开触发、唯一装配根。② `12-runtime-objects` `[契约已定]`：五级宿主表、GameInstance 只准放三样、GC 引用规则（`TObjectPtr`/`TWeakObjectPtr`/`TSoftObjectPtr`/行 ID+`TMap`）、生成权唯一写入方表、销毁与存档归属。③ 新增 `17-workstation-toolchain`：Mac 只管文档、Windows 只管代码，**Windows 技术栈钉值**（UE 5.8 / VS 2022 17.14+ / MSVC v14.50 / Win11 SDK 10.0.26100+）+ 装机校验命令 + 仓库初始化 + 日常命令。④ 新增 `18-asset-pipeline`：六阶段资产流水线、导入设置、**空槽兜底规则表（空槽永不崩）**、主材质 `M_AnjiaoStandard`、替换波次 W1–W6。⑤ 新增 `64-asset-binding` `[设计中]`：`TYP-ASSET-BINDING` 14 字段契约 + 7 类需求表→绑定键映射，每行标 `⛔OPEN-0218`。⑥ 三条 ADR 落 `已接受`：`0005` 工具链、`0006` 持久化（**无数据库**：`USaveGame` 版本化槽 + 逐级纯函数迁移 + 原子写 + `.bak`；SQLite 列为有触发条件的未来路径）、`0007` 资产策略（灰盒先行 + `asset_id` 绑定 + 台账驱动替换 + 9 项收货验收单） | `需/20-SYSTEM/21-building`（设施生成权）· `需/30-DATA/30-SCHEMA`（7 类表列契约）· `需/40-INTERFACE.md` `INT-SAVE`/`INT-SLOT`/`INT-BODY-SIZE` · `需/50-DECISION/52-OPEN.md`（`OPEN-0218`/`0219`）· 用户 2026-11-10 指令（Windows 技术栈 + 默认方块 + 后期逐个替换） | 见下「B1 三份回执」 |
| 2026-11-10 | **B0 建档** | `DOC-ENTRY` `DOC-MODULE-MAP` `DOC-CONTRACT-REGISTRY` `DOC-TRACEABILITY` `DOC-BACKLOG` `90-LAYER-RULES` `91-GLOSSARY` `ADR-S-0001` `ADR-S-0002` + 44 份骨架 | 建立系统设计层库：目录分区、L1–L10 派生规则、ID 命名空间、施工包预算、自足头格式、`tools/check.py`；模块清单从需求层 11 模块码派生并补 `UI/INP/SAV`；契约注册表覆盖需求层 41 个活接口（含 7 个 `[待立项]`） | `需/90-DOC-RULES.md`（R1/R3/R4/R11/R12/R13）· `需/01-IMPACT.md` 依赖图 · `需/40-INTERFACE.md` 接口全集 · `需/PROJECT-BRIEF.md` 方向三 | 本次**零数值写入**：本层不含任何需求值，只建锚点。已按 `01-MODULE-MAP` 依赖图复查 13 模块的上游 INT-*，逐个对照 `02-CONTRACT-REGISTRY` 分组，无遗漏、无重复定义。`⛔` 缺口 12 项已镜像进 `97-OPEN-S` |

## B3 三份回执（L8 · 2026-11-10 · 需求层第十七批同批）

**回执一 · 变更流水**：本层触碰 **14 份文件** = 内容件 8（**新建** `ADR-S-0009`；`30-CONTRACT/32`、`40-STATE/41`、`20-MODULE/22` 三件由 `[未开工]` 骨架转 **`[契约已定]`**；`10-ARCH/13` 登记 `JOB-PRESSURE-TICK` + 影响面；`50-SEQ/53` 的 S4 定义处写实；`60-DATA-MODEL/61`、`/62` 填 B3 子集，状态仍 `[设计中]`——两文件仍含 `⛔OPEN-0223`/`OPEN-0221`/`OPEN-0222` 接缝，不准整体转正）+ 治理件 6（`01-MODULE-MAP`、`02-CONTRACT-REGISTRY`、`04-BACKLOG`、`97-OPEN-S`、`00-ENTRY`、`05-HANDOFF`）+ 本文件；`03-TRACEABILITY` 由 `--trace` 重生成（非手改，L6）。**零删除**：三件骨架的模板列头全部沿用，只填内容；`02-CONTRACT-REGISTRY` 32 组旧行的"本层形态"从号段（`API-CHR-*`）填实为具体号，原六列口径保留。**命名更正一处**：注册表原登记 `RUN-PRIMARY-PRESSURES`、`SM-ENCUMBRANCE` 落在 32 组——前者按本批实际定义改为 **`RUN-CHR-PRESSURES`**（`62-structs` 第 2.9 节是唯一定义处，R1 单一事实源），后者**移出**本批（超载状态机归 B5 `MOD-ITEM`，本批只交 `API-CHR-005` 的上限查询）。需求库侧触碰 **4 份**（`52-OPEN` 新立 `OPEN-0223` + `00-INDEX` + `PROJECT-BRIEF` + `53-CHANGELOG`），由本批在需求库目录内完成，**需求层正文零改动**。

**回执二 · 待决状态迁移**：本层 **L4 新增 1 条**（提出方 = 系统设计层，已先进需求库 `52-OPEN` Q 组，需求层第十七批；计数 **182→183** / ✅143 / ❌7 / ⏳**32→33**，**需用户拍板仍 1 项** = `OPEN-0179`）：
- `OPEN-0223` 体力恢复式 `1 + (体质调整值 ÷ 5)` 的**取整口径**：`需/12-character 第 3.5.2 节` 明写 `[待定]`，而 `需/40-INTERFACE.md` 第二节声称"无接口级待定" → 需求层内部 R12 冲突，**本层不择一**（L3/L4）。四种口径（A 定点累加／B 向下／C 向上／D 改公式）由需求层 `52-OPEN` 列出，推荐 A。**本层处置** = 三种可能取值收敛为 `TYP-ROUNDING-MODE` 的三个成员 + `DT_PressureCfg.RoundingMode` 一列；缺值即 `SEQ-BOOT` 断言失败并报号（`GWT-ATTR-08`/`GWT-CHR-07`）。**不阻塞 B3**（扣减侧、档位、闸门、日代谢全部可交实装），只卡 `API-CHR-009` 恢复侧实装与 B7 的余数字段宽度。
- 本层**未新增、未关闭任何本层编号**（L10：待决号只存在于需求层）；`blocks` 新挂 `OPEN-0223` 四处 = `ADR-S-0009`、`30-CONTRACT/32`、`40-STATE/41`、`20-MODULE/22`，另 `61-enums`/`62-structs`/`02-REGISTRY` 的 `blocks` 增列同号。
- 既有项状态未动：`OPEN-0221`（区块边长）、`OPEN-0222`（季长）仍 `[待系统设计 · 需求层补定义体]`；`OPEN-0050`/`OPEN-0058`（理智分池数值）仍 ⏳，本批只把**容器与入口**定形、数值照旧留 `⛔`；`OPEN-0133`（体积轨）仍归 B5；`OPEN-0179` 仍等用户。
- 本层决策件迁移：`ADR-S-0009` **新增即已接受**（用户批准施工清单 = 授权按推荐口径推进）；`ADR-S-0003` 仍 `未立`（B14 才需要）。

**回执三 · 影响检查**：
1. **数值面（L1）**：本批写入的本层自有数值只有 `[技术值]` 一族（`JOB-PRESSURE-TICK` 的 T2 档与帧预算，来源 `ADR-S-0004`）。需求侧的阈值（饥饿五档、理智四档、上限式）、周期（恢复/黑暗/归零级联）、倍率（长休、单日封顶）**一律以 `PRS-BAND-*`/`PRS-PERIOD-*` 行 ID + `↑ INT-*` 出现**，`32`/`41`/`61`/`62` 四份文件内无一个裸数值；`GWT-ATTR-09` 把这条变成可 grep 的判据。
2. **接口面（L10 / 签名）**：**未新增任何 `INT-*`**；`INT-SANITY-POOL` 需求层仍 `[待立项]`，本层按规则**不代立**，只以接缝承接（`API-CHR-010`/`011` + `TYP-SANITY-CONTRIBUTION`）。`02-REGISTRY` 覆盖度不变（需求层活接口 **51 / 覆盖 51**），32 组由号段填实为 14 API + 2 EVT；`04-BACKLOG` 第三章新增一行 `OPEN-0223`。
3. **追溯面（L6）**：`--trace` 重生成 = **63 节点 / 83 条反向映射**（上批 62/81；+1 节点 = `ADR-S-0009`，+2 映射 = `MOD-CHR`/`ADR-S-0009` 新挂的 `INT-HUNGER-RATE`、`INT-SANITY-POOL`、`INV-05`、`FORM-STACK-01` 等）。本批上游触碰的 INT-* 反查下游：`INT-ATTR-MOD`、`INT-HUNGER/VIGOR/SANITY`、`INT-HUNGER-RATE`、`INT-SANITY-POOL`、`INT-RING-TIER`、`INT-AC`、`INT-WEIGHT-CAP` 共 8 个，其下游节点中**需同步并已同步 6 处** = `01-MODULE-MAP` 的 `MOD-CHR` 行、`02-REGISTRY` 32 组与横切件、`04-BACKLOG` 第二/三/四章、`10-ARCH/13` 第 4 节、`50-SEQ/53` S4、`97-OPEN-S` 第一/二章；其余为尚未开工批次（`MOD-CHT`/`MOD-MGC`/`MOD-FOOD`/`MOD-BLD`/`MOD-ECO`/`MOD-DUN`/`MOD-UI`/`SEQ-CHAR-CREATE`）与通配登记行，它们对本层的诉求只是"有一个唯一闸门可读"，B3 正是提供该保证的一批。
4. **ownership 守恒**：`RUN-CHR-ATTRIBUTES`/`RUN-CHR-PRESSURES` 的 writer 唯一 = `MOD-CHR`（`GWT-CHR-02` 的扫描判据）；档位/效果/调整值/负重上限/理智净变化**五量全部派生、零落盘**（`ADR-S-0009` D-2/D-7）；压力闸门只有 `API-CHR-007` 一个出口（`GWT-CHR-03`）。跨模块越界点已前置封堵：伤害只转 `API-CHT-DAMAGE`（`INV-02`）、随机只在 `MOD-CHT`（`INV-01`）、叠加求值只在外包服务（`FORM-STACK-01`）、日代谢数值 owner 在 `MOD-FOOD`。
5. **向下影响**：B4 拿到 `API-CHR-001`/`004` 的求值契约（首版 004 无人调用属预期）；B5 拿到 `API-CHR-008` 的口粮注入口与 `CauseId` 审计要求；B7 存档面按 D-7 只剩"值 + 修改器 + 池项 + 绝对 next-due"，迁移面与 B2 的"一个 `int64`"同构；B8/B11/B13 的开工/施法/刷怪闸门改为读 `007` 与订阅 `EVT-CHR-001`，**不需要各自缓存档位**。
6. **状态词（L7）**：本批转 `[契约已定]` 的 3 件（`CG-ATTR`、`SM-*` 三机、`MOD-CHR`）**可交 Windows 实装**，但 `61/62` 保持 `[设计中]` = 不准入实装（内含 `⛔`）；`ADR-S-0009` 用需求层 ADR 词表 `已接受`，非本层内容状态词。需求层 R4 的词只出现在 `↑`/状态列。
7. **机械校验**：`tools/check.py --trace` 后 `tools/check.py` 退出码 **0**（**63 份文件** / 需求层定位 OK / 51 接口全覆盖 / `L4-DANGLING` 无命中 / 提示项 0）。

## `OPEN-0220` 落库三份回执（L8 · 2026-11-10 · 需求层第十六批）

**回执一 · 变更流水**：上表「`OPEN-0220` 裁决 A+C 落库」行即完整流水。两库同批，本层触碰 **9 份文件** = 内容件 3（`ADR-S-0008` 状态叙述与复判条款、`30-CONTRACT/31-time-space` 两条 API 的接缝行、`20-MODULE/21-world` 第 8 节缺口行）+ 治理件 6（`02-CONTRACT-REGISTRY`、`04-BACKLOG`、`00-ENTRY`、`05-HANDOFF`、`97-OPEN-S`、本文件）；`03-TRACEABILITY` 由 `--trace` 重生成（非手改，L6）。需求库侧触碰 7 份（`ADR-0027` 新建 + `51-ADR/README` + `52-OPEN` + `53-CHANGELOG` + `23-ecology` 第 1.8 节 + `00-INDEX` + `PROJECT-BRIEF`），由本批在需求库目录内完成。**零删除**：`97-OPEN-S` 与 `52-OPEN` 的问题、证据、三个选项原文全部保留（R10/L8），只在状态与处置列写结论。本层**未新建文件、未新建节点**。

**回执二 · 待决状态迁移**：
- 需求层 `OPEN-0220`：⏳ 需用户拍板 → **✅ 已决**（用户 2026-11-10 择 **A+C**，决策件 `ADR-0027`）。`52-OPEN` 计数 **182 / ✅142→143 / ❌7 / ⏳33→32**；**需用户拍板由 2 项回落 1 项**（仅剩 `OPEN-0179`，已约定延后到样品跑完）。
- 本层 `blocks` 撤号：`ADR-S-0008`、`02-CONTRACT-REGISTRY`、`04-BACKLOG` 三处 HEAD 的 `blocks` 由含 `OPEN-0220` 改为不含（前两者仍留 `OPEN-0221`/`0222`/`0079`，BACKLOG 留 `OPEN-0179`）。`97-OPEN-S` 该号转 ✅、阻塞列改"无"；`ADR-S-0008` 行的 ⛔ 残留收为仅 `OPEN-0222`。
- 本层**其余 OPEN 状态未动**：`OPEN-0221`（区块尺寸）、`OPEN-0222`（季长）仍 `[待系统设计 · 需求层补定义体]`，`OPEN-0179` 仍等人拍板。本层本批**未新增、未关闭任何本层编号**（L10：待决号只在需求层存在）。
- `ADR-S-0008` 的 D-4 由"过渡实现"升为**正式口径**；它不是新决策，而是需求层裁决落到本层已有形状上——所以本层**没有为本批另立 `ADR-S-*`**。

**回执三 · 影响检查**：
1. **数值面（L1）**：本层零数值写入。昼夜时长仍只以 `↑ INT-GAME-DAY` 出现；`23-ecology` 第 1.8 节那行日照表留在需求库原处、逐字未改，本层不复制其值，因此**没有产生第二数值源**。选项 C（呈现层表季节差）复用 `ADR-S-0007` 已接受的母材质参数通道，属 B17 资产波次，**不在本层新增契约或字段**。
2. **接口面（L10 / 签名）**：**未新增 `INT-*`、未新增或改动任何 `API-*`/`EVT-*`/`TYP-*` 签名**。`API-WRL-004`/`006` 只把"⛔ 缺口"两行改为"缺口已闭 ✅"，返回类型、参数、前后置、幂等语义一字未动 → 实装侧无返工。翻案路径（若将来裁 B）＝ 只给 `DT_GameCalendar` 加季列，`MOD-WRL` 派生函数与所有 `JOB-*` 不变。
3. **追溯面（L6）**：本批无 `upstream` 变更（`ADR-S-0008` 的 `blocks` 属阻塞栏，不进追溯键），追溯矩阵重生成后节点数与反向映射数**与 B2 收工时一致（62 节点 / 81 条）**，说明既无孤儿也无重复登记。`02-CONTRACT-REGISTRY` 覆盖度未动（需求层活接口 51 / 覆盖 51）。
4. **下游同步检查**：逐一复查 `OPEN-0220` 在本层的全部命中点（`31-time-space`、`21-world` 第 8 节、`ADR-S-0008`、`97-OPEN-S`、`04-BACKLOG` 第三/四章、`00-ENTRY`、`05-HANDOFF`）——**共 9 处，全部已同步**，无遗留 `⛔OPEN-0220`。另检查 `60-DATA-MODEL/61`、`/62` 内三句"若 `OPEN-0220` 裁 B"：它们是**设计理由叙述**（说明为何把边界做成表行），不是接缝标记，按 L8 保留不动，不属未闭环缺口。
5. **四行下游节拍（需求层侧）**：`需/11-world` 第 6.2.2 节自动存档触发、`需/13-combat` 第 2.3.8 节"长休＝一夜"、`需/21-building` 第 3.6.2/3.6.4 节两处锚点、`INT-SC-TRAILEFFECT` 的夜间窗口——**四处全部不改**（这正是选 A 的判据），本层对应实现（`SEQ-DAILY-TICK`、`JOB-*` 绝对截止时刻）随之保持原形状。
6. **状态词（L7）**：本批无文件换档。`ADR-S-0008` 仍 `已接受`、`31-time-space`/`21-world` 仍 `契约已定`（本批只减少其 `⛔`，是收敛不是回退）、`61`/`62` 仍 `设计中`（仍含 `⛔OPEN-0221`/`0222`，**不准入实装**）。
7. **机械校验**：`tools/check.py --trace` 重生成 + `tools/check.py` 复跑，退出码 **0**（62 份文件 / 需求层定位 OK / 51 接口全覆盖 / `L4-DANGLING` 无命中）。

## B2 三份回执（L8）

**回执一 · 变更流水**：本层触碰 **15 份文件** = 内容件 8（新建 `ADR-S-0004`、`ADR-S-0008`；`10-ARCH/13`、`30-CONTRACT/31`、`50-SEQ/53`、`20-MODULE/21` 四件由 `[未开工]` 骨架转 **`[契约已定]`**；`60-DATA-MODEL/61`、`/62` 填时间空间面，状态 `[设计中]`——因为两文件还承载后续批次的枚举与结构体，不能整体转正）+ 治理件 7（`02-CONTRACT-REGISTRY`、`01-MODULE-MAP`、`04-BACKLOG`、`00-ENTRY`、`91-GLOSSARY`、`97-OPEN-S`、本文件）。**未删除任何节点**：两个旧 `JOB-*` 名称（腐坏、冷却）按 L10「号永不复用/不改派」原地留痕，改为 `JOB-EXPIRY-TICK` 的 `EXP-*` 类别。需求层侧本层**一字未改**，三条缺口以 L4 三步回需求库登记（见回执二）。

**回执二 · 待决状态迁移**：本批 **L4 新增 3 条**（提出方 = 系统设计层，已进需求库 `52-OPEN` 新立的 **Q 组**，需求层第十五批；计数 179→**182** / ✅142 / ❌7 / ⏳30→**33**，**需用户拍板由 1 项回到 2 项**）：
- `OPEN-0220` 两季日照表与"固定昼夜"口径不相容 → 本层**未择一**：按 `↑ INT-GAME-DAY` 出契约，边界全部落在 `DT_GameCalendar` 表行，用户若改口径 = 改表 + 重跑 `GWT-TICK-02`，签名不动。**不阻塞 B2**。（✅ **第十六批结案痕**：用户 2026-11-10 择 A+C → 需求层 `ADR-0027`，本层该号 `⛔` 已全部解除，见上「`OPEN-0220` 落库三份回执」。）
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
