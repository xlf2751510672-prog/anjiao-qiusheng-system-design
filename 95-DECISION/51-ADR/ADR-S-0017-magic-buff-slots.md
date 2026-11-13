# ADR-S-0017 · 法术与增益位口径：法术位存"已用"派生剩余 / 冷却·恢复·增益全走统一到期队列（新增 EXP-RECOVERY）/ 专注互斥唯一与受击下界 / 增益三独立槽＋法术增益列表 / DC 与法术攻击纯函数转调 / SEC-MGC 一面两节点 4→5 / 升环零入口 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0017" kind="adr" status="已接受" max_lines="200"
  upstream="INT-SPELL-SLOT INT-SPELL-DC INT-CONCENTRATION INT-SPELL-COOLDOWN INT-HALF-CASTER INT-BUFF-SLOT INT-RING-TIER INT-DISEASE FORM-STACK-01 INT-SAVE INV-01 INV-02 INV-07 ADR-S-0008 ADR-S-0010 ADR-S-0013 ADR-S-0016"
  req_src="需/10-CORE/14-magic.md 第 4.1~4.6 节 需/10-CORE/12-character.md 第 3.5.1 节 第 3.5.4 节 需/20-SYSTEM/22-food.md 第 4.1 节 需/20-SYSTEM/24-equip-item.md 第 7.2 节 需/40-INTERFACE.md INT-SPELL-SLOT INT-BUFF-SLOT INT-DISEASE FORM-STACK-01"
  provides="ADR-S-0017 RUN-SPELL-SLOTS RUN-BUFF-SLOTS"
  consumes="MOD-MGC MOD-FOOD MOD-ITEM MOD-CLS MOD-CHR MOD-CHT MOD-BLD MOD-SAV"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/36-magic-facility.md 60-DATA-MODEL/70-structs-magic.md 20-MODULE/24-magic.md 40-STATE/46-concentration.md 10-ARCH/13-tick-scheduling.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0013-save-versioning.md 95-DECISION/51-ADR/ADR-S-0016-combat-loop-progression.md"
  blocks="OPEN-0008 OPEN-0018 OPEN-0021 OPEN-0030 OPEN-0241 OPEN-0242 OPEN-0243"
-->

**状态**：已接受（用户 2026-11-12「按建议执行」＝授权按本层推荐推进 B11 施工清单；本 ADR 只定"法术与增益位的工程口径"，**不新增也不改动任何需求层数值、不新增任何 `INT-*`**；三处需求层定义体缺口按 L4 回流登记 `OPEN-0241`/`0242`/`0243`，均 `[待系统设计]` 不需用户拍板） ｜ **日期**：2026-11-12 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

B11 要同时交四件互不相邻的事：法术资源面（法术位/记忆/冷却/DC/升环）、专注状态机、增益位结构（法术与料理共用）、`SEC-MGC` 存档面。它们踩在已被前批锁死的口径上：`ADR-S-0008`（模拟秒唯一真源、禁倒计时）、`ADR-S-0010`（骰子与伤害唯一管线、叠加单点）、`ADR-S-0013`（新面三件套、迁移纯字段、派生量零入档）、`ADR-S-0016`（门控单点、两个互不合成的绝对截止、行 ID 不冻结枚举）、`ARC-OWNERSHIP` D-5（writer 唯一）。不先定口径，`36`/`24`/`46`/`70` 四份文件会各选一套。

