# 契约组：输入·动作门控契约组

<!--HEAD id="CG-INP" kind="contract" status="契约已定" max_lines="200"
  upstream="INT-ACTION-SPEED INT-STAND-STILL INT-SAVE INT-COMBAT-STATE INT-DIE-ROLL INT-DURA-MODEL FORM-STACK-01 INV-01 INV-02 可运行必需"
  req_src="需/40-INTERFACE.md INT-ACTION-SPEED INT-STAND-STILL INT-SAVE INT-COMBAT-STATE 需/10-CORE/13-combat.md 第 2.3.1 节 第 2.3.2 节 第 2.3.3 节 第 2.3.4 节 第 2.3.9 节 需/10-CORE/11-world.md 第 6.2.2 节 需/20-SYSTEM/24-equip-item.md 第 5.2 节 需/30-DATA/36b-weapons.md 第 5.2 节"
  provides="API-INP-001 API-INP-002 API-INP-003 API-INP-004 API-INP-005 API-INP-006 API-INP-007 EVT-INP-001 EVT-INP-002"
  consumes="MOD-INP MOD-CHT MOD-ECO"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 95-DECISION/51-ADR/ADR-S-0003-ui-input-boundary.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md 95-DECISION/51-ADR/ADR-S-0021-ui-input-collector.md 60-DATA-MODEL/69-structs-progression-input.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/62-structs.md 60-DATA-MODEL/65-structs-combat.md 60-DATA-MODEL/66-structs-container.md 30-CONTRACT/33-dice-damage.md 30-CONTRACT/34-container-item.md 30-CONTRACT/37-ecology-gathering.md 30-CONTRACT/32-attributes.md 40-STATE/43-action-lock.md 50-SEQ/54-attack-resolve.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md"
  blocks="OPEN-0008 OPEN-0016 OPEN-0024 OPEN-0205"
-->

