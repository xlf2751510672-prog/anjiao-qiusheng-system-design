# 对象归属与生命周期：谁 new / 谁持有 / 谁 GC / 谁持久化 ｜ `ARC-OWNERSHIP` 架构决定

<!--HEAD id="ARC-OWNERSHIP" kind="arch" status="契约已定" max_lines="400"
  upstream="可运行必需 INT-SAVE INT-WEIGHT-CAP INT-SANITY"
  req_src="需/40-INTERFACE.md 需/30-DATA/30-SCHEMA.md"
  provides="ARC-OWNERSHIP" consumes="MOD-*"
  load_with="00-ENTRY 01-MODULE-MAP 10-ARCH/11-process-topology.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B1）。回答四个问题，且每个运行时对象**四问都有唯一答案**：谁创建、谁持有（决定 GC）、谁销毁、谁持久化。
> 本文件的目的是消灭 UE 单人项目最常见的两类 bug：**对象被 GC 静默回收**（没被 UPROPERTY 链持有）与**读档后引用悬空**（存了 Actor 引用而不是 ID）。

## 1. 决定

### D-1 · 五级宿主，宿主决定 GC 与生命周期
| 级别 | UE 载体 | 生命周期 | 允许放什么 | 落哪个 Module |
|---|---|---|---|---|
| **进程级** | `UGameInstanceSubsystem` | 整个游戏会话，跨 World 不销毁 | 时间基准、存档队列、内容表只读快照、资产绑定表 | `AnjiaoSim`（基准）/ `AnjiaoSave`（存档）/ `AnjiaoCore`（快照类型） |
| **World 级** | `UWorldSubsystem`（需要节拍的用 `UTickableWorldSubsystem`） | 随 World 创建/销毁 | 某张地图内的模拟：设施、生物刷新、地牢实例 | `AnjiaoSim` |
| **Actor 级** | `AActor` 子类 | 由 World 级 Subsystem 生成与销毁 | 可被看见/碰撞/交互的实体 | `AnjiaoPresentation`（装配）+ `AnjiaoSim`（逻辑 Component） |
| **Component 级** | `UActorComponent` | 随宿主 Actor | 挂在实体上的可复用状态：三大压力、背包、法术位 | `AnjiaoSim` |
| **纯数据级** | `USTRUCT` / `TArray`（非 UObject） | 值语义，无 GC | 快照、查询结果、存档载荷、伤害上下文 | `AnjiaoCore` |

**判定**：每个 `RUN-*` 与 `API-*` 实现体必须在模块卡第 4/5 节写明落在哪一级；写不出宿主 = 不许开工。

### D-2 · 跨 World 的只有三种东西（**首版单玩家会话·可翻案**，见 `ADR-S-0025`）
只有 ① 时间/日历基准 ② 存档会话状态 ③ 内容表与资产绑定快照 允许挂在 `GameInstanceSubsystem`。
其余一律 World 级或更低。↑ `INT-GAME-DAY`。**首版判定**：`GameInstanceSubsystem` 子类数量 ≤ 白名单三件 + `MOD-SAV`，超出须走新 `ADR-S`。
> 🧭 **多人预留（`ADR-S-0025` D-1/D-3）**：本白名单按**单玩家会话**定；多人时会话状态按玩家 ID 分身（`RUN-*` 已"逐角色一份以身份寻址"，扩展即可），翻案走新 ADR-S。**D-3 行 ID 寻址/不存 Actor 引用、D-5 唯一 writer 是多人友好地基，永久守住**（`ADR-S-0025` D-2）。
> 为什么严格：World 级对象在远征切换时被回收，若把模拟状态误挂进程级，会出现"地牢里的怪回到主世界"这类跨循环污染——需求层双循环设计最怕的就是这个。

