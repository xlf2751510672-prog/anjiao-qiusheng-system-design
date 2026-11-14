<!--HEAD id="DOC-HANDOFF" kind="meta" status="框架已定" max_lines="100"
  upstream="INT-GAME-DAY INT-SAVE"
  req_src="需/PROJECT-BRIEF.md 需/00-INDEX.md"
  provides="DOC-HANDOFF" consumes="DOC-ENTRY DOC-BACKLOG"
  load_with="00-ENTRY" blocks="-"
-->

# 05-HANDOFF · 过程快照 → 下一步 → 下次开场话术

> 🔔 **最新状态（2026-11-13 · 本层第三十四批 · B15 进游戏链贯通已收口 ⇒ 五条基础链全绿、第二层收口）**：`SEQ-CHAR-CREATE` 整卡转正（创建五步 C1~C8 + 初始面注入 + **角色 Pawn `SpawnActor` 权威**）+ 新建 `50-SEQ/57` `SEQ-REST`（短休 S1~S6／长休 L1~L9：跨夜快进 + 代谢减半 + 按序清零）+ 新建 `ADR-S-0022`（D-1~D-7）+ **命中链按 `OPEN-0224` 已决转正**（`API-CHT-006`／`SEQ-ATTACK`：五条暴击合成、「大失误」作废、`TYP-ATTACK-INTENT` 加实例号两列）+ `API-CHR-016` 生命骰唯一写入口（`HitDiceSpent` 随 #3 `SEC-CHR-ATTR` 落盘、`schema_version` **8→9**、`Migrate_v8_to_v9`）+ `EVT-UI-006~008`（创建/休息/加点意图）+ 两处 caller 写实（`API-CLS-011`／`API-MGC-005` 长休批量）。**零新 `JOB-*`/`EXP-*`、零 ⛔ 填值、零 L4 回流**。**模块 14 个全数 `[契约已定]`**；`ADR-S-0001`~`0023` 共 23 件全接受。**需求库计数 216 = ✅175/❌7/🧊7/⏳27，待用户拍板 0 项**（第三十三批 `ADR-0032` 禁忌法术环位更正＋计数核定；第三十六批同步）。
> 🔔 **B16 第四层派生已收口（2026-11-13 · 本层第三十五批）**：新建 `60-DATA-MODEL/74`（`DB-SLOT` = header + **21 面**按面 ID 序／`DB-INDEX`／`DB-SETTINGS`；**187 项持久化字段双向对账** + **18 处**版本副本逐分册明细 + v1→v9 迁移对账 + 派生量零入档核对 + `GWT-SCHEMA-01~08`；第三十六批更正原"193"含设置面旧口径）+ `ADR-S-0023`（D-1~D-6，否决 A~G）。**三处口径对账**：① **设置载体归一**（键位/音量/UI 偏好 → `RUN-SETTINGS`；**画质 → 引擎 `GameUserSettings.ini`**，`ADR-S-0006` D-1 留痕补注）② **版本副本统一 18 处**（`91` 原 15、`15` 原七处/十五处均校正留痕）③ **`DT_SaveCfg` 补形状**（`SAVE-GATE-*` 行组 ⇒ 技术配置表 **十三张**，`63:31` B7 遗留报告项**闭合**）。**零字段增删 ⇒ `schema_version` 保持 9**、零 ⛔ 填值、零新 `JOB-*`/`EXP-*`、零 L4 回流。`ADR-S-0001`~`0023` 共 **23** 件全接受。
> **下一步 = 转第三层落地**（第二层已收口、第四层文档已交）：① ~~B16 第四层派生~~ **✅ 已交** ② **B17** 资产替换队列（贯穿）③ **B18** Windows 工作站落地（用户侧动作）④ **内容导入批次**（**十三张**技术配置表行值 + 七类业务表 → `DT_*` 资产，Windows 侧）⑤ 冷却段写入（`OPEN-0237` 已决）仍归实装期；~~`TYP-DAMAGE-TYPE` 第 14 类「内部衰竭」可在实装期同批补~~ **第三十六批已补入 `61`（`INTERNAL_FAILURE`，按需求层 `ADR-0028` 第 8 条已决）**。**接手三件事**：① 各模块第 8 节叙述以 `97-OPEN-S` 与注册表为准；② `ToolUseCount` 与 `TOOL-WEAR-*` 可删（次数轴取消），`FLAT_REDUCE` 保持空集；③ 引导 ⛔`OPEN-0251` 仍待需求层定义体。**"契约齐备"≠"已实装"**（`[已实现]` 由 Windows 侧回填、`[已验证]` 由用户验收）。

