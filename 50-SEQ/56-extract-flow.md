# 时序：远征进出与撤离判定权威时序 ｜ `SEQ-EXTRACT`

<!--HEAD id="SEQ-EXTRACT" kind="seq" status="未开工" max_lines="150"
  upstream="INT-ZONE-DIFFICULTY INT-SAVE INT-SANITY"
  req_src="需/20-SYSTEM/26-dungeon.md"
  provides="SEQ-*" consumes="MOD-DUN MOD-CHR MOD-SAV"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 60-DATA-MODEL/61-enums.md"
  blocks="-"
-->

## 1. 参与方（只写 `MOD-*` / `API-*` / `EVT-*`）
- 待填。

## 2. 主路径（编号步骤，每步标注调用与归属）
| # | 调用 | 归属模块 | 产出/断言 | 上游 |
|---|---|---|---|---|
| 1 | 待填 | | | |

## 3. 失败与回滚路径
- 待填：谁失败、状态如何回到一致点、是否入档。

## 4. 时序不变量（红线）
- 待填。例：随机只经骰子入口、伤害只走管线（`INV-01`/`INV-02`），本时序必须显式声明它没有旁路。