### D-3 · 引用规则（GC 三条）
| 场景 | 用什么 | 禁止 |
|---|---|---|
| 权威持有下属对象 | `TObjectPtr<>` 且必须在 `UPROPERTY()` 字段里 | 裸 `UClass*`/`Actor*` 成员 |
| 观察别人的对象 | `TWeakObjectPtr<>` | 用强引用"顺便记住"（会阻止回收） |
| 引用内容资产（网格/贴图/音效） | `TSoftObjectPtr<>` | 硬引用（会把整包资产拉进启动加载）→ 见 `ADR-S-0007` |
| 引用**逻辑**实体（物品/生物/设施） | **行 ID + `TMap` 查表** | 存 `AActor*` 进存档或跨模块契约 |

↑ `可运行必需`。**判定**：`60-DATA-MODEL` 中任何 `RUN-*` 字段若含 `TObjectPtr<AActor>` 且标了持久化 = 违规（B7 存档管线的硬性前置检查）。

### D-4 · 创建权（谁 new）
- **玩家/角色**：由 `GameMode`（装配根）创建，其余模块不得 new 角色。
- **设施**：玩家放置动作 → `API-BLD-*` → `MOD-BLD` 的 World 级 Subsystem `SpawnActor`。**只有它能 spawn 设施**（↑ `INT-FOOTPRINT` 占位判定在同处，避免两处判定不一致）。
- **生物**：只由 `MOD-ECO` 刷新任务创建；玩家击杀后由同一 Subsystem 决定尸体/掉落留存（↑ `INT-SPOILAGE-MODEL` 尸体计时）。
- **掉落物**：`MOD-DUN`/`MOD-ECO` 只产出**行 ID + 数量**，实际 Actor 由 `MOD-ITEM` spawn。← 这样"掉落是什么"与"掉落长什么样"分离，资产替换不动逻辑（`ADR-S-0007`）。
- **UI**：`MOD-UI` 自行创建 Widget，但**永不** new 模拟对象。

### D-5 · 唯一写入方（权威）
每个 `RUN-*` 字段只有一个 writer 模块，其余只读（读的是快照或 `API-*` 查询）。已定的关键权威划分：

| 状态 | 权威模块（唯一 writer） | 其他人怎么读 |
|---|---|---|
| 三大压力（饥饿/体力/理智） | `MOD-CHR` | `API-CHR-*` 查询；UI 订阅 `EVT-CHR-*` |
| 负重与占用 | 上限 `MOD-CHR`，占用 `MOD-ITEM` | ↑ `INT-WEIGHT-CAP`（重量轨；体积轨不实装 `OPEN-0133`） |
| 装备耐久 / 设施两层损耗 | `MOD-ITEM` / `MOD-BLD`（**两套不共用一条 HP**） | `API-*-DURA` |
| 生产链进度 | `MOD-BLD` | 快照 |
| 价格与好感 | `MOD-ECON` | `API-ECON-*` |
| 骰子结果与伤害结算 | `MOD-CHT` | 只准调用，不准自算（`INV-01`/`INV-02`） |
| 时间/昼夜 | `MOD-WRL` | 全局只读 |

**判定**：模块卡第 5 节的 `RUN-*` 表里，一个字段出现两个 writer = 不许转 `[契约已定]`。

### D-6 · 销毁与回收
- 生物/掉落/设施由其权威 Subsystem 统一 `Destroy`，禁止 Actor 自己 `Destroy(this)` 后仍被别人引用。
- 远征结束（撤离或死亡结算完成）→ 整个地牢 World 卸载；**结算必须在卸载前完成**，卸载后不得再回调地牢对象（用 `TWeakObjectPtr` 兜底）。↑ `需/26-dungeon` 第 5 节「撤离判定权威」。

### D-7 · 持久化归属
运行时对象**不直接序列化**。链路固定：`RUN-*`（纯数据 USTRUCT）→ `MOD-SAV` 汇总 → 存档槽。读档 = 先建 World，再按行 ID 重建 Actor 并回填状态。
↑ `INT-SAVE`、`INV-07`（版本号与迁移）。存储介质与格式的决定见 `ADR-S-0006`；字段清单在 `60-DATA-MODEL`（B7/B16 批次填）。