> **用途**：跨会话/跨设备的"接着干"入口，只回答三件事：**做到哪了 / 下一步做什么 / 下次对新会话说什么**。
> **边界**：规则事实源 = 需求库 `暗窖求生-设计文档库/`；进度事实源 = 本库 `04-BACKLOG` 第二/四章；决策事实源 = `95-DECISION/`。本文件**只指路不重抄**，一旦开始写规则数值就是错位（L5/L1）。

## 一、做到哪了（2026-11-13 收工快照 · **第三十五批 B16 第四层派生已收口** ｜ **五条基础链全绿 + 第四层文档已交** ｜ schema_version 9 不变 ｜ 187 字段对账、三处口径对账；第三十六批更正原"193"含设置面旧口径）

| 库 | 仓库 | HEAD | 状态 |
|---|---|---|---|
| 需求层 | `anjiao-qiusheng-design` | **需求库第三十三批（ADR-0032，体检修复批）**；再往前 = 第三十二批 `50b3197`（ADR-0031）、第三十一批 `11001c5`（ADR-0030） | 52-OPEN **216** 条 = ✅175 / ❌7 / 🧊7 / ⏳27（第三十三批逐行核定：0024/0029 误计已决纠正、0207 已修补 ✅、新立 0256 ✅）；ADR-0001~**0032**；**待用户拍板 0 项** |
| 系统设计层 | `anjiao-qiusheng-system-design` | 本批 = **第三十五批（B16 第四层派生，`ADR-S-0023`）**；上一批 = 第三十四批 `377579e`+`1960625`（B15 进游戏链贯通，已 push）、第三十三批 `7f54905`（B14） | B0~**B16** 已完成、**第二层收口 + 第四层文档已交**，`tools/check.py` 退出码 0。本批改动：新建 `74`/`ADR-S-0023` · 三处口径对账（`ADR-S-0006` D-1/D-4 · `15` D-2 与两处历史计数 · `91` 副本与面数 · `63` 表数与遗留闭合 · `61` 清单 · `51` B2/B7 · `02` 两处）· 治理面（`97`/`04`/本文件/`00`/`02`/`01`/`98`）· `03`（脚本重生成）；**零字段增删、版本保持 9** |

> HEAD 那一列是**批次提交**（不是分支最新值）：批次提交号在收口后回填一次，此后本文件自身的提交会让本层 HEAD 前移，**不必再回填**。
> ⚠ **两库的批次计数器是两套独立编号**：本层 B12 = **本层第三十批**；需求库 B12 一次回流 = **需求库第三十批**（序数巧合相同，仍须写明哪一库）。跨库引用一律写明"本层第 X 批"／"需求库第 Y 批"，**禁止裸写批号**。

