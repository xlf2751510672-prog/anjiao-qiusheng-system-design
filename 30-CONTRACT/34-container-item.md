# 契约组：容器·堆叠·稀有度·耐久契约组

<!--HEAD id="CG-ITEM" kind="contract" status="未开工" max_lines="200"
  upstream="INT-STACK INT-SLOT INT-INVENTORY INT-SPOILAGE-MODEL INT-RARITY-LADDER INT-QUALITY-TIER INT-DURA-MODEL INT-SC-TRAILEFFECT INT-PROJECTILE"
  req_src="需/40-INTERFACE.md 第四节"
  provides="API-ITEM-*" consumes="MOD-ITEM MOD-FOOD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY"
  blocks="OPEN-0133 OPEN-0066"
-->

> 本文件的定义体是 `API-*` / `EVT-*` 的**唯一落点**；模块卡只列 ID 与一句话，正文不得两处并存（L1 层内版）。

## 1. 上游接口 → 本组契约映射
| 上游 | 需求层状态 | 本组节点 | 实现归属 |
|---|---|---|---|
| 待填 | 照抄需求层 | | `MOD-*` |

## 2. 定义体模板（逐条复制填写，不可省列）
```
### API-XXX-0NN  `<函数名>`  [状态]
- 上游：↑ `INT-*` / `REQ-*`
- 签名：（形参类型/返回值类型，只写类型，不写数值）
- 前置条件：调用方必须保证什么
- 后置条件：调用后可断言什么（必须可测）
- 幂等 / 副作用：
- 失败语义：（不可恢复时谁负责）
- 调用方清单：（谁在用；改动前按此逐个复查 = L8 影响回执）
- ⛔ 缺口：（需求层未定处显式列出，含 OPEN 号；无则写 -）
```

## 3. 本组事件（EVT-*）
| EVT-* | 载荷（`TYP-*`/`RUN-*`，禁止塞裸数值） | 发布方 | 订阅方 |
|---|---|---|---|
| 待填 | | | |

## 9. 不许出现的写法
- 复述需求层数值（应写 `↑ INT-*`）；给需求层未定项拍值（L3）；跨组引用具体实现类名（应引用 `MOD-*`）。
