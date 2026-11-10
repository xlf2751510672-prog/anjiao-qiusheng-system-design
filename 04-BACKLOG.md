<!--HEAD id="DOC-BACKLOG" kind="map" status="框架已定" max_lines="160"
  upstream="INT-SAVE INT-GAME-DAY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-WEIGHT-CAP"
  req_src="需/PROJECT-BRIEF.md 需/00-INDEX.md"
  provides="-" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP" blocks="OPEN-0179 OPEN-0224 OPEN-0226 OPEN-0227 OPEN-0228 OPEN-0229 OPEN-0230"
-->

# 04-BACKLOG · 系统设计施工队列

> 工程很长，本表是**唯一进度事实源**（跨设备靠它，不靠记忆）。一行 = 一个可交付单元 = 一次会话的量。
> 用法：换设备/新会话开场，读本表"当前批次"一节即可接手。每完成一行：改状态 → 写 `98-CHANGELOG-S` 一行 → 跑 `tools/check.py`。

## 一、批次原则（为什么是这个顺序）

1. **红线优先**：`INV-01`（骰子唯一入口）/ `INV-02`（伤害唯一管线）/ `INV-07`（存档版本迁移）是全库不变量，实现越晚，各模块越会各写一套，返工代价最大 → 排在内容之前。
2. **基准先于内容**：时间/空间/属性三类基准是所有人的公共依赖，先冻结契约。
3. **对齐需求层"可运行"判据**：需求层用**五条基础链**（进游戏 / 建角色 / 采集 / 战斗 / 存档）判定可运行；本表批次直接按这五链排里程碑，链跑通 = 系统设计的阶段性验收。
4. **缺口回流优先**：发现需求层缺口（第三章）不阻塞时先记 `⛔` 接缝，继续往下；**阻塞时必须停下来走 L4 上报**，不在本层填空。

## 二、队列（B0 建档 / B1 架构与三项技术决策 / B2 时间空间基准 / B3 角色与三大压力 / B4 骰子与伤害管线 / B5 物品与容器 / B6 数据管线 / B7 存档管线 已完成，B8 起待做）