另有三处需求层事实必须先摆出来（均已按 L4 取证，**真缺定义体、非数值偏好**）：① ↑ `需/14-magic:98`/`:111` 专注中断「**短时间内**受到 ≥30% 最大血量伤害才豁免」——阈值 30% 与 DC 式（10 或伤害一半取高）已 `[已定]`，但「短时间」的**窗口时长**与**单次/累计**口径全库无一处给出 ⇒ `OPEN-0241`；② ↑ `需/14-magic:117`「饥饿达标→**可自行恢复**」＋ `需/13-combat:269`「恢复**不是自动的**」＋ `:259` 长休恢复「**部分**法术环位」——单槽成本（2×N 饥饿）/时长（5×N 秒）/阈值均已定，但**恢复请求的并行与顺序、长休"部分"的数量与选取**无定义体 ⇒ `OPEN-0242`；③ ↑ `需/14-magic:32-34` 记忆法术位只给**公式**（等级+施法调整值+4），**何时选、何时可换**全库无条文（`15-class` grep 记忆/准备/已知/更换 = 0 命中）⇒ `OPEN-0243`。三号均 `[待系统设计]`（需求层自补型，同 `OPEN-0221`~`0238` 先例，不需用户拍板）。〔**第三十六批留痕补注**：三号已由需求库第三十一批 `ADR-0030` D-1/D-2/D-3 裁决——0241 单次 ≥20% MaxHp 即触发、不累计、无窗口（30%→20%）；0242 串行按环位从低到高＋长休一次性回满全部环位（绕过阈值）；0243 随时可换（非战斗 ∧ 未专注）。本 ADR 下文 D-1 推论二/D-2 推论三/D-3 推论一的"不实现/只交下界"表述均为**裁决前口径留痕**，现行口径以 `40-STATE/46`、`30-CONTRACT/36`、`20-MODULE/24` 的第三十六批同步为准。〕

**已定可直接派生、不登记**：升环已取消（↑ `需/14-magic 第 4.6 节`，`OPEN-0240` 承载 `upcast_note` 空列）；建造侧不占法术位（`OPEN-0075` ✅已决，定义归 `14-magic`、建造只引用）；戏法全局 2s／单法术独立 20s／反应类各自 20s 无动作速度（↑ `第 4.5 节` `[已定]`）；DC = 8+熟练+施法调整值、法术攻击 = 熟练+施法调整值（↑ `第 4.2 节`）；半施法者减半四舍五入、12 级内最高 3 环（↑ `INT-HALF-CASTER`）；专注同时仅一个、无助中断、新专注替换（↑ `第 4.3 节`）；料理单槽／药剂·灵药三独立槽／`FORM-STACK-01`（↑ `INT-BUFF-SLOT`、`需/24-equip-item 第 7.2 节`）。

## 结论（定案）

### D-1 · 法术位面 `RUN-SPELL-SLOTS` 存"**已用数**"，剩余 = 上限 − 已用**派生**；记忆/专注是事实

- **决定**：`RUN-SPELL-SLOTS`（`70` 第 2.1 节，writer `MOD-MGC`，逐角色一份）只存三类事实——`SpentSlots`（`TMap<int32,int32>`，环→**已用数**）、`MemorizedSpellRowIds`（`TArray<FName>`，记忆法术）、`ConcentrationSpellRowId`（`FName`，当前专注，空=无）。**每环上限**由 `DT_MgcCfg.SLOT-CAP-*` 行按等级 + 施法者类别现算（半施法者逐环减半四舍五入、最高 3 环，↑ `INT-HALF-CASTER`），**剩余 = 上限 − 已用**，一律派生不落盘。
- **为什么存"已用"不存"剩余"**：与 B10 `FeatureUses` 存"已用次数"同手法（`ADR-S-0016` D-6）——迁移补**空 `TMap`** 即"零次消耗 = 满法术位"，**无需在迁移里查配置表算上限**（那会违 `ADR-S-0013` D-4 纯字段操作）。若存"剩余"，v4 旧档升级时无法不反推配置表就填出正确剩余。
- **推论一 · 消耗唯一入口**：`API-MGC-004 SpendSlot` 是法术位消耗的唯一写入口（`SpentSlots[环]++`）；调用方 = 施法编排（`MOD-MGC` 内部）。**建造侧不占法术位**（`OPEN-0075`）：`SPELL_SLOT` 驱动设施的**激活**走施法入口消耗（↑ `需/21-building 第 10 节` 形态 A/B/C 都是"施法"），`MOD-BLD` 的**周期驱动税/日结算**对 `RUN-SPELL-SLOTS` 的赋值点 = 0（`GWT-MGC-02`）。
- **推论二 · 记忆选取窗口 ⛔`OPEN-0243`**：`API-MGC-007 SetMemorizedSpells` 只交**容量校验**（≤ 等级+施法调整值+4，取整下限）与行 ID 校验；**选取/更换窗口不实现、本批零调用方**（同 B10 `GrantXpOnce`/`API-CLS-011` 先例），初始记忆与更换时机等需求层补窗口定义。
- **复判触发 1**：`OPEN-0243` 关闭 ⇒ 只补窗口守卫 + 接 B15 创建链/B14 更换入口，签名不变。

