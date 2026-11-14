# 工程拓扑：进程 / Module / 构建目标 / World 划分 ｜ `ARC-TOPOLOGY` 架构决定

<!--HEAD id="ARC-TOPOLOGY" kind="arch" status="契约已定" max_lines="400"
  upstream="可运行必需 INT-GAME-DAY INT-SAVE"
  req_src="需/PROJECT-BRIEF.md 需/40-INTERFACE.md"
  provides="ARC-TOPOLOGY" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0002-ue-project-topology.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B1）。决策理由与备选比较记在 `ADR-S-0002`；**本文件是该决定的现状契约**，不重抄 ADR 的表，只写"边界规则 + 可判定条件"。
> 分工实况（用户 2026-11-10 口述，2026-11-14 改判）：原 MacBook 只写文档、家里 Windows 写代码；**现家里 Windows 文档与代码都可处理**，MacBook 外出只文档 → 本拓扑的一切构建假设**只在 Windows 上成立**，工具链清单见 `10-ARCH/17`。

## 1. 决定（每条都可判定）

### D-1 · 单进程，不做网络/服务分层（**首版范围·可翻案**，见 `ADR-S-0025`）
一个游戏进程 = 一个 `UGameInstance` + 若干 `UWorld`。**首版判定**：工程内不存在任何 server/client 构建目标、不存在 RPC 依赖（`UFUNCTION(Server/Client/NetMulticast)` 出现即为**首版**违例）。
↑ `可运行必需`。理由：单机搜刮生存，`需/11-world` 的"主世界 + 小世界地牢"双循环是**同一玩家的两个 World**，不是两个进程。
> 🧭 **多人预留（`ADR-S-0025` D-1）**：多人是已声明未来目标（需求层 `PROJECT-BRIEF` 方向四）。本条"无网络"是**首版范围、非永久禁令**——启用多人时新立 `ADR-S-*` 按服务器权威引入 RPC 即可翻案，不构成违宪。但 `ARC-OWNERSHIP` D-5 唯一 writer 权威（=服务器权威地基）须守住。

### D-2 · 六个 C++ Module，依赖方向由 `.Build.cs` 强制
清单与允许依赖 = `ADR-S-0002` 结论 2（`AnjiaoCore` / `AnjiaoSim` / `AnjiaoSave` / `AnjiaoPresentation` / `AnjiaoGame` / `AnjiaoEditor`）。本文件只锁**边界规则**：

| 编号 | 边界规则 | 机械判定方法 |
|---|---|---|
| B-1 | 跨模块调用的**签名只准声明在 `AnjiaoCore`**，实现只准在 `AnjiaoSim` | `AnjiaoPresentation`/`AnjiaoSave` 里 grep `#include ".*Sim.*"` = 0 命中 |
| B-2 | 模拟层不知道 UI 存在 | `AnjiaoSim` 的 `PublicDependencyModuleNames` 不含 `UMG`/`Slate`/`SlateCore`/`EnhancedInput` |
| B-3 | 存档不认识系统实现 | `AnjiaoSave` 依赖表只含 `AnjiaoCore`（+ 引擎模块） |
| B-4 | 业务规则不在装配根 | `AnjiaoGame` 内不出现任何 `API-*` 的实现体，只做注入与 `GameMode` 装配 |
| B-5 | 编辑器工具不进发行包 | `AnjiaoEditor` 的 `Type` = `Editor`，且不出现在 Game 目标的模块列表 |

**这些规则替代"code review 自觉"**：违反时是链接期/编译期错误，不是评审意见。这是本层对需求层"改 A 崩 B"担忧的正面回答。

### D-3 · 构建目标三档，日常只用第一档
| Target | 配置 | 用途 |
|---|---|---|
| `AnjiaoEditor` | Development Editor | 日常开发（在编辑器里跑，热重载） |
| `AnjiaoGame` | Development Game | 裸跑测试（排除编辑器污染） |
| `AnjiaoGame` | Shipping Game | 分发/性能基准 |
**首版判定**：`.uproject` 的 `Modules[].LoadingPhase` 全部为 `Default`；不存在第三类 Target。〔🧭 多人预留 `ADR-S-0025` D-1：多人时可加 Server Target，翻案走新 ADR-S，本条非永久禁令〕

### D-4 · World 划分：主世界一个持久关卡，地牢运行时流送
- **主世界** = 一个 Persistent Level（`M_Principal`）+ 每个群系一个 Level Instance。**判定**：`M_Principal` 的 World Settings 里 `Is Partitioned = false`。
- **地牢实例** = 运行时用 `ULevelStreamingDynamic` 装载的**预制房间模板**组合；一次远征只存在一个活动地牢 World。
  ↑ `INT-ZONE-DIFFICULTY`（层级↔难度映射）、`需/26-dungeon` 第 3 节（生成三层结构，本层只做装配，不重述其参数）。
- **切换**：远征进出 = 新开/关闭一个 World，**不**用 `OpenLevel` 硬切主世界（避免玩家在主世界的建造状态被重载）。
  ↑ `INT-GAME-DAY`：时间基准由 `GameInstance` 级 Subsystem 持有，跨 World 不重置（见 `ARC-OWNERSHIP` D-2）。

