<!--HEAD id="DOC-MODULE-MAP" kind="map" status="框架已定" max_lines="120"
  upstream="INT-GAME-DAY INT-ZONE-DIFFICULTY INT-WEIGHT-CAP INT-FACTION-DIPLOMACY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-AC INT-PROFICIENCY INT-DAMAGE-TYPE INT-SAVE FORM-STACK-01"
  req_src="需/01-IMPACT.md 需/90-DOC-RULES.md 第四章"
  provides="MOD-*" consumes="-"
  load_with="00-ENTRY" blocks="-"
-->

# 01-MODULE-MAP · 模块清单与依赖图

> 全局感来源之二。本文件**恒定小**（≤120 行）：只回答"有哪些模块、谁依赖谁、这次该读哪一节"。任何细节写进模块卡，不写这里（L5）。

## 一、模块清单（14 个）

模块码前 11 个**沿用需求层** `90-DOC-RULES` 第四章；后 3 个是本层为"可运行必需"新增（L2 例外档）。

| 节点 | 码 | 落哪个 C++ Module（`ADR-S-0002` **已定**） | 需求层源头 | 关键上游 INT-* | provides | 状态 |
|---|---|---|---|---|---|---|
| `MOD-WRL` | WRL | `AnjiaoSim` · **`UAnjiaoClockSubsystem`（进程级 GameInstance 层，`ARC-OWNERSHIP` D-2 白名单①）+ `UAnjiaoWorldIndexSubsystem`（World 级）** | `需/10-CORE/11-world.md` | `INT-GAME-DAY` `INT-UNIT-SCALE` `INT-ZONE-DIFFICULTY` `INT-FACTION-DIPLOMACY`(定义) | `API-WRL-*` `EVT-WRL-*` `JOB-*` | `[契约已定]`（B2） |
| `MOD-CHR` | CHR | `AnjiaoSim` · `UAnjiaoCharacterComponent`（数值随角色）+ World 级 `JOB-PRESSURE-TICK` 服务 + `AnjiaoCore` 纯函数 | `需/10-CORE/12-character.md` | `INT-ATTR-MOD` `INT-WEIGHT-CAP` `INT-HUNGER/VIGOR/SANITY` `INT-HUNGER-RATE` `INT-SANITY-POOL`⛔ `INT-AC` `INT-RING-TIER` | `API-CHR-*` `EVT-CHR-*` | `[契约已定]`（B3）★压力闸门唯一出口 |
| `MOD-CHT` | CHT | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`**（骰子/伤害唯一入口）· World 级 `UAnjiaoDiceService` + Actor 级 `UAnjiaoDamageableComponent` + `UAnjiaoStackRules` 纯函数 | `需/10-CORE/13-combat.md` | `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `INT-AC` `INT-PROFICIENCY` `INT-DAMAGE-TYPE` `FORM-STACK-01` `INT-SAVE`（`INT-ACTION-SPEED`/`INT-STAND-STILL` **不在本组**，**B10 已交** = `MOD-INP` 门控侧） | `API-CHT-*` `EVT-CHT-*` `RUN-CHT-*` `RUN-RNG-STREAMS` | `[契约已定]`（B4）★`INV-01/02` 落点；✅ `API-CHT-006` 已按 `OPEN-0224` 已决转正（B15，五条暴击合成；~~原"停 [设计中]"~~ 作废留痕，第三十六批同步） |
| `MOD-MGC` | MGC | `AnjiaoSim` · World 级 `UAnjiaoMagicSubsystem`（法术位/增益逐角色一份、以身份寻址）+ `UAnjiaoMagicRules` 纯函数；**不设 Actor 级组件、零 `SpawnActor`、零 `JOB-*`**（首版**不引入 GAS**，`ADR-S-0005`） | `需/10-CORE/14-magic.md` | `INT-SPELL-SLOT` `INT-SPELL-DC` `INT-CONCENTRATION` `INT-SPELL-COOLDOWN` `INT-HALF-CASTER` `INT-BUFF-SLOT` `INT-RING-TIER` `INT-DISEASE` | `API-MGC-001~015` `EVT-MGC-001~004` `RUN-SPELL-SLOTS` `RUN-BUFF-SLOTS` `SM-CONCENTRATION` | `[契约已定]`（B11；契约组 = `30-CONTRACT/36` MGC 半边）★法术位/专注/冷却/DC/增益位五问权威、`SEC-MGC` #18、增益唯一入料口 `API-MGC-012`；✅ 专注单次 20%（`OPEN-0241` 已决）、恢复串行＋长休全环位（`OPEN-0242` 已决）、记忆随时换（`OPEN-0243` 已决）——需求库第三十一批 `ADR-0030` D-1/D-2/D-3（~~原三处 ⛔ 接缝~~ 作废留痕，第三十六批同步）；**建造侧不占法术位**（`OPEN-0075`）、**升环零入口**、**先攻零节点** |
| `MOD-CLS` | CLS | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`** · **Actor 级 `UAnjiaoProgressionComponent`**（逐角色一份，与 `UAnjiaoCharacterComponent` 并列）+ `UAnjiaoClsRules` 纯函数；**不设 World 级 Subsystem、零 `JOB-*`**（成长无周期节拍，`ADR-S-0016` D-1） | `需/10-CORE/15-class.md` | `INT-LEVEL-CAP` `INT-PROFICIENCY` `INT-HALF-CASTER` | `API-CLS-001~013` `EVT-CLS-001/002` `RUN-CLS-PROGRESSION` | `[契约已定]`（B10；契约组 = `30-CONTRACT/38` 的 CLS 半边，DUN 半边 B13 已写实 ⇒ 整组 `[契约已定]`；~~原"仍 [未开工] 归 B13"~~ 作废留痕，第三十六批同步）★`RUN-CLS-PROGRESSION` 唯一 writer、`SEC-CLS` #16；**不写 `DistributablePoints`**（经 `API-CHR-014` 请求加点，writer 唯一 `MOD-CHR`）；✅ `API-CLS-008` 效果侧已决（`OPEN-0236`，`INT-WEAPON-DICE` 玩家骰梯已立，按 ↑ 填 `MASTERY-*` 行）、升级 HP 回满已决（`OPEN-0225`，公式 `floor(力量调整值÷2)` 负记 0；~~原"空列/停 [设计中]"~~ 作废留痕，第三十六批同步）、**零先攻节点**（`OPEN-0235` ✅用户裁定取消）；`XP-SRC-*` 七来源本批只接击杀一个调用方 |
| `MOD-BLD` | BLD | `AnjiaoSim` · World 级 `UAnjiaoFacilitySubsystem`（**全工程唯一 `SpawnActor` 调用方** + 独立实例号发号器）+ `UAnjiaoFacilityRules` 纯函数；Actor 级 `AAnjiaoFacilityActor` 装配在 **`AnjiaoPresentation`**（持非持久化"实例号 ↔ Actor"映射） | `需/20-SYSTEM/21-building.md` | `INT-FOOTPRINT` `INT-DURA-MODEL`(设施) `INT-DRIVE` `INT-TIER` `INT-CRAFT-MULT`(设施侧) `INT-SPOILAGE-MODEL`③ `INT-PROJECTILE`(回收) | `API-BLD-*` `EVT-BLD-*` `RUN-FACILITY-*` `TYP-FACILITY-STATE/TEARDOWN-MODE/WEAR-TRIGGER` | `[契约已定]`（B8）★损耗层 L3 唯一 writer=`API-BLD-014`、占地判定唯一入口=`API-BLD-001`；✅ `API-BLD-015` 倍率值与作用轴已决（`OPEN-0231`／`0232`，速率乘数轴，只填 `SLOWDOWN-*` 行）、`API-BLD-020` 防疫效果已决（`OPEN-0233`，`INT-DISEASE` 已立，只填 `MEDICAL-*` 行）——~~原"空列/零字段"~~ 作废留痕（第三十六批同步）；**损耗层 L2 零字段**、零新 `JOB-*`（`ADR-S-0014` D-3） |
| `MOD-FOOD` | FOOD | `AnjiaoSim` · World 级 `UAnjiaoFoodSubsystem`（出锅槽按**设施实例号**寻址、单调计数全局一份）+ `UAnjiaoFoodRules` 十条纯函数；**不设 Actor 级组件**（料理宿主是设施实例号 + 物品实例号，本模块零 `SpawnActor`） | `需/20-SYSTEM/22-food.md` | `INT-HUNGER-RATE` `INT-SPOILAGE-MODEL`② `INT-CRAFT-MULT`(料理侧) `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `FORM-STACK-01` | `API-FOOD-*` `EVT-FOOD-*` `RUN-CRAFT-SLOTS` `RUN-FOOD-MONOTONY` | `[契约已定]`（B8，**只转三面**：食谱与制作倍率／腐坏结算／日代谢与缺粮档数值 owner）★腐坏②层唯一结算方=`API-FOOD-013`；✅ `API-FOOD-010` 的**"饮水风险 → 患病"一条分支**已决（`OPEN-0233`，`INT-DISEASE` 已立，后果按 ↑ 投递；~~原"停 [设计中] 只掷骰不投递"~~ 作废留痕，第三十六批同步）；**料理增益位面（`INT-BUFF-SLOT`／`EXP-BUFF`）归 B11**（本批只以 `BuffRowId` 转交、零槽字段）；契约组 = `30-CONTRACT/39`（B8 新建，号段 `API-FOOD-001~099`／`EVT-FOOD-001~099` 由该批自声明，L10） |
| `MOD-ECO` | ECO | `AnjiaoSim` · World 级 `UAnjiaoEcoSubsystem`（刷新／索敌／采集／尸体腐坏结算）+ `UAnjiaoEcoRules` 纯函数；**零 `SpawnActor`**（生物个体实例化归后续批次） | `需/20-SYSTEM/23-ecology.md` | `INT-BODY-SIZE` `INT-SC-TRAILEFFECT`(结算) `INT-ZONE-DIFFICULTY` `INT-SPOILAGE-MODEL`①(尸体) `INT-DIE-ROLL` `INT-HOSTILITY`⛔ `INT-GATHER-METHOD`⛔ `INT-CARCASS-SPOIL`⛔ | `API-ECO-*` `EVT-ECO-*` `RUN-ECO-POPULATION` `TYP-CARCASS-STAGE` | `[契约已定]`（B9）★尸体四阶段腐坏结算唯一方=`API-ECO-CARCASS`（`RUN-SPOILAGE.Settler=MOD-ECO`）、SC 索敌结算=`API-ECO-TRAIL`；✅ CW／WP 失温四档后果已决（`OPEN-0229`，`INT-WARMTH`/`INT-WETNESS` 已立、后果定义源归装备稿，`API-ECO-THERMAL` 只填 `THERMAL-*` 行；~~原"只交一半、停 [设计中]"~~ 作废留痕，第三十六批同步）、区块边长 `OPEN-0221`／季长 `OPEN-0222` ✅已决（`INT-CHUNK` 16×16 占地格、季长 24 游戏日，均 `[初值]`，只填表）、`TYP-HOSTILITY` 保持**零成员**（`INT-HOSTILITY` 待立项）；**基地卫生（腐坏尸体每晚扣理智）已由用户裁定取消（`OPEN-0234`），本模块零每游戏夜结算** |
| `MOD-ITEM` | ITEM | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`** · World 级 `UAnjiaoItemSubsystem`（五个 `RUN-ITEM-*` + 实例号发号器）+ `UAnjiaoItemRules` 纯函数（**不设 Actor 级组件**：物品宿主是容器不是持物者） | `需/20-SYSTEM/24-equip-item.md` | `INT-WEIGHT-CAP`(占用侧) `INT-STACK` `INT-SLOT` `INT-INVENTORY` `INT-DURA-MODEL`(装备) `INT-QUALITY-TIER` `INT-RARITY-LADDER` `INT-SPOILAGE-MODEL` `INT-SC-TRAILEFFECT`(数值) `INT-PROJECTILE` `FORM-STACK-01`(外包求值) | `API-ITEM-*` `EVT-ITEM-*` `RUN-ITEM-*` `TYP-SLOT/DURA-BAND/ENCUMBRANCE-BAND/WEAR-CAUSE` | `[契约已定]`（B5）★耐久唯一 writer=`API-ITEM-011`；⚠ 体积轨零字段（`OPEN-0133`，首版不实装）；✅ `TOOL_USE` 次数轴已取消（`OPEN-0230`，工具与武器共用百分比轴，`ToolUseCount` 字段可删；~~原"停 [设计中]"~~ 作废留痕）、CW/WP 结算已决（`OPEN-0229`，只填表；第三十六批同步） |
| `MOD-ECON` | ECON | `AnjiaoSim` · 进程级 `UAnjiaoEconomySubsystem`（关系面 World 级一份、宿主进程级保跨地牢连续）+ `UAnjiaoEconomyRules` 纯函数；**零 `SpawnActor`、零自掷骰、零金币字段、零增益槽** | `需/20-SYSTEM/25-economy.md` `需/20-SYSTEM/21-building.md 第 3.6 节` | `INT-PRICE` `INT-PRICE-BUY` `INT-PRICE-SELL` `INT-FACTION-DIPLOMACY` `INT-BLACK-MARKET` `INT-DEMAND-DRIFT`⛔ `INT-RESTAURANT-PREMIUM`⛔ | `API-ECON-001~007` `API-ECON-DAILY` `EVT-ECON-001~004` `RUN-ECON-RELATION` `JOB-RAID-ROLL` | `[契约已定]`（B12；契约组 = `30-CONTRACT/35`）🧊 **第三十一批阵营机制冻结**（需求库 `ADR-0030` D-8 / 本层 `ADR-S-0019`）：收税/袭击/好感/限购/任务取消、阵营中立 ⇒ `API-ECON-003~007`/`DAILY`/`JOB-RAID-ROLL`/`EVT-ECON-001~003`/`SM-SETTLEMENT-RELATION`/关系面冻结（R10 留痕）；**保留定价/交易/黑市/金币**（`API-ECON-001/002`/`EVT-ECON-004`/`API-CHR-015`）；`SEC-ECON` #19 冻结保留、`schema_version=6` 不变。⚠ 卖价范围 ⛔`OPEN-0032`；~~归属/级别/月度/任务四接缝~~ 随冻结归档（`OPEN-0244` ✅中心格、`0245`/`0246`/`0247` 🧊）；**金币归 `MOD-CHR`** |
| `MOD-DUN` | DUN | `AnjiaoSim` · World 级 `UAnjiaoDungeonSubsystem` + `UAnjiaoDungeonRules` 纯函数 + 运行时关卡流送（`ARC-TOPOLOGY` D-4）；**零 `SpawnActor`、零自掷骰、零金币字段、零 HP 直写** | `需/20-SYSTEM/26-dungeon.md`（第 2~8 节）`需/10-CORE/11-world.md 第 6.1/6.2.3 节` | `INT-ZONE-DIFFICULTY` `INT-DIE-ROLL` `INT-RARITY-LADDER` `INT-GAME-DAY` `INT-WEIGHT-CAP` `INT-SANITY` `INT-SAVE` | `API-DUN-001~008` `EVT-DUN-001~003` `RUN-DUN-INSTANCE` `RUN-DUN-INSURANCE` `RUN-UNIQUE-MARKS`(首通/鲸尸) `SEQ-EXTRACT` | `[契约已定]`（B13）★实例 World 级一份（种子复现）、四路压力只组合、撤离权威 + 死亡三层容错 + 简单三选一、保险按实际带出（200/300+13%·8%/15%）、掉落消费唯一源（经 `API-CHT-DIE` `LOOT` 域）；`SEC-UNIQUE` #20 + `SEC-DUN` #21（6→7）；⚠ 生成规模 ⛔`OPEN-0008`、生成算法 `[待实装期]`；🧊 袭击队 Actor 已移除（`ADR-S-0019` D-4）；**金币归 `MOD-CHR`**、HP 治疗经 `API-CHT-005`、物品经 `API-ITEM-001`/`002` |
| `MOD-UI` | UI | `AnjiaoPresentation` · UMG（**原生，不用 CommonUI**）· `UAnjiaoHudWidget`/`UAnjiaoMenuWidget`（表现层控件）+ `UAnjiaoSettingsService`（进程级，设置面唯一 writer）；**零 `SpawnActor`、零 `JOB-*`、零进度 `RUN-*` 写** | 需求层**无系统稿** ↑`可运行必需` | 引用各模块 `EVT-*` 渲染 + 只读读数 | `EVT-UI-001~008` `RUN-SETTINGS` | `[契约已定]`（B14 整卡转正；B15 补 006~008 创建/休息/加点；`ADR-S-0003` D-2／`ADR-S-0021`）★纯只读消费面 + 意图通路（provides 收窄 `EVT-UI-*`，零 `API-UI-*`）；HUD 四项可读（三压力/负重/时间/伤害数字）+ 地牢面板只读 `EVT-DUN-*`/`API-DUN-002` + 保险/三选一经意图；`RUN-SETTINGS` 独立文件不进迁移链；⚠ HUD 布局 ⛔`OPEN-0249`／镜头 ⛔`OPEN-0250`／引导 ⛔`OPEN-0251`／键位 ⛔`OPEN-0248`／设置项 ⛔`OPEN-0253`；🧊 冻结面板零渲染（`ADR-S-0019`） |
| `MOD-INP` | INP | **一分为二**：**门控侧 `AnjiaoSim`** · World 级 `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`（全工程只有一份，`JOB-ACTION-TICK` 宿主）+ `UAnjiaoActionGateRules` 纯函数；**采集侧 `AnjiaoPresentation`** · Enhanced Input + Actor 级 `UAnjiaoInputCollectorComponent`（**B14 已实现**，零 `RUN-*`、零 `API-*`，只调一次 `API-INP-001`）+ `UAnjiaoCharacterMoveComponent`（移动权威，移速比率应用点） | `需/10-CORE/13-combat.md` `INT-ACTION-SPEED` `INT-COMBAT-STATE` | `INT-ACTION-SPEED` `INT-STAND-STILL` `INT-SAVE`(硬规则①) `INT-COMBAT-STATE` | `API-INP-001~007` `EVT-INP-001/002` `RUN-INP-ACTION-GATE` `JOB-ACTION-TICK` | `[契约已定]`（B14 整卡转正：门控半边 B10 + 采集侧半边 B14；契约组 = `30-CONTRACT/40`，`ADR-S-0003`/`ADR-S-0021`）★动作锁定与站定判定唯一权威、`SEC-INP` #17、战斗态读数是 `API-SAV-007` 的唯一来源；**战斗态完整判据 B14 已交**（`API-INP-005` 三锚点 + 脱战、`API-INP-007` 锚点直调，`SEC-INP` 7→8）；⚠ 冷却截止一项 `OPEN-0237` 已决写入归后续批次、执行窗口不拆三段（`OPEN-0205`）、键位 ⛔`OPEN-0248` |
| `MOD-SAV` | SAV | **`AnjiaoSave` 独立 Module** · `UAnjiaoSaveSubsystem`（进程级 GameInstance 层，白名单第④件＝`ARC-OWNERSHIP` D-2 的"+`MOD-SAV`"）+ **自持实时计时器**（"每若干实时分钟"档，只产生存档请求、永不写 `RUN-*`，故**不是** `JOB-*`；登记例外见 `10-ARCH/13` 第 3.2 节） | `需/40-INTERFACE.md` `INT-SAVE` 节 + `11-world 第 6.2 节` | `INT-SAVE` `INV-07` `INV-08` | `API-SAV-001~010` `API-SAV-DAILY` `EVT-SAV-001/002` `RUN-SAVE-HEADER/INDEX` `RUN-SETTINGS` `TYP-SAVE-SLOT-KIND/SAVE-TRIGGER/MIGRATE-OUTCOME` | `[契约已定]`（B7）★第四层唯一输入面＝`10-ARCH/15` 第 2 节面清单；正文（`API-SAV-*` 定义体）在 `10-ARCH/15` 不在契约组；⚠ **待交面清零**（B13 已交 #20/#21）；`API-SAV-007` 的战斗态读数 **B10 已交**（来源 = `API-INP-005`，只读 `bBlocksSave` 一位）；`API-SAV-009` 死亡终结调用方 **B13 已写实**（`50-SEQ/56`）；面清单已交 **21 面**（B13 新增 #20 `SEC-UNIQUE`／#21 `SEC-DUN`，`SEC-ECON` #19 🧊冻结保留；**B14 #17 `SEC-INP` 加两战斗态锚点字段、B15 #3 `SEC-CHR-ATTR` 加 `HitDiceSpent`**）、`schema_version` = **9**（B15 `Migrate_v8_to_v9`） |

> 装配根与注入点 = `AnjiaoGame`（只做装配，不写业务规则）；编辑器工具 = `AnjiaoEditor`。边界规则的机械判据见 `10-ARCH/11` 第 1 节 B-1~B-5。

## 二、依赖图（箭头 = 上游变更冲击下游）

运行时数据流**沿用需求层 `01-IMPACT` 第一节的方向**，本层只在其上叠三条工程侧约定：

```
        [配置面] 30-DATA 表 → TYP-* RowStruct → 只读快照（禁止运行时改写）
                                   ↓
  MOD-WRL(时间/空间/势力基准) ──► 所有模块的唯一时钟与刻度来源
        ↓                ↓                 ↓
   MOD-CHR ─► MOD-CHT ◄─ MOD-MGC ─► MOD-CLS        ← 骰子/伤害只能走 MOD-CHT（INV-01/02）
        ↓         ↓          ↓
   MOD-BLD  MOD-FOOD  MOD-ECO ─► MOD-ITEM          ← 物品/容器/耐久权威只有 MOD-ITEM 一家
        \         \         \      /
          ────────►  MOD-ECON  ◄──                  ← 定价唯一入口
                        ↓
                     MOD-DUN                        ← 消费以上全部
   ───────────────────────────────────────────────
   [横切] MOD-SAV ◄─ 各模块 RUN-*    MOD-UI ◄─ 各模块 EVT-*    MOD-INP ─► MOD-CHT/BLD/ITEM
   [B10 新增边] MOD-CLS ─► MOD-CHR（只经 API-CHR-014 请求加点，不写其字段）
                MOD-SAV ─► MOD-INP（只经 API-INP-005 读 bBlocksSave 一位）
