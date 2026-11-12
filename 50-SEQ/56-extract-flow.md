# 时序：远征进出与撤离判定权威时序 ｜ `SEQ-EXTRACT`

<!--HEAD id="SEQ-EXTRACT" kind="seq" status="契约已定" max_lines="150"
  upstream="INT-ZONE-DIFFICULTY INT-DIE-ROLL INT-GAME-DAY INT-SANITY INT-WEIGHT-CAP INT-SAVE INV-01 INV-02"
  req_src="需/20-SYSTEM/26-dungeon.md 第 2~8 节 需/10-CORE/11-world.md 第 6.1 节 第 6.2.3 节"
  provides="SEQ-EXTRACT" consumes="MOD-DUN MOD-CHR MOD-CHT MOD-ITEM MOD-WRL MOD-CLS MOD-SAV MOD-INP MOD-ECO"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/38-progression-dungeon.md 20-MODULE/31-dungeon.md 60-DATA-MODEL/72-structs-dungeon.md 60-DATA-MODEL/61-enums.md 10-ARCH/15-save-pipeline.md 95-DECISION/51-ADR/ADR-S-0020-dungeon-extract.md"
  blocks="OPEN-0008"
-->

> 状态：`[契约已定]`（2026-11-13 · B13）。本时序是地牢远征的**唯一权威步序**：入场买险 → 四路压力推进 → 撤离保留 / 死亡三层容错 + 简单三选一 → 保险结算 → 掉落消费 → 写盘。口径在 `ADR-S-0020`，契约定义体在 `30-CONTRACT/38` 第 4/5 节，字段在 `72`。
> 🧊 袭击队 Actor 生成已随阵营冻结移除（`ADR-S-0019` D-4）：本时序**零 `SpawnActor`**、不消费 `EVT-ECON-003`。

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）

- **主导**：`MOD-DUN`（`API-DUN-001~008`）。
- **转交方**：`MOD-CHR`（`API-CHR-015` 金币、`API-CHR-006` 压力读数）· `MOD-CHT`（`API-CHT-005` 治疗、`API-CHT-DIE` 掷骰、`EVT-CHT-002` 跨零沿）· `MOD-ITEM`（`API-ITEM-001`/`002`/`005` 物品入包/丢失/负重）· `MOD-WRL`（`API-WRL-001`/`007`/`009` 时间/换算/难度）· `MOD-CLS`（`API-CLS-002 GrantXpOnce` 层首通）· `MOD-SAV`（`API-SAV-001`/`004`/`009` 存档/读档/终结）· `MOD-INP`（`API-INP-005` 战斗态只读）。
- **触发沿**：`EVT-CHT-002`（HP 跨零，死亡流程唯一触发）；入场/撤离由玩家意图经 `MOD-UI` 回到模拟层（**B14 已写实**：`EVT-UI-002 OnDungeonIntent` → `MOD-DUN` 转调 `API-DUN-001`/`003`，`30-CONTRACT/41`）；死亡三选一由 `EVT-UI-003 OnDeathChoiceIntent` 递入 `Choice`（**唯一调用方仍是本时序 E9**，意图只递选择、不直调 `API-DUN-004`）。

## 2. 主路径（编号步骤，每步标注调用与归属）

