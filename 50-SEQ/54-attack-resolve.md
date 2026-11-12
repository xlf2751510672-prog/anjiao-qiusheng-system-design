# 时序：攻击结算链时序（起锁→站定→弹药→命中→伤害→击杀→经验） ｜ `SEQ-ATTACK`

<!--HEAD id="SEQ-ATTACK" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-AC INT-PROFICIENCY INT-PROJECTILE INT-ACTION-SPEED INT-STAND-STILL INT-LEVEL-CAP INT-VIGOR INT-SAVE FORM-STACK-01 INV-01 INV-02 INV-07 ADR-S-0016"
  req_src="需/10-CORE/13-combat.md 第 2.3.1 节 第 2.3.2 节 第 2.3.3 节 第 2.3.5 节 第 2.3.6 节 第 2.3.7 节 第 3.2.5 节 需/10-CORE/15-class.md 第 5.3 节 第 5.4 节 需/10-CORE/11-world.md 第 6.1 节 需/20-SYSTEM/23-ecology.md 第 1.7 节 需/20-SYSTEM/24-equip-item.md 第 3.2 节"
  provides="SEQ-ATTACK" consumes="MOD-INP MOD-CHT MOD-ITEM MOD-ECO MOD-CLS MOD-CHR MOD-WRL API-INP-001 API-CHT-006 API-ECO-003 API-CLS-002 API-ITEM-017"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/33-dice-damage.md 30-CONTRACT/34-container-item.md 30-CONTRACT/37-ecology-gathering.md 30-CONTRACT/38-progression-dungeon.md 30-CONTRACT/40-input-action.md 30-CONTRACT/32-attributes.md 40-STATE/43-action-lock.md 60-DATA-MODEL/65-structs-combat.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/61-enums.md 10-ARCH/13-tick-scheduling.md 95-DECISION/51-ADR/ADR-S-0010-dice-damage-pipeline.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0019 OPEN-0024 OPEN-0026 OPEN-0205"
-->