> 本文件的定义体是 `API-INP-*` / `EVT-INP-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。号段 `API-INP-001~099`／`EVT-INP-001~099` **由本批（B10）自己声明**（L10）。
> 状态：整组 `[契约已定]`（2026-11-13 · B14）——**七条全数 `[契约已定]`**（B10 交六条，B14 新增 `API-INP-007` 并把 `API-INP-005` 由下界口径写实为完整判据）。`API-INP-005` 按 ✅已解除〔`ADR-0028`〕`OPEN-0238`（`INT-COMBAT-STATE` `[已定]`，需求库第二十七批第 16 条）交**三锚点进入 + 最后锚点后 5 秒脱战**（值走 `COMBAT-*` 行）。口径依据（`MOD-INP` 一分为二、门控单点、两个互不合成的绝对截止时刻、战斗态单点出口、T1 `JOB-ACTION-TICK`、战斗态完整判据与锚点直调）在 `ADR-S-0003` D-1/D-3、`ADR-S-0016` D-1/D-2/D-5 与 `ADR-S-0021` D-3/D-4，字段名在 `69-structs-progression-input` 第 2.2 节，枚举成员在 `61-enums` 第 2.10 节，本文件不重抄。
> ⚠ **准入范围（两种接缝粒度并存）**：① **条目级**——`API-INP-001` 的「**冷却截止时刻**」**一项** ✅已解除〔`ADR-0028`〕`OPEN-0237`（需求库第二十七批已裁：间隔=冷却、执行独立、乘法式成立），**写入实现归后续批次**，本批 `CooldownEndByAction` 仍不写入；② **输入位取值域**——`API-INP-004` 只交「站定不足」这一条已定理由，其余优劣势来源 ⛔`OPEN-0024` 留接缝（`API-CHT-006` 整条仍停 `[设计中]`，B4 原状，本批不降也不升）。**战斗态完整判据本批已交**（原"整条级接缝、首版只交下界"留痕不删，R10）。
> ⚠ **本组零随机、零 HP 写、零伤害**（`ADR-S-0003` D-3）：命中与伤害的权威仍是 `API-CHT-006`／`API-CHT-DAMAGE`（`33`，B4）；扣体力由动作的权威模块调 `API-CHR-009`，门控**只读"够不够"、不代扣**。

## 1. 上游接口 → 本组契约映射

| 上游 | 需求层状态 | 本组节点 | 实现归属 / 备注 |
|---|---|---|---|
| `INT-ACTION-SPEED` | `[已定 · 初值待校准]` | `API-INP-001`/`002`/`003` + `RUN-INP-ACTION-GATE.ExecEndSimSeconds` | 定义与主归属 ↑ `需/40-INTERFACE:126`/`:127`；**0.5–2.4 s 建议初值需手感实测** ⛔`OPEN-0016`（`:128`）⇒ `ACTION-EXEC-*` 行值留空；**执行时长恒定、不接受任何比率项**（加速只缩冷却，↑ `需/13-combat:89`/`:90` `[已定]`） |
| `INT-STAND-STILL` | `[已定 · 细则待定]` | `API-INP-004` + `StandStillSinceSimSeconds` | 站定 0.5 秒阈值 ↑ `需/13-combat 第 2.3.2 节` `[已定]`；**成立边界** ⛔`OPEN-0024` ⇒ 门控只出「站定不足」一条理由（`TYP-ADVANTAGE-SOURCE.STAND_SHORT`，B4 已建成员），判定归调用方 |
| `INT-SAVE` 硬规则① | `[已定]` | `API-INP-005` → **`API-SAV-007 CanSaveNow()` 唯一来源** | 「战斗中禁止存档」自此有唯一实现方（`10-ARCH/15` 第 222–230 行，B7 已定形状）；**判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`，B14 已写实完整判据**（三锚点 + 脱战）⇒ 覆盖面完整，原"首版只覆盖攻击执行期间"验收报告项**已关闭**（`ADR-S-0021` D-4） |
| `FORM-STACK-01` | `[已定]` | `API-INP-001` 消费 `API-CLS-013` 的 `RATIO` 贡献项 | 攻击间隔／移速／装填时长都是**比率型**（乘法）；求值唯一在 `API-CHT-003`，本组**不自实现叠加**；**合成式 ✅已解除〔`ADR-0028`〕`OPEN-0237`** ⇒ 本批不合成 |
| `INT-DURA-MODEL` | `[已定]` | `API-INP-001` 的**准入一项**（读 `API-ITEM-012`） | 「损毁：武器不能攻击」↑ `需/24-equip-item:557` `[已定]`；**判定落点由 B10 从 `MOD-CHT` 改派到门控准入**（`API-CHT-006` 整条 ✅已解除〔`ADR-0028`〕`OPEN-0224` 不准入实装，放那里会连带被卡）；本组**只读档位、不写耐久**（唯一 writer 仍是 `API-ITEM-011`） |
| `INV-01` / `INV-02` | `[已定]` | 本组**零骰子、零扣血** | grep `API-CHT-DIE` = 0、grep `ApplyHpDelta` = 0（`ADR-S-0003` D-3 推论三，交实装转自动化测试） |
| ⛔ **攻击间隔基准值与合成式** | 需求层两条 `[已定]` 互斥 → ✅已裁（`ADR-0028` 第 15 条：间隔=冷却、执行独立、乘法式成立） | `API-INP-001` 的**冷却截止时刻一项**（写入实现归后续批次） | `OPEN-0237` ✅；`ACTION-INTERVAL-*` 行值待内容批次（逐武器间隔初值表 ↑ `需/13-combat 第 3.2.6 节`）；本批 `CooldownEndByAction` 仍不写入 |
| `INT-COMBAT-STATE` **战斗态进入/退出判据** | ✅`[已定 · 脱战秒数待校准]`（`ADR-0028` 第 16 条新立） | **`API-INP-005` 完整判据 + `API-INP-007` 锚点直调** | `OPEN-0238` ✅；三锚点进入 + 最后锚点后 5 秒脱战（值走 `COMBAT-*` 行）；`SEC-INP` 加两锚点字段 7→8（`ADR-S-0021` D-4）；「敌对」筛选 ⛔`INT-HOSTILITY` 占位 |
| ⛔ **动作窗口三段拆分** | 需求层未裁 | 本批**只交单段执行窗口** | `OPEN-0205`；将来加字段须递增 `schema_version`（`ADR-S-0016` D-1 推论四） |