| # | 调用 | 归属模块 | 产出/断言 | 上游 |
|---|---|---|---|---|
| E1 | 玩家发现入口 → `API-DUN-008 QuoteInsurance(0)` 报价 | `MOD-DUN` | 固定部分 200（涨价窗口内 300）；入场前基数=0 只报固定 | ↑ `需/26-dungeon 第 6 节` |
| E2 | `API-DUN-001 EnterDungeon(InsuredEquipmentIds)` | `MOD-DUN` | 掷种子（`API-CHT-DIE` `GENERATION`）→ 写实例 → 经 `API-CHR-015` 扣固定保费 → 登记装备险（≤2 件）→ 发 `EVT-DUN-001` | ↑ `INT-DIE-ROLL` `INV-01` |
| E3 | `API-SAV-001 RequestSave`（进入地牢自动存档②） | `MOD-SAV` | 存档点一致（`INT-SAVE` 自动存档②） | ↑ `INT-SAVE` |
| E4 | 远征推进：四路压力随各权威 tick 累积 | `MOD-WRL`/`MOD-CHR`/`MOD-ITEM`/`MOD-FOOD` | 时间（`API-WRL-001`）/理智（`API-CHR-006`）/负重（`API-ITEM-005`）/口粮各单路推进；`MOD-DUN` 只读组合成撤离窗口（`API-DUN-002`），**不造单路数值** | ↑ `INT-GAME-DAY` `INT-SANITY` `INT-WEIGHT-CAP` |
| E5 | 搜刮/击杀 → `API-DUN-006 ConsumeLoot(CreatureRowId, NodeKey)` | `MOD-DUN` | 读 `Drops` → 经 `API-CHT-DIE`（`LOOT`）掷骰 → 命中经 `API-ITEM-001` 入包 → 推进 `ExhaustedNodes`（不补刷）；**击杀沿 `API-ECO-003` 已由 B10 `SEQ-ATTACK` 调一次，本步不重复** | ↑ `INT-DIE-ROLL` `OPEN-0139` ✅ |
| E6 | 层全清 → `API-DUN-007 RegisterFirstClear(LayerKey)` | `MOD-DUN` | 经 `API-CLS-002 GrantXpOnce` 授一次性 XP（幂等）→ 写 `DungeonFirstClearKeys` | ↑ `需/15-class 第 5.3 节` |
| E7 | **分支 A · 主动撤离**：`API-DUN-003 Extract()` | `MOD-DUN` | 守卫非战斗态（`API-INP-005`）+ 开放撤离点 → 保留全部已带出 → 转 E8 | ↑ `需/26-dungeon 第 5 节` |
| E8 | `API-DUN-005 SettleInsurance()` | `MOD-DUN` | 现算收益基数（实际带出基准价值）→ 经 `API-CHR-015` 扣比例部分（13%/8%/15%）→ 参保装备保留 → 清实例 → 发 `EVT-DUN-002` → 转 E10 | ↑ `OPEN-0203` ✅ |
| E7' | **分支 B · 死亡**：`EVT-CHT-002` 跨零沿到达 | `MOD-CHT` | **第一层防死结界已由法术侧在归零瞬间改 1 HP**；若仍死亡 ⇒ 触发 `API-DUN-004`（同一沿只调一次） | ↑ `INV-02` `需/11-world 第 6.1 节` |
| E9 | `API-DUN-004 ResolveDeath(Choice)` | `MOD-DUN` | **硬核**：生命险已买 ⇒ 魔法矩阵复活（`API-CHT-005` 回满）+ `API-DUN-005`（未带出=0、固定不退）+ 写涨价窗口（`API-WRL-007`，2 游戏日）+ 未参保战利品经 `API-ITEM-002` 丢失；耗尽/未买 ⇒ `API-SAV-009 MarkTerminated`。**简单**：`LOAD_RECENT`⇒`API-SAV-004`／`CONTINUE_IN_PLACE`⇒`API-CHT-005` 回满+`API-CHR-015` 扣 20% 金币（递增 10%）+`API-ITEM-002` 随机丢 1 件（`API-CHT-DIE` `SAMPLING`）／`RETURN_MENU`⇒回主菜单。发 `EVT-DUN-003` | ↑ `需/11-world 第 6.2.3 节` `INT-SAVE` 硬规则② |
| E10 | `API-SAV-001 RequestSave`（离开地牢自动存档②） | `MOD-SAV` | 存档点一致；写盘由 `SEQ-SAVE-WRITE` 在链尾 flush | ↑ `INT-SAVE` |

## 3. 失败与回滚路径

- **入场失败**（金币不足/登记件超限/远征中再入）：`API-DUN-001` 返回失败 + 无副作用，**不静默免票**；实例不生成、保费不扣。
- **撤离失败**（无开放撤离点/战斗态）：`API-DUN-003` 返回失败 + 无副作用，远征继续（四路压力照常推进）。
- **保险结算失败**（金币不足扣比例）：报号 + `EVT-SAV-002`，**链不回滚**（存档点是唯一一致点，`53` 第 3 节同口径）；固定部分入场已收不退。
- **死亡扣金币/丢物品失败**：链不回滚、报号；复活/终结状态以 `API-DUN-004` 返回为准。
- **写盘失败**：`EVT-SAV-002`，原槽与 `.bak` 保持可用（`ADR-S-0013` D-11），**不先清空再写**。
- **读档（简单 `LOAD_RECENT`）失败**：回退 `.bak` 再试，仍失败拒载报号（**禁止**用默认值造新档冒充成功）。

## 4. 时序不变量（红线）

- **I-1 随机唯一入口**：生成种子与掉落骰只经 `API-CHT-DIE`（`GENERATION`/`LOOT`/`SAMPLING` 域），本时序 grep `FRand` = 0（`INV-01`）。
- **I-2 伤害/治疗唯一管线**：HP 扣减只经 `API-CHT-DAMAGE`、死亡回满只经 `API-CHT-005` 治疗侧；本时序零 `CurrentHp` 直写（`INV-02`）。防死结界第一层归法术侧，本时序不自建。
- **I-3 金币单一账本**：保费/死亡惩罚只经 `API-CHR-015`；本时序零金币字段（`ADR-S-0018` D-6）。
- **I-4 掉落唯一数值源**：只消费 `TYP-CREATURE-ROW.Drops`（`24-equip-item 第 4.6 节`），不建第二份概率/件数（R1）；不补刷（`ExhaustedNodes` 只增不减）。
- **I-5 死亡单调用方**：`EVT-CHT-002` 跨零沿 ⇒ `API-DUN-004` 恰一次；击杀沿 `API-ECO-003` 已由 B10 调，本时序不建第二条。
- **I-6 四路只组合**：本时序不造时间/理智/负重/口粮任一路数值，只读各权威读数组合撤离窗口（`ADR-S-0020` D-2）。
- **I-7 存档点唯一一致点**：进出地牢经 `API-SAV-001` 请求、链尾 flush；失败不回滚游戏状态（`INT-SAVE`）。
- **I-8 袭击零旁路**：本时序零 `SpawnActor`、不消费 `EVT-ECON-003`（阵营冻结，`ADR-S-0019` D-4）。