### D-2 · 冷却/恢复/增益到期**全走统一到期队列**；新增 `EXP-RECOVERY` 第八类，零新 `JOB-*`

- **决定**：三类到期都投 `RUN-EXPIRY-QUEUE`（`MOD-WRL` 持队列），由 `JOB-EXPIRY-TICK`（T2）回调 `MOD-MGC`——**单法术冷却** `EXP-COOLDOWN`（B2 已预留）、**增益时限** `EXP-BUFF`（B11 已登记）、**法术位恢复完成** `EXP-RECOVERY`（**本批新增第八类**）。`TYP-EXPIRY-CATEGORY` 七→八成员，`10-ARCH/13` §3.1 加一行。**零新 `JOB-*`**（同 B8/B9 手法）。
- **为什么新增 `EXP-RECOVERY` 而不复用 `EXP-COOLDOWN`**：分界判据是"到点有没有副作用"（`13` §3.1）——恢复完成有副作用（`SpentSlots[环]--`）⇒ 必须投队列；但语义上"恢复"≠"冷却"，复用会把两类回调混在一个类别里靠 `OwnerKind` 二次分派，造隐性第二分类。新增一类是 B8 增 `EXP-BUILD`/`EXP-PRODUCTION` 的同型手法。
- **推论一 · 冷却"可用"是派生**：`now >= 该法术 EXP-COOLDOWN 项截止` 即冷却好，**不另存冷却字段**；冷却截止只在队列项里（随 `SEC-EXPIRY` 落盘）。戏法全局冷却 = 一条 `OwnerId = CANTRIP-GLOBAL` 的 `EXP-COOLDOWN` 项（施放任一戏法即覆盖重投）。
- **推论二 · 加速只缩冷却、在施放时定值**：冷却截止 = 施放时刻 + 基础冷却 × 比率（比率经 `API-CHT-003` 合算，↑ `FORM-STACK-01` ③、`ADR-S-0016` D-1"比率只作用冷却段"）；**执行窗口（动作速度 2s）恒定不接受比率**（↑ `需/14-magic 第 4.5/4.6 节` v1.6 定案）。**在途冷却不因中途施加加速而重算**（需求层无此条文，本层取"施放时定值"这一确定性读法）。
- **推论三 · 恢复单事务可交、调度 ⛔`OPEN-0242`**：`API-MGC-006 RequestSlotRecovery` 交**单次显式请求**事务（查闸门 → 经 `API-CHR-008` 扣 2×N 饥饿 → 投 `EXP-RECOVERY` 截止 now+5×N → 到点 `SpentSlots[环]--`），这是 ↑ `需/12-character 第 3.5.1 节` 已定单槽规则的直接派生，且"恢复非自动"（↑ `需/13-combat:269`）⇒ 显式请求口径成立。**多请求并行/排队顺序、长休批量恢复** ⛔`OPEN-0242` 不实现：本批各请求独立事务（队列可并存多项、各自结算），若裁"须串行"只加排队闸门、签名不变；**长休"部分环位"的数量与选取本批不实现**（长休 caller 归 B15）。
- **复判触发 2**：`OPEN-0242` 关闭 ⇒ 只补调度闸门/长休批量入口，`API-MGC-005`/`006` 签名不变。