**通用约定**：① 门控是 **World 级单例**（地牢与地表同一 World ⇒ 只有一份，`ADR-S-0003` D-4），宿主 `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem` 在 `AnjiaoSim`（承载 T1 节拍 ⇒ 用可 Tick 的 World 级宿主，`ARC-TICK` D-2），签名声明在 `AnjiaoCore`（B-1）；② **四家共用一个 `BeginAction`**——**采集侧（`MOD-INP` 自己）／`MOD-ECO`（采集与尸体处理）／`MOD-BLD`（建造）／`MOD-FOOD`（制作与进食）**都**只发起、不持锁**，任何一家不得自建"是否可行动"布尔（`ADR-S-0003` D-1 推论三）；③ 时刻一律**绝对模拟秒**，1 模拟秒 = 1 实时秒（`ADR-S-0008` D-1 `[技术值]`）⇒ 动作时长**不经 `API-WRL-007`**（那是天／游戏日换算）；④ 采集侧（`AnjiaoPresentation`）**零 `API-*`、零 `RUN-*` 写、载荷零秒数**；⑤ 本组**零 `SpawnActor`**、**零新 `EXP-*`**，只新增一个 T1 `JOB-ACTION-TICK`（`ADR-S-0016` D-5）。

## 2. 定义体

### 2.1 动作准入与执行窗口

#### API-INP-001  `BeginAction(const TYP-ACTION-INTENT&)`  [契约已定]（**冷却截止时刻一项 `[设计中]`** ✅已解除〔`ADR-0028`〕`OPEN-0237`）
- 上游：↑ `INT-ACTION-SPEED` · ↑ `需/13-combat 第 2.3.4 节`（基础攻击动作执行约 2 秒、冷却独立计算 `[已定]`；攻击动作一律锁移动）
- 签名：`TYP-ACTION-QUOTE BeginAction(const TYP-ACTION-INTENT& Intent)`
- 前置条件：`Intent.ActionRowId` 是 `DT_ActionCfg.ACTION-EXEC-*` 已登记行；调用方是四家发起方之一（采集侧／ECO／BLD／FOOD）；**意图载荷零秒数**（时长一律由门控查表）
- 后置条件：准入通过则写 `ActiveActionRowId` + `ExecEndSimSeconds`（= now + 行时长，**一次写死、中途不改写**），发 `EVT-INP-001` **恰一次**；`ExecEndSimSeconds` **不接受任何比率项**；准入失败则**零写入**、返回 `bAllowed = false` + `BlockReasonRowId`
- 幂等 / 副作用：**非幂等**（写门控 + 发沿）；**已持锁时重复调用一律拒绝**（不排队、不覆盖、不延长）；到点解锁由 T1 `JOB-ACTION-TICK` 驱动，**不投 `RUN-EXPIRY-QUEUE`**（无副作用的纯解锁，`10-ARCH/13` 第 95 行分界）
- 失败语义：锁未释放／体力不足（读 `API-CHR-006` 读数）／**手持武器已损毁**（读 `API-ITEM-012`，↑ `需/24-equip-item:557`「损毁：武器不能攻击」`[已定]`，B5 交下第③件的判定落点）／目标不在射程 ⇒ 返回拒绝 + 理由行 ID；**换装类动作本批不接**（`SWAP-LOCK-*` 只定列形状、零调用方，"先报价后起锁"的顺序归 B14 换装链，见 `20-MODULE/33` 第 8.1 节）；**`ACTION-EXEC-*` 缺行 ⇒ `SEQ-BOOT` 断言报号**（`OPEN-0008`/`OPEN-0016`），不回退默认时长
- 调用方清单：`MOD-INP` 采集侧（B14，Enhanced Input → 意图）· `MOD-ECO`（`API-ECO-GATHER`，B9 已交发起侧）· `MOD-BLD`（建造，B8）· `MOD-FOOD`（制作与进食，B8）· `MOD-UI`（B14，经意图回到模拟层，**不存在"UI 直接改锁"这条路径**）
- ⛔ 缺口：**冷却截止时刻一项** ✅已解除〔`ADR-0028`〕`OPEN-0237` ⇒ `CooldownEndByAction` **本批永不写入**、`TYP-ACTION-QUOTE.CooldownEndSimSeconds` 恒哨兵 + Development 断言，首版**只有执行窗口、无冷却段**；`ACTION-EXEC-*` 行值 ⛔`OPEN-0008`/`OPEN-0016`；三段拆分 ⛔`OPEN-0205`