- **已 `[契约已定]` 可交 Windows 实装**：`10-ARCH/11~18` · `30-CONTRACT/31~41`（**十一组全数**，含 `33` 命中链 B15 转正、`40` 战斗态完整判据、`41` UI 意图八条）· `40-STATE/41~47` · `50-SEQ/51,52,53,54,55,56,57`（**七条全数**，B15 补齐创建链 `52`／命中链 `54`／休息链 `57`）· `20-MODULE/21~33`（**十四模块全数**）· `60-DATA-MODEL/63,64,65`。**五条基础链全绿 ⇒ 第二层收口**（判据 `GWT-FIVE-CHAINS-01/02`，落 `50-SEQ/52` 第 5.2 节）。
- **本层决策件**：`ADR-S-0001`~**`0023`** 共 **23** 件全 `[已接受]`（`ADR-S-0022` 第三十四批新建：创建链与五链收口口径；`ADR-S-0023` 第三十五批新建：第四层派生口径；第三十六批更正原"22 件"旧数）。
- **故意不准入实装**：① `60-DATA-MODEL/61,62,66,67,68,69,70,71,72,73` **十份**结构体分册留 `[设计中]`（**`74` 第四层派生视图已 `[契约已定]`**，B16）（承载后续批次枚举与结构体、内含 `⛔` 接缝，**不整体转正**）。② **B12 四处条目级接缝**（均 `[待系统设计]`/`[待玩测]`）：卖价范围按"仅注册商人"保守（`OPEN-0032`）；归属守卫只读已登记（`OPEN-0244`）；袭击级别只交候选（`OPEN-0245`）；月度窗口刷新停 `[设计中]`（`OPEN-0246`）；任务奖励入口零调用方（`OPEN-0247`）。③ 既有口子（第三十六批刷新：Q 组与第三十一批均已裁决，下列多数已解除、本层只填表或补转交路径）：~~`API-CHT-006`（OPEN-0224）~~ ✅B15 转正、~~MOD-CHR→API-CHT-DAMAGE 调用路径（OPEN-0228）~~ ✅类型「内部衰竭」已补 `61`、~~API-ITEM-011 的 TOOL_USE（OPEN-0230）~~ ✅次数轴取消（字段可删）、~~API-BLD-015/020 与 API-FOOD-010 饮水分支（OPEN-0231/0232/0233）~~ ✅只填表/补后果路径、~~API-ECO-THERMAL 失温后果侧（OPEN-0229）~~ ✅只填 THERMAL-* 行、~~API-CLS-008 效果侧（OPEN-0236）~~ ✅玩家骰梯已立、~~升级 HP 回满（OPEN-0225）~~ ✅公式已给；**仍留接缝**：`API-INP-001` 冷却截止一项（`OPEN-0237` 已决、写入归后续批次）；**`API-INP-005` 战斗态完整判据 B14 已交、不再停 `[设计中]`**。④ **U 组五号具体内容留接缝**（B14 只交工程形状）：HUD 布局 ⛔`OPEN-0249`／镜头 ⛔`OPEN-0250`／引导 ⛔`OPEN-0251`／键位 ⛔`OPEN-0248`／设置项 ⛔`OPEN-0253`。⑤ **待交面清零**（B13 已交 `SEC-UNIQUE` #20 + `SEC-DUN` #21；B14 `SEC-INP` 加两锚点字段，`schema_version=8`；`SEC-ECON` #19 🧊冻结保留）。⑥ 本层**十三张**技术配置表行值仍留空（B16 补 `DT_SaveCfg` 形状）（`DT_*` 资产生成归 Windows 侧；`DT_DunCfg` 保险定价行已决写实、生成规模行留空）；七类业务表行数据上游就绪可导入。
- **待用户拍板**：**0 项**（第三十一批：`OPEN-0179` 制作账目已收敛 ✅，需求库待拍板清零）。**阵营机制冻结是用户已裁定**（非待决）：收税/袭击/好感/限购/任务暂时取消、阵营中立，恢复须另走 ADR。三项排位你 2026-11-11 已裁定并**全部落库**（`OPEN-0229` owner = B9、`MOD-CLS` = B10 ✅已交、`MOD-FOOD` 主体 = B8 ✅已交 + 料理增益位面 = B11 ✅已交）。
- **报告项**：① ~~**B7 遗留（仍在）**：`DT_SaveCfg` 只在 `10-ARCH/15:225` 被引用、全库无 RowStruct 形状（不计入十一张技术配置表）~~ **B16 已补 `SAVE-GATE-*` 形状、报告项闭合**（`63:31` 留痕，技术配置表十三张；第三十六批同步）。② 消耗品效果扩展表（`41-consumables`）列集待需求层下一版立项，仍归 `OPEN-0008` 承载。③ ~~R 组两接缝 `OPEN-0239`/`0240`、S 组三接缝 `OPEN-0241`/`0242`/`0243` 均 [待系统设计]~~ **均已决**（需求库第三十一批 `ADR-0030` D-14/D-15/D-1/D-2/D-3，本层只填表或补守卫；第三十六批同步）。
- **首版验收报告项**：~~`INT-SAVE` 硬规则①「战斗中禁止存档」首版只覆盖下界~~ → **B14 已关闭**（战斗态完整判据写实：`API-INP-005` 三锚点进入 + 最后锚点后脱战、`API-INP-007` 锚点直调、`SEC-INP` 7→8，`ADR-S-0021` D-4；脱战秒数 `[初值]` 待校准 `OPEN-0008`、「敌对」筛选 ⛔`INT-HOSTILITY` 占位）。CW 失温四档后果 `OPEN-0229`（首版验收口径第一条，后果侧归 B9）。
- **用户侧待办（不是决策）**：B18 = 在家里 Windows 跑 `10-ARCH/17` 第 2 节校验并回填 `ADR-S-0005` D-1（**已回填**）；**工程仓库 + LFS + 冒烟第四十二批已交**（UE `a538f80`）；**装配根 + 拓扑判据第四十四批已交**（UE `c231998`，C1 `[已实现]`、`BuildCookRun` 留后续）；IDE 钉值已由用户 2026-11-13 改判为 **VS 2026 18.0+**（`ADR-S-0024`），本机 VS 2026 18.11 + MSVC 14.50.35717 已合规、无需改装 VS 2022。
- **Windows 工具链新增（用户授权编辑器工具侧 · 第四十三批补记）**：UE 原生 MCP 服务 `http://127.0.0.1:8000/mcp`（端口 8000、路径 `/mcp`、loopback 仅本机）+ **VibeUE 插件已装并冒烟**（37 toolsets、顶层 `execute_python_code` 主力）；`.uproject` = 白名单三 + 用户 MCP 三 + VibeUE 共七插件、UTF-8 无 BOM（UE 库 `0f3e0f8`）。**用户主动操作、已裁定保留，新会话不得还原/擅自增删**；VibeUE 编辑器依赖（StateTree/Niagara 等）属工具侧、不计运行时白名单违例，各 `.Build.cs` 不得引用；**2026-11-14 用户裁定：这些插件与 MCP 服务可自由使用（代码写后进编辑器验证、若有蓝图可操作蓝图），无需按次确认；豁免已登记 `ADR-S-0005` D-2 注，使用边界见 `10-ARCH/17` 第 10 节**。连接与能力明细见项目记忆。
- **C1 剩余段已交（第四十四批 · 实装回填）**：装配根 `AnjiaoAssemblyRoot`（D-7 唯一装配点，C1 绑定表空=接缝留空 L3）+ Core 服务注册（进程/世界双作用域，UObject 弱引用 + 非 UObject `TSharedPtr<void>`）+ GameMode/GameInstance 接线 + `M_Principal.umap`（LFS，`IsPartitioned=false`）+ `Scripts/topo_check.py`（B-1~B-5/D-7/GWT-TOPO-02/D-4 八判据退出码 0）；Editor 目标 `Build.bat` Succeeded、PIE 冒烟证世界装配根执行。UE `c231998`，C1 `[已实现]`（`[已验证]` 待用户验收）。**Game 目标 monolithic 链接受 Installed(Rocket) 引擎缺 `UnrealGame` `.lib` 限制（环境非缺陷）、`BuildCookRun` 留后续**；进程作用域仅 standalone 触发（PIE 用编辑器 GameInstance）。
- **C2 数据管线已交（第四十五批 · 实装回填）**：Core 九头（枚举四组 + 七业务 RowStruct 93 字段 + 绑定 14 字段 + 骰子表达式 + 只读快照）+ Sim `UAnjiaoContentSubsystem`（SEQ-BOOT B2~B5 启动期一次成型、`IAnjiaoContentApi` 九条 const 只读口、缺值报号不猜值）+ 装配根单点绑 `ContentSnapshot`（D-7）+ **8 张空 `DT_*` 形状载体**（LFS、**行值留空归内容导入批次**）+ `Scripts/data_check.py`；同批修 C1 接线（`GameInstanceClass` 归 `GameMapsSettings`，引擎源码查证）。UE `9240dbb`，C2 `[已实现]`（`[已验证]` 待用户验收）。判据 = topo 8/8 + data 9/9（`GWT-DATA-01/02/04/06`）+ Build Succeeded + **standalone 冒烟证快照成型 ⇒ C1 遗留③闭合**。**报告项（只报不改）**：`63` §2.5 damage_type 仍写"十三成员"、`61` 已 14 成员，陈旧表述归后续文档批。下一批 = C3。
- **C3 时钟/空间基准 + 日节拍已交（第四十六批 · 实装回填）**：Core `AnjiaoTimeRules` 纯函数集 + `AnjiaoUnitScaleProvider` 唯一换算出口（C4273 导出约束 ⇒ 均落 Core，`21` §4 已修正）+ Sim `UAnjiaoClockSubsystem`（进程级，单 int64 `SimSeconds` + 四 JOB + 到期队列 64/帧）/ `UAnjiaoWorldIndexSubsystem`（World 级区块索引，哑世界优雅跳过）+ 装配根 D-7 单点补两绑定 + `DT_GameCalendar` 空表载体（LFS，行值留空 ⛔OPEN-0221/0222）+ `Scripts/wrl_check.py`；UE `44cbc6a`，C3 `[已实现]`（`[已验证]` 待用户验收）。判据 = **`GWT-TICK-02`** + 12/12 自动化 + wrl 11/11 + topo 8/8 + data 9/9 + Build Succeeded + standalone 冒烟证空日历启动断言（GWT-WRL-07 生产半）。**报告项（只报不改）**：`62` §2.6 到期 Category"七成员"陈旧（C3 实装八成员、修订归 B9）；`63` §2.5 damage_type"十三成员"承第四十五批。下一批 = C4。
- **C4 属性/三压力已交（第四十七批 · 实装回填）**：Core `AnjiaoAttributeRules` 纯函数集（002/012，C4273 导出约束 ⇒ 声明+实现同落 Core，`22` §4 已修正）+ 角色枚举/状态/契约接口/`DT_PressureCfg` 形状 + Sim `UAnjiaoCharacterComponent`（Actor 级，`RUN-CHR-*` 唯一 writer，档位/效果位/上限/理智净值全派生零落盘，C5/C8 接缝 `TFunction` 未绑定即断言）/ `UAnjiaoPressureTickService`（World 级，`JOB-PRESSURE-TICK` next-due 批量补算 + 受检加载 + 启动断言）+ 时钟通用 provider 钩子（WRL 仍四 JOB）+ 装配根 D-7 单点补 `CharacterPressure` + `DT_PressureCfg` 空表载体（LFS，0 行 ⛔OPEN-0008）+ `Scripts/chr_check.py`；UE `a34e410`，C4 `[已实现]`（`[已验证]` 待用户验收）。判据 = **`GWT-CHR-01`/`GWT-ATTR-05`/`GWT-ATTR-08`** + 24/24 自动化（C3 世界 12 回归）+ chr 5/5 + wrl 11/11 + topo 8/8 + data 9/9 + Build Succeeded。**[技术值] 三点**（① Numer/Denum 通用标量载体 Denum=1 ② JOB 接时钟边界集分段补算 ③ 带事件事务括号只发最终沿）+ 理智 INSTANT/SUSTAINED 模型记回执；FCheckScope 捕获态补断言后零写入守卫。**报告项（只报不改）**：`61` 行 144 + `22` §8 OPEN-0223 仍写"未裁定"（`62`/`22` §2/§5 已 ✅ADR-0028）陈旧；`62` §2.11 Numer/Denum"仅 RATE 用"与设计点①通用载体不符。下一批 = C5★红线。
- **C5 骰子/伤害/叠加已交（第五十批 · 实装回填）**：Core 战斗枚举补八组 + `AnjiaoCombatState`（`RUN-RNG-STREAMS`/`VITALS`/`MITIGATIONS` + 叠加/攻击/事件载荷，字段照 `65`）+ `AnjiaoCombatCfgRow`（`DT_CombatCfg` 形状）+ `AnjiaoStackRules` 纯函数集（001/002/003，全库唯一池内取最高，C4273 ⇒ 落 Core）+ `AnjiaoCombatApi`（三接口 + 2 EVT）+ Sim `FAnjiaoDiceService`（非 UObject，分域 SplitMix64 + 拒绝采样，唯一随机点 INV-01）/ `UAnjiaoDamageableComponent`（Actor 级，HP 唯一 writer + 减免注入 + 六步管线 INV-02，INTERNAL_FAILURE 四步不减免）/ `UAnjiaoCombatSubsystem`（World 级，API-CHT-006 暴击五条 + 受检加载）+ 装配根 D-7 补 `CombatDice`/`CombatService` + C4 角色注册接 `StackResolver`（HealSink/DamageSink 条件式待 B15）+ `DT_CombatCfg` 空表载体（LFS，0 行 ⛔OPEN-0008）+ `Scripts/cht_check.py` + 编辑器工具侧脚本（`mcp_call.py`/`c5_*.py`）；UE `98d8384`，C5 `[已实现]`（`[已验证]` 待用户验收）。判据 = **`GWT-CHT-01/02/06/07/09`** + 36/36 自动化（C5 战斗 12 + C3 世界 12 + C4 角色 12 回归）+ cht 6/6 + topo 8/8 + data 9/9 + wrl 11/11 + chr 5/5 + Build Succeeded；PIE 冒烟证进程装配根 + 上游空日历闸门先挡（同 C4，C5 boot 断言由 `GWT-CHT-07` 夹具证）。**[技术值]**：StackRules 落 Core（C4273）/ `AC_OTHER` 与 `ABILITY_%d` 池名 / 攻击组装与目标 AC 经 `TFunction` 接缝（C8/B15）/ 伤害请求补 `TargetInstanceId`+`TargetRowId` 两列 / 空叠加比率单位元 1000。**报告项（只报不改）**：`23` §4 宿主表 StackRules 原写「Core 声明 + Sim 实现」与 C4273 落点不符（同 `21`/`22` §4 修正手法，待文档批）；`65` §2.6 伤害请求字段表未列目标寻址两列（C5 补 `TargetInstanceId`/`TargetRowId`，待文档批同步）。下一批 = C6。
- **C6 容器/堆叠/重量轨/耐久/发号器已交（第五十一批 · 实装回填）**：Core 补六组物品枚举 + `AnjiaoItemCfgRow`（`DT_ItemCfg` 十五列形状）+ `AnjiaoItemState`（五 RUN 面 + 十读数 + 五事件载荷，字段照 `66`）+ `AnjiaoItemApi`（001~020 共 23 签名 + 5 EVT）+ `AnjiaoItemRules` 纯函数集（004/006/012/013/014 + 011 求值侧，C4273 ⇒ 落 Core，`29` §4 注）+ Sim `UAnjiaoItemSubsystem`（World 级，五面唯一 writer + int64 发号器，011 耐久唯一写入单赋值点，SPOILAGE 到期回调，零 JOB/随机/SpawnActor/环境判定）+ 时钟补 `RemoveExpiry` 与到期事务括号钩子（快进只发最终负重沿）+ 角色组件补 `SetEquipAcProvider` 接缝（兑现 C4 装备面）+ 装配根 D-7 补 `ItemService` + `DT_ItemCfg` 空表载体（LFS，0 行 ⛔OPEN-0008）+ `AnjiaoItemTests.cpp`（16 自动化）+ `Scripts/item_check.py`（8 静态）/`c6_create_table.py`；UE `3f41a90`（18 文件 +3685），C6 `[已实现]`（`[已验证]` 待用户验收）。判据 = **`GWT-ITEM-01~10`** + 51/51 自动化（C6 物品 16 + C3 世界 12 + C4 角色 12 + C5 战斗 12 回归）+ item 8/8 + topo 8/8 + data 9/9 + wrl 11/11 + chr 5/5 + cht 6/6 + Build Succeeded。**[技术值]**：ItemRules 落 Core（C4273）/ ITM-* 行 ID 常量集 / 枚举短名助手零反射依赖 / 到期事务括号同 C4 provider 手法 / 角色登记接 API-CHR-005/001/004 + 装备 AC 接缝。**报告项（只报不改）**：`29` §4 宿主表 ItemRules 落点已同批修正（同 `21`/`22`/`23` 先例）；武器双手/轻量特性行值归内容批（本批默认单手非轻量，不猜特性值）。下一批 = C7★红线。

