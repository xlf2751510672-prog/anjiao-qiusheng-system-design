# 状态机：设施两层损耗与装备耐久状态机 ｜ `SM-FACILITY-STATE SM-EQUIP-DURA`

<!--HEAD id="SM-FACILITY-STATE SM-EQUIP-DURA" kind="state" status="未开工" max_lines="150"
  upstream="INT-DURA-MODEL INT-DRIVE"
  req_src="需/20-SYSTEM/21-building.md"
  provides="SM-*" consumes="MOD-BLD MOD-ITEM"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 60-DATA-MODEL/61-enums.md"
  blocks="-"
-->

## 1. 状态集与初态
- 枚举定义在 `60-DATA-MODEL/61-enums.md`（本处只引用 `TYP-*`）。初态：待填。

## 2. 迁移表
| 现态 | 触发（`EVT-*`/`JOB-*`/输入） | 守卫（必须可判定） | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 待填 | | | | | `REQ-*`/`INT-*` |

## 3. 禁区（不允许的迁移及理由）
- 待填。守卫条件写不出来的迁移 = 未定，转 `⛔OPEN`（L3）。

## 4. 存档面
- 本机哪些字段必须持久化 → 交 `60-DATA-MODEL/62-structs.md` 的 `RUN-*`，第四层据此出 schema（`INV-07` 要求带版本号与迁移规则）。
