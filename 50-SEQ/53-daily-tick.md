# 时序：每游戏日节拍：代谢/衰减/产出/再生 ｜ `SEQ-DAILY-TICK`

<!--HEAD id="SEQ-DAILY-TICK" kind="seq" status="未开工" max_lines="150"
  upstream="INT-GAME-DAY INT-HUNGER-RATE INT-SPOILAGE-MODEL"
  req_src="需/20-SYSTEM/22-food.md"
  provides="SEQ-*" consumes="MOD-WRL MOD-FOOD MOD-BLD"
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