#### API-INP-002  `EndAction` ｜ `CancelAction`  [契约已定]
- 上游：↑ `INT-ACTION-SPEED` · ↑ `需/13-combat 第 2.3.1 节`（动作打断）
- 签名：`void EndAction()`；`void CancelAction(FName ReasonRowId)`
- 前置条件：当前持锁（`ActiveActionRowId` 非空）；`EndAction` 只由 `JOB-ACTION-TICK` 在 `now ≥ ExecEndSimSeconds` 时调
- 后置条件：清 `ActiveActionRowId`（置空）+ `ExecEndSimSeconds`（置哨兵），发 `EVT-INP-001` **恰一次**；`CancelAction` 额外保留 `ReasonRowId` 进载荷（打断惩罚由动作的权威模块结算，门控不代扣）
- 幂等 / 副作用：**幂等**（空闲态调用短路、不发沿）；副作用 = 写门控 + 发沿
- 失败语义：无（空闲态是合法输入）；**撤离时的复位归 B13 `SEQ-EXTRACT`**（`ADR-S-0003` D-4 推论二），本批不写撤离清理
- 调用方清单：`JOB-ACTION-TICK`（T1，本批新增）· `SEQ-ATTACK`（`50-SEQ/54`）· B13 `SEQ-EXTRACT` · 各权威模块的打断沿
- ⛔ 缺口：-（打断惩罚的数值归各权威模块与 `DT_ActionCfg` 行，⛔`OPEN-0008`）

### 2.2 只读读数

#### API-INP-003  `GetActionLockReadout()`  [契约已定]
- 上游：↑ `INT-ACTION-SPEED` · `SM-ACTION-LOCK`（`40-STATE/43`，**零持久化字段**）
- 签名：`TYP-ACTION-LOCK-READOUT GetActionLockReadout()`
- 前置条件：无
- 后置条件：`State` 由 `ActiveActionRowId` + `now` vs `ExecEndSimSeconds` **现算**（`TYP-ACTION-LOCK-STATE` 两成员）；`RemainingRatioPermille` 为千分比定点（`ADR-S-0012` D-3）；**不返回冷却剩余**（✅已解除〔`ADR-0028`〕`OPEN-0237`，本批无冷却段）
- 幂等 / 副作用：幂等、无副作用、**零写入**
- 失败语义：无（空闲态返回 `IDLE` + 哨兵时刻）
- 调用方清单：`MOD-UI`（B14 进度条与按钮禁用）· `MOD-INP` 采集侧（B14 IMC 上下文切换，**零规则**）· 四家发起方的前置自检
- ⛔ 缺口：-（行值 ⛔`OPEN-0008`/`OPEN-0016` 不影响本读数形状）