```

**三条工程侧约定**（✅ 已定 · `ADR-S-0002` + `10-ARCH/11` 第 1 节；违反 = 编译期/链接期错误，不靠自觉）：
1. **模拟与表现分离**：`MOD-UI` 只读 `EVT-*` 与快照，任何模块不得反向调用 UI —— 由 `AnjiaoSim` 的 `.Build.cs` 不含 UMG/Slate 强制（判据 B-2）。
2. **单向下层**：`MOD-WRL/CHR` 不得依赖 `BLD/FOOD/ECO/ITEM/ECON/DUN`。出现反向依赖 = 循环，停下走 L4。
3. **随机与伤害不旁路**：任何模块要掷骰或结算伤害，只能调 `API-CHT-DIE` / `API-CHT-DAMAGE` / `API-CHT-001~006`（`INT-DIE-ROLL`/`INT-DAMAGE-PIPELINE` 唯一入口）；实现只存在于 `AnjiaoSim`（判据 B-1/B-4 + GWT-TOPO-02）。**叠加求值"池内取最高、池间相加"全工程只许有 `API-CHT-003` 一处**（`FORM-STACK-01`，判据 `GWT-CHT-06`）。

## 三、节级切片指引（本层控量的主要手段）

| 我这次要干的事 | 只读这些节 |
|---|---|
| 想知道某模块对外提供什么 | 模块卡第 `0/2/3` 节 |
| 想知道某模块内部怎么分 | 模块卡第 `0/4/5/6` 节 |
| 想知道某处需求缺口怎么接 | 模块卡第 `8` 节 + `04-BACKLOG` 对应行 |
| 要交实装 | 模块卡第 `2/5/6/7/9` 节 + 契约组第 `2-N` 节 |
| 要评估改动冲击 | `03-TRACEABILITY` 对应行（脚本生成，勿手读全表） |

**状态**：`01-MODULE-MAP` v1 ｜ 更新 2026-11-13（第三十六批瘦身）。**当前：B0~B16 全部完成、第二层收口**——14 模块全数 `[契约已定]`、第四层派生视图 `74` 已交（21 面 / 187 字段 / 18 副本 / v1→v9，`schema_version=9`）、五条基础链全绿（`GWT-FIVE-CHAINS-01/02`）。下一步转第三层（B17 资产替换 / B18 Windows 落地 / 内容导入）。**逐批交付明细（B2~B16 各批新建/转正/接缝清单）见 `04-BACKLOG` 第二章与 `98-CHANGELOG-S`，本行不再重抄**（第三十六批入口瘦身：原 6494 字符批次摘要移出，权威本体在两份历史文件）。模块级当前状态见上表"状态"列；待决接缝见 `97-OPEN-S`。
