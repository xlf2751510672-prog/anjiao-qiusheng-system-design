# 状态机：负重与超载状态机 ｜ `SM-ENCUMBRANCE`

<!--HEAD id="SM-ENCUMBRANCE" kind="state" status="未开工" max_lines="150"
  upstream="INT-WEIGHT-CAP"
  req_src="需/10-CORE/12-character.md"
  provides="SM-*" consumes="MOD-CHR MOD-ITEM"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 60-DATA-MODEL/61-enums.md"
  blocks="OPEN-0133"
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