| 批次 | 交付件 | 施工包 | 上游锚点 | 完成判据（可机械/可测） | 状态 |
|---|---|---|---|---|---|
| **B0** | 建库 + 结构 + 宪法 + 注册表 + 校验脚本 | — | 需/`ADR-0002` 同型 | `tools/check.py` 在骨架上退出码 0 | ✅ 2026-11-10 |
| **B1** | UE 工程拓扑：Module/构建目标/World 划分 + 对象归属与生命周期 + 工具链/持久化/资产策略三项技术决策 | WP-1 + `10-ARCH/11,12` + `17,18` + `60-DATA-MODEL/64` | ↑`可运行必需` | `ADR-S-0002`/`0005`/`0006`/`0007` 已接受；`ARC-TOPOLOGY`/`ARC-OWNERSHIP` 每条决定都有唯一宿主与判据 | ✅ 2026-11-10 |
| **B2** | 时间与空间基准契约 + 昼夜/游戏日调度 | WP-3 `31` + WP-4 | `INT-GAME-DAY` `INT-UNIT-SCALE` `INT-FOOTPRINT` `INT-ZONE-DIFFICULTY` | `JOB-DAILY-TICK` 可测：推进 ↑ `INT-GAME-DAY` 一日之长 ⇒ 日序 +1、昼/夜事件各恰 1 次（判据本体 = `ARC-TICK` **GWT-TICK-02**，本层不重抄时长） | ✅ 2026-11-10 |
| **B3** | 角色与三大压力（属性函数 + 三状态机 + 快照结构） | WP-2 `MOD-CHR` + WP-4 `SM-*` | `INT-ATTR-MOD` `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-AC` `INT-HUNGER-RATE` | `API-CHR-002`/`012` 免构造 Actor 即可全覆盖单测（`GWT-CHR-01`）；三压力迁移表逐档有守卫且态不落盘（`40-STATE/41`）；快进与逐帧等价（`GWT-ATTR-05`）；理智分池接缝已标 `⛔INT-SANITY-POOL`，体力恢复取整口径回流为 `⛔OPEN-0223` | ✅ 2026-11-10 |
| **B4** | **骰子与伤害唯一管线**（含叠加统一服务） | WP-3 `33` + WP-2 `MOD-CHT`(20-MODULE/23) + `10-ARCH/16` `ARC-RNG` + `60-DATA-MODEL/65` | `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `FORM-STACK-01` `INV-01` `INV-02` | 契约侧：8 条 `API-CHT-*` + 2 条 `EVT-CHT-*` 有正文与 GWT；**7 条 `[契约已定]` 可交实装，`API-CHT-006` 按 L7 停在 `[设计中]`**（⛔`OPEN-0224`）。实装侧判据 = `GWT-CHT-01`（全库 grep 无第二处随机调用）`GWT-CHT-02`（无第二处伤害自算）`GWT-CHT-06`（同型压制只取最高且实现点唯一）`GWT-CHT-07`/`09`（缺值即断言报号，五处接缝都不猜值） | `[契约已定]` 2026-11-10 ★红线 · 第十九批二次回流后另有三处接缝（⛔`OPEN-0226`/`0227`/`0228`），可交实装的 7 条结论不变 |
| **B5** | 物品与容器：重量轨 + 堆叠接缝 + 耐久两层 | WP-2 `MOD-ITEM`(20-MODULE/29) + WP-3 `34` + `10-ARCH` 无新增 + `60-DATA-MODEL/66`（新建）+ `61-enums` 第 2.5 节 + `40-STATE/42`（转正）+ `40-STATE/47`（新建）+ `ADR-S-0011` | `INT-WEIGHT-CAP` `INT-STACK` `INT-SLOT` `INT-INVENTORY` `INT-DURA-MODEL` `INT-QUALITY-TIER` `INT-RARITY-LADDER` `INT-SPOILAGE-MODEL` `INT-SC-TRAILEFFECT` `INT-PROJECTILE` | 契约侧：19 条 `API-ITEM-*` + 5 条 `EVT-ITEM-*` 有正文与 GWT，**本组无整条不准入实装的契约条**（只有 `API-ITEM-011` 的 `TOOL_USE` 一条原因路径停在 `[设计中]`，⛔`OPEN-0230`）。判据 = `GWT-ITEM-01`（上限不复算：占用侧归本批、上限侧在 `API-CHR-005`，两处不各算一遍）`02`（耐久唯一 writer）`03`（派生量零落盘 + 无裸数值）`04`（零新 `JOB-*`，六类定时项全走 `EXP-SPOILAGE`）`05`（叠加外包 `API-CHT-003`）`06`（实例号确定性、发号器落盘）`07`（四组空列缺值即断言报号）`08`（损毁 ≠ 消失）`09`（逐帧／快进／读档三路径等价）`10`（**体积轨零字段**，`OPEN-0133`）；超载三档 `NORMAL`/`OVERLOADED`/`IMMOBILE` 可测，`IMMOBILE` = 千分比为 0 的比率贡献项而非第二套闸门 | `[契约已定]` 2026-11-10 ★第二十批回流两项（⛔`OPEN-0229` CW／WP 无接口条目与结算 owner、⛔`OPEN-0230` 工具次数轴两稿互指）；`OPEN-0229` **owner 已指派 = B9**（用户 2026-11-11；↑ `需/24-equip-item 第 2.6 节` 明写 CW 首版全量实装且为验收口径第一条，首版验收自此有归属批次） |
| **B6** | 数据管线：`30-DATA` → DataTable/RowStruct → 只读快照 | WP-1 + `10-ARCH/14`（`ARC-DATAPIPELINE` 转正）+ `60-DATA-MODEL/63`（转正·逐列映射）+ 新建 `ADR-S-0012`（加载与快照口径）+ `61-enums` 第 2.6 节（内容表派生枚举十条）+ `02-REGISTRY` §二 三行 | 需/`30-SCHEMA.md` `INV-08` `INV-07` | 需求层**七类业务表**逐列有 RowStruct 字段，或有一条带 `⛔OPEN-*` 的"首版不建字段"处置，两者必居其一（`GWT-DATA-01`；`TAB-ASSETS` 是八类表里的第八类，其逐列映射唯一落点在 `64`）；**运行时改表路径不存在**（`GWT-DATA-02`，快照只暴露 `const` 读数）；作废列不派生（`GWT-DATA-04`：`exposure_delta` 无字段、`wear_layer` 只两档）；B2~B5 四张已交表的**十处 `⛔` 空列接缝改动 = 0 行、填值 = 0 处**（`GWT-DATA-07`）；数值改动不迁存档（`GWT-DATA-06`，↑ `INV-07`） | ✅ 2026-11-11 · **只交「列与类型」**：行数据与 `⛔` 组之值归内容批次（B8/B9/B12/B13，口径 `ARC-DATAPIPELINE` D-2）。行数据导入的前置不在本批——需求层阶段二尚未把逐件内容拆进 `30-DATA` 表文件（`OPEN-0008` ✅已决-执行未开工），现存分册（`36a`/`36b`/`35`/`32`/`31-spells-*`）以 `#` 记行、列集 ⊄ `30-SCHEMA` ⇒ 本层判据只到"逐列有字段"，**不声称任何行已导入**，且**不新立号**。需求层 `30-SCHEMA` 四处陈旧表述 + `spoils`／`shelf_life` 同指两列 = 报告项，见 `98-CHANGELOG-S` 第二十二批（本批未动需求库） |
| **B7** | 存档管线 + 版本迁移规则 | WP-6 + `10-ARCH/15`（转正·面清单与 `API-SAV-*` 定义体）+ `50-SEQ/51`（`SEQ-BOOT`/`SEQ-LOAD`/`SEQ-SAVE-WRITE` 三条时序转正）+ 新建 `ADR-S-0013`（版本与迁移口径）+ `61-enums` 第 2.7 节（三条枚举）+ `02-REGISTRY` §二 四行 | `INT-SAVE` `INV-07` `INV-08` ↑`需/11-world 第 6.2.1~6.2.4 节` | 存档含版本号（`RUN-SAVE-HEADER.schema_version` 为**全局唯一版本键**）；改字段有迁移（`ADR-S-0013` D-3 七行判据 + D-2 逐级纯函数）；基础链"存档"跑通（`GWT-SAV-01~10` + `GWT-BOOT/LOAD/WRITE-01~11`）。**B6 交下的一句口径已落**：静态内容一律不进存档 ⇒ `RUN-CONTENT-SNAPSHOT` 不是存档槽、改表值不递增 `schema_version`（`GWT-SAV-07` 守派生量与档位零入档，↑ `ADR-S-0012` D-4、`GWT-DATA-06`）。**十二个已交面（`SEC-*`）进清单、七个待交面零字段**（`GWT-SAV-03` 的"三件套"断言只查已交面）；发号器与各域 `DrawsUsed` 逐字恢复、禁止重算（`GWT-SAV-08`，↑ `ADR-S-0011` D-7、`ADR-S-0010` D-1） | ✅ 2026-11-11 ★红线 · **零新增 `JOB-*`**（实时自动存档计时器是 `10-ARCH/13` 第 3.2 节登记的**唯一例外**，只产生存档请求、不进模拟层）；`S8 = API-SAV-DAILY` 已写实，`SEQ-DAILY-TICK` I-7 收紧为"全链 S0~S8 grep `Flush` = 0、全工程 = 1 处"；**需求层零改动**（`save_version` ≡ `schema_version` 按同义异名登记进 `91-GLOSSARY`，不新立号）；`API-SAV-007` 的战斗态读数**形状已定、来源待 B10**（↑ 第二章 B10 行第⑥件） |
| **B8** | 建造与生产链调度（设施状态机 + 驱动五类 + 工时）**+ `MOD-FOOD` 主体** | WP-2 `MOD-BLD` + WP-2 `MOD-FOOD`(`20-MODULE/27`) + WP-3 `36`（`API-BLD-*`）**+ 需新建 `30-CONTRACT/39`（`API-FOOD-*` 目前无归属组：注册表 31~38 八组不含 FOOD，B8 开工第一件事是建组并在 `02-REGISTRY` 补一行）** + WP-4 `SM-FACILITY-STATE`（`40-STATE/44`，**自 B5 起收为设施独占**；装备侧已独立到 `40-STATE/47`）+ WP-5 `SEQ-CRAFT`(`50-SEQ/55`) | `INT-DRIVE` `INT-TIER` `INT-FOOTPRINT` `INT-DURA-MODEL` `INT-CRAFT-MULT` `INT-SPOILAGE-MODEL` `INT-HUNGER-RATE` | 生产链输入→产出→消耗闭环（`INV-04` 净产出断言可测）；**占地校验 = 本批 `API-BLD-*`**（B2 已把键形状 `API-WRL-011` 交出来，判定不在 WRL）。**B5 交下四件**：① 维修的**执行**（锻打台／缝纫架、工时、驱动、体力节拍；报价求值已在 `API-ITEM-014`）② 弹药**回收产出**结算（消耗判定已在 `API-ITEM-017`）③ 仓储腐坏**减缓倍率值**（`SlowdownSourceRowId` 列已留）④ 装备**逐件抗性档位值**（`EQUIP` 渠道已打通，⛔`OPEN-0226`）。两侧**不得共用 HP／公式／状态机**（↑ `ADR-0006`）。**另加第⑤件＝`MOD-FOOD` 主体**（用户 2026-11-11 指派）：食谱与制作倍率（`INT-CRAFT-MULT`、`SEQ-CRAFT`）、食材三层腐坏**结算**（`INT-SPOILAGE-MODEL`，消费 `EVT-ITEM-004`；数据面 `RUN-SPOILAGE` 已由 B5 的 `API-ITEM-018` 交出）、日代谢与缺粮惩罚档的**数值 owner**（`INT-HUNGER-RATE`，B3 的 `API-CHR-008`/`-DAILY` 只留了注入口）——与 ③ 同批，否则减缓倍率值没有消费方。**料理增益位面不在本批**（`INT-BUFF-SLOT`／`EXP-BUFF` 归 B11，与法术增益同批定形，避免 B8 早于增益位结构） | `[未开工]` |
| **B9** | 生态：刷新/腐坏计时/索敌/采集路径 **+ CW／WP 失温结算（`OPEN-0229` 的 owner）** | WP-2 `MOD-ECO` + WP-3 `37` | `INT-BODY-SIZE` `INT-SC-TRAILEFFECT` `INT-SPOILAGE-MODEL` | 基础链"采集"跑通；`INT-HOSTILITY`/`-GATHER-METHOD`/`-CARCASS-SPOIL` 三处接缝已回流。**B5 交下三件**：① SC **结算**（`API-ECO-TRAIL` 消费 `API-ITEM-009` 的合计读数；口径 `OPEN-0175` ✅ 生态口径）② 尸体四阶段结算（订阅 `EVT-ITEM-004`，`RUN-SPOILAGE.Settler = MOD-ECO`）③ **CW／WP 的环境需求档 + 失温四档后果的判定与结算**（消费 `API-ITEM-010 GetThermalReadout()` 的只读合计、填 `DT_ItemCfg` 的 `CW-*`／`WP-*` 表行）。**`OPEN-0229` 的 owner = 本批**（用户 2026-11-11 指派；理由：`MOD-ECO` 已持群系与区域难度＝环境需求档的天然宿主）⇒ ↑ `需/24-equip-item 第 2.6 节` 要求的 CW 首版全量实装自此有归属批次；开工前需与 ⛔`OPEN-0228`（周期扣血是否走伤害管线）同批裁口径，两号的"扣 HP 走不走唯一入口"是同一句话 | `[未开工]` |
| **B10** | 战斗环与输入（动作锁定 + 站定判定 + 命中流程）**+ `MOD-CLS` 整卡（等级/经验/熟练/职业能力）** | WP-2 `MOD-CHT`/`MOD-INP` + WP-2 `MOD-CLS`(`20-MODULE/25`) + WP-3 `38`（`API-CLS-*` 半边；`API-DUN-*` 仍归 B13）+ WP-4 `SM-ACTION-LOCK` + WP-5 `SEQ-ATTACK` | `INT-ACTION-SPEED` `INT-STAND-STILL` `INT-PROFICIENCY` `INT-DAMAGE-TYPE` `INT-LEVEL-CAP` `INT-HALF-CASTER` | 基础链"战斗"跑通；投射物消耗一次判定（**消耗入口 B5 已交 `API-ITEM-017`，本批只做触发点**）。**B5 交下四件**：① 换装的**动作锁定与输入门控**（耗时读数已在 `API-ITEM-007`/`008` 的 `TYP-SWAP-QUOTE`）② 移速比率的**应用点**（`IMMOBILE` = 千分比 0 的贡献项，合算已在 `API-CHT-003`）③ "损毁件不可攻击"的判定（读数已在 `API-ITEM-012`）④ `API-CHT-006` 的优劣势输入位仍等 ⛔`OPEN-0024`。**另加第⑤件＝`MOD-CLS` 整卡**（用户 2026-11-11 指派）：等级与经验曲线（表驱动）、`INT-PROFICIENCY` 熟练加值、`INT-HALF-CASTER`、职业能力抗性＝`API-CHT-004` 的 `CLASS` 渠道（需求层唯一例外）。**放本批而不是 B11 的理由**：`INT-PROFICIENCY` 已是本批 upstream（命中流程要用），放 B11 会让本批没有定义方＝依赖倒置；且 `62-structs` 第 3b 节与 `22-character` 第 5 节**早已把 `MOD-CLS` 写作 B10**，本行只是把既有口径补进队列表。B11 只**读**本批交出的等级与半施法者读数。**另加第⑥件＝`API-SAV-007 GetCombatStateReadout()` 的来源**（B7 交下）：B7 只定了它的形状（返回"是否处于禁止存档的战斗态"的只读读数，缺失即保守拒绝 + Development 断言），**谁判定战斗态归本批**（`SM-ACTION-LOCK` 与命中流程都在本批），↑ `需/11-world 第 6.2.2 节` 硬规则①「战斗中禁止存档」自此有实现方 | `[未开工]` |
| **B11** | 法术：法术位/专注/冷却/DC/升环 **+ 增益位结构（法术与料理共用）** | WP-2 `MOD-MGC` + WP-2 `MOD-FOOD`(`20-MODULE/27`) 的**料理增益位面** + WP-3 `36`（`API-MGC-*`）+ WP-4 `SM-CONCENTRATION` | `INT-SPELL-SLOT` `INT-SPELL-DC` `INT-CONCENTRATION` `INT-SPELL-COOLDOWN` `INT-HALF-CASTER` `INT-BUFF-SLOT` | 专注互斥唯一；单法术 CD；建造侧不占法术位（`OPEN-0075`）。**`MOD-FOOD` 的增益位面归本批**（用户 2026-11-11 指派）：`INT-BUFF-SLOT` 的增益位结构 + `EXP-BUFF` 到期类别（`10-ARCH/13` 第 3.1 节已标 B11）+ 料理注入 `API-CHT-003`／撤销，与法术增益**同批定形**才能保证 `FORM-STACK-01` 全库仍只有一处合算实现；`MOD-FOOD` 的**其余三面**（食谱/制作倍率、腐坏结算、日代谢数值）在 B8。⛔`OPEN-0226`（固定减伤来源）与 ⛔`OPEN-0227`（上限下调截断）在本批只填表 | `[未开工]` |
| **B12** | 经济与聚落关系（定价服务 + 好感状态机 + 袭击判定） | WP-2 `MOD-ECON` + WP-3 `35` + WP-4 `SM-SETTLEMENT-RELATION` | `INT-PRICE*` `INT-FACTION-DIPLOMACY` | 买入/卖出/黑市走同一函数；袭击判定经 `API-CHT-DIE`（不旁路） | `[未开工]` |
| **B13** | 地牢与撤离（实例生成 + 四路压力接缝 + 撤离权威） | WP-2 `MOD-DUN` + WP-5 `SEQ-EXTRACT` | `INT-ZONE-DIFFICULTY` `SEQ-EXTRACT` `26-dungeon 第 5 节` | 基础链闭环：进地牢→耗时间/理智/负重/口粮→撤离保留或死亡三层容错 | `[未开工]` |
| **B14** | UI/HUD 最小反馈（只读 EVT 与快照） | WP-2 `MOD-UI` | ↑`可运行必需` | 三压力/负重/时间/伤害数字四项可读；无反向调用 | `[未开工]` 需 `ADR-S` |
| **B15** | 进游戏链贯通（启动→主界面→建角色→入世界） | WP-5 `SEQ-BOOT` `SEQ-CHAR-CREATE` | `需/12-character 第 3.1.2d 节` `INT-SAVE` | **五条基础链全绿 = 第二层收口**，转第三层落地 | `[未开工]` |
| **B16** | 第四层派生：`RUN-*` → 表结构 / 存档 schema | WP-6 | `INV-07` | 每个持久化字段可指回一个 `RUN-*` | `[未开工]` 后置 |
| **B17** | 资产替换队列（灰盒 L1 → 正式 L2/L3，分六波） | `10-ARCH/18` 第 5 节 + `60-DATA-MODEL/64` 台账 | ↑`可运行必需` · `ADR-S-0007` · 需求层 `TAB-ASSETS` | 每波 diff = 新增 `.uasset` + `TAB-ASSETS` 一行的 `final`/`status` + 台账一行，**无逻辑/数值改动**（GWT-ASSET-02） | `[未开工]` **贯穿**，B2 起与内容批次并行；进度只看 `status != 已替换` 的行数 |
| **B18** | Windows 工作站落地 + UE 工程仓库初始化（**用户侧动作**） | `10-ARCH/17` 第 2-3 节 | `ADR-S-0005` | `ADR-S-0005` D-1 版本实测列全部回填；`Build.bat` 与冒烟脚本跑通；LFS 跟踪生效 | `[未开工]` |