## 二、下一步 = 转第三层落地（第二层已收口）

> ✅ **上一批 = B15「进游戏链贯通」（2026-11-13 · 本会话）**：`50-SEQ/52` `SEQ-CHAR-CREATE` 整卡转正（C1~C8 创建五步 + 初始面注入 + **角色 Pawn `SpawnActor` 权威** + 五链判据）＋ 新建 `50-SEQ/57` `SEQ-REST`（短休 S1~S6／长休 L1~L9，恢复经 `API-WRL-008` 快进、能力次数与环位按序直调、增益专注沿用既有订阅）＋ 新建 `ADR-S-0022`（**D-1** 创建五步与初始面注入／**D-2** Pawn 生成权威／**D-3** 休息链与清零分工／**D-4** UI 三条意图／**D-5** 生命骰落盘 8→9／**D-6** 命中链按已决转正／**D-7** 五链判据与第二层收口；**否决 A~G**）＋ `30-CONTRACT/33` `API-CHT-006` 与 `50-SEQ/54` `SEQ-ATTACK` **按 `OPEN-0224` 已决转正**（五条暴击合成、「大失误」作废）+ `65` `TYP-ATTACK-INTENT` 加实例号两列 ＋ `30-CONTRACT/32` `API-CHR-016` 生命骰唯一写入口 + `62` `HitDiceSpent` + `15` `SEC-CHR-ATTR` 三件套（**8→9**）＋ `41`/`73` 三条意图（`EVT-UI-006~008`）＋ `38`/`36` caller 写实 + `22`/`32`/`51` 同步 + 治理面。**判据** = `GWT-CREATE-01~06` + `GWT-REST-01~07` + `GWT-FIVE-CHAINS-01/02` + `GWT-CHT-07` + `GWT-ATTACK-08`。**B15 零 ⛔ 填值、零新 `JOB-*`/`EXP-*`、零 L4 回流、`check.py` 退出码 0。**

