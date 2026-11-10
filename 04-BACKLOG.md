<!--HEAD id="DOC-BACKLOG" kind="map" status="框架已定" max_lines="160"
  upstream="INT-SAVE INT-GAME-DAY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-WEIGHT-CAP"
  req_src="需/PROJECT-BRIEF.md 需/00-INDEX.md"
  provides="-" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP" blocks="OPEN-0179"
-->

# 04-BACKLOG · 系统设计施工队列

> 工程很长，本表是**唯一进度事实源**（跨设备靠它，不靠记忆）。一行 = 一个可交付单元 = 一次会话的量。
> 用法：换设备/新会话开场，读本表"当前批次"一节即可接手。每完成一行：改状态 → 写 `98-CHANGELOG-S` 一行 → 跑 `tools/check.py`。

## 一、批次原则（为什么是这个顺序）

1. **红线优先**：`INV-01`（骰子唯一入口）/ `INV-02`（伤害唯一管线）/ `INV-07`（存档版本迁移）是全库不变量，实现越晚，各模块越会各写一套，返工代价最大 → 排在内容之前。
2. **基准先于内容**：时间/空间/属性三类基准是所有人的公共依赖，先冻结契约。
3. **对齐需求层"可运行"判据**：需求层用**五条基础链**（进游戏 / 建角色 / 采集 / 战斗 / 存档）判定可运行；本表批次直接按这五链排里程碑，链跑通 = 系统设计的阶段性验收。
4. **缺口回流优先**：发现需求层缺口（第三章）不阻塞时先记 `⛔` 接缝，继续往下；**阻塞时必须停下来走 L4 上报**，不在本层填空。

## 二、队列（B0 建档 / B1 架构与三项技术决策 / B2 时间空间基准 / B3 角色与三大压力 / B4 骰子与伤害管线 已完成，B5 起待做）