### D-3 · 专注互斥唯一 = `SM-CONCENTRATION`；受击中断首版只交**单次下界**，窗口 ⛔`OPEN-0241`

- **决定**：专注态由 `ConcentrationSpellRowId` **派生**（空=无，`TYP-CONCENTRATION-STATE` 两成员），**零落盘状态位**（落盘的只有行 ID 这个事实）。`SM-CONCENTRATION`（`40-STATE/46`）守三条已定迁移：施放新专注法术**替换**旧的、专注法术到期/被解除**清空**、死亡（`EVT-CHT-002` 跨零沿）**清空**。
- **推论一 · 受击中断下界**：订阅 `EVT-CHT-001`，目标=自己且专注中时——**单次伤害 ≥ 30% MaxHp** 即做一次体质豁免（DC = max(10, 该次伤害/2)，经 `API-CHT-DIE` + `API-CHR-002` CON 调整值 + 熟练若 proficient），失败则中断。这是"短时间内 ≥30%"的**可证明子集**（单次命中必落在任何窗口内）。**累计多次小伤害的窗口判定 ⛔`OPEN-0241` 不实现**（窗口时长与单次/累计口径未定，本层不自定 N 秒，同 `ADR-S-0016` 否决项 G 手法）。〔第三十六批留痕：✅`OPEN-0241` 已决——**单次 ≥20% MaxHp 即触发、不累计、无窗口**，阈值 30%→20%，本推论的"下界"口径作废，`SM-CONCENTRATION` 按 20% 写实〕
- **推论二 · 无助中断**：HP 归零即死（↑ `需/11-world 第 6.1 节`）⇒ 死亡清空专注已覆盖"昏迷"分支；**麻痹等无助状态**属状态效果系统（内容批次），本批只交死亡清空路径，不建麻痹态。
- **推论三 · 专注与长休**：专注法术是增益的一种 ⇒ 长休清空增益时一并清专注（`EVT-CHR-002` LONG）；"力墙术专注维持→不能长休"（↑ `需/21-building 第 10.2 节`）是**该法术行的标记**，休息链（B15）读专注读数判能否长休，本批只出读数。
- **复判触发 3**：`OPEN-0241` 关闭 ⇒ 只填 `CONCENTRATION-*` 窗口行 + 在 `SM-CONCENTRATION` 内补累计判定，签名不变。

### D-4 · 增益位 = **三独立来源槽＋法术增益列表**；合算唯一 `API-CHT-003`；到期/顶替/清空全在 `MOD-MGC`

