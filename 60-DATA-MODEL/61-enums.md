# 数据模型：枚举全集：伤害类型/体型/驱动/稀有度/设施档/施法类型

<!--HEAD id="TYP-*" kind="model" status="未开工" max_lines="300"
  upstream="INT-DAMAGE-TYPE INT-BODY-SIZE INT-DRIVE INT-RARITY-LADDER INT-TIER INT-HALF-CASTER INT-HUNGER"
  req_src="需/40-INTERFACE.md"
  provides="TYP-* RUN-*" consumes="MOD-SAV"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY"
  blocks="-"
-->

> 本目录是第三层（代码）与第四层（持久化）的**唯一交接面**。字段命名在此定，代码与存档都不得自造字段。

## 1. 清单
| 节点 | 类型 | 定义位置 | 持久化 | 上游 |
|---|---|---|---|---|
| 待填 | 枚举/结构体/表映射 | 本文件第 2 节 | Y/N | `INT-*` |

## 2. 字段模板（逐条复制）
```
### TYP-XXX / RUN-XXX  `<UE 类型名>`  [状态]
| 字段 | UE 类型 | 单位/取值域 | 谁写 | 谁读 | 持久化 | 上游 |
|---|---|---|---|---|---|---|
```
- 取值域来自需求层枚举时，**只写 `↑ INT-*`**，不重列取值（L1）。

## 3. 与需求层 `30-DATA` 的列映射
- 待填（对照 `需/30-DATA/30-SCHEMA.md` 六类表逐列给 RowStruct 字段）。

## 4. 持久化标记（第四层输入）
- 待填：`RUN-*` → 存档字段 + 版本号 + 迁移规则（`INV-07`）。
