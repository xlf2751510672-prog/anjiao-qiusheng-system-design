<!--HEAD id="DOC-MODULE-MAP" kind="map" status="框架已定" max_lines="120"
  upstream="INT-GAME-DAY INT-ZONE-DIFFICULTY INT-WEIGHT-CAP INT-FACTION-DIPLOMACY INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-AC INT-PROFICIENCY INT-DAMAGE-TYPE INT-SAVE FORM-STACK-01"
  req_src="需/01-IMPACT.md 需/90-DOC-RULES.md 第四章"
  provides="MOD-*" consumes="-"
  load_with="00-ENTRY" blocks="-"
-->

# 01-MODULE-MAP · 模块清单与依赖图

> 全局感来源之二。本文件**恒定小**（≤120 行）：只回答"有哪些模块、谁依赖谁、这次该读哪一节"。任何细节写进模块卡，不写这里（L5）。

## 一、模块清单（13 个）

模块码前 11 个**沿用需求层** `90-DOC-RULES` 第四章；后 3 个是本层为"可运行必需"新增（L2 例外档）。

| 节点 | 码 | 落哪个 C++ Module（`ADR-S-0002` **已定**） | 需求层源头 | 关键上游 INT-* | provides | 状态 |
|---|---|---|---|---|---|---|
| `MOD-WRL` | WRL | `AnjiaoSim` · **`UAnjiaoClockSubsystem`（进程级 GameInstance 层，`ARC-OWNERSHIP` D-2 白名单①）+ `UAnjiaoWorldIndexSubsystem`（World 级）** | `需/10-CORE/11-world.md` | `INT-GAME-DAY` `INT-UNIT-SCALE` `INT-ZONE-DIFFICULTY` `INT-FACTION-DIPLOMACY`(定义) | `API-WRL-*` `EVT-WRL-*` `JOB-*` | `[契约已定]`（B2） |
| `MOD-CHR` | CHR | `AnjiaoSim` · `UAnjiaoCharacterComponent`（数值随角色）+ World 级 `JOB-PRESSURE-TICK` 服务 + `AnjiaoCore` 纯函数 | `需/10-CORE/12-character.md` | `INT-ATTR-MOD` `INT-WEIGHT-CAP` `INT-HUNGER/VIGOR/SANITY` `INT-HUNGER-RATE` `INT-SANITY-POOL`⛔ `INT-AC` `INT-RING-TIER` | `API-CHR-*` `EVT-CHR-*` | `[契约已定]`（B3）★压力闸门唯一出口 |
| `MOD-CHT` | CHT | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`**（骰子/伤害唯一入口）· World 级 `UAnjiaoDiceService` + Actor 级 `UAnjiaoDamageableComponent` + `UAnjiaoStackRules` 纯函数 | `需/10-CORE/13-combat.md` | `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `INT-AC` `INT-PROFICIENCY` `INT-DAMAGE-TYPE` `FORM-STACK-01` `INT-SAVE`（`INT-ACTION-SPEED`/`INT-STAND-STILL` **不在本组**，归 B10） | `API-CHT-*` `EVT-CHT-*` `RUN-CHT-*` `RUN-RNG-STREAMS` | `[契约已定]`（B4）★`INV-01/02` 落点；⚠ `API-CHT-006` 因 `OPEN-0224` 停在 `[设计中]` |
| `MOD-MGC` | MGC | `AnjiaoSim` 服务 + 角色侧 Component（首版**不引入 GAS**，`ADR-S-0005`） | `需/10-CORE/14-magic.md` | `INT-SPELL-SLOT` `INT-SPELL-DC` `INT-CONCENTRATION` `INT-SPELL-COOLDOWN` `INT-HALF-CASTER` `INT-BUFF-SLOT` | `API-MGC-*` | `[未开工]` |
| `MOD-CLS` | CLS | `AnjiaoSim` · 数据驱动，无 Actor | `需/10-CORE/15-class.md` | `INT-LEVEL-CAP` `INT-PROFICIENCY` `INT-HALF-CASTER` | `API-CLS-*` | `[未开工]`（**批次 = B10**，用户 2026-11-11 指派；契约组 = `30-CONTRACT/38` 的 `API-CLS-*` 半边） |
| `MOD-BLD` | BLD | `AnjiaoSim` WorldSubsystem（生成权唯一）+ Actor 装配在 `AnjiaoPresentation` | `需/20-SYSTEM/21-building.md` | `INT-FOOTPRINT` `INT-DURA-MODEL`(设施) `INT-DRIVE` `INT-TIER` | `API-BLD-*` `EVT-BLD-*` | `[未开工]` |
| `MOD-FOOD` | FOOD | `AnjiaoSim` 服务（buff 走 `TYP-BUFF` 隔离） | `需/20-SYSTEM/22-food.md` | `INT-HUNGER-RATE` `INT-SPOILAGE-MODEL` `INT-CRAFT-MULT` `INT-BUFF-SLOT` `FORM-STACK-01` | `API-FOOD-*` | `[未开工]`（**批次拆两面**，用户 2026-11-11 指派：主体＝食谱/制作倍率/腐坏结算/日代谢数值归 **B8**，料理增益位面（`INT-BUFF-SLOT`／`EXP-BUFF`）归 **B11**。⚠ `API-FOOD-*` **尚无归属契约组**（注册表 31~38 八组不含 FOOD）⇒ B8 开工先新建 `30-CONTRACT/39` 并补注册表一行） |
| `MOD-ECO` | ECO | `AnjiaoSim` WorldSubsystem（刷新/索敌结算） | `需/20-SYSTEM/23-ecology.md` | `INT-BODY-SIZE` `INT-SC-TRAILEFFECT`(结算) `INT-ZONE-DIFFICULTY` `INT-DIE-ROLL` | `API-ECO-*` `EVT-ECO-*` | `[未开工]`（批次 = B9；**`OPEN-0229` 的 CW／WP 失温结算 owner = 本模块**，用户 2026-11-11 指派） |
| `MOD-ITEM` | ITEM | `AnjiaoSim` 实现 + **接口声明在 `AnjiaoCore`** · World 级 `UAnjiaoItemSubsystem`（五个 `RUN-ITEM-*` + 实例号发号器）+ `UAnjiaoItemRules` 纯函数（**不设 Actor 级组件**：物品宿主是容器不是持物者） | `需/20-SYSTEM/24-equip-item.md` | `INT-WEIGHT-CAP`(占用侧) `INT-STACK` `INT-SLOT` `INT-INVENTORY` `INT-DURA-MODEL`(装备) `INT-QUALITY-TIER` `INT-RARITY-LADDER` `INT-SPOILAGE-MODEL` `INT-SC-TRAILEFFECT`(数值) `INT-PROJECTILE` `FORM-STACK-01`(外包求值) | `API-ITEM-*` `EVT-ITEM-*` `RUN-ITEM-*` `TYP-SLOT/DURA-BAND/ENCUMBRANCE-BAND/WEAR-CAUSE` | `[契约已定]`（B5）★耐久唯一 writer=`API-ITEM-011`；⚠ 体积轨零字段（`OPEN-0133`）、`TOOL_USE` 一条原因路径因 `OPEN-0230` 停在 `[设计中]`、CW/WP 只出读数（`OPEN-0229`） |
| `MOD-ECON` | ECON | `AnjiaoSim` 服务（定价单入口） | `需/20-SYSTEM/25-economy.md` | `INT-PRICE` `INT-PRICE-BUY` `INT-PRICE-SELL` `INT-FACTION-DIPLOMACY`(定价减免) | `API-ECON-*` | `[未开工]` |
| `MOD-DUN` | DUN | `AnjiaoSim` WorldSubsystem + 运行时关卡流送（`ARC-TOPOLOGY` D-4） | `需/20-SYSTEM/26-dungeon.md` | `INT-ZONE-DIFFICULTY` `INT-DIE-ROLL` `INT-SAVE` | `API-DUN-*` `SEQ-EXTRACT` | `[未开工]` |
| `MOD-UI` | UI | `AnjiaoPresentation` · UMG（**原生，不用 CommonUI**） | 需求层**无系统稿** ↑`可运行必需` | 引用各模块 `EVT-*` 渲染 | `API-UI-*` | `[未开工]` 需 `ADR-S-0003` |
| `MOD-INP` | INP | `AnjiaoPresentation` · Enhanced Input | `需/10-CORE/13-combat.md` `INT-ACTION-SPEED` | `INT-ACTION-SPEED` `INT-STAND-STILL` | `API-INP-*` | `[未开工]` 需 `ADR-S-0003` |
| `MOD-SAV` | SAV | **`AnjiaoSave` 独立 Module** · `UAnjiaoSaveSubsystem`（进程级 GameInstance 层，白名单第④件＝`ARC-OWNERSHIP` D-2 的"+`MOD-SAV`"）+ **自持实时计时器**（"每若干实时分钟"档，只产生存档请求、永不写 `RUN-*`，故**不是** `JOB-*`；登记例外见 `10-ARCH/13` 第 3.2 节） | `需/40-INTERFACE.md` `INT-SAVE` 节 + `11-world 第 6.2 节` | `INT-SAVE` `INV-07` `INV-08` | `API-SAV-001~010` `API-SAV-DAILY` `EVT-SAV-001/002` `RUN-SAVE-HEADER/INDEX` `RUN-SETTINGS` `TYP-SAVE-SLOT-KIND/SAVE-TRIGGER/MIGRATE-OUTCOME` | `[契约已定]`（B7）★第四层唯一输入面＝`10-ARCH/15` 第 2 节面清单；正文（`API-SAV-*` 定义体）在 `10-ARCH/15` 不在契约组；⚠ 七个待交面（B8~B13）本批零字段、`API-SAV-007` 的战斗读数待 B10 |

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