- **决定**：`RUN-BUFF-SLOTS`（`70` 第 2.2 节，writer `MOD-MGC`）= `SourceSlots`（`TMap<TYP-BUFF-SLOT-KIND, TYP-BUFF-ENTRY>`，**料理/药剂/灵药三独立槽**，各 0 或 1，↑ `需/24-equip-item 第 7.2 节`）+ `SpellBuffs`（`TArray<TYP-BUFF-ENTRY>`，法术增益**列表、无固定槽数**）。`TYP-BUFF-ENTRY` 只存身份（`BuffRowId`/`SourceId`）+ `ExpireSimSeconds`（绝对秒，−1=至长休/死亡/显式撤销），**贡献项与数值由 `DT_MgcCfg.BUFF-*` 行派生、不落盘**。
- **推论一 · 法术增益无槽数上限**：↑ `INT-BUFF-SLOT`"与法术 buff 可共存"＋ `FORM-STACK-01`"同类跨系统不叠加取最高"⇒ 法术增益共存数量由**叠加规则**自然约束（同维度取最高/比率连乘），不需固定槽数；专注法术另受"同时仅一个"约束（D-3）。这是工程自决、不立号。
- **推论二 · 唯一入料口**：`API-MGC-012 ApplyBuff` 是增益的**唯一写入**——料理经 `API-FOOD-006` 的增益请求（`BuffRowId`，空集合法）、消耗品经 `API-ITEM-016`、法术经施法编排，**都转交本入口**；`MOD-FOOD`/`MOD-ITEM` **不持槽、不判共存、不做到期清空**（`GWT-FOOD-10` 不变）。**吃无增益料理不清 buff**（↑ `需/22-food 第 4.1 节`）由本入口"空请求短路"实现，不由 `MOD-FOOD` 实现。
- **推论三 · 顶替与清空**：同来源槽新增益**顶替**旧的（不叠加不排队）；三槽**互不顶替**；到期（`EXP-BUFF` 回调）/死亡/长休（`EVT-CHR-002` LONG）清空。撤销按 `SourceId` 幂等。
- **推论四 · 合算单点**：`API-MGC-015 GetBuffContributions` 只**收集**活跃增益的 `TYP-STACK-CONTRIBUTION`，求值唯一在 `API-CHT-003`（`FORM-STACK-01` 全库唯一实现，`GWT-CHT-06` 不破）。`MOD-MGC` 零"池内取最高/池间相加/比率连乘"实现。
- **推论五 · 食物不给抗性**：料理增益贡献项**不含**抗性/免疫/易伤（↑ `需/22-food FB7`、`OPEN-0115` 作废）；`ApplyBuff` 对 `SourceKind=MEAL` 的抗性类贡献项**拒绝注入**（`API-CHT-004` 渠道校验亦拒 `FOOD`）。

### D-5 · DC 与法术攻击**纯函数转调**；施法者类别读 `API-CLS-009`，`MOD-CLS` 不反向依赖

- **决定**：`API-MGC-001 SpellSaveDC` = 8 + 熟练 + 施法属性调整值；`API-MGC-002 SpellAttackBonus` = 熟练 + 施法属性调整值。熟练**转调 `API-CHT-002 ProficiencyBonusOf`**（经 `API-CLS-004`，不二次实现）；施法属性调整值经 `API-CHR-001`/`002`；施法属性与类别读 `API-CLS-009 GetCasterReadout`（B10 已交）。**`MOD-MGC` 调 `MOD-CLS` 是下游消费，`MOD-CLS` 不反向依赖 `MOD-MGC`**（`ADR-S-0016` D-8）。
- **推论 · 半施法者法术位由本批算**：`MOD-MGC` 读 `DT_MgcCfg.SLOT-CAP-*` 全施法者表（按等级），施法者类别=HALF 时逐环减半四舍五入、最高 3 环（↑ `INT-HALF-CASTER`）；"全施法者同等级数量"由本批从表提供（B10 交下的入参义务）。`API-CLS-009` 签名不动。

### D-6 · `SEC-MGC` **一面两节点**，`schema_version` 4→5，`Migrate_v4_to_v5` 补空集

按 `10-ARCH/15` D-3 三件套同批交付：① §2.1 加 **#18 `SEC-MGC`**（载荷 `RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS`，writer 均 `MOD-MGC`，一面两节点同 `SEC-WORLD` 手法）；② `schema_version` **4→5**（一次）；③ `Migrate_v4_to_v5`：`SpentSlots` 补**空 `TMap`**（=零消耗=满法术位）、`MemorizedSpellRowIds`/`SpellBuffs` 补**空集**、`ConcentrationSpellRowId` 补**空**、`SourceSlots` 补**空 `TMap`**，两节点 `SchemaVersion` 与 header 写 5，返回 `OK`。**不得**从 `DT_MgcCfg`/`DT_ClassCfg` 反推任何法术位/记忆/增益（违 `ADR-S-0013` D-4）；**无新发号器**（法术位逐角色一份以身份寻址、增益以 `SourceId` 寻址）。冷却/恢复/增益的到期项随 `SEC-EXPIRY`（#2）落盘，**不在本面**。

### D-7 · 升环**零入口**；反应类/仪式类分类走技术配置行；`DT_MgcCfg` 为第十张技术配置表