| 批次 | 交付件 | 施工包 | 上游锚点 | 完成判据（可机械/可测） | 状态 |
|---|---|---|---|---|---|
| **B0** | 建库 + 结构 + 宪法 + 注册表 + 校验脚本 | — | 需/`ADR-0002` 同型 | `tools/check.py` 在骨架上退出码 0 | ✅ 2026-11-10 |
| **B1** | UE 工程拓扑：Module/构建目标/World 划分 + 对象归属与生命周期 + 工具链/持久化/资产策略三项技术决策 | WP-1 + `10-ARCH/11,12` + `17,18` + `60-DATA-MODEL/64` | ↑`可运行必需` | `ADR-S-0002`/`0005`/`0006`/`0007` 已接受；`ARC-TOPOLOGY`/`ARC-OWNERSHIP` 每条决定都有唯一宿主与判据 | ✅ 2026-11-10 |
| **B2** | 时间与空间基准契约 + 昼夜/游戏日调度 | WP-3 `31` + WP-4 | `INT-GAME-DAY` `INT-UNIT-SCALE` `INT-FOOTPRINT` `INT-ZONE-DIFFICULTY` | `JOB-DAILY-TICK` 可测：推进 ↑ `INT-GAME-DAY` 一日之长 ⇒ 日序 +1、昼/夜事件各恰 1 次（判据本体 = `ARC-TICK` **GWT-TICK-02**，本层不重抄时长） | ✅ 2026-11-10 |
| **B3** | 角色与三大压力（属性函数 + 三状态机 + 快照结构） | WP-2 `MOD-CHR` + WP-4 `SM-*` | `INT-ATTR-MOD` `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-AC` `INT-HUNGER-RATE` | `API-CHR-002`/`012` 免构造 Actor 即可全覆盖单测（`GWT-CHR-01`）；三压力迁移表逐档有守卫且态不落盘（`40-STATE/41`）；快进与逐帧等价（`GWT-ATTR-05`）；理智分池接缝已标 `⛔INT-SANITY-POOL`，体力恢复取整口径回流为 `⛔OPEN-0223` | ✅ 2026-11-10 |
| **B4** | **骰子与伤害唯一管线**（含叠加统一服务） | WP-3 `33` + WP-2 `MOD-CHT`(20-MODULE/23) + `10-ARCH/16` `ARC-RNG` + `60-DATA-MODEL/65` | `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `FORM-STACK-01` `INV-01` `INV-02` | 契约侧：8 条 `API-CHT-*` + 2 条 `EVT-CHT-*` 有正文与 GWT；**7 条 `[契约已定]` 可交实装，`API-CHT-006` 按 L7 停在 `[设计中]`**（⛔`OPEN-0224`）。实装侧判据 = `GWT-CHT-01`（全库 grep 无第二处随机调用）`GWT-CHT-02`（无第二处伤害自算）`GWT-CHT-06`（同型压制只取最高且实现点唯一） | `[契约已定]` 2026-11-10 ★红线 · 唯 `API-CHT-006` 待需求层合成暴击口径 |
| **B5** | 物品与容器：重量轨 + 堆叠接缝 + 耐久两层 | WP-2 `MOD-ITEM` + WP-3 `34` | `INT-WEIGHT-CAP` `INT-STACK` `INT-DURA-MODEL` `INT-RARITY-LADDER` | 超载惩罚三档可测；体积轨**不实现**只留接缝（`OPEN-0133`） | `[未开工]` |
| **B6** | 数据管线：`30-DATA` → DataTable/RowStruct → 只读快照 | WP-1 + `10-ARCH/14` + `60-DATA-MODEL/63` | 需/`30-SCHEMA.md` `INV-08` | 六类表列契约逐列有 RowStruct 字段；运行时改表路径不存在（L1） | `[未开工]` 可与 B3 并行 |
| **B7** | 存档管线 + 版本迁移规则 | WP-6 + `10-ARCH/15` | `INT-SAVE` `INV-07` | 存档含版本号；改字段有迁移；基础链"存档"跑通 | `[未开工]` ★红线 |
| **B8** | 建造与生产链调度（设施状态机 + 驱动五类 + 工时） | WP-2 `MOD-BLD` + WP-4 `SM-FACILITY-STATE` | `INT-DRIVE` `INT-TIER` `INT-FOOTPRINT` `INT-DURA-MODEL` | 生产链输入→产出→消耗闭环（`INV-04` 净产出断言可测）；**占地校验 = 本批 `API-BLD-*`**（B2 已把键形状 `API-WRL-011` 交出来，判定不在 WRL） | `[未开工]` |
| **B9** | 生态：刷新/腐坏计时/索敌/采集路径 | WP-2 `MOD-ECO` + WP-3 `37` | `INT-BODY-SIZE` `INT-SC-TRAILEFFECT` `INT-SPOILAGE-MODEL` | 基础链"采集"跑通；`INT-HOSTILITY`/`-GATHER-METHOD`/`-CARCASS-SPOIL` 三处接缝已回流 | `[未开工]` |
| **B10** | 战斗环与输入（动作锁定 + 站定判定 + 命中流程） | WP-2 `MOD-CHT`/`MOD-INP` + WP-4 `SM-ACTION-LOCK` + WP-5 `SEQ-ATTACK` | `INT-ACTION-SPEED` `INT-STAND-STILL` `INT-PROFICIENCY` `INT-DAMAGE-TYPE` | 基础链"战斗"跑通；投射物消耗一次判定 | `[未开工]` |
| **B11** | 法术：法术位/专注/冷却/DC/升环 | WP-2 `MOD-MGC` + WP-4 `SM-CONCENTRATION` | `INT-SPELL-SLOT` `INT-SPELL-DC` `INT-CONCENTRATION` `INT-SPELL-COOLDOWN` `INT-HALF-CASTER` | 专注互斥唯一；单法术 CD；建造侧不占法术位（`OPEN-0075`） | `[未开工]` |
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
| 刀具定义缺失（归属已定、全库 grep 0 命中） | `OPEN-0041` `OPEN-0195` | B5 B9 | 接缝 + 回流 L4 |
| 逐层掉落概率表无人出 | `OPEN-0139` `OPEN-0176` | B13 | 先定 `API-DUN-LOOT` 输入形状，表待需求层 |
| 体积轨三件套未立项 | `OPEN-0133` | B5 | **首版不实装**，代码不留半成品分支 |
| 品质三档是否合并堆叠 | `OPEN-0066` `INT-QUALITY-TIER` | B5 | 接缝 |
| 理智分池与日增封顶数值 | `OPEN-0050` `OPEN-0058` `INT-SANITY-POOL` | B3 | 池结构与入口已定（`API-CHR-010`/`011` + `TYP-SANITY-CONTRIBUTION`），**值仍走表并逐行 `⛔`** |
| **体力恢复式 `1 + (体质调整值 ÷ 5)` 的取整口径 `[待定]`**（`需/12-character 第 3.5.2 节` 与 `需/40-INTERFACE.md` 的"无接口级待定"相冲；B3 按 L4 新立） | `OPEN-0223` | B3 B7 | 接缝：口径进 `DT_PressureCfg.RoundingMode` 列 + `TYP-ROUNDING-MODE` 三备选形状；缺值即启动断言并报号（`GWT-ATTR-08`），**本层不择一** |
| **暴击与大失误三处语义未合成**（nat20 是否自动命中／大失误后果／暴击范围是否能力参数／倍率式／固定加值是否翻倍／必定暴击是否跳过命中——需求层三处各写一半；B4 按 L4 新立） | `OPEN-0224` | B4 B10 B13 | 接缝：六个问题全做成 `DT_CombatCfg` 的 `CRIT-*` 组参数，**本层一行不填**；`API-CHT-006` 按 L7 停在 `[设计中]`、不准入实装，缺值即 `SEQ-BOOT` 断言并报号（`GWT-CHT-07`） |
| **HP 上限式 2 级起的"力量加成"无定义体**（`需/15-class 第 2 节` 与 `需/12-character 第 3.1 节` 同句两读；B4 按 L4 新立） | `OPEN-0225` | B4 B7 B10 | 接缝：该项进 `DT_CombatCfg` 的 `HP-TERM-STR` 组（空列）；**只卡 `API-CHT-005` 的上限侧**，`CurrentHp`／扣减／治疗／沿事件仍可交实装 |
| 敌意/获取路径/尸体腐化三接口未立项 | `INT-HOSTILITY` `INT-GATHER-METHOD` `INT-CARCASS-SPOIL` | B9 | 枚举先不冻结，避免返工 |
| 黑市/浮动/餐馆溢价三接口 | `INT-BLACK-MARKET` `INT-DEMAND-DRIFT` `INT-RESTAURANT-PREMIUM` | B12 | 接缝 |
| 制作域账目未收敛（171 vs 213） | `OPEN-0179` ★需用户拍板 | B6 B8 | 数据管线按"表为准"设计，不受账目影响 |
| 保险定价与档次 | `OPEN-0203` | B13 | 接缝 |
| ~~**两季日照表与"固定昼夜"口径不相容**（B2 提出）~~ | ~~`OPEN-0220`~~ ✅ **已决**（2026-11-10 需求层 `ADR-0027` · 用户择 **A+C**） | B2 B9 | **`⛔` 已解除**：契约按 ↑ `INT-GAME-DAY` 出的固定相位由"过渡实现"升为**正式口径**，相位边界仍全在 `DT_GameCalendar` 行 `CAL-PHASE-*`（改口径 = 改表）；生态那张日照表降为呈现口径，其"季节差"走 `ADR-S-0007` 的母材质参数通道＝选项 C。**签名与实装形状一字未动** |
| **「区块」跨 5 份文档被引用却无尺寸、未立接口**（内容/契约 4 份 + `01-IMPACT`；`23-ecology` 占 65 处；B2 提出） | `OPEN-0221` | B2 B9 B13 | 只定键的**形状**（`FAnjiaoChunkKey`），边长走表 `CAL-SPACE-CHUNK`；表空 ⇒ 启动断言失败并报号，**不准入实装** |
| **一季多少游戏日从未定义**（B2 提出） | `OPEN-0222` | B2 B9 | 接缝：`API-WRL-005`/`EVT-WRL-004`/`TYP-SEASON` 三处占位，季长走表 `CAL-SEASON-*`，枚举禁加 `UNKNOWN` |
| ~~内容表无"资产绑定"列~~ ✅ **已闭** | 需求层 `OPEN-0218`（用户择 A → `ADR-0026` 新立 `TAB-ASSETS`） | B6 B17 | 权威源 = `TAB-ASSETS`；本层 `DT_AssetBinding` 由它生成，**一行 = 一个业务行 × 一个槽**，替换只改 `Final`/`Status`/`Tier` |
| ~~`TAB-FACILITIES` 两个幽灵列~~ ✅ **已闭** | 需求层 `OPEN-0219`（用户授权修 → `ADR-0026`） | B6 B8 | 需求层已回改（作废留痕 / 取值域收 `L2`·`L3`）；本层 B6 派生时**仍跳过 `exposure_delta` 这一作废留痕列** |

**B4 发现、按用户限定未回流的四项**（2026-11-10 · 只在本层记为"接缝 + 观察项"，是否新立 `OPEN-*` 等用户裁定）：
① `INT-DAMAGE-PIPELINE` 第③步"固定减伤"无数值 owner ⇒ `RUN-CHT-MITIGATIONS` 首版为空集；
② HP 归零之后的后果（倒下／死亡／重伤）需求层未在接口层定义 ⇒ `EVT-CHT-002` 只发跨零沿、**不发死亡结论**；
③ 上限下调时当前值是否自动截断未定 ⇒ `API-CHT-005` 断言并报号、**不自动截断**（`ADR-S-0010` D-3 观察项）；
④ 同内容行多实例（两把同型号武器／两只同名怪）的身份形状未定 ⇒ `FName` 行 ID 不足以区分，B10/B13 需要时**只加一列 `InstanceOrdinal`**（`65-structs-combat` 第 2.6 节 ⛔ 条）。

## 四、当前批次指针（换设备看这里）

```
当前批次 = **B4 已完成**（2026-11-10 · 骰子与伤害唯一管线 + 叠加统一服务，红线 INV-01/INV-02）：
           ADR-S-0010（分域随机流且流水计数落盘 / 同步纯链且本批零 JOB-* / HP 当前值归 CHT 而 MaxHp 现算 / 叠加求值单点无状态且千分比定点 /
           注入决胜键 InjectedAtSimSeconds→InjectionSeq / 暴击参数全表化缺值断言）已接受；ARC-RNG(10-ARCH/16) 转 [契约已定]；
           MOD-CHT(20-MODULE/23) / CG-DICE(30-CONTRACT/33) / 65-structs-combat(60-DATA-MODEL/65) / 61-enums 第 2.4 节 均已写齐；
           **可交 Windows 实装 = API-CHT-DIE / DAMAGE / 001~005（7 条）**；API-CHT-006 停在 [设计中]（⛔OPEN-0224），不准入；
           判据 = GWT-CHT-01~08，其中 01/02/06/08 是可机械执行的 grep 项