**里程碑判据**：B15 完成 = 需求层"可运行"目标在系统设计层有了完整技术契约支撑。

## 三、需求层缺口回流清单（本层不动手，只负责催）

| 缺口 | 上游 | 影响批次 | 本层做法 |
|---|---|---|---|
| ~~刀具定义缺失（归属已定、全库 grep 0 命中）~~ ✅ **已闭** | `OPEN-0041` `OPEN-0195`（**第五批 `ADR-0018` 结**：分册B §7.1 补 DT1 小刀／DT2 猎刀／DT3 剥皮刀，生态 §1.4.2 钩子改引行 ID，"只能取肉"降级为品质惩罚） | ~~B5~~ B9 | **B5 复核时撤除本行 ⛔**（原标注属状态漂移）；B9 采集路径直接引 DT1–DT3 行 ID，不再留接缝 |
| 逐层掉落概率表无人出 | `OPEN-0139` `OPEN-0176` | B13 | 先定 `API-DUN-LOOT` 输入形状，表待需求层 |
| 体积轨三件套未立项 | `OPEN-0133` | ~~B5~~ 已处理 | **B5 已落**：`TYP-VOLUME-TRACK ≡ NOT_IMPLEMENTED`、`RUN-INVENTORY` **零容积字段**（`GWT-ITEM-10` 守），首版只重量轨；关闭后**只加列不改签名** |
| 品质三档是否合并堆叠 | `OPEN-0066` `INT-QUALITY-TIER` | ~~B5~~ 已处理 | **B5 已落**：堆叠键做成 `(RowId, Quality, DuraState)` 三段 + `STACK-KEY-*` FLAG 行；关闭后**只改 FLAG**；若裁"合并"须同批出迁移（`INV-07`） |
| 理智分池与日增封顶数值 | `OPEN-0050` `OPEN-0058` `INT-SANITY-POOL` | B3 | 池结构与入口已定（`API-CHR-010`/`011` + `TYP-SANITY-CONTRIBUTION`），**值仍走表并逐行 `⛔`** |
| **体力恢复式 `1 + (体质调整值 ÷ 5)` 的取整口径 `[待定]`**（`需/12-character 第 3.5.2 节` 与 `需/40-INTERFACE.md` 的"无接口级待定"相冲；B3 按 L4 新立） | `OPEN-0223` | B3 ~~B7~~ **B7 已收口** | 接缝：口径进 `DT_PressureCfg.RoundingMode` 列 + `TYP-ROUNDING-MODE` 三备选形状；缺值即启动断言并报号（`GWT-ATTR-08`），**本层不择一**。**B7 处置**：`RegenAccumulators` 的 `int32` 定点分子**照落盘**（进面 `SEC-CHR-PRESSURE`），裁决后只改该列宽度、值域含义不变 ⇒ **不递增 `schema_version`、不出迁移函数**（↑ `ADR-S-0013` D-3） |
| **暴击与大失误三处语义未合成**（nat20 是否自动命中／大失误后果／暴击范围是否能力参数／倍率式／固定加值是否翻倍／必定暴击是否跳过命中——需求层三处各写一半；B4 按 L4 新立） | `OPEN-0224` | B4 B10 B13 | 接缝：六个问题全做成 `DT_CombatCfg` 的 `CRIT-*` 组参数，**本层一行不填**；`API-CHT-006` 按 L7 停在 `[设计中]`、不准入实装，缺值即 `SEQ-BOOT` 断言并报号（`GWT-CHT-07`） |
| **HP 上限式 2 级起的"力量加成"无定义体**（`需/15-class 第 2 节` 与 `需/12-character 第 3.1 节` 同句两读；B4 按 L4 新立） | `OPEN-0225` | B4 ~~B7~~ **B7 已收口** B10 | 接缝：该项进 `DT_CombatCfg` 的 `HP-TERM-STR` 组（空列）；**只卡 `API-CHT-005` 的上限侧**，`CurrentHp`／扣减／治疗／沿事件仍可交实装。**B7 处置**：`MaxHp` 是**派生量、不入档**（↑ `ADR-S-0010` D-3、`GWT-SAV-07`），故存档面零字段、迁移链零影响；本号只影响读档后 `CurrentHp` 的越界校验能否成立（口径正文在 `10-ARCH/15` 第 7 节） |
| 敌意/获取路径/尸体腐化三接口未立项 | `INT-HOSTILITY` `INT-GATHER-METHOD` `INT-CARCASS-SPOIL` | B9 | 枚举先不冻结，避免返工 |
| 黑市/浮动/餐馆溢价三接口 | `INT-BLACK-MARKET` `INT-DEMAND-DRIFT` `INT-RESTAURANT-PREMIUM` | B12 | 接缝 |
| 制作域账目未收敛（171 vs 213） | `OPEN-0179` ★需用户拍板 | B6 B8 | 数据管线按"表为准"设计，不受账目影响 |
| 保险定价与档次 | `OPEN-0203` | B13 | 接缝 |
| ~~**两季日照表与"固定昼夜"口径不相容**（B2 提出）~~ | ~~`OPEN-0220`~~ ✅ **已决**（2026-11-10 需求层 `ADR-0027` · 用户择 **A+C**） | B2 B9 | **`⛔` 已解除**：契约按 ↑ `INT-GAME-DAY` 出的固定相位由"过渡实现"升为**正式口径**，相位边界仍全在 `DT_GameCalendar` 行 `CAL-PHASE-*`（改口径 = 改表）；生态那张日照表降为呈现口径，其"季节差"走 `ADR-S-0007` 的母材质参数通道＝选项 C。**签名与实装形状一字未动** |
| **「区块」跨 5 份文档被引用却无尺寸、未立接口**（内容/契约 4 份 + `01-IMPACT`；`23-ecology` 占 65 处；B2 提出） | `OPEN-0221` | B2 B9 B13 | 只定键的**形状**（`FAnjiaoChunkKey`），边长走表 `CAL-SPACE-CHUNK`；表空 ⇒ 启动断言失败并报号，**不准入实装** |
| **一季多少游戏日从未定义**（B2 提出） | `OPEN-0222` | B2 B9 | 接缝：`API-WRL-005`/`EVT-WRL-004`/`TYP-SEASON` 三处占位，季长走表 `CAL-SEASON-*`，枚举禁加 `UNKNOWN` |
| ~~内容表无"资产绑定"列~~ ✅ **已闭** | 需求层 `OPEN-0218`（用户择 A → `ADR-0026` 新立 `TAB-ASSETS`） | B6 B17 | 权威源 = `TAB-ASSETS`；本层 `DT_AssetBinding` 由它生成，**一行 = 一个业务行 × 一个槽**，替换只改 `Final`/`Status`/`Tier` |
| ~~`TAB-FACILITIES` 两个幽灵列~~ ✅ **已闭** | 需求层 `OPEN-0219`（用户授权修 → `ADR-0026`） | B6 B8 | 需求层已回改（作废留痕 / 取值域收 `L2`·`L3`）；本层 B6 派生时**仍跳过 `exposure_delta` 这一作废留痕列** |
| **`INT-DAMAGE-PIPELINE` 第③步"固定减伤"无数值 owner**（B4 收尾发现，第十九批按 L4 新立） | `OPEN-0226` | B4 B8 B11 | 接缝：`RUN-CHT-MITIGATIONS` 减伤条目首版**空集** + `DT_CombatCfg` 的 `MITIG-*` 组空列；缺值即启动断言并报号（`GWT-CHT-09`），**不编来源表** |
| **上限下调时当前值是否自动截断，五量同型无条文**（同上） | `OPEN-0227` | B4 ~~B7~~ **B7 已收口** B11 | 接缝：`API-CHT-005`/`API-CHR-008` 固定"断言 + 报号、不静默截断"+ `DT_CombatCfg` 的 `TRUNC-*` 组空列。**B7 处置**：`API-SAV-004` 的读档不变式校验（`SEQ-LOAD` L10）**沿用同一口径**——越界即断言报号、不截断、不新建档，故 `ADR-S-0013` 的 `blocks` 只挂本号的读档回落侧；裁决后只填 `TRUNC-*` 表行，三条链的步序与签名一字不动 |
| **周期性状态扣血走不走伤害入口、类型实参填什么**（同上） | `OPEN-0228` | B4 B13 | 接缝：`MOD-CHR` → `API-CHT-DAMAGE` 的这条**调用路径**标 `[设计中]`；`TYP-DAMAGE-TYPE` **不加第 14 成员、不塞 `NONE`** |
| **保暖 CW／防水 WP 是跨四稿共享字段，却在 `40-INTERFACE` 没有条目 ⇒ 结算 owner 无依据**（装备给单件值、群系给需求档、建筑给热源、食物给耐冻增益；B5 按 L4 新立） | `OPEN-0229` | **B9（owner，用户 2026-11-11 指派）** B5 B8 B11 | 接缝：`API-ITEM-010` 只出**只读合计**（首版无合法消费方）、`DT_ItemCfg` 的 `CW-*`／`WP-*` 组**空列**、缺行即 `SEQ-BOOT` 断言并报号（`GWT-ITEM-07`）；**失温档判定与后果一律不实现**。↑ `需/24-equip-item 第 2.6 节` 明写 CW **首版全量实装**且为验收口径第一条 ⇒ 这曾是 B5 唯一使首版验收无法闭合的缺口；**owner 已指派 = B9**（第二章 B9 行第③件），首版验收自此有归属批次 |
| **「工具兼武器」的次数轴两稿互指、N 无值无 owner**（`需/24-equip-item 第 3.5 节` 引《建造》L3「每 N 次使用需磨」，而 `需/21-building` 无该条，且其「磨料」行反指"工具属装备耐久"；B5 按 L4 新立） | `OPEN-0230` | B5 B8 B14 | 接缝：`ToolUseCount` 字段**照落盘**、`TOOL-WEAR-*` 组**空列**，`API-ITEM-011` 的 **`TOOL_USE` 一条原因路径**标 `[设计中]`；**不猜 N、不猜磨料作用哪条轴**；百分比轴与其余十条原因不受影响（双轴分别显示口径牵连 B14） |