- **升环已取消**（↑ `需/14-magic 第 4.6 节`）⇒ 本层**无升环入口、无高环位消耗低环法术路径**；`TYP-SPELL-ROW.UpcastNote` 照映射不参与结算（`OPEN-0240`）。
- **反应类/仪式类分类**：业务表 `TAB-SPELLS` 无"是否反应/仪式"列（列集冻结，L1 不补列）⇒ 分类标记落 `DT_MgcCfg.SPELL-FLAG-*` 技术配置行（值 ⛔`OPEN-0008`），反应类无动作速度、各自独立冷却（↑ `第 4.5 节`），仪式类长时施法（`casting_time_s` 为真实引导时长）。反应类**触发窗口** ⛔`OPEN-0018`（既有 `[待玩测/实装期]`）⇒ 本批不建触发判定。
- **`DT_MgcCfg`**（`70` 第 3 节）= 本层**第十张**技术配置表（`63:30` 九→十），行组 `SLOT-CAP-*`/`SLOT-RECOVERY-*`/`CONCENTRATION-*`/`BUFF-*`/`MEMORIZE-*`/`CD-*`/`SPELL-FLAG-*`；**七类业务表的 `SPELLS` 归 `63` 派生、不新建业务表**。值一律留空（⛔`OPEN-0008`/`OPEN-0021`），缺行即 `SEQ-BOOT` 断言报号。

### D-8 · 法术/增益/环位一律 `FName` 行 ID + `int32` 环位；不冻结枚举、先攻零节点

- 法术、增益、记忆法术一律 **`FName` 行 ID**；环位 = `int32`（0–6），**不建 `TYP-SPELL-LEVEL`/`TYP-BUFF-ID` 枚举**（值域包装零信息量，同 `ADR-S-0016` D-8）。本节只切 `TYP-BUFF-SLOT-KIND`（3）/`TYP-BUFF-SOURCE`（4）/`TYP-CONCENTRATION-STATE`（2 派生）三条枚举（`61` 第 2.11 节）。
- **先攻零节点**（`OPEN-0235` ✅已决）：本批不建任何先攻字段/入口；法术无"遭遇开始掷先攻"。
- **战斗态只读 `API-INP-005`**（`ADR-S-0016` D-2）：施法门控读战斗态不自持第二份；`OPEN-0238` 已裁决，战斗态判据由门控侧实装，本批只消费。

## 备选与否决

| 备选 | 否决理由 |
|---|---|
| **A** · 法术位存"剩余数" | 迁移须查配置表算上限才能填正确剩余 ⇒ 违 `ADR-S-0013` D-4 纯字段操作；存"已用"补空集即满，零反推（D-1） |
| **B** · 恢复完成复用 `EXP-COOLDOWN` 类别 | "恢复"≠"冷却"，复用须靠 `OwnerKind` 二次分派造隐性第二分类；新增 `EXP-RECOVERY` 是 B8 增类别同型手法（D-2） |
| **C** · 为法术位恢复/冷却新开 `JOB-*` | 违 `ARC-TICK` D-2 与 B11"零新 JOB"红线；到点有副作用一律走统一到期队列（D-2） |
| **D** · 本层自定专注"短时间"窗口 N 秒 | N 秒是游戏规则不是工程常量，走 `[技术值]`+ADR 违 L1/L3；首版只交单次 ≥30% 下界（D-3，同 `ADR-S-0016` 否决项 G） |
| **E** · 法术增益也设固定槽数 | ↑ `INT-BUFF-SLOT` 只约束料理单槽、法术 buff 共存；同维度由 `FORM-STACK-01` 取最高自然约束，设槽数是发明规则（D-4 推论一） |
| **F** · `MOD-FOOD`/`MOD-ITEM` 自持增益槽 | 违 writer 唯一与 B8"增益位面归 B11"；三家都转交 `API-MGC-012` 唯一入料口（D-4 推论二） |
| **G** · 把反应/仪式分类补进 `TAB-SPELLS` 列 | 业务表列集冻结（L1 不改列名/不补列）；分类落 `DT_MgcCfg` 技术配置行（D-7） |