## 2. 备选与否决

| 备选 | 否决代价 |
|---|---|
| Actor 自持状态、自 spawn（UE 教程默认写法） | 无权威可言：同一天数被三处各写一次，`INV-04`（净产出闭环）不可测；读档要靠 Actor 自己记得一切 → 返工面最大 |
| 全部状态挂 `GameInstance`（"反正单机"） | 主世界与地牢互相污染、World 卸载不彻底、内存只增不减 |
| 用 GAS（GameplayAbilitySystem）承载 buff/专注/冷却 | 学习成本与黑盒化：需求层只要三件事（同型压制 `FORM-STACK-01`、专注互斥 `INT-CONCENTRATION`、单法术 CD `INT-SPELL-COOLDOWN`）→ 自研最小实现可控。代价 = 将来若接 GAS 需重写 `MOD-MGC`/`MOD-FOOD` 的 buff 层，故用 `TYP-BUFF` 抽象隔离（见 `ADR-S-0005`）。〔🧭 **首版范围·非永久禁令**：多人是未来目标，届时 GAS 与否按需求评估、替换点收敛 `AnjiaoSim`，见 `ADR-S-0025` D-3〕 |
| 用 Mass/ECS 承载生物群体 | 单人游戏的同屏数量级不需要；调试可见性差 |
| 存档直接序列化 UObject 图 | 引擎官方即不推荐：引用重建不可控，且违 D-7 |

## 3. 落点与影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `10-ARCH/11` D-2 边界规则 | 五级宿主与 Module 一一对应 | 本批同步 |
| `20-MODULE/*` 第 4 节「内部组成」/ 第 5 节「持有的运行时状态」 | 必须逐级填"宿主 + writer"，B2 起生效 | B2–B13 |
| `10-ARCH/13`（调度） | 只有 `UTickableWorldSubsystem` / `GameInstanceSubsystem` 可挂 `JOB-*` | B2 |
| `10-ARCH/15` + `60-DATA-MODEL` | D-3/D-7 是存档字段合法性的前置检查 | B7/B16 |
| `60-DATA-MODEL/64`（资产绑定） | D-3 的"软引用 + 行 ID"是资产可替换的结构前提 | 本批 |
| `MOD-UI` / `MOD-INP` | 只读快照 + 订阅事件，永不 new 模拟对象（D-4） | B14 |

## 4. 可验证断言

- **GWT-OWN-01**：Given 地牢 World 被卸载，When 检查其生物/掉落对象，Then 权威 `TMap` 中不再存在指向已销毁对象的强引用（弱引用可失效但不得崩）。
- **GWT-OWN-02**：Given 两个模块同时尝试写理智值，When 静态扫描 `RUN-CHR-PRESSURES.CurrentValues` 的赋值点，Then 命中 = 1（仅 `MOD-CHR`）。→ 这条是 D-5 的机器化，防"改 A 崩 B"。
- **GWT-OWN-03**：Given 一次存档，When 检查存档载荷类型图，Then 不含任何 `AActor` 派生类型，只含 `USTRUCT`/基础类型与 `FName` 行 ID。
- **GWT-OWN-04**：Given 读档完成，When 对比存档前后的行 ID 集合与三大压力值，Then 完全一致（对象可重建，身份不可变）。
- **GWT-OWN-05**：Given 玩家放置一个设施，When 追踪调用，Then `SpawnActor` 只出现在 `MOD-BLD` 权威 Subsystem 内一处（**判据范围 = 设施 Actor**，B10 收窄；角色 Pawn 归 B15、怪物与地牢物件归 B13，`ADR-S-0014` D-4 留痕）。**全工程口径的那一条是"`AnjiaoSim` 内 spawn 命中 = 0"**（D-3）。