**B4 收尾时记为"未回流"的四项 · 第十九批取证分流结果**（用户当批限定回流范围＝`OPEN-0224`/`0225`，故先留观察；现按 L4 补齐）：
① 固定减伤无 owner → **已回流 `OPEN-0226`**；
② HP 归零之后的后果 → **不登记**：需求层已定（↑ `需/11-world 第 6.1 节`「归零即直接死亡，无濒死机制」＋该节三层容错）。本层原叙述"未在接口层定义"有误，已改；`EVT-CHT-002` 仍只发跨零沿、不播死亡结论，那是**层间分工**；
③ 上限下调是否截断 → **已回流 `OPEN-0227`**；
④ 同内容行多实例身份 → **不登记**：需求层已定"逐实例"（↑ `需/11-world 第 6.2.1 节` ＋ ↑ `需/23-ecology 第 1.3.1 节`），剩下的"运行时实例 id 形状"是本层工程问题，待 B10/B13 出一条 `ADR-S`（`65-structs-combat` 第 2.6 节口径已改）；
⑤（第十九批新查出的第五项）周期性扣血的管线归属与类型 → **已回流 `OPEN-0228`**。

**B5 收尾时的五项观察 · 第二十批取证分流结果**（判据同第十九批：真缺 → 回流；已定 → 不登记，登记即造假缺口）：
① CW／WP 无接口条目与结算 owner → **已回流 `OPEN-0229`**；
② 「工具兼武器」次数轴两稿互指、N 无值 → **已回流 `OPEN-0230`**；
③ 装备的**逐件身份** → **不登记**：需求层已定（↑ `需/11-world 第 6.2.1 节` 按 `equip_id` + 实例属性、品质与耐久逐件存）。剩下的"运行时实例号用什么形状"是本层工程问题 → `ADR-S-0011` D-7 自决（`int64` 单调、World 级发号、发号器落盘），并**接管**第十九批 ④ 留给 B10/B13 的那条 `ADR-S`（理由：背包／穿戴／腐坏三面都必须按实例寻址，等不到 B10；`65-structs-combat` 第 2.6 节指针已改）；
④ 维修的**设施、工时与体力口径** → **不登记**：需求层已定（↑ `需/24-equip-item 第 3.4.1 节` 明写锻打台／缝纫架、时间系数、体力同制作三成向上取整）。本层出纯函数报价（`API-ITEM-014`），**执行归 B8**；
⑤ **品质四档与材质五档的系数** → **不登记**：需求层已给全表（↑ `需/24-equip-item 第 1.3 节`／`第 1.4 节`，含五档材质的 AC 加值／耐久系数／保暖／SC）。本层 `TYP-QUALITY`／`TYP-MATERIAL-TIER` 只切符号、**一行值不抄**（R1/L1），逐件值归内容批次落表（B6 只派生**列与类型**，见 `ARC-DATAPIPELINE` D-2）。
另：B5 复核时发现本表「刀具定义缺失」一行的 ⛔ 属**状态漂移**（`OPEN-0041`/`OPEN-0195` 已由第五批 `ADR-0018` 结案），已按上表撤除并留痕。

