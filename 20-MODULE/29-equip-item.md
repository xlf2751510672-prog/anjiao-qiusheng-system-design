# 模块卡：背包/容器/装备/耐久权威 ｜ `MOD-ITEM`

<!--HEAD id="MOD-ITEM" kind="module" status="未开工" max_lines="300"
  upstream="INT-STACK INT-SLOT INT-INVENTORY INT-RARITY-LADDER INT-WEIGHT-CAP INT-DURA-MODEL INT-QUALITY-TIER INT-PROJECTILE"
  req_src="需/20-SYSTEM/24-equip-item.md"
  provides="API-ITEM-* EVT-ITEM-*" consumes="EVT-*"
  load_with="00-ENTRY 01-MODULE-MAP 02-CONTRACT-REGISTRY 30-CONTRACT/34-container-item.md"
  blocks="OPEN-0133 OPEN-0139 OPEN-0066"
-->

> 一句话身份见上。本文件**可以单独喂给 AI**：`load_with` 列出的就是它需要的其余文件（L5/第三章施工包）。

## 1. 职责与禁止清单
- **负责**：待填（三到六条，每条挂一个上游 `INT-*`）。
- **明确不负责**：待填。此处写"禁止在本模块定义"的字段，防第二事实源（L1）。

## 2. 对外 API 契约清单
| API-* / EVT-* | 一句话职责 | 上游 | 正文位置 |
|---|---|---|---|
| 待填 | | | `30-CONTRACT/` 对应组 |

## 3. 消费的 EVT-* / 上游依赖
- 待填。只写 ID 与调用条件，不写对方模块的内部实现。

## 4. 内部组成（Subsystem / Service / Component）
- 待填。类型名一律来自 `60-DATA-MODEL/61-enums.md` `62-structs.md`，本处只引用 `TYP-*` / `RUN-*`。

## 5. 持有的运行时状态
| RUN-* | 谁写 | 谁读 | 是否持久化（→ 第四层） |
|---|---|---|---|
| 待填 | | | |

## 6. 调度（JOB-*）
| JOB-* | 触发 | 频率档 | 帧预算 `[技术值]` |
|---|---|---|---|
| 待填 | | 事件 / 1Hz / 10Hz / 每游戏日 | 频率与预算是本层自有技术值，须挂 `ADR-S-*`（L1 例外档） |

## 7. 接缝与状态机 / 时序落点
- 待填：指向 `40-STATE/*`、`50-SEQ/*` 的节点 ID。

## 8. 缺口登记（需求层未 `[已定]` 处，本层只留接缝）
| 需求层缺口 | OPEN | 本层占位写法 |
|---|---|---|
| 待填 | 见 HEAD `blocks` | ⛔ 接缝 + `⛔OPEN-xxxx`，**不得自创实现值**（L3） |

## 9. 可运行验收
- 待填 Given/When/Then（对齐需求层 R11）。写不出验收 → 不许转 `[契约已定]`。