#### API-INP-004  `GetStandStillReadout` ｜ `CollectAdvantageSources`  [契约已定]（**边界 ⛔`OPEN-0024`**）
- 上游：↑ `INT-STAND-STILL`（`[已定 · 细则待定]`）· ↑ `需/13-combat 第 2.3.2 节`（远程射击站定 0.5 秒 `[已定]`）
- 签名：`TYP-STAND-STILL-READOUT GetStandStillReadout()`；`TArray<TYP-ADVANTAGE-SOURCE> CollectAdvantageSources(const TYP-ACTION-INTENT& Intent)`
- 前置条件：`CollectAdvantageSources` 的入参是同一份意图（不另造载荷）
- 后置条件：`bSatisfied` = `now − StandStillSinceSimSeconds ≥ STAND-*` 行阈值（**派生**）；站定不足且属远程攻击 ⇒ 输出 **`TYP-ADVANTAGE-SOURCE.STAND_SHORT`** 一条（B4 已建成员，`61` 第 2.4 节）；**弩免站定**按 `STAND-*` 行豁免位（↑ `OPEN-0191` ✅）
- 幂等 / 副作用：两条均幂等、无副作用；**门控自己不掷任何骰**——双骰取低/取高唯一在 `API-CHT-DIE`（`INV-01`）
- 失败语义：`STAND-*` 缺行 ⇒ 断言报号（`OPEN-0008`）；**边界判定（移动多少算破站定、转身算不算）⛔`OPEN-0024` ⇒ 不猜、只交"站定不足"这一条已定理由**
- 调用方清单：`SEQ-ATTACK`（把理由作为 `TYP-ATTACK-INTENT.AdvantageSources` 的一个输入位交 `API-CHT-006`）· `MOD-UI`（B14 站定提示）
- ⛔ 缺口：**优劣势成立边界** ⛔`OPEN-0024`（其余来源——掩体／法术／体力归零——按 `61` 已有成员**留接缝不新造**）；`API-CHT-006` 整条仍 ✅已解除〔`ADR-0028`〕`OPEN-0224` 停 `[设计中]`（B4 原状）

#### API-INP-006  `ReportMovement(bMoving, TargetCell)`  [契约已定]
- 上游：↑ `INT-STAND-STILL` · ↑ `需/13-combat 第 2.3.2 节`（站定与移动互斥）
- 签名：`void ReportMovement(bool bMoving, TYP-CELL-KEY TargetCell)`
- 前置条件：调用方是移动权威（B14 表现层的角色移动组件经意图回报）；`TargetCell` 是合法格键（`62` 第 2.4 节）
- 后置条件：**任何移动即把 `StandStillSinceSimSeconds` 重写为哨兵**（重新起算）；停止移动则写当前绝对秒。**门控不执行移动**、不写角色位置（位置权威归 `MOD-WRL`／B14）
- 幂等 / 副作用：**幂等**（同一 `bMoving` 状态重复调用短路，不重写起点）；副作用 = 写一个字段
- 失败语义：无（移动沿是事实通知，不做准入拒绝）
- 调用方清单：B14 角色移动组件 · `MOD-INP` 采集侧（轴值 → 移动意图）
- ⛔ 缺口：**"多少位移算破站定"的边界** ⛔`OPEN-0024` ⇒ 本批按"任何移动即破"的**保守口径**实现，裁决后只改 `STAND-*` 行与一处判定，签名不变

### 2.3 战斗态（**完整判据本批写实** ✅已解除〔`ADR-0028`〕`OPEN-0238`，`INT-COMBAT-STATE` `[已定]`）

