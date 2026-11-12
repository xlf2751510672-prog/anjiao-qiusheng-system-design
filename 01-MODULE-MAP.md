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
| `MOD-CHT` | CHT | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`**（骰子/伤害唯一入口）· World 级 `UAnjiaoDiceService` + Actor 级 `UAnjiaoDamageableComponent` + `UAnjiaoStackRules` 纯函数 | `需/10-CORE/13-combat.md` | `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `INT-AC` `INT-PROFICIENCY` `INT-DAMAGE-TYPE` `FORM-STACK-01` `INT-SAVE`（`INT-ACTION-SPEED`/`INT-STAND-STILL` **不在本组**，**B10 已交** = `MOD-INP` 门控侧） | `API-CHT-*` `EVT-CHT-*` `RUN-CHT-*` `RUN-RNG-STREAMS` | `[契约已定]`（B4）★`INV-01/02` 落点；⚠ `API-CHT-006` 因 `OPEN-0224` 停在 `[设计中]` |
| `MOD-MGC` | MGC | `AnjiaoSim` · World 级 `UAnjiaoMagicSubsystem`（法术位/增益逐角色一份、以身份寻址）+ `UAnjiaoMagicRules` 纯函数；**不设 Actor 级组件、零 `SpawnActor`、零 `JOB-*`**（首版**不引入 GAS**，`ADR-S-0005`） | `需/10-CORE/14-magic.md` | `INT-SPELL-SLOT` `INT-SPELL-DC` `INT-CONCENTRATION` `INT-SPELL-COOLDOWN` `INT-HALF-CASTER` `INT-BUFF-SLOT` `INT-RING-TIER` `INT-DISEASE` | `API-MGC-001~015` `EVT-MGC-001~004` `RUN-SPELL-SLOTS` `RUN-BUFF-SLOTS` `SM-CONCENTRATION` | `[契约已定]`（B11；契约组 = `30-CONTRACT/36` MGC 半边）★法术位/专注/冷却/DC/增益位五问权威、`SEC-MGC` #18、增益唯一入料口 `API-MGC-012`；⚠ 专注窗口 ⛔`OPEN-0241`（只交单次下界）、恢复调度 ⛔`OPEN-0242`、记忆窗口 ⛔`OPEN-0243`（零调用方）；**建造侧不占法术位**（`OPEN-0075`）、**升环零入口**、**先攻零节点** |
| `MOD-CLS` | CLS | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`** · **Actor 级 `UAnjiaoProgressionComponent`**（逐角色一份，与 `UAnjiaoCharacterComponent` 并列）+ `UAnjiaoClsRules` 纯函数；**不设 World 级 Subsystem、零 `JOB-*`**（成长无周期节拍，`ADR-S-0016` D-1） | `需/10-CORE/15-class.md` | `INT-LEVEL-CAP` `INT-PROFICIENCY` `INT-HALF-CASTER` | `API-CLS-001~013` `EVT-CLS-001/002` `RUN-CLS-PROGRESSION` | `[契约已定]`（B10；契约组 = `30-CONTRACT/38` 的 CLS 半边，DUN 半边仍 `[未开工]` 归 B13）★`RUN-CLS-PROGRESSION` 唯一 writer、`SEC-CLS` #16；**不写 `DistributablePoints`**（经 `API-CHR-014` 请求加点，writer 唯一 `MOD-CHR`）；⚠ `API-CLS-008` **只回"选了哪一档"**（档位序 `OPEN-0236` 空列）、升级 HP 回满一条调用停 `[设计中]`（`OPEN-0225`）、**零先攻节点**（`OPEN-0235` ✅用户裁定取消）；`XP-SRC-*` 七来源本批只接击杀一个调用方 |
| `MOD-BLD` | BLD | `AnjiaoSim` · World 级 `UAnjiaoFacilitySubsystem`（**全工程唯一 `SpawnActor` 调用方** + 独立实例号发号器）+ `UAnjiaoFacilityRules` 纯函数；Actor 级 `AAnjiaoFacilityActor` 装配在 **`AnjiaoPresentation`**（持非持久化"实例号 ↔ Actor"映射） | `需/20-SYSTEM/21-building.md` | `INT-FOOTPRINT` `INT-DURA-MODEL`(设施) `INT-DRIVE` `INT-TIER` `INT-CRAFT-MULT`(设施侧) `INT-SPOILAGE-MODEL`③ `INT-PROJECTILE`(回收) | `API-BLD-*` `EVT-BLD-*` `RUN-FACILITY-*` `TYP-FACILITY-STATE/TEARDOWN-MODE/WEAR-TRIGGER` | `[契约已定]`（B8）★损耗层 L3 唯一 writer=`API-BLD-014`、占地判定唯一入口=`API-BLD-001`；⚠ `API-BLD-015` 只出**来源行 ID**（倍率值与作用轴 `OPEN-0231`／`OPEN-0232` 空列）、`API-BLD-020` 只出**产能读数**（防疫效果 `OPEN-0233` 零字段）；**损耗层 L2 零字段**、零新 `JOB-*`（`ADR-S-0014` D-3） |
| `MOD-FOOD` | FOOD | `AnjiaoSim` · World 级 `UAnjiaoFoodSubsystem`（出锅槽按**设施实例号**寻址、单调计数全局一份）+ `UAnjiaoFoodRules` 十条纯函数；**不设 Actor 级组件**（料理宿主是设施实例号 + 物品实例号，本模块零 `SpawnActor`） | `需/20-SYSTEM/22-food.md` | `INT-HUNGER-RATE` `INT-SPOILAGE-MODEL`② `INT-CRAFT-MULT`(料理侧) `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `FORM-STACK-01` | `API-FOOD-*` `EVT-FOOD-*` `RUN-CRAFT-SLOTS` `RUN-FOOD-MONOTONY` | `[契约已定]`（B8，**只转三面**：食谱与制作倍率／腐坏结算／日代谢与缺粮档数值 owner）★腐坏②层唯一结算方=`API-FOOD-013`；⚠ `API-FOOD-010` 的**"饮水风险 → 患病"一条分支**因 `OPEN-0233` 停 `[设计中]`（只掷骰不投递）；**料理增益位面（`INT-BUFF-SLOT`／`EXP-BUFF`）归 B11**（本批只以 `BuffRowId` 转交、零槽字段）；契约组 = `30-CONTRACT/39`（B8 新建，号段 `API-FOOD-001~099`／`EVT-FOOD-001~099` 由该批自声明，L10） |
| `MOD-ECO` | ECO | `AnjiaoSim` · World 级 `UAnjiaoEcoSubsystem`（刷新／索敌／采集／尸体腐坏结算）+ `UAnjiaoEcoRules` 纯函数；**零 `SpawnActor`**（生物个体实例化归后续批次） | `需/20-SYSTEM/23-ecology.md` | `INT-BODY-SIZE` `INT-SC-TRAILEFFECT`(结算) `INT-ZONE-DIFFICULTY` `INT-SPOILAGE-MODEL`①(尸体) `INT-DIE-ROLL` `INT-HOSTILITY`⛔ `INT-GATHER-METHOD`⛔ `INT-CARCASS-SPOIL`⛔ | `API-ECO-*` `EVT-ECO-*` `RUN-ECO-POPULATION` `TYP-CARCASS-STAGE` | `[契约已定]`（B9）★尸体四阶段腐坏结算唯一方=`API-ECO-CARCASS`（`RUN-SPOILAGE.Settler=MOD-ECO`）、SC 索敌结算=`API-ECO-TRAIL`；⚠ CW／WP **只交一半**（`API-ECO-THERMAL` 只出需求档读数、失温四档后果因 `OPEN-0229` 停 `[设计中]`）、区块边长 `OPEN-0221`／季长 `OPEN-0222` 走表不猜值、`TYP-HOSTILITY` 保持**零成员**（`INT-HOSTILITY` 待立项）；**基地卫生（腐坏尸体每晚扣理智）已由用户裁定取消（`OPEN-0234`），本模块零每游戏夜结算** |
| `MOD-ITEM` | ITEM | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`** · World 级 `UAnjiaoItemSubsystem`（五个 `RUN-ITEM-*` + 实例号发号器）+ `UAnjiaoItemRules` 纯函数（**不设 Actor 级组件**：物品宿主是容器不是持物者） | `需/20-SYSTEM/24-equip-item.md` | `INT-WEIGHT-CAP`(占用侧) `INT-STACK` `INT-SLOT` `INT-INVENTORY` `INT-DURA-MODEL`(装备) `INT-QUALITY-TIER` `INT-RARITY-LADDER` `INT-SPOILAGE-MODEL` `INT-SC-TRAILEFFECT`(数值) `INT-PROJECTILE` `FORM-STACK-01`(外包求值) | `API-ITEM-*` `EVT-ITEM-*` `RUN-ITEM-*` `TYP-SLOT/DURA-BAND/ENCUMBRANCE-BAND/WEAR-CAUSE` | `[契约已定]`（B5）★耐久唯一 writer=`API-ITEM-011`；⚠ 体积轨零字段（`OPEN-0133`）、`TOOL_USE` 一条原因路径因 `OPEN-0230` 停在 `[设计中]`、CW/WP 只出读数（`OPEN-0229`） |
| `MOD-ECON` | ECON | `AnjiaoSim` · 进程级 `UAnjiaoEconomySubsystem`（关系面 World 级一份、宿主进程级保跨地牢连续）+ `UAnjiaoEconomyRules` 纯函数；**零 `SpawnActor`、零自掷骰、零金币字段、零增益槽** | `需/20-SYSTEM/25-economy.md` `需/20-SYSTEM/21-building.md 第 3.6 节` | `INT-PRICE` `INT-PRICE-BUY` `INT-PRICE-SELL` `INT-FACTION-DIPLOMACY` `INT-BLACK-MARKET` `INT-DEMAND-DRIFT`⛔ `INT-RESTAURANT-PREMIUM`⛔ | `API-ECON-001~007` `API-ECON-DAILY` `EVT-ECON-001~004` `RUN-ECON-RELATION` `JOB-RAID-ROLL` | `[契约已定]`（B12；契约组 = `30-CONTRACT/35`）🧊 **第三十一批阵营机制冻结**（需求库 `ADR-0030` D-8 / 本层 `ADR-S-0019`）：收税/袭击/好感/限购/任务取消、阵营中立 ⇒ `API-ECON-003~007`/`DAILY`/`JOB-RAID-ROLL`/`EVT-ECON-001~003`/`SM-SETTLEMENT-RELATION`/关系面冻结（R10 留痕）；**保留定价/交易/黑市/金币**（`API-ECON-001/002`/`EVT-ECON-004`/`API-CHR-015`）；`SEC-ECON` #19 冻结保留、`schema_version=6` 不变。⚠ 卖价范围 ⛔`OPEN-0032`；~~归属/级别/月度/任务四接缝~~ 随冻结归档（`OPEN-0244` ✅中心格、`0245`/`0246`/`0247` 🧊）；**金币归 `MOD-CHR`** |
| `MOD-DUN` | DUN | `AnjiaoSim` WorldSubsystem + 运行时关卡流送（`ARC-TOPOLOGY` D-4） | `需/20-SYSTEM/26-dungeon.md`（第 5/6 节） | `INT-ZONE-DIFFICULTY` `INT-DIE-ROLL` `INT-SAVE` `INT-RARITY-LADDER` | `API-DUN-*` `SEQ-EXTRACT` | `[未开工]`（**B13 施工包已修订**，第三十一批：🧊 移除袭击队 Actor；✅ 保险结算 `OPEN-0203`＋掉落消费 `OPEN-0139` 写实；`SEC-UNIQUE`+`SEC-DUN` 6→7） |
| `MOD-UI` | UI | `AnjiaoPresentation` · UMG（**原生，不用 CommonUI**） | 需求层**无系统稿** ↑`可运行必需` | 引用各模块 `EVT-*` 渲染 | `API-UI-*` | `[未开工]`（**批次 = B14**；`ADR-S-0003` **B10 已接受**⇒ 阻塞解除，只读边界已定、本卡正文未写） |
| `MOD-INP` | INP | **一分为二**：**门控侧 `AnjiaoSim`** · World 级 `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`（全工程只有一份，`JOB-ACTION-TICK` 宿主）+ `UAnjiaoActionGateRules` 纯函数；**采集侧 `AnjiaoPresentation`** · Enhanced Input + Actor 级 `UAnjiaoInputCollectorComponent`（**B14**，零 `RUN-*`、零 `API-*`，只调一次 `API-INP-001`） | `需/10-CORE/13-combat.md` `INT-ACTION-SPEED` | `INT-ACTION-SPEED` `INT-STAND-STILL` `INT-SAVE`(硬规则①) | `API-INP-001~006` `EVT-INP-001/002` `RUN-INP-ACTION-GATE` `JOB-ACTION-TICK` | `[设计中]`（B10 **门控半边 `[契约已定]`**、采集侧归 B14；契约组 = `30-CONTRACT/40`，`ADR-S-0003` 已接受）★动作锁定与站定判定唯一权威、`SEC-INP` #17、战斗态读数是 `API-SAV-007` 的唯一来源；⚠ `API-INP-005` **整条**停 `[设计中]`（判据 `OPEN-0238`，首版只交下界口径）、冷却截止一项 `OPEN-0237` **本批永不写入**、执行窗口不拆三段（`OPEN-0205`） |
| `MOD-SAV` | SAV | **`AnjiaoSave` 独立 Module** · `UAnjiaoSaveSubsystem`（进程级 GameInstance 层，白名单第④件＝`ARC-OWNERSHIP` D-2 的"+`MOD-SAV`"）+ **自持实时计时器**（"每若干实时分钟"档，只产生存档请求、永不写 `RUN-*`，故**不是** `JOB-*`；登记例外见 `10-ARCH/13` 第 3.2 节） | `需/40-INTERFACE.md` `INT-SAVE` 节 + `11-world 第 6.2 节` | `INT-SAVE` `INV-07` `INV-08` | `API-SAV-001~010` `API-SAV-DAILY` `EVT-SAV-001/002` `RUN-SAVE-HEADER/INDEX` `RUN-SETTINGS` `TYP-SAVE-SLOT-KIND/SAVE-TRIGGER/MIGRATE-OUTCOME` | `[契约已定]`（B7）★第四层唯一输入面＝`10-ARCH/15` 第 2 节面清单；正文（`API-SAV-*` 定义体）在 `10-ARCH/15` 不在契约组；⚠ **三个待交面**（B12~B13）本批零字段；`API-SAV-007` 的战斗态读数 **B10 已交**（来源 = `API-INP-005`，只读 `bBlocksSave` 一位）；面清单已交 **19 面**（B12 新增 #19 `SEC-ECON`）、`schema_version` = **6** |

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

**状态**：`01-MODULE-MAP` v1 ｜ 更新 2026-11-12（**B12：`MOD-ECON` 转 `[契约已定]`**——`30-CONTRACT/35` 写实（`API-ECON-001~007` + `API-ECON-DAILY` + `EVT-ECON-001~004`，号段由该批自声明）、`20-MODULE/30` 整卡转正、`40-STATE/45` 的 `SM-SETTLEMENT-RELATION` 转正（好感五档落盘事实、戒备期与欠费独立轴）、新增 `ADR-S-0018`（经济与聚落关系口径）与 `60-DATA-MODEL/71`（经济分册，`RUN-ECON-RELATION` + `DT_EconCfg`）、`10-ARCH/15` 第 2.1 节交 `SEC-ECON` #19（一面单节点 + 金币 `GoldBalance` 随 #3、`schema_version` 5→6、`Migrate_v5_to_v6` 补好感 2/欠费 0/各键集空集）、`61-enums` 第 2.12 节补三条枚举、`10-ARCH/13` 新增 `JOB-RAID-ROLL`（本层第七个 `JOB-*`、T3 相位档、零新 `EXP-*`、账单复用 `EXP-BILL`）、`30-CONTRACT/32` 补 `API-CHR-015`（金币唯一写入口）；⚠ 卖价范围 ⛔`OPEN-0032`／归属判定 ⛔`OPEN-0244`／级别映射 ⛔`OPEN-0245`／月度窗口 ⛔`OPEN-0246`／任务系统 ⛔`OPEN-0247`（均本批 L4 回流或既有号）；**金币归 `MOD-CHR`**、后果转交 BLD/ITEM、袭击队生成归 B13；**B11：`MOD-MGC` 转 `[契约已定]`**——`30-CONTRACT/36` MGC 半边写实（`API-MGC-001~015` + `EVT-MGC-001~004`，号段由该批自声明）⇒ **整组转正**（BLD 半边 B8 已交）、`20-MODULE/24` 整卡转正、`40-STATE/46` 的 `SM-CONCENTRATION` 转正（派生态、零持久化状态位）、新增 `ADR-S-0017`（法术与增益位口径）与 `60-DATA-MODEL/70`（法术／增益分册，`RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS` + `DT_MgcCfg`）、`20-MODULE/27` 料理增益位面写实（`API-FOOD-006` 增益请求 → `API-MGC-012` 唯一入料口）、`10-ARCH/15` 第 2.1 节交 `SEC-MGC` #18（一面两节点、`schema_version` 4→5、`Migrate_v4_to_v5` 补空集）、`61-enums` 第 2.11 节补三条枚举 + `TYP-EXPIRY-CATEGORY` 七→八（`RECOVERY`）、`10-ARCH/13` §3.1 新增 `EXP-RECOVERY`（**零新 `JOB-*`**）；⚠ 专注窗口 ⛔`OPEN-0241`／恢复调度 ⛔`OPEN-0242`／记忆窗口 ⛔`OPEN-0243`（均 `[待系统设计]`、本批 L4 回流）；**建造侧不占法术位**（`OPEN-0075`）、**升环零入口**、**先攻零节点**；**B10：`MOD-CLS` 转 `[契约已定]`、`MOD-INP` 转 `[设计中]`（门控半边 `[契约已定]`）**——新建契约组 `30-CONTRACT/40`（`API-INP-*` 首次有归属组，号段由该批自声明）、`30-CONTRACT/38` 的 CLS 半边写实（DUN 半边仍 `[未开工]` 归 B13 ⇒ 整组 `[设计中]`）、`20-MODULE/25` 整卡转正 + `20-MODULE/33` 门控半边写实、新增 `ADR-S-0003`（UI／输入边界，**同批解除 `MOD-UI` 阻塞**）与 `ADR-S-0016`（战斗环与成长口径）、新增 `60-DATA-MODEL/69`（成长／输入分册）、`40-STATE/43` 的 `SM-ACTION-LOCK` 与 `50-SEQ/54` 的 `SEQ-ATTACK` 同批落地（后者整条 `[设计中]` ✅已解除〔`ADR-0028`〕`OPEN-0224`）、`10-ARCH/15` 第 2.1 节交 `SEC-CLS` #16 + `SEC-INP` #17（两面**共用一次** `schema_version` 3→4、`Migrate_v3_to_v4` 只补空集与哨兵、无新发号器）、`61-enums` 第 2.10 节补四条枚举、`10-ARCH/13` 新增 `JOB-ACTION-TICK`（本层第六个 `JOB-*`、零新 `EXP-*`）；**先攻经用户裁定取消（`OPEN-0235`）**⇒ 全库零先攻节点；⚠ `API-INP-005` 整条 ✅已解除〔`ADR-0028`〕`OPEN-0238`（首版只交下界口径 ⇒ `INT-SAVE` 硬规则①覆盖面窄于需求层意图，已列首版验收报告项）、冷却截止 ✅已解除〔`ADR-0028`〕`OPEN-0237`、武器专精档位序 ✅已解除〔`ADR-0028`〕`OPEN-0236`；**`SEQ-CHAR-CREATE` 改派 B15**、`DistributablePoints` 唯一 writer 收窄为 `MOD-CHR`（经新增 `API-CHR-014` 请求加点）、`MOD-BLD` 的"全工程唯一 `SpawnActor`"收窄为**设施 Actor**；**B9：`MOD-ECO` 转 `[契约已定]`**——写实转正契约组 `30-CONTRACT/37`（CG-ECO 骨架，`API-ECO-*`）、`20-MODULE/28` 转正、新增 `ADR-S-0015`（生态结算口径）与 `60-DATA-MODEL/68`（生态分册）、`10-ARCH/15` 第 2.1 节交 `SEC-WORLD` #15（`schema_version` 2→3、`Migrate_v2_to_v3` 补空集）、`61-enums` 补 `TYP-CARCASS-STAGE` 四成员（`TYP-HOSTILITY` 保持零成员）；**基地卫生经用户裁定取消（`OPEN-0234`）**、CW／WP 只交一半（`OPEN-0229`）；**B8：`MOD-BLD` 与 `MOD-FOOD` 双双转 `[契约已定]`**——新建契约组 `30-CONTRACT/39`（`API-FOOD-*` 首次有归属组，号段由该批自声明）、`30-CONTRACT/36` 的 BLD 半边写实（MGC 半边仍 `[未开工]` 归 B11 ⇒ 整卡 `[设计中]`）、`40-STATE/44` 的 `SM-FACILITY-STATE` 与 `50-SEQ/55` 的 `SEQ-CRAFT` 同步转正、新增 `ADR-S-0014`（设施与生产链口径）与 `60-DATA-MODEL/67`（设施／食物分册）；**B7**：`MOD-SAV` 转 `[契约已定]`，`API-SAV-*` 定义体在 `10-ARCH/15` 而非契约组，版本与迁移口径新增 `ADR-S-0013`；B6 只动数据管线、不改模块状态；此前 B5 令 `MOD-ITEM` 转正、`SM-EQUIP-DURA` 独立成文于 `40-STATE/47`；连同 B2 `MOD-WRL`、B3 `MOD-CHR`、B4 `MOD-CHT`、B11 `MOD-MGC`、B12 `MOD-ECON`，**十一模块 `[契约已定]` + `MOD-INP` `[设计中]`，其余 2 模块仍 `[未开工]`**（`MOD-DUN` B13、`MOD-UI` B14））｜ 阻塞项：无（`ADR-S-0002`/`0003`/`0011`/`0013`/`0014`/`0015`/`0016`/`0017` 已接受；**`ADR-S-0003` 对 B14 的阻塞由 B10 解除**）｜ ✅ 已指派（2026-11-11 用户裁定）：`OPEN-0229`（CW／WP 的接口条目与失温结算 owner）= **B9 `MOD-ECO`**——↑ `需/24-equip-item 第 2.6 节` 明写 CW **首版全量实装**且为验收口径第一条，指派后首版验收有归属批次；同批裁定 `MOD-CLS` = **B10（已交付）**、`MOD-FOOD` 主体 = **B8**（已交付）+ 料理增益位面 = **B11**（三行状态列已标注）