> 状态：`[契约已定]`（2026-11-13 · B15 整链转正）。**命中步 A4 已解除**——`OPEN-0224` 由需求库第二十七批 `ADR-0028` 第 4 条裁决（五条合成、「大失误」作废），`API-CHT-006` 同批转 `[契约已定]`（`30-CONTRACT/33`／`ADR-S-0022` D-6）⇒ **A1~A8 与 F1~F6 全链可交实装**（原"整链停 `[设计中]`、A4 不准入"留痕不删，R10）。暴击参数从 `DT_CombatCfg.CRIT-*` 行读入，**行值仍 ⛔`OPEN-0008`**、缺行断言报号。
> 本文件**不含任何规则与数值**：每步"做什么"由 `30-CONTRACT/40`（`API-INP-*`）、`33`（`API-CHT-*`）、`34`（`API-ITEM-017`）、`37`（`API-ECO-003`）、`38`（`API-CLS-*`）的权威契约决定，本处只锁定**谁在什么时候被调用**、以及**步骤之间不可调换的理由**（同 `55-craft-flow` 的分工）。
> ⚠ **本链由玩家动作驱动，不是节拍链**：唯一的节拍参与是 **A8 的解锁**（T1 `JOB-ACTION-TICK`），它**不构成本链的一步**——否则"解锁"就依赖玩家再按一次键，快进等价当场失效（同 `55` 文首 ⚠ 第二条手法）。
> ⚠ **本链零 `SpawnActor`、零 HP 直写、零掷骰**：尸体由 `MOD-ECO` 生成、HP 由 `API-CHT-005` 写、骰由 `API-CHT-DIE` 掷（`INV-01`／`INV-02`／`ARC-OWNERSHIP` D-2）。链内出现这三类调用 = 违例（判据 `GWT-ATTACK-02`／`03`）。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **发起**：玩家动作（`MOD-INP` 采集侧，`AnjiaoPresentation`，**B14 才实现**）→ `TYP-ACTION-INTENT` → `API-INP-001`。**本链无 `JOB-*` 发起方**；怪物攻击的发起归 **B13**（同一组契约、另一条发起路径）。
- **门控**：`MOD-INP` 门控侧（`AnjiaoSim`，World 级单例）——准入、执行窗口、站定理由、战斗态读数。**战斗态锚点**（B14，`ADR-S-0021` D-4）：锚点①攻击由门控在 A1 起锁时自察；锚点②受击由伤害管线在 `API-CHT-DAMAGE` 结算后（目标为玩家且来源敌对）**直调** `API-INP-007 ReportCombatAnchor(DAMAGE_TAKEN,...)`；锚点③索敌由 `MOD-ECO` 直调（`EVT-ECO-003` 同刻）。门控**零订阅**（不订阅 `EVT-CHT-001`/`EVT-ECO-003`）。
- **命中与伤害权威**：`MOD-CHT`（`API-CHT-006` → `API-CHT-DAMAGE` → `API-CHT-005`）。**本链只调 `006`，管线由它内部转交**。
- **弹药与装备读数**：`MOD-ITEM`（`API-ITEM-017` 唯一消耗入口、`API-ITEM-012` 损毁读数）。
- **击杀后果**：`MOD-ECO`（`API-ECO-003`：尸体生成 + 腐坏绑定 + 种群 −− + 枯竭窗口 + 投 `EXP-RESPAWN`，**五件事全在它内部**）。
- **成长**：`MOD-CLS`（`API-CLS-002 GrantXp`，**本批唯一 XP 调用方**；升级沿与加点请求都在它内部）。
- **只读参与**：`MOD-CHR`（`API-CHR-006` 体力前置、`API-CHR-009` 扣体力的**权威方**）、`MOD-WRL`（`API-WRL-001` 绝对模拟秒、`API-WRL-011` 格键、`API-WRL-010` 区块键）。
- **广播**：`EVT-INP-001`／`EVT-ITEM-005`／`EVT-CHT-001`／`EVT-CHT-002`／`EVT-ECO-002`／`EVT-CLS-001`（发布点与载荷见各契约组第 3 节，本处不重抄）。
- **不在本链**：① 尸体四阶段腐坏计时与种群补刷（`EXP-SPOILAGE`／`EXP-RESPAWN` 由 `JOB-EXPIRY-TICK` 驱动，B9）；② 掉落（B13 `API-DUN-LOOT`）；③ **死亡结论与撤离**（↑ `需/11-world 第 6.1 节` 是世界层规则，流程归 **B13** `SEQ-EXTRACT`，`ADR-S-0016` D-3 推论二）；④ 声响索敌与惊动（`MOD-ECO` 订阅 `EVT-ITEM-005`，B9 已交）；⑤ 法术攻击、专注中断、法术位（**B11**）；⑥ 休息清零与角色创建（**B15**）；⑦ 换装（**B14** 换装链，`20-MODULE/33` 第 8.1 节）。

## 2. 主路径（编号步骤，每步标注调用与归属）