#### API-INP-005  `GetCombatStateReadout()`  [契约已定]
- 上游：↑ `INT-SAVE` 硬规则①「战斗中禁止存档」· ↑ `INT-COMBAT-STATE`（需求库第二十七批 `ADR-0028` 第 16 条）· ↑ `需/13-combat 第 2.3.9 节`／`需/11-world 第 6.2.2 节`
- 签名：`TYP-COMBAT-STATE-READOUT GetCombatStateReadout()`
- 前置条件：无
- 后置条件（**完整判据**，↑ `需/13-combat 第 2.3.9 节`）：**进入（任一锚点即进入）**① 玩家发起攻击动作（门控自察 `API-INP-001` 起锁且 `bIsAttack`）② 玩家受到敌对生物伤害（经 `API-INP-007` 直调）③ 敌对生物对玩家进入索敌（经 `API-INP-007` 直调）；**退出** = 最后锚点之后 `COMBAT-*` 行脱战秒数（↑ 5 秒 `[初值]`）内无新锚点 ⇒ `OUT_OF_COMBAT`。`State` 由 `LastCombatAnchorSimSeconds` + `now` 现算；`SinceSimSeconds` = `CombatEntryAnchorSimSeconds`（重甲持续战斗时长 = `now − SinceSimSeconds`，派生不落盘）；`bBlocksSave` = `State == IN_COMBAT`
- 幂等 / 副作用：幂等、无副作用、**零落盘**（`TYP-COMBAT-STATE` 是派生读数；锚点事实字段在 `RUN-INP-ACTION-GATE`，本入口只读）
- 失败语义：`COMBAT-*` 缺行 ⇒ 断言报号（`OPEN-0008`，脱战秒数 `[初值]` 待校准）；**`API-SAV-007` 在读数缺失时保守拒绝 + Development 断言**（B7 原口径一字不动，`10-ARCH/15` 第 228 行）
- 调用方清单：**`API-SAV-007 CanSaveNow()` 是唯一闸门消费方**（`10-ARCH/15` 第 222–230 行）· `MOD-UI`（存档按钮，**只取决于 `API-SAV-007` 的返回，不得自造脱战计时器**，`ADR-S-0003` D-2 推论四）· `API-DUN-003`（撤离守卫）· `API-ITEM-020`/换装链（护甲饰品非战斗才可换）· `API-CLS-006`（回气「战斗中仅 1 次」）· `API-MGC-007`（记忆更换窗口「非战斗 ∧ 未专注」）
- ⛔ 缺口：脱战秒数 `[初值]` 待校准（`OPEN-0008`，值走 `COMBAT-*` 行）；锚点②③的「敌对」筛选沿用 B9 `FName Hostility` 占位 + ⛔`INT-HOSTILITY`（取值域未立项，不猜）。**首版验收报告项关闭**：`INT-SAVE` 硬规则① 覆盖面自此**完整**（含"两次攻击之间""被怪追击但自己没出手"），不再是下界（`ADR-S-0021` D-4）

#### API-INP-007  `ReportCombatAnchor(AnchorKind, SourceInstanceId, AtSimSeconds)`  [契约已定]（**B14 新增**）
- 上游：↑ `INT-COMBAT-STATE`（锚点②③）· `ADR-S-0021` D-4
- 签名：`void ReportCombatAnchor(TYP-COMBAT-ANCHOR-KIND AnchorKind, int64 SourceInstanceId, int64 AtSimSeconds)`
- 前置条件：`AnchorKind` ∈ {`DAMAGE_TAKEN`（受击）, `ENEMY_AGGRO`（索敌）}（锚点①攻击由门控自察，不经本入口）；`AtSimSeconds` 经 `API-WRL-001` 取绝对模拟秒；调用方是伤害管线（`SEQ-ATTACK`/`MOD-CHT`）或 `MOD-ECO` 索敌
- 后置条件：写 `LastCombatAnchorSimSeconds = AtSimSeconds`；若当前 `OUT_OF_COMBAT` ⇒ 同时写 `CombatEntryAnchorSimSeconds = AtSimSeconds`（进入锚点）+ 发 `EVT-INP-002` 恰一次；若已 `IN_COMBAT` ⇒ 只刷新最后锚点、**不发沿**（态未变）
- 幂等 / 副作用：**幂等**（同一 `AtSimSeconds` 重复调用短路）；副作用 = 写两锚点字段 + 必要时发沿
- 失败语义：`AnchorKind` 非成员 ⇒ 断言；**门控零订阅**——本入口是调用方**直调**（同 `API-INP-006` 手法），不订阅 `EVT-CHT-001`/`EVT-ECO-003`（`GWT-INP-M4` 不放宽）
- 调用方清单：`SEQ-ATTACK`/`MOD-CHT`（锚点②，玩家受敌对生物伤害结算后）· `MOD-ECO`（锚点③，索敌进入时，与 `EVT-ECO-003` 发布同刻）
- ⛔ 缺口：「敌对」筛选 ⛔`INT-HOSTILITY`（取值域未立项，调用方按 B9 `FName Hostility` 占位判定，本入口只收事实锚点）

## 3. 本组事件（EVT-*）