### 下一步路线（可并行，按 `04-BACKLOG` 排期）

> ★ **当前主线 = 第三层代码实装 C1~C12**（`ADR-S-0026`，队列在 `04-BACKLOG` **第二之二章**）。**C1/C2/C3/C4/C5/C6 已实现**（第四十四批 UE `c231998` / 第四十五批 UE `9240dbb` / 第四十六批 UE `44cbc6a` / 第四十七批 UE `a34e410` / 第五十批 UE `98d8384` / 第五十一批 UE `3f41a90`；工程段第四十二批 `a538f80`），`[已验证]` 均待用户验收。**当前批次 = C7**：`MOD-SAV` 21 面落盘 + 槽模型 + 逐级迁移 + 三条时序（判据 `GWT-SAV-01~11` + `GWT-BOOT/LOAD/WRITE-01~11` + `GWT-SCHEMA-01~08`，`schema_version=9`）。
> 序：边界最先 → C2 数据管线 → C3 WRL → C4 CHR → C5 CHT★红线 → C6 ITEM → **C7 SAV★红线** → C8 INP/CLS → C9 BLD/FOOD → C10 ECO/MGC → C11 ECON/DUN → **C12 UI + 五链收口**。
> **一行 = 一次会话的量**；每批收工 = 该批 GWT + `Build.bat` 编译（**先关编辑器**，否则 DLL 占用致链接失败）+ 三份回执 + `check.py` 退出码 0。`[已实现]` 须附代码路径。

