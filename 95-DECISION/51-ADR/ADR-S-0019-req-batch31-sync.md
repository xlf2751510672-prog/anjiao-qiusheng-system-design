# ADR-S-0019 · 需求库第三十一批同步：阵营机制冻结 / 已决锚点解除 / 熟练度四阶 / 长休跨夜 / 法术首发 ｜ 格式沿用需求层 `90-DOC-RULES` 5.2 节

<!--HEAD id="ADR-S-0019" kind="adr" status="已接受" max_lines="200"
  upstream="INT-FACTION-DIPLOMACY INT-PRICE INT-PROFICIENCY INT-CONCENTRATION INT-SPELL-SLOT INT-SAVE INT-ZONE-DIFFICULTY INV-01 INV-07 可运行必需"
  req_src="需/50-DECISION/51-ADR/ADR-0030.md 需/50-DECISION/52-OPEN.md 需/20-SYSTEM/26-dungeon.md 第 6 节 需/10-CORE/14-magic.md 第 4.1/4.3/4.4 节 需/10-CORE/13-combat.md 第 2.3.8/3.2.7 节 需/10-CORE/15-class.md 第 5.3 节"
  provides="ADR-S-0019"
  consumes="MOD-ECON MOD-DUN MOD-MGC MOD-CLS MOD-CHT MOD-SAV MOD-WRL"
  load_with="00-ENTRY 05-HANDOFF 30-CONTRACT/35-economy-faction.md 30-CONTRACT/36-magic-facility.md 30-CONTRACT/38-progression-dungeon.md 95-DECISION/51-ADR/ADR-S-0018-economy-faction.md 95-DECISION/97-OPEN-S.md"
  blocks="-"
-->

**状态**：已接受（用户 2026-11-13「按你建议的顺序处理」＝授权执行同步批 → 修订 B13 施工包 → 开 B13；本 ADR 只把需求库第三十一批 `ADR-0030` 的裁决**同步到本层**，不新增也不改动任何需求层数值） ｜ **日期**：2026-11-13 ｜ **决策人**：用户（授权） ｜ **执行**：助手

## 背景

需求库第三十一批（`ADR-0030`，2026-11-13）落定用户 10 点裁决＋四项澄清＋「其余按推荐」：12 项 OPEN 转 ✅、7 项阵营相关 OPEN 冻结归档、新立 U 组 `OPEN-0248`–`0254`（七项整域零覆盖）。本层 B12 已交的 `MOD-ECON` 整卡（收税/袭击/好感）与多处 ⛔ 锚点直接受影响，须先同步再开 B13。本 ADR 是该同步批的技术决策依据。

## 结论（定案）

### D-1 · 阵营机制冻结（需求库 D-8）：保留定价/交易，冻结收税/袭击/好感/限购/任务

- **冻结面**（条目级停 `[设计中]`、原文 R10 留痕、签名与号段不动）：`API-ECON-003`/`004`/`005`/`006`/`007`/`API-ECON-DAILY`、`JOB-RAID-ROLL`（`10-ARCH/13` 任务表第七行 + `EXP-BILL`）、`EVT-ECON-001/002/003`、`SM-SETTLEMENT-RELATION`（`40-STATE/45`）、`RUN-ECON-RELATION` 关系面、`DT_EconCfg` 的 `BILL-*`/`RELATION-*`/`RAID-*`/`QUOTA-*`/`QUEST-*`/`SCALE-*` 行组、`TYP-RAID-TIER`（`61` 第 2.12 节）、`SEQ-DAILY-TICK` S7（`50-SEQ/53`）。
- **保留面**：`API-ECON-001 QuotePrice`（去好感折扣/限购分支，`bQuotaExceeded` 恒 false）/`002 ExecuteTrade`（去限购计数）/`EVT-ECON-004`、黑市、金币 `API-CHR-015`、`PRICE-*`/`FACTION-*` 行组、`TYP-PRICE-KIND`/`TYP-MERCHANT-KIND`。
- **存档面**：`SEC-ECON` #19 **冻结保留**——`RUN-ECON-RELATION` 落盘值冻结为好感中立 2/欠费 0/账单哨兵/各键集空集，**面与 `schema_version=6` 不变、不新增迁移**（冻结不是字段面变更，`ADR-S-0013` D-3）；`GoldBalance`（#3）保留。
- **判定**：`MOD-ECON` 内 `JOB-RAID-ROLL` 触发点 = 0；`EVT-ECON-001/002/003` 发布点 = 0；定价/交易/黑市/金币照常可交。
- **恢复路径**：需求层另走 ADR 恢复阵营机制 → 本层复判（`ADR-S-0018` 复判触发 1–4 改为「冻结恢复触发」）。**冻结是暂时性，非永久取消**。

### D-2 · 已决锚点解除（需求库 12 项 ✅）

