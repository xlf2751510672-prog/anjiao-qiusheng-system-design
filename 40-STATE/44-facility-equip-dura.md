# 状态机：设施两层损耗状态机 ｜ `SM-FACILITY-STATE`

<!--HEAD id="SM-FACILITY-STATE" kind="state" status="未开工" max_lines="150"
  upstream="INT-DURA-MODEL INT-DRIVE"
  req_src="需/20-SYSTEM/21-building.md"
  provides="SM-FACILITY-STATE" consumes="MOD-BLD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 40-STATE/47-equip-dura.md 60-DATA-MODEL/61-enums.md"
  blocks="-"
-->

> ⚠ **B5 起本文件收为 `SM-FACILITY-STATE` 独占**：`SM-EQUIP-DURA` 已迁至 `40-STATE/47-equip-dura.md`（`[契约已定]`）。理由是需求层明令两侧**彻底解耦**——↑ `需/24-equip-item 第 3.5 节`「两边不再共用任何机制或公式」＋ ↑ `ADR-0006`（设施取消 L1 结构耐久，`OPEN-0096` ✅）；共用一份文件会让"设施无 HP 条"这条已决口径在代码里失效（`ADR-S-0011` D-3）。**节点 ID 未变**，本次是**定义位置迁移**、不是改派。
> 本文件保持 `[未开工]`，等 B8（设施与生产批次）开工；届时须写明：L2 耗材税、L3 状态衰减、设施侧**不共用** `API-ITEM-011`（那是装备本体耐久的唯一 writer）。

## 1. 状态集与初态
- 枚举定义在 `60-DATA-MODEL/61-enums.md`（本处只引用 `TYP-*`）。初态：待填（B8）。
- 已定纪律（B5 交下）：本机**不得**引用 `TYP-DURA-BAND`（那是装备侧的五档），也不得读 `RUN-ITEM-INSTANCE.CurrentDura`。

## 2. 迁移表
| 现态 | 触发（`EVT-*`/`JOB-*`/输入） | 守卫（必须可判定） | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 待填（B8） | | | | | `REQ-*`/`INT-*` |

## 3. 禁区（不允许的迁移及理由）
- 待填（B8）。守卫条件写不出来的迁移 = 未定，转 `⛔OPEN`（L3）。
- 已定禁区（B5 交下）：**禁止与 `SM-EQUIP-DURA` 共用 HP、公式或状态机**（↑ `需/24-equip-item 第 3.5 节`、↑ `ADR-0006`）；维修的执行侧（锻打台／缝纫架、工时、驱动、体力节拍）归本批 B8，但**报价求值**归 `API-ITEM-014`，两侧不各写一份公式。

## 4. 存档面
- 本机哪些字段必须持久化 → 交 `60-DATA-MODEL/62-structs.md`（或届时新增的分册）的 `RUN-*`，第四层据此出 schema（`INV-07` 要求带版本号与迁移规则）。装备侧的存储面见 `66-structs-container.md`，**本机不得复用其字段**。