| 路线 | 内容 | 归属 |
|---|---|---|
| ~~**B16** 第四层派生~~ **✅ 已交** | `60-DATA-MODEL/74`（`DB-SLOT`/`DB-INDEX`/`DB-SETTINGS` + 187 字段对账 + `DT_SaveCfg` 形状）+ `ADR-S-0023`；**实装 `MOD-SAV` 时以它为输入面** | 本层已完成 |
| **B17** 资产替换队列 | 灰盒 L1 → 正式 L2/L3，分六波；每波 diff = `.uasset` + `TAB-ASSETS` 一行 + 台账一行，**无逻辑/数值改动** | 贯穿，Windows 侧 |
| ~~**B18** Windows 工作站落地~~ ✅ **已完成** | 十三行实测列已填（第三十八批）；IDE 改判 `ADR-S-0024`。**工程仓库 + LFS + Build.bat 冒烟第四十二批交**（UE `a538f80`，六 Module）；**装配根 + 拓扑判据 C1 第四十四批交**（UE `c231998`）；`BuildCookRun` 留后续 | 工程段 + 装配根交，余 **C4~C12** |
| **Windows 工具链 MCP+VibeUE** ✅ 已装（第四十三批补记） | UE 原生 MCP `127.0.0.1:8000/mcp` + VibeUE 37 toolsets（`execute_python_code` 主力／PerformanceService 性能分析）；内容导入批次配置表导入、B17 资产替换可走此路（C2 八张空表即经此建）；**用户授权自由使用（2026-11-14：代码写后验证、若有蓝图可操作）、不得还原**；运行时白名单不变 | 贯穿，Windows 侧 |
| **内容导入批次** | **十三张**技术配置表行值（含 B16 新补形状的 `DT_SaveCfg`）+ 七类业务表行数据 → `DT_*` 资产生成（⛔`OPEN-0008`/`OPEN-0016`/`OPEN-0019` 等行值接缝在此关闭） | Windows 侧 |