### D-5 · 插件开关：默认关，白名单开
| 引擎能力 | 首版 | 依据 |
|---|---|---|
| Enhanced Input | **开** | `MOD-INP` 唯一输入入口（↑ `INT-ACTION-SPEED`） |
| Nanite / Lumen | **开（引擎默认值）** | 灰盒阶段零成本，正式资产直接受益 |
| MetaSounds | **开** | 音频全部走它，不用旧 Sound Cue |
| World Partition | **关** | 见 D-6 |
| Gameplay Ability System (GAS) | **关** | 见 `ADR-S-0005` 否决项 |
| Mass / ECS、CommonUI、Smart Objects | **关** | 同上 |
| SQLite Support | **关** | 持久化决定见 `ADR-S-0006` |
| Modeling Tools Editor | 仅编辑器（不参与打包） | 灰盒建模/占位网格批量生成 |
**首版判定**：`.uproject` 的 `Plugins` 白名单外不得出现 `Enabled: true`。〔🧭 多人预留 `ADR-S-0025` D-1：GAS / Network/Replication 的"关"是**首版范围**，多人时按需开、翻案走新 ADR-S；GAS 与否届时按需求复杂度评估，替换点收敛在 `AnjiaoSim`（`ADR-S-0005` D-3）〕〔🔧 编辑器工具豁免（2026-11-14 登记）：`ModelContextProtocol`/`MCPClientToolset`/`AllToolsets`/`VibeUE` 四插件属工具侧豁免、用户授权自由使用，不计运行时白名单违例；各 `.Build.cs` 不得引用，见 `ADR-S-0005` D-2 注与 `10-ARCH/17` 第 10 节〕

### D-6 · 不启用 World Partition（可翻案，但要新立 ADR-S）
主世界规模 = 单人搜刮生存的首版地图，一个持久关卡 + Level Instance 足够；World Partition 带来的 HLOD/网格配置与提交冲突对单人项目是净负担。
**翻案触发**：单关卡的编辑器打开时间或内存成为瓶颈时 → 新立 `ADR-S-*`，并同步改 D-4 的判定条件。

### D-7 · 装配根唯一
`AnjiaoGame` 内一个装配根负责把 `AnjiaoSim` 的实现注入 `AnjiaoCore` 的接口（单例服务注册）。
**判定**：`API-*` 实现指针的赋值点全工程 grep = 1 处，且位于 `AnjiaoGame`。

## 2. 备选与否决（拓扑侧，Module 划分的备选见 `ADR-S-0002`）

| 备选 | 否决代价 |
|---|---|
| 主世界用 World Partition | 配置成本 + 单人与 AI 协作时的提交体积不可控 → 否（D-6） |
| 地牢用运行时程序化几何（ProceduralMesh 现算房间） | 需求层 `26` 已把生成定为**三层结构**（区域→房间→内容），程序化在"房间形状"层；用几何现算会把碰撞/寻路/资产绑定三件事一起动态化 → 改"预制房间模板 + 运行时装配"，程序化只决定**选哪个模板、怎么连** |
| 每个 Module 一个 Plugin | 打包与双端配置成本最高，与单人项目不匹配 → 否 |
| 主世界/地牢共用一个 World 靠 Actor 显隐 | 时间基准与 GC 边界会互相污染，`INT-SAVE` 的分区存储（↑ `需/11-world` 第 6.2 节）失去天然边界 → 否 |

## 3. 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `01-MODULE-MAP` 三条工程侧约定 | 由"工作假设"转**已定**，UE 形态列填 6 个 Module 名 | 本批已同步 |
| `20-MODULE/*` 14 份模块卡 第 4 节「内部组成」 | 每份必须写明自己落哪个 Module | B2 起逐份填（第三十六批更正份数） |
| `ARC-OWNERSHIP`（`10-ARCH/12`） | Subsystem 层级必须落在 D-2 的 Module 里 | 本批已写实 |
| `10-ARCH/13`（调度） | `JOB-*` 宿主只能是 World 级/GameInstance 级 Subsystem | B2 |
| `10-ARCH/15`（存档）+ `MOD-SAV` | 独立 Module `AnjiaoSave`；跨 World 状态必须在 GameInstance 层 | B7 |
| `10-ARCH/18` + `60-DATA-MODEL/64` | 资产目录三分与 `Content/` 结构由 D-2 的 Module 划分决定归属 | B1 本批 |
| 需求层 `INV-01`/`INV-02` | 骰子/伤害唯一入口的实现只在 `AnjiaoSim`，编译期即无法旁路 | 无需需求层改动 |

## 4. 可验证断言（对齐需求层 R11；交实装时转成自动化测试）

- **GWT-TOPO-01**：Given 一个 `AnjiaoPresentation` 内的类，When 它试图 `#include` `AnjiaoSim` 的内部头，Then 编译失败（缺依赖），无需人工评审。
- **GWT-TOPO-02**：Given 任一 `AnjiaoSim` 类，When grep `FRand|FMath::RandRange|Randomize` 命中且调用点不在 `API-CHT-DIE` 实现体内，Then 判定违反 `INV-01`，CI 脚本报错。
- **GWT-TOPO-03**：Given 玩家在主世界经过若干游戏日，When 进入并退出一次地牢远征，Then 主世界时间基准值不变（`↑ INT-GAME-DAY`），地牢 World 被完整回收（对象计数回落）。
- **GWT-TOPO-04**：Given Shipping 构建，When 检查产物，Then 不含 `AnjiaoEditor` 符号（D-2 B-5）。
- **GWT-TOPO-05**：Given `.uproject`，When 对比 D-5 白名单，Then 无白名单外 `Enabled: true` 项。