| OPEN | 需求库裁决 | 本层处置 |
|---|---|---|
| `0139` 战利品概率 | D-12：565 接缝转骰式＋特殊生物 12 种补值＋8 件饰品落点 | `API-DUN-LOOT` 锚点解除，B13 消费已转骰式数据表（写实，不再 ⛔） |
| `0203` 保险定价 | D-9：生命险 200/300+13%、装备险 8%/15% 最多 2 件、按实际带出 | `26-dungeon §6` 锚点解除，B13 写实保险结算（撤离/死亡时算带出价值） |
| `0244` 基地归属 | D-7：中心格判定、范围不重叠 | `FACTION-*` 群系清单保留；归属守卫可补中心格判定式（冻结期仅商人归属用） |
| `0241` 专注窗口 | D-1：单次 ≥20% MaxHp、不累计 | `SM-CONCENTRATION`/`API-MGC-008` 阈值 30%→20%、`CONCENTRATION-*` 窗口组不再需要、blocks 解除 |
| `0242` 恢复调度 | D-2：串行低→高＋长休全环位 | `API-MGC-005/006` 补串行调度闸门＋长休批量入口（caller 归 B15） |
| `0243` 记忆窗口 | D-3：随时可换 | `API-MGC-007` 窗口守卫＝非战斗 ∧ 未专注（读 `API-INP-005`/`008`），可接 B14/B15 |
| `0202` 统一熟练度 | D-4：四阶 +1/+2/+3/+4 锚定 1/5/9/12 | `API-CHT-002`/`API-CLS-004` 上游标注三档→四阶（纯查表 ↑ 需求层，签名不动） |
| `0205` 攻击三段 | D-5：拆执行时长三段、不动间隔 | `INT-ACTION-SPEED` 消费三段占比（`13-combat §3.2.7`）；`API-INP-001` 执行窗口口径不变 |
| `0206` 法术首发 | D-6：首发 50 条核心 | `DT_Spells` 增 `release_first` 消费（B13/B11 内容批次按标记筛选） |
| `0239` 食谱口径 | D-14：表值权威 | `TYP-FOOD-ROW.HungerRecover` 按表值导入（原口径不变，锚点解除） |
| `0240` upcast_note | D-15：恒空标注 | `TYP-SPELL-ROW.UpcastNote` 恒空、不参与结算（原口径不变，锚点解除） |
| `0179` 制作账目 | D-11：七块 205 条 | 数据管线按「表为准」（原口径不变，锚点解除） |

### D-3 · 长休跨夜（需求库 D-2）

- `API-CLS-011 ResetFeatureUses` 的长休口径 ↑ `需/13-combat 第 2.3.8 节`：**帐篷/睡袋可长休、直接跨夜快进、回大量 HP（床档 50/65/75%）/理智 +30/全部法术环位**（绕过阈值）；~~原长休 18 min~~ 作废留痕。长休触发点归 B15；本层只同步口径引用，签名不动。

### D-4 · 冻结归档 7 项（需求库 D-8 连锁）

- `OPEN-0245`/`0246`/`0247`/`0135`/`0137`/`0138`/`0140` 随阵营机制冻结归档（失去宿主）；本层 `97-OPEN-S` 镜像同步标冻结；B13 施工包**移除袭击队 Actor 生成**（原交付件⑥）与 ⛔`OPEN-0137`/`0138` 锚点。

### D-5 · U 组七项整域立号（需求库 D-16）

- `OPEN-0248`–`0254`（输入键位/UI-HUD/镜头/新手引导/音频/设置本地化/任务与终局）镜像进 `97-OPEN-S`；本层 `MOD-UI`（B14）/`MOD-INP` 采集侧（B14）/`SEQ-CHAR-CREATE`（B15）消费时按 ⛔ 留接缝；任务与终局（0254）关联已冻结的 0247 但玩家主线独立。

## 影响面

| 受影响 | 影响 |
|---|---|
| `30-CONTRACT/35`/`20-MODULE/30`/`40-STATE/45`/`60-DATA-MODEL/71`/`61`/`10-ARCH/13`/`10-ARCH/15`/`50-SEQ/53`/`ADR-S-0018` | D-1 冻结（R10 留痕） |
| `30-CONTRACT/33`/`38`/`36`/`40-STATE/46` | D-2/D-3 锚点解除与口径同步 |
| `97-OPEN-S`/`04-BACKLOG`/`05-HANDOFF`/`00-ENTRY`/`02-REGISTRY`/`01-MODULE-MAP` | 治理面计数同步（214/175/7/7/25、待拍板 0）+ B13 施工包修订 |
| 需求层 | **零规则改动**（本层只同步，L4） |

## 复判触发

1. 需求层恢复阵营机制（另走 ADR）→ D-1 冻结面解冻，`ADR-S-0018` 复判触发 1–4 复活。
2. `OPEN-0248`–`0254` 任一定义体补齐 → 对应 B14/B15 接缝转正。
3. 保险比例/价格/三段占比玩测校准 → 只填表，签名不动。