> **实装期可同批补的两项**（均已决、非缺口）：① **冷却段写入**（`OPEN-0237` 已决：间隔=冷却、执行独立、乘法式成立；B14/B15 均未写 `CooldownEndByAction`）② **`TYP-DAMAGE-TYPE` 第 14 类「内部衰竭」**（`OPEN-0228` 已决，周期性状态扣血的类型实参，留 B4/B10 执行）。
> **别顺手做**：不填 ⛔ 值（引导 ⛔`OPEN-0251`、U 组其余四号、全部行值）；UI 零反向调用；不自持战斗态；不新增第二处叠加合算（唯一 `API-CHT-003`）；不动需求库正文（除 L4 回流登记）；不预占号段（L10）；**先攻零节点**（`OPEN-0235`）；**不复活已冻结的收税/好感/限购/任务**。

## 三、每次会话都生效的红线

1. **分工（2026-11-14 改判）**：家里 Windows 全能——文档、代码、资产、构建都可处理；MacBook 外出只处理文档，**不装 UE、不碰 `.uasset`**。跨设备唯一事实源是 Git。
1b. **多人预留（`ADR-S-0025`）**：多人是未来目标、首版单人不变。"无网络/无 GAS"是首版范围·可翻案（非永久禁令）；唯一 writer/行 ID 寻址/确定性随机/模拟表现分离/buff 抽象是多人地基须守住。实装不得把首版范围当永久红线，也不得借留口子破坏地基。
2. **不代决**：需求层非 `[已定]` 处只留接缝 + `⛔OPEN-*`（L3）；发现缺口走 L4 三步——回需求库 `52-OPEN` 登记（提出方=系统设计层）→ `97-OPEN-S` 镜像 → 报告用户，**绝不在本层裁决**；本层不得新增 `INT-*`（L10）。
3. **不重抄**：数值一律 `↑ INT-*` 引用（L1），复述需 `[技术值]` + ADR。
4. **不塞全量**：只加载施工包；需求库整库约 1.8 万行，**禁止一次读入**。
5. **收口三件**：`python3 tools/check.py` 退出码 0 → `98-CHANGELOG-S` 三份回执（L8）→ `git commit` + 用户确认后才 `push`。
6. **网络**：**两库的 `git`（fetch/push）一律直连**，勿设 `HTTPS_PROXY`——走 Clash `127.0.0.1:7897` 会 `SSL_ERROR_SYSCALL`（本会话实测）。只有 `brew`/官方站点下载才需要代理。