下一步   = **B5**（物品与容器：重量轨 + 堆叠接缝 + 耐久两层；`API-CHR-005` 的占用侧与 `SM-ENCUMBRANCE` 惩罚档等它，B3 只出了上限），B6（数据管线）可并行；
           B17 资产替换贯穿进行中（等 Windows 侧）；
           用户侧 B18（Windows 装机 + 建 UE 工程仓库）：机器据称已装好，
           回家在那台 Windows 的 Qoder 里按 10-ARCH/17 第 2 节逐条跑校验命令、
           把实测版本号回填到 ADR-S-0005 D-1 的「回填实测」列即可（本层无法远程读取）
等待用户 = ① 需求层 OPEN-0179（制作域账目，已同意延后到样品跑完）
           ② B18 的版本实测回填（不是决策，是数据）
           ③ B4 发现的四项是否要新立 OPEN-*（见第三章末尾；未授权前本层只记接缝，不回流）
           ④ 需求库 `10-CORE/13-combat.md` 接口小结表的 `INT-DIE-ROLL`/`INT-DAMAGE-PIPELINE` 两行仍标 ⚠[待立项] OPEN-0079
              —— 该号已由 ADR-0017 结案，属 OPEN-0215 漏同步；**改需求库需用户授权**，本层只报告不动手
已结案   = 需求层 OPEN-0220（两季日照表 vs 固定昼夜）→ 用户 2026-11-10 择 **A+C**，两库均已落；
           需求层 OPEN-0223（体力恢复取整口径，B3 按 L4 新立）→ 需求库第十七批已登记，本层只留接缝；
           **需求层 OPEN-0079（骰子/伤害接口立项）→ 由需求层 ADR-0017 结案**，本层 B4 起解除三处陈旧 blocks；
           需求层 OPEN-0218 / OPEN-0219 已于 2026-11-10 闭环
不需拍板 = OPEN-0221（区块边长）、OPEN-0222（季长）、OPEN-0223（体力恢复取整）、OPEN-0225（HP 上限式的力量加成）
           = 需求层自补型缺口，本层已按 ⛔ 接缝 + 启动断言处理，**不阻塞本层其余节点**；
           OPEN-0224（暴击与大失误）**阻塞 B4 的 API-CHT-006 一条**，该条已按 L7 停在 [设计中]，同样不需本层裁决
接手入口 = 05-HANDOFF（过程快照 / 下一步任务清单 / 下次开场话术）——新会话先读它再读本表
```