## 四、当前批次指针（换设备看这里）

```
当前批次 = **B7 已完成**（2026-11-11 · 存档管线 + 版本迁移规则）：
           10-ARCH/15(→313 行) 与 50-SEQ/51(24→117 行) 双转 [契约已定]；新建 ADR-S-0013（D-1 全局唯一版本键 = RUN-SAVE-HEADER.schema_version，
           七处既有 SchemaVersion 降级为**冗余校验副本**（字段面／行数零变化，只改语义列）/ D-2 Migrate_vN_to_vN+1 逐级纯函数、只进不退、高版本拒载 /
           D-3 七行"改什么要不要递增版本"判据（填数值·改系数·改资产绑定·改日历表 = 不迁；增删改名·改枚举成员名·新增 SEC-* 面 = 迁 + 三件套）/
           D-4 迁移内禁一切结算入口·禁 API-CHT-DIE·禁 EVT-*（除 MOD-SAV 在返回后发的 EVT-SAV-002）；**凡不能由字段推出的量一律不落盘、读档后重算，
           唯一例外 = NextInstanceId 逐字恢复**（重算即复用旧号 ⇒ 串腐坏／串耐久／串预设）/ D-5 四档失败语义 + 默认值只能取该字段"单位／取值域"列声明的零值或空集）；
           15 第 2 节面清单 = **十二个已交面 SEC-CLOCK/EXPIRY/CHR-ATTR/CHR-PRESSURE/RNG/VITALS/MITIGATION/ITEM/INVENTORY/EQUIPPED/SPOILAGE/PRESET +
           七个待交面 SEC-WORLD(B9)/FACILITY(B8)/ECON(B12)/CLS(B10)/MGC(B11)/UNIQUE(B13)/DUN(B13)＝零字段**（L3：只登记纪律，不造字段）；
           API-SAV-001~010 + API-SAV-DAILY + EVT-SAV-001/002 定义体在 15 第 3 节（**不在 31~38 任一契约组**，号段由本批自己声明，L10）；
           三条时序 = SEQ-BOOT(B1~B9，含 B6 面清单自检与三条启动断言) / SEQ-LOAD(L1~L12) / SEQ-SAVE-WRITE(W1~W7)；
           61-enums 第 2.7 节补三条枚举（TYP-SAVE-SLOT-KIND 5 成员·唯一持久化者 / TYP-SAVE-TRIGGER 8 成员·PHASE_CHANGE 与 DAILY_ANCHOR **禁止合并**，
           合并即 GWT-SAV-01 失去存在理由 / TYP-MIGRATE-OUTCOME 4 成员·**禁加 PARTIAL**）；91-GLOSSARY 加 8 词 + 「存档」四段拆分 + save_version ≡ schema_version 同义异名登记；
           **零新增 JOB-***：实时自动存档计时器是 10-ARCH/13 第 3.2 节登记的**唯一例外**（跑实时钟、只能待在 AnjiaoSave／AnjiaoPresentation、只产生存档请求）；
           SEQ-DAILY-TICK S8 = API-SAV-DAILY 已写实，I-7 收紧为"全链 S0~S8 grep Flush = 0、全工程 = 1 处"；判据 = GWT-SAV-01~10 + GWT-BOOT/LOAD/WRITE-01~11；
           **需求层零改动、不新立号**（上一批 B6 报的四处 30-SCHEMA 陈旧表述仍等授权，见 ⑥）
下一步   = **B8**（建造与生产链调度 + MOD-FOOD 主体）——B7 交下三条口径：
           ① 新增任何持久化字段必须同批交"**三件套**"：15 第 2 节面清单一行 + schema_version 递增 + 该级 Migrate_* 函数，缺一即启动断言报出面名（GWT-SAV-03）；
              七个待交面**本批零字段**，B8 交 SEC-FACILITY、B9 交 SEC-WORLD、B10 交 SEC-CLS、B11 交 SEC-MGC、B12 交 SEC-ECON、B13 交 SEC-UNIQUE/SEC-DUN；
           ② 派生量零入档：档位／合计／上限／现算值一律不落盘（GWT-SAV-07），落盘即第二事实源；
           ③ B8 开工第一件事仍是**新建 30-CONTRACT/39**（API-FOOD-* 无归属组，用户 2026-11-11 指派 MOD-FOOD 主体归 B8）；**B8 另开会话**（用户约定）；
           另：API-SAV-007 的战斗态读数**形状已定、来源待 B10**（第二章 B10 行第⑥件）；B17 资产替换贯穿进行中（等 Windows 侧）；
           用户侧 B18（Windows 装机 + 建 UE 工程仓库）：机器据称已装好，
           回家在那台 Windows 的 Qoder 里按 10-ARCH/17 第 2 节逐条跑校验命令、
           把实测版本号回填到 ADR-S-0005 D-1 的「回填实测」列即可（本层无法远程读取）
等待用户 = ① 需求层 OPEN-0179（制作域账目，已同意延后到样品跑完）
           ② B18 的版本实测回填（不是决策，是数据）
           ~~③ **OPEN-0229 的 owner 指派**~~ → **用户 2026-11-11 已指派 = B9 生态批**（第二章 B9 行已写成交付件第③件 + 判据；
              理由：MOD-ECO 已持群系与区域难度＝环境需求档的天然宿主。B9 开工前需与 OPEN-0228 同批裁"扣 HP 走不走唯一管线"）
           ~~④ **MOD-FOOD(20-MODULE/27) 与 MOD-CLS(20-MODULE/25) 在本表无批次行**~~ → **用户 2026-11-11 已裁定，未新开 B5b**：
              MOD-CLS **整卡 = B10**（INT-PROFICIENCY 已是 B10 的 upstream，放 B11 会让 B10 无定义方＝依赖倒置；
              且 62-structs 第 3b 节与 22-character 第 5 节早已把它写作 B10，本次只是补进队列表）；
              MOD-FOOD **主体 = B8**（食谱与制作倍率／食材三层腐坏结算／日代谢与缺粮惩罚档数值 owner，与仓储减缓倍率值同批），
              **料理增益位面 = B11**（INT-BUFF-SLOT 与 EXP-BUFF 到期类别，10-ARCH/13 第 3.1 节已标 B11，与法术增益同批定形）。
              顺带查出一处**结构缺口**：`API-FOOD-*` 在 02-REGISTRY 的 31~38 八组里**无归属契约文件** ⇒ B8 开工第一件事是新建 `30-CONTRACT/39` 并补注册表一行
           ~~⑤ 需求库三处滞后（改需求库正文需用户授权，本层只报告不动手）~~ → **用户 2026-11-11 已授权，需求库「第二十一批」清完（提交 `6b72425`，共 19 处、零数值改动、零状态迁移）**：
              上报的 (a) `10-CORE/13-combat.md` 第 90.2 节两行 ⚠`OPEN-0079`、(b) `52-OPEN` 的 `OPEN-0179` 子行仍计已决的 `OPEN-0200`、(c) `40-INTERFACE.md` 的 SC「降低手段」行与文末自检末行 `OPEN-0175`、(d) `30-SCHEMA` 的 `TAB-EQUIPMENT.slot` 只挂 `OPEN-0097` 未记结论
              —— 这 6 处已改；需求库 grep 自查又清同类 13 处（`01-IMPACT` 七处、`40-INTERFACE` 另三处含 `INT-FACTION-DIPLOMACY`「待定」行仍挂的"A 级阻塞"句、`52-OPEN` L 组标题、`25-economy` 第 6 节末、`24-equip-item` 抬头状态行）。
              **对本层的影响 = 0**：B4/B5 早已按 ✅ 口径施工（`02-CONTRACT-REGISTRY` 第 34 组的陈旧 ⛔ 已在 B5 同批撤除）；`OPEN-0181` 的"A 级阻塞"解除后，B12 的 `INT-FACTION-DIPLOMACY` 侧不再有需求层挡路。
           ⑥ **B6（第二十二批）新报的 `需/30-DATA/30-SCHEMA.md` 四处陈旧表述 = 要不要改需求库，等你授权**（① `weight_kg` 行仍引 ❌作废的 `OPEN-0131`／② `slots`·`rarity`·`spoils` 三行仍挂已决的 `OPEN-0005`/`0004`/`0006`／③ `quality_tier` 写"三档"而权威为四档／④ `TAB-ITEMS.spoils` 与 `TAB-FOOD.shelf_life` 同指腐坏周期）。**对本层的影响 = 0，B7 已按现状收口、不阻塞 B8**：③ 本层已按四档切 `TYP-QUALITY`（`61` 第 2.6 节接缝说明），④ 两列各建字段、不合并不择一（`63` 第 3.2 节接缝；B7 侧两列同属一个面 `SEC-SPOILAGE`，同指不产生迁移），①② 属需求层状态留痕、本层只按 ✅ 口径施工
已结案   = 需求层 OPEN-0220（两季日照表 vs 固定昼夜）→ 用户 2026-11-10 择 **A+C**，两库均已落；
           需求层 OPEN-0223（体力恢复取整口径，B3 按 L4 新立）→ 需求库第十七批已登记，本层只留接缝；
           **需求层 OPEN-0079（骰子/伤害接口立项）→ 由需求层 ADR-0017 结案**，本层 B4 起解除三处陈旧 blocks；
           需求层 OPEN-0041 / OPEN-0195（刀具）→ 第五批 ADR-0018 结案，本层 B5 复核时撤除本表第三章的陈旧 ⛔；
           需求层 OPEN-0218 / OPEN-0219 已于 2026-11-10 闭环；
           ~~B4 四项"是否新立 OPEN-*"待用户裁定~~ → **第十九批已按取证裁定并落库**：新立 OPEN-0226/0227/0228 三项，
           另两项（HP 归零后果、多实例身份）取证后**判定需求层已定、不登记**（本层叙述同批改正）；
           ~~B5 五项观察~~ → **第二十批已按取证裁定并落库**：新立 OPEN-0229/0230 两项，
           另三项（逐件身份、维修设施与工时口径、品质四档与材质五档系数）取证后**判定需求层已定、不登记**；实例号形状由 ADR-S-0011 D-7 提前接管；
           **B7 把三项既有号的"存档侧"做完了**（OPEN-0223 定点分子照落盘·裁决后只改列宽不触发迁移 / OPEN-0225 MaxHp 是派生量·存档面零字段 /
           OPEN-0227 API-SAV-004 与 SEQ-LOAD L10 沿用"断言报号、不静默截断"）——三号本身仍 [未决]，只是本层等它们的那部分不再欠账；
不需拍板 = OPEN-0221（区块边长）、OPEN-0222（季长）、OPEN-0223（体力恢复取整）、OPEN-0225（HP 上限式的力量加成）、
           OPEN-0226（固定减伤的数值 owner）、OPEN-0227（上限下调是否截断）、OPEN-0228（周期扣血是否算伤害）、
           OPEN-0230（工具次数轴的 N 值与作用轴）、OPEN-0010/0026/0066/0133（体积轨四件套，均 [待实装期]）
           = 需求层自补型缺口，本层已按 ⛔ 接缝 + 启动断言处理，**不阻塞本层其余节点**；
           OPEN-0224（暴击与大失误）**阻塞 B4 的 API-CHT-006 一条**，OPEN-0228 只卡 MOD-CHR → API-CHT-DAMAGE 一条调用路径，
           OPEN-0230 只卡 API-ITEM-011 的 TOOL_USE 一条原因路径 —— 三处均已按 L7 停在 [设计中]，同样不需本层裁决；
           OPEN-0229 特殊：它不卡本层任何签名（读数早已产出），卡的是**别的批次没人接** → 2026-11-11 用户已指派 owner = **B9**，缺口自此有归属
接手入口 = 05-HANDOFF（过程快照 / 下一步任务清单 / 下次开场话术）——新会话先读它再读本表
```