## 影响面

| 受影响节点 | 影响 | 需同步的下游 |
|---|---|---|
| `30-CONTRACT/36`（`CG-MAGIC`） | **MGC 半边写实**：`API-MGC-001~015` + `EVT-MGC-001~004`；BLD 半边（B8）一字不动 ⇒ **整组转 `[契约已定]`** | 号段 `API-MGC-001~099`/`EVT-MGC-001~099` 本批自声明（L10）；`02-REGISTRY` 36 组 |
| `60-DATA-MODEL/70-structs-magic.md` | **本批新建**：`RUN-SPELL-SLOTS` + `RUN-BUFF-SLOTS` + `TYP-BUFF-ENTRY` + 读数载荷 + `DT_MgcCfg` 行组形状，值全留空 | `61-enums` 第 2.11 节、`63:30` 十张表、`02-REGISTRY` §二 |
| `20-MODULE/24-magic.md` · `40-STATE/46-concentration.md` | `24` 整卡转 `[契约已定]`；`46` `SM-CONCENTRATION` 转正（派生态、零持久化状态位） | `01-MODULE-MAP`、`04-BACKLOG` |
| `20-MODULE/27-food.md` | 料理增益位面写实：`API-FOOD-006` 增益请求 → `API-MGC-012` 唯一入料口；`MOD-FOOD` 仍零槽字段 | `GWT-FOOD-10` 不变 |
| `10-ARCH/13` §3.1 | 新增 `EXP-RECOVERY` 第八类 + 写实 `EXP-COOLDOWN`/`EXP-BUFF` 语义；**零新 `JOB-*`** | `61` `TYP-EXPIRY-CATEGORY` 七→八、`62` §2.6 注、`91-GLOSSARY` |
| `10-ARCH/15` §2 | #18 `SEC-MGC` 一面两节点 + `schema_version` 4→5 + `Migrate_v4_to_v5`；待交面 4→3 | 第四层 B16 输入面、`50-SEQ/51` 待交面计数 |
| `60-DATA-MODEL/61` · `63` | `61` 第 2.11 节三条枚举 + `TYP-EXPIRY-CATEGORY` 补 `RECOVERY`；`63:30` 九→十张（`DT_MgcCfg`） | `02-REGISTRY` §二 |
| 需求层 | **正文零改动**。L4 登记三号：`OPEN-0241`（专注窗口）/`0242`（恢复调度）/`0243`（记忆窗口），均 `[待系统设计]` | 回执第三份、`97-OPEN-S` 镜像三行 |

## 复判触发

1. `OPEN-0241`（专注窗口）关闭 ⇒ 只填 `CONCENTRATION-*` 窗口行 + `SM-CONCENTRATION` 内补累计判定，签名不动（D-3）。
2. `OPEN-0242`（恢复调度）关闭 ⇒ 只补并行/排队闸门与长休批量入口，`API-MGC-005`/`006` 签名不动（D-2）。
3. `OPEN-0243`（记忆窗口）关闭 ⇒ 只补窗口守卫 + 接 B15/B14 入口，`API-MGC-007` 签名不动（D-1）。
4. ⛔`OPEN-0018`（反应类触发窗口）关闭 ⇒ 才接反应类触发判定，冷却口径不变（D-7）。
5. ⛔`OPEN-0030`（沉默术禁魔边界）关闭 ⇒ 只补 `QuoteCast` 的禁魔校验，签名不变。
6. ⛔`OPEN-0021`（法术位表校准）/`OPEN-0008`（行值）关闭 ⇒ 只填 `DT_MgcCfg` 行值，结构不动（D-7）。
7. 需求层若定"在途冷却随加速重算" ⇒ 改 D-2 推论二的施放时定值读法，`EXP-COOLDOWN` 项重写截止，签名不变。