| EVT-* | 载荷（`TYP-*`/`RUN-*`，禁止塞裸数值） | 发布方 | 订阅方 |
|---|---|---|---|
| `EVT-INP-001` `OnActionLockChanged` | `TYP-ACTION-LOCK-CHANGED`（`FName ActionRowId` + `TYP-ACTION-LOCK-STATE` 新旧态 + `int64` 绝对模拟秒 + `FName ReasonRowId`；**只带身份与态，不带判定过程**） | `MOD-INP` 门控侧（`API-INP-001`/`002`，**每次态变恰一次**） | `MOD-UI`（B14 进度条与按钮禁用）· `MOD-INP` 采集侧（B14 IMC 上下文切换，**零规则**） |
| `EVT-INP-002` `OnCombatStateChanged` | `TYP-COMBAT-STATE-CHANGED`（`TYP-COMBAT-STATE` 新旧态 + `int64` 绝对模拟秒；**完整判据本批已交**：三锚点进入 + 最后锚点后脱战，`ADR-S-0021` D-4） | `MOD-INP` 门控侧（态变沿，`API-INP-001`/`007`） | `MOD-UI`（存档按钮禁用提示）· `MOD-INP` 采集侧（上下文切换） |

> **不新造投射物／声响沿**：`API-ITEM-017 SpendProjectile` 已由 `MOD-ITEM` 发 `EVT-ITEM-005`（`34` 第 3 节，`MOD-ECO` 已订阅做声响与惊动，B9）⇒ B10 命中流程**只调一次** `API-ITEM-017`，本组**不建第二条消耗或声响事件**（B9 交下第③条规则在此兑现）。

## 8. 可验收断言（GWT-INP-*）

- **GWT-INP-01**（门控单点）：Given 全工程，When grep `RUN-INP-ACTION-GATE` 的写操作，Then 全部命中 `AnjiaoSim` 的门控实现；`AnjiaoPresentation` 内命中 = 0；四家发起方（采集侧/ECO/BLD/FOOD）内自建的"是否可行动"布尔命中 = 0。
- **GWT-INP-02**（执行窗口恒定）：Given 一次攻击动作起锁，When 在窗口内注入任意加速类 `RATIO` 贡献项（含 `API-CLS-013`），Then `ExecEndSimSeconds` **一字不变**；比率只可能作用于冷却段（本批冷却段不写入）。
- **GWT-INP-03**（派生量不落盘）：Given 全工程，When grep `RUN-*` 中名为 `ActionLockState|CombatState|bStandStillSatisfied|CooldownRemaining|RemainingRatio` 的字段，Then 命中 = 0；门控持久化只有 `69` 第 2.2 节的五个事实字段。
- **GWT-INP-04**（T1 解锁精度）：Given 一个执行窗口截止时刻，When 逐帧推进，Then 解锁发生在截止时刻的**同一 T1 节拍内**（最坏误差 ≤ 0.1 秒），**不经 T2 `JOB-EXPIRY-TICK`**；grep `EXP-*` 新类别命中 = 0。
- **GWT-INP-05**（接缝不猜值）：Given `DT_ActionCfg` 的 `ACTION-INTERVAL-*` 为空列，When 触发一次冷却准入求值，Then 断言失败并报出 `OPEN-0237`（写入实现归后续批次）；`CooldownEndByAction` 的写入点命中 = 0。Given `COMBAT-*` 脱战秒数缺行，When 触发战斗态判定，Then 断言报 `OPEN-0008`（值待校准，判据本身已交）。
- **GWT-INP-06**（存档闸门单来源 + 完整判据）：Given 全工程，When grep `API-SAV-007` 的战斗态来源，Then 只有 `API-INP-005` 一处；When grep `MOD-UI` 内的脱战计时器／"最近 N 秒没攻击"判定，Then 命中 = 0；Given 读数缺失，When 调 `CanSaveNow()`，Then 保守拒绝 + Development 断言。Given ① 玩家攻击后停止一切动作且无敌人索敌 ② 经过 `COMBAT-*` 脱战秒数，When 读 `API-INP-005`，Then 转 `OUT_OF_COMBAT` 且允许存档与换装；Given 玩家受敌对生物伤害（非持锁），When 经 `API-INP-007` 报锚点，Then 转 `IN_COMBAT`（完整判据，`ADR-S-0021` D-4）。
- **GWT-INP-07**（门控零随机零 HP 写）：Given 门控实现，When grep `API-CHT-DIE|ApplyHpDelta|API-CHT-DAMAGE|FMath::Rand|FRandomStream`，Then 命中 = 0；扣体力命中全部在动作的权威模块（`API-CHR-009`）。
- **GWT-INP-08**（三条 grep 判据，`ADR-S-0003` D-1 推论二）：Given 全工程，Then ① `AnjiaoSim` 内 `EnhancedInput|UInputAction|UInputMappingContext` = 0；② `AnjiaoPresentation` 内 `RUN-INP-ACTION-GATE` 写 = 0；③ `API-INP-*` 实现体只在 `AnjiaoSim`。
- **GWT-INP-09**（三轨等价 + 幂等）：Given 同一起点，When 分别走 ①逐帧推进 ②`API-WRL-008` 快进 ③存 → 读档，Then 三者的起锁次数、`EVT-INP-001` 条数、`StandStillSinceSimSeconds` 逐项相等；Given 空闲态，When 连调两次 `EndAction`，Then 第二次短路、无沿；读档后门控从**空闲态**起（`ADR-S-0003` D-4）。