## 四、下次开场话术（复制下面整段给新会话）

```
继续《暗窖求生》C7。本机 Windows 文档与代码都可处理（Mac 外出只文档）；UE 工程 D:/Unreal Projects/Anjiao（UE 5.8.4，六 Module Core/Sim/Save/Presentation/Game/Editor）；文档库 C:/Users/12398/Desktop/anjiao-qiusheng-system-design。GitHub 用 gh CLI（xlf2751510672-prog），勿用 GitHub MCP。

进度：C1~C6 已实现（UE 待回填 / 文档第五十一批），[已验证] 待我验收。本次只做 C7 MOD-SAV★红线，不顺手做 C8+。先按顺序只读、禁止整库读入：① 00-ENTRY → 05-HANDOFF → 04-BACKLOG 第二之二章 C7 行；② C7 施工包 10-ARCH/15 + 50-SEQ/51 + 60-DATA-MODEL/74 及其 GWT 小节；③ 需要规则细节才读需求库对应小节。范围/锚点/判据以 04-BACKLOG C7 行为准（GWT-SAV-01~11 + GWT-BOOT/LOAD/WRITE-01~11 + GWT-SCHEMA-01~08，schema_version=9，复用既有 GWT 不新编）。

规则不重抄、全在库里：红线见 05-HANDOFF 第三节；C3~C6 实装教训见 98 回执 + 21/22/23/29 §4 注（C4273 落点 / FCheckScope 捕获态零写入守卫 / TFunction IsSet / 显式 floor / 指针数组用 Algo::Sort / NewObject 直构子系统须补建非 UObject 服务 / 测试夹具档行集经 BuildConfigView 成型 / 每夹具独立时钟防一类一权威断言 / 判据词避撞），直接复用别重蹈；复用既有结构（装配根 D-7 单点 / 服务注册 / C2 快照 / C3 时钟 + 到期队列 / C4 角色 TFunction 接缝 / C5 骰子 + 叠加 + 可伤组件 / C6 物品五面 + 发号器）见第一节 C 段 bullet。编辑器工具侧 MCP+VibeUE 已授权自由使用（10-ARCH/17 第 10 节）：代码写后经 MCP 进编辑器验证、跑自动化用 AutomationTestToolset.RunTestsByFilter（绕后台帧率门槛）、建表用 DataTableFactory+static_struct。待我拍板 0 项，三项排位/阵营冻结/Q 组/先攻零节点均已裁定（第一节 + 97-OPEN-S），不要重复提问。

收口：动手前先给我改动清单；构建先关编辑器跑 Build.bat AnjiaoEditor Win64 Development，check.py 用 python -X utf8 tools/check.py；收口三件 = C7 GWT 过 + Build 过 + 三份回执（98）与 check.py 退出码 0；04-BACKLOG C7 回填 [已实现] 附代码路径、同步 00/05、commit。git 先直连，不通换 -c http.proxy=http://127.0.0.1:7897 -c http.version=HTTP/1.1（逐命令、勿设环境变量），push 前先问我。[已实现] 附代码路径，[已验证] 由我验收。保留件（.uproject 七插件 / DefaultInput.ini / .vsconfig / Plugins/VibeUE / UpgradeLog*.htm / 文档 99- 旁路件）未经授权不提交、不还原。
```

## 五、本文件怎么维护

每完成一个批次：① 改写第一节快照（含两库 HEAD 与计数）② 换成下一个任务 ③ 用**极简骨架**重写第四节话术——只指路不重抄：定位（机器/两库/gh CLI）+ 进度一句话 + 读哪几份 + 下一批范围判据（指向 `04-BACKLOG` C 行）+ 收口节奏；红线/教训/复用结构/已裁定项一律指向库内对应节，**不内联重抄** ④ **收工时把下一批的交接话术（第四节整段）给用户**，供其开新会话。**超过 90 行 = 它开始重抄规则**，删内容、留指针。