**状态**：`01-MODULE-MAP` v1 ｜ 更新 2026-11-11（**B7：`MOD-SAV` 转 `[契约已定]`**，`API-SAV-*` 定义体在 `10-ARCH/15` 而非契约组，版本与迁移口径新增 `ADR-S-0013`；B6 只动数据管线、不改模块状态；此前 B5 令 `MOD-ITEM` 转正、`SM-EQUIP-DURA` 独立成文于 `40-STATE/47`、`40-STATE/44` 收为 `SM-FACILITY-STATE` 独占（节点 ID 未变＝定义位置迁移，仍 `[未开工]` 等 B8）；连同 B2 `MOD-WRL`、B3 `MOD-CHR`、B4 `MOD-CHT`，**其余 8 模块仍 `[未开工]`**）｜ 阻塞项：无（`ADR-S-0002`/`ADR-S-0011`/`ADR-S-0013` 已接受；`ADR-S-0003` 只卡 B14）｜ ✅ 已指派（2026-11-11 用户裁定）：`OPEN-0229`（CW／WP 的接口条目与失温结算 owner）= **B9 `MOD-ECO`**——↑ `需/24-equip-item 第 2.6 节` 明写 CW **首版全量实装**且为验收口径第一条，指派后首版验收有归属批次；同批裁定 `MOD-CLS` = **B10**、`MOD-FOOD` 主体 = **B8** + 料理增益位面 = **B11**（三行状态列已标注）