## 9. 不许出现的写法

- 复述需求层数值（应写 `↑ INT-*` 或指到 `DT_ActionCfg` 的一行）；给未定项拍值（L3）——本组红线：**不得给 `OPEN-0237` 提前写冷却段实现（归后续批次）**、**不得给 `OPEN-0024` 猜站定成立边界**、**不得给 `OPEN-0016`/`OPEN-0008` 提前落任何行值**（含 `COMBAT-*` 脱战秒数）。战斗态判据已由需求层裁决（`INT-COMBAT-STATE`），本组只写实、不自创锚点。
- 把「单次战斗窗口约 10 min」（↑ `需/21-building:1648` 的**弹药消耗测算口径**）当战斗态判据（R7 量级脱钩）；把「持锁」直接写死成「战斗中」的唯一判据（完整判据含受击/索敌锚点，非持锁也可能在战斗中）；让 `MOD-UI` 自造脱战计时器点亮存档按钮。
- 让 `ExecEndSimSeconds` 接受比率项（加速只缩冷却，↑ `需/13-combat:89`/`:90`）；把执行窗口拆三段（⛔`OPEN-0205`）；把冷却截止存成剩余量而非绝对模拟秒；用 T2 `JOB-EXPIRY-TICK` 兑现 T1 预登记（最坏晚 1 秒解锁）。
- 在门控内掷骰／算 AC／算伤害／扣 HP（`INV-01`/`INV-02`，权威在 `33`）；代扣体力（归动作的权威模块调 `API-CHR-009`）；自实现叠加求值（唯一 `API-CHT-003`）；出最终攻击间隔（✅已解除〔`ADR-0028`〕`OPEN-0237`）。
- 让采集侧（`AnjiaoPresentation`）持锁、写 `RUN-*`、算时长或在载荷里带秒数；让四家发起方各自建"是否可行动"布尔；让 `MOD-UI` 直接改锁（`ADR-S-0003` D-2 推论三）。
- 新造第二条投射物消耗沿或声响沿（唯一在 `API-ITEM-017` → `EVT-ITEM-005`）；新开 `EXP-*` 类别；`SpawnActor`（`AnjiaoSim` grep = 0）；在本批写撤离清理（归 B13 `SEQ-EXTRACT`）。
- 用 `FString` 传动作行 ID／理由行 ID／战斗态；把 `Readout`／`Quote`／事件载荷塞进任何 `RUN-*`；用数组下标或 `TObjectPtr<AActor>` 当身份。
- 写 `UCLASS` 名与宿主细节（归 `20-MODULE/33` 第 4 节）；写状态迁移守卫（归 `40-STATE/43`）；写步序（归 `50-SEQ/54`）；写采集侧的键位绑定与 IMC（归 **B14**，`ADR-S-0003` D-1）。