### 2.1 攻击段 A（玩家一次攻击）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **A1** | `API-INP-001 BeginAction(Intent)` | `MOD-INP` 门控侧 | 准入四查：锁未释放／体力不足（读 `API-CHR-006`）／**手持武器已损毁**（读 `API-ITEM-012`，↑ `需/24-equip-item:557`「武器不能攻击」）／目标不在射程 ⇒ 拒绝 + `BlockReasonRowId`、**零写入零沿**。通过则写 `ActiveActionRowId` + `ExecEndSimSeconds`（**一次写死、不接受比率项**）+ 发 `EVT-INP-001` 恰一次。**冷却截止一项 ✅已解除〔`ADR-0028`〕`OPEN-0237` 本批不写** | ↑ `INT-ACTION-SPEED` · `SM-ACTION-LOCK` |
| **A2** | `API-INP-004 CollectAdvantageSources(Intent)` | `MOD-INP` 门控侧 | 站定不足且属**弓类**远程 ⇒ 出 `TYP-ADVANTAGE-SOURCE.STAND_SHORT` **一条**；**弩免站定**按 `STAND-*` 行豁免位（↑ `OPEN-0191` ✅）。**门控不掷骰**、不判优劣势抵消（抵消在 `API-CHT-DIE`）；成立边界 ⛔`OPEN-0024` | ↑ `INT-STAND-STILL` · ↑ `需/13-combat 第 2.3.2／2.3.6 节` |
| **A3** | `API-ITEM-017 SpendProjectile(InstanceId)`（**仅远程弓箭／弩类**） | `MOD-ITEM` | **恰调一次**：件数减一 + 发 `EVT-ITEM-005`（`MOD-ECO` 订阅做声响与惊动）。**本链不做索敌、不另造第二条消耗沿或声响沿**；叠加上限 ⛔`OPEN-0026`、回收产出归 B8 | ↑ `INT-PROJECTILE` · ↑ `需/13-combat 第 3.2.5 节` |
| **A4** | `API-CHT-006 ResolveAttack(TYP-ATTACK-INTENT)` **[契约已定]**（B15 按 `OPEN-0224` 已决转正） | `MOD-CHT` | 命中 = d20 + 调整值（经 `API-CHT-002`／`001`／`003`）≥ 目标 AC；命中后掷伤害骰并**转交** A5。**暴击按已决五条**（nat20 自动命中／范围是能力参数／骰数 ×2 且固定加值不翻／必定暴击仍过命中／nat1 仅失手，「大失误」作废），参数从 `DT_CombatCfg.CRIT-*` 读入、**行值 ⛔`OPEN-0008` 不填默认**；缺行即 `SEQ-BOOT` 断言报号。A2 的理由作为 `AdvantageSources` 输入位传入；**载荷带实例号**（B15 加两列） | ↑ `INT-DIE-ROLL` · `INT-AC` · `INT-PROFICIENCY` · ↑ `需/13-combat 第 2.3.7 节` |
| **A5** | `API-CHT-DAMAGE ApplyDamage(Request)`（**由 A4 内部转交，本链不第二次调用**） | `MOD-CHT` | 六步顺序（伤害骰 → 类型判定 → 固定减伤 → 扣 HP → 广播）；免疫即终止；经 `API-CHT-005` 写 `CurrentHp` + 发 `EVT-CHT-001`，跨零发 `EVT-CHT-002`。**本链零 HP 直写**；固定减伤来源 ✅已解除〔`ADR-0028`〕`OPEN-0226`（首版空集） | ↑ `INV-02` · ↑ `INT-DAMAGE-PIPELINE` |
| **A6** | `API-WRL-011 GetCellKey` → `API-ECO-003 OnCreatureKilled(CreatureRowId, DeathCell)`（**仅当 A5 产生跨零沿且方向为"跨零"**） | `MOD-WRL` → `MOD-ECO` | **恰调一次**：尸体生成 + 腐坏绑定 + 种群 `CurrentCount` −− + 枯竭窗口 ++／重锚 + 投／重写 `EXP-RESPAWN` **五件事全在 `MOD-ECO` 内部**，本链不重算、不 `SpawnActor`、不写 `RUN-SPOILAGE`。区块键经 `API-WRL-010` 现算（边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`） | ↑ `需/23-ecology 第 1.7 节` · `ADR-S-0015` D-1/D-2 |
| **A7** | `API-CLS-002 GrantXp(XP-SRC-击杀行, Times = 1)` | `MOD-CLS` | **恰调一次**、与 A6 同一次击杀沿；`Times` 是**事实计数不是数值**。跨阈值即 `Level` 进位（可连升多级）、**每级恰一条** `EVT-CLS-001` + 调 `API-CHR-014` 请求加可分配点（`MOD-CLS` 自己不写该字段）。**授予值 ⛔`OPEN-0019`／`OPEN-0008`**；击杀是**可重复来源** ⇒ 走 `GrantXp` 而非 `GrantXpOnce` | ↑ `需/15-class 第 5.3 节` · `ADR-S-0016` D-4/D-8 |
| **A8** | ⚠ 执行窗口到点 → **T1 `JOB-ACTION-TICK`** → `API-INP-002 EndAction`（**不在本链内**） | `JOB-ACTION-TICK` → `MOD-INP` | 清 `ActiveActionRowId` + `ExecEndSimSeconds` 置哨兵 + 发 `EVT-INP-001` 恰一次；**不经 T2 `JOB-EXPIRY-TICK`、不投任何 `EXP-*`**（无副作用的纯解锁不入队列，`10-ARCH/13` 第 95 行分界） | `10-ARCH/13` 第 3.2 节 · `ADR-S-0016` D-5 |

> **体力不在本链的步序里**：A1 只**读** `API-CHR-006` 判"够不够"，实际扣减经 `API-CHR-009` 由**动作的权威模块**结算（量与时机走 `ACTION-EXEC-*` 行）；门控与本链**零扣减**（`GWT-INP-07`）。**打断惩罚同理**归权威模块（`API-INP-002` 已明令门控不代扣）。
> **`TYP-ATTACK-INTENT` 已在 B15 加实例号两列**：`65` 第 2.6 节原预留"将来只加一列、签名与调用方不动"，B15 与 `OPEN-0224` 裁决同批兑现 `AttackerInstanceId`／`TargetInstanceId`（`ADR-S-0022` D-6）；`TYP-ACTION-INTENT` 侧仍持 `TargetInstanceId`（`69` 第 2.3 节），两者不互替。

### 2.2 职业能力分支 F（回气，↑ `需/15-class 第 5.4 节` Lv1）

| # | 调用 | 归属模块 | 产出 / 可断言 | 上游 |
|---|---|---|---|---|
| **F1** | `API-INP-001 BeginAction`（回气的 `ACTION-EXEC-*` 行） | `MOD-INP` 门控侧 | 与 A1 **同一个入口**，不另建"能力专用锁"；需求层的"附赠动作"在实时制下即一次独立动作（↑ `需/13-combat 第 2.3.1 节`） | ↑ `INT-ACTION-SPEED` |
| **F2** | `API-CLS-006 GetFeatureReadout(FeatureRowId)` ＋ `API-INP-005 GetCombatStateReadout()` | `MOD-CLS` ／ `MOD-INP` | 剩余次数 = 上限 − 已用（**现算**）；「**战斗中仅 1 次**」守卫消费战斗态读数 ⇒ **B14 已交完整判据**（三锚点 + 脱战，`ADR-S-0021` D-4）⇒ 本步**照常判定**。**每长休 1 次**那一半由 `FeatureUses` 上限生效（长休清零 caller = `SEQ-REST` L6，B15） | ↑ `需/15-class 第 5.4 节` · `INT-COMBAT-STATE` |
| **F3** | `API-CLS-012 SpendFeatureUse(FeatureRowId)` | `MOD-CLS` | 已用次数 ++（**只写次数，不产生任何效果**）；返回假即整支终止、**零治疗** | 同上 · `ADR-S-0016` D-8 |
| **F4** | `API-CHT-DIE Roll(Expr, COMBAT)` | `MOD-CHT` | 骰池表达式**由调用方从 `FEATURE-*` 行读出**（`1d10 + 战士等级` 的形状 ↑ 需求层，**本链不写死面数与加值**）；域取 `COMBAT`（五分域是 `[技术值]`，`ARC-RNG` 1.2；**不新增域**——新增域要迁移 `RUN-RNG-STREAMS`） | ↑ `INV-01` · ↑ `需/15-class 第 5.4 节` |
| **F5** | `API-CHT-005 ApplyHpDelta(+治疗量, CauseId)` | `MOD-CHT` | **治疗侧合法调用**（不经伤害管线：管线只管扣减，↑ `INV-02`）；结果钳在 `[0, MaxHp]`；`MaxHp` 现算 ✅已解除〔`ADR-0028`〕`OPEN-0225`。**本调用方由 B10 增补进 `33` 的 `API-CHT-005` 调用方清单** | ↑ `需/15-class 第 5.4 节` · `30-CONTRACT/33` |
| **F6** | 解锁同 **A8**（**不在本链内**） | `JOB-ACTION-TICK` → `MOD-INP` | 与攻击段共用同一个 T1 兑现点，**不为能力另起节拍** | `ADR-S-0016` D-5 |

> **动作如潮／不屈／战斗直觉不在本批**：动作如潮的"一次攻击动作内额外 1 次攻击"要改 A 段的**调用次数**，其加速叠加走乘法而攻击间隔合成式 ✅已解除〔`ADR-0028`〕`OPEN-0237` ⇒ 本批**不实现**；不屈（豁免重掷）依赖豁免链（B15 休息／检定侧）；战斗直觉只保留「被偷袭时 AC +2」（经 `FEATURE-*` → `API-CHT-004` 的 `CLASS` 渠道），其「遭遇开始 3 s」窗口起点 ⛔`OPEN-0018`。**先攻零实装**（⛔`OPEN-0235` ✅已决，用户 2026-11-12 裁定）。

**顺序为何不可调换**（每条都是"反了会怎样"，不是偏好）：

- **A1 先于 A2／A3**：准入失败必须**零副作用**。先扣箭再判准入 ⇒ 玩家为一次没打出去的攻击付了弹药；先起锁再查损毁 ⇒ 一把废剑占住输入窗口。
- **A2 先于 A4**：站定理由是 `TYP-ATTACK-INTENT.AdvantageSources` 的**输入**；命中骰掷完再补劣势位等于重掷（`API-CHT-DIE` 非幂等，重掷即改流水）。
- **A3 先于 A4**：弹药是攻击的**成本**而非结果。命中判定后扣箭 ⇒ 未命中也要扣（需求层是"每次远程攻击消耗一支"，↑ `需/13-combat 第 3.2.5 节`，与命中无关），但**先掷骰后扣**会让"箭不够"这一拒绝理由出现在流水已进位之后，重放不等价。
- **A4 先于 A5，且 A5 只由 A4 转交**：`API-CHT-DAMAGE` 的前置明写"命中判定已由 `API-CHT-006` 为真，**本入口不重掷、不复判**"。本链第二次调用管线 = 一次攻击结算两次伤害。
- **A5 先于 A6**：击杀的判据是**跨零沿**（`EVT-CHT-002`），不是"伤害大于某值"。先调 `API-ECO-003` 再结算 ⇒ 尸体先于死亡出现，种群可能 −− 到负。
- **A6 与 A7 同一次击杀沿、各恰一次**：两者是**并列后果**（生态侧与成长侧），互不依赖 ⇒ **不得**把 A7 写成 A6 的内部步骤（那会让 `MOD-ECO` 反向依赖 `MOD-CLS`），也**不得**订阅 `EVT-CHT-002` 再调一次（事件 + 直调双路径，同 `GWT-ECO-03` 手法）。
- **F3 先于 F4／F5**：先扣次数再掷骰治疗 ⇒ 崩溃窗口里"次数已扣、血没回"可由读档一致点解释；反过来则出现**免费回气**（次数未扣、血已回）。
- **A8／F6 不得写成本链的步骤**：见文首 ⚠ 第一条。

## 3. 失败与回滚路径

| 情形 | 处置 | 是否入档 |
|---|---|---|
| A1 准入失败（持锁／体力不足／武器损毁／超射程） | 返回 `bAllowed = false` + `BlockReasonRowId`，**零写入、零沿、零扣箭、零掷骰** | — |
| A3 弹药不足或实例非弹药类别 | 不足 ⇒ 整链在 A4 前终止并回报理由（**不起第二次锁**）；非弹药类别 ⇒ Development 断言（`API-ITEM-017` 失败语义） | 不入档 |
| A4 的 `DT_CombatCfg.CRIT-*` 任一子项缺行值 | `SEQ-BOOT` 断言并报 ⛔`OPEN-0008`（判据已决、行值待内容批次）；**不得**按任一种默认暴击口径继续跑（L3） | 不入档 |
| A5 目标已归零 | 管线记警告并返回零结果，**不崩溃、不在本层判死亡**；A6／A7 **不触发**（无新的跨零沿） | 不入档 |
| A5 免疫 | 管线终止并回"免疫"结果；**A6／A7 不触发**（HP 未跨零） | 不入档 |
| A6 的 `SPAWN-*` 缺行／区块边长缺值 | `SEQ-BOOT` 断言并报 ⛔`OPEN-0008`／`OPEN-0221`；**禁止**回退"上限 = 0"或"永不枯竭" | 不入档 |
| A7 的 `XP-SRC-*` 未登记／`Times ≤ 0` | Development 断言 + **零授予**（不静默给默认 XP）；击杀沿**不重试** | 不入档 |
| 攻击中途被打断（受击／玩家取消／撤离） | `API-INP-002 CancelAction(ReasonRowId)` ⇒ 清锁 + 发沿；**打断惩罚由动作的权威模块结算**，门控与本链不代扣；**已扣的箭不退**（消耗是事实，`API-ITEM-017` 无逆入口）；撤离复位归 **B13** | 打断结果入档（锁与库存都是事实） |
| F2 剩余次数为 0 | 整支终止、**零治疗零掷骰**；「战斗中仅 1 次」守卫按 `API-INP-005` 完整判据判定（B14 已交） | 不入档 |
| F3 返回假之后继续 F4／F5 | **违例**：断言失败（免费回气）；判据 `GWT-ATTACK-06` | 不入档 |
| 写入步成功之后、写盘之前崩溃 | **不回滚、不重放**：一致点 = 上一次 `SEQ-SAVE-WRITE` 完成的存档（同 `55` 第 3 节手法）；读档后门控从**空闲态**起（`ADR-S-0003` D-4） | 存档点是唯一一致点 |
| ⛔ 行组缺行值（`ACTION-INTERVAL-*`／`COMBAT-*`／`CRIT-*`／`XP-*`） | 缺行即断言并报 ⛔`OPEN-0008`（四组判据均已决：`OPEN-0237`/`0238`/`0224` ✅关闭，值待内容批次）；**不得**按任何默认值继续跑（L3） | 不入档 |

**一致点定义**：本链是**玩家动作驱动**，没有链级一致点——一致点仍是上一次 `SEQ-SAVE-WRITE`（`50-SEQ/51` 第 2.3 节）完成的存档。**本链内禁止调用任何存档写入口**：一次攻击不产生存档请求，`TYP-SAVE-TRIGGER` 里**没有**"攻击命中"这个成员（`61-enums` 第 2.7 节）；`EVT-CHT-002` 的订阅方 `MOD-SAV` 只按 `INT-SAVE` 的既有时机判断，**不由本链驱动**。

## 4. 时序不变量（红线）

- **I-A1 · 本链零节拍、零新 `JOB-*`、零新 `EXP-*`**：链内不得出现 `FTimerHandle|SetTimer|Tick(` 驱动的周期结算。解锁走 **T1 `JOB-ACTION-TICK`**（B10 新增的唯一 JOB，宿主在门控不在本链）；尸体腐坏与种群补刷走 `EXP-SPOILAGE`／`EXP-RESPAWN`（B9 既有类别）。本链**一项都不投**。
- **I-A2 · 随机唯一入口**：本链**零掷骰**——命中骰、伤害骰、回气治疗骰全部经 `API-CHT-DIE`（`INV-01`）。链内 grep `FMath::Rand|FRandomStream|rand(` = 0；优劣势的"双骰取高/取低"**只在 `API-CHT-DIE` 一处**，本链不得自己掷两次再挑。
- **I-A3 · 伤害唯一管线**：本链**零 HP 直写**（`INV-02`）。扣减只经 A4 → A5；F5 的治疗是 `API-CHT-005` 的**治疗侧**合法调用，不是第二条伤害路径。
- **I-A4 · 击杀沿恰一次**：一次跨零 ⇒ `API-ECO-003` **恰一次** + `API-CLS-002 GrantXp` **恰一次** + `API-ITEM-017`（若远程）**恰一次**。三者都不许由事件订阅再触发一遍（判据 `GWT-ATTACK-04`／`05`）。
- **I-A5 · 无实时秒、无倒计时**：一切时刻经 `API-WRL-001` 取**绝对模拟秒**；`ExecEndSimSeconds` 一次写死、**不接受任何比率项**（加速只缩冷却，↑ `需/13-combat:89`/`:90`）。动作时长**不经 `API-WRL-007`**（那是天／游戏日换算，1 模拟秒 = 1 实时秒是 `[技术值]`，`ADR-S-0008` D-1）。
- **I-A6 · 顺序即契约**：调换 A1~A7 或 F1~F5 = 改本文件 ＋ 出 L8 三份回执 ＋ 更新 `98-CHANGELOG-S`；不得由配置开关或代码顺序决定。
- **I-A7 · 本链不含游戏规则**：链内出现"攻击几秒""站定几秒""暴击几倍""击杀给多少 XP""回气回多少血"作为常量或分支 → 违 L1，应下沉到 `33`／`38`／`40` 与 `DT_CombatCfg`／`DT_ClassCfg`／`DT_ActionCfg` 的行（判据 `GWT-ATTACK-07`）。
- **I-A8 · 本链不持状态**：不建 `RUN-*`、不建 `SM-*`、不持"是否战斗中"布尔。锁在 `RUN-INP-ACTION-GATE`（writer `MOD-INP`）、血在 `RUN-CHT-VITALS`（writer `MOD-CHT`）、成长在 `RUN-CLS-PROGRESSION`（writer `MOD-CLS`）、种群在 `RUN-ECO-POPULATION`（writer `MOD-ECO`）——**四家按 writer 分家**（`ARC-OWNERSHIP` D-5）。

## 5. 可运行验收（Given/When/Then，对齐需求层 R11）

- **GWT-ATTACK-01**（准入零副作用）：Given 手持武器耐久为 0 或体力不足，When 发起一次攻击，Then `API-INP-001` 返回拒绝 + 理由行 ID，且 `RUN-INP-ACTION-GATE`／库存／`DrawsUsed`／`EVT-*` **逐项零变化**。
- **GWT-ATTACK-02**（零 `SpawnActor`、零 HP 直写）：Given 本链实现，When grep `SpawnActor|DestroyActor` 与对 `RUN-CHT-VITALS.CurrentHp` 的赋值点，Then 两者命中均 = 0（尸体在 `MOD-ECO`、HP 在 `API-CHT-005`）。
- **GWT-ATTACK-03**（零掷骰、零第二处优劣势实现）：Given 本链实现，When grep `FMath::Rand|FRandomStream` 与"掷两次 d20 取高/取低"的代码位置，Then 前者命中 = 0、后者全工程仍 = **1 处**（`API-CHT-DIE`）。
- **GWT-ATTACK-04**（击杀三调用各恰一次）：Given 一次把目标打到 0 HP 的远程攻击，When 追调用栈，Then `API-ITEM-017`／`API-ECO-003`／`API-CLS-002 GrantXp` **各恰一次**；Given 一次免疫或目标已归零的结算，Then 三者中 `003` 与 `GrantXp` 命中 = 0。
- **GWT-ATTACK-05**（无双路径）：Given 全工程，When grep `EVT-CHT-002` 的订阅方里对 `API-ECO-003`／`API-CLS-002` 的调用，Then 命中 = 0（击杀后果只由本链直调，事件只作通知）；`MOD-CLS` 的事件订阅点总数 = 0。
- **GWT-ATTACK-06**（能力次数先于效果）：Given 回气剩余次数为 0，When 走 F 分支，Then `API-CHT-DIE` 与 `API-CHT-005` 命中 = 0；Given 一次成功回气，Then `SpendFeatureUse` 的调用时刻**早于**治疗骰，且 `FeatureUses` 恰 ++1。
- **GWT-ATTACK-07**（无裸数值）：Given 本文件与本链实现，When grep 时长／阈值／倍率／XP／治疗量类字面量（不含 `[技术值]` 与行 ID），Then 命中 = 0；每个数都能指到 `↑` 或 `DT_CombatCfg`／`DT_ClassCfg`／`DT_ActionCfg` 的一行（I-A7）。
- **GWT-ATTACK-08**（三轨等价 + 行值不猜）：Given 同一起点与同一 `BaseSeed`，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的起锁次数、`EVT-INP-001` 条数、弹药余量、`DrawsUsed`、种群计数、`XpTotal` 逐项相等；Given `CRIT-*`／`ACTION-INTERVAL-*`／`COMBAT-*` 缺行值，When 启动并分别触发命中、冷却准入、战斗态判定，Then 三处断言失败并报 ⛔`OPEN-0008`（判据均已决，值待内容批次；`OPEN-0224`/`0237`/`0238` ✅关闭）。