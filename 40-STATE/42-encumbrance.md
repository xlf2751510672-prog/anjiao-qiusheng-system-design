# 状态机：负重与超载状态机 ｜ `SM-ENCUMBRANCE`

<!--HEAD id="SM-ENCUMBRANCE" kind="state" status="契约已定" max_lines="150"
  upstream="INT-WEIGHT-CAP INT-SLOT INT-ATTR-MOD FORM-STACK-01 INV-07"
  req_src="需/20-SYSTEM/24-equip-item.md 第 1.5 节 需/10-CORE/12-character.md 第 3.1 节"
  provides="SM-ENCUMBRANCE" consumes="MOD-ITEM MOD-CHR MOD-CHT"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/34-container-item.md 30-CONTRACT/32-attributes.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/66-structs-container.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md"
  blocks="OPEN-0133"
-->

> 状态：`[契约已定]`（2026-11-10 · B5）。
> **本机是"派生档位机"，不是存储机**（`ADR-S-0011` D-1，手法同 `ADR-S-0009` D-2）：态 = `API-ITEM-005` 查 `DT_ItemCfg` 的 `ENC-BAND-*` 行算出的标签，**任何态都不落盘**；"迁移"的唯一意义是**沿**——它是 `EVT-ITEM-002` 的发布点，也是超重惩罚的换档时刻。
> **占用侧归本机、上限侧在 `API-CHR-005`（B3 已交）**，两侧不得各算一遍（判据 `GWT-ITEM-01`）。
> 表内**不写任何数字**（L1）：两个档边界一律以 `ENC-BAND-*` 行 ID 表达，语义 ↑ `需/24-equip-item 第 1.5 节`；实装时数值只在 `DT_ItemCfg` 出现一处。
> 态名在 `60-DATA-MODEL/61-enums.md` 第 2.5 节的 `TYP-ENCUMBRANCE-BAND` 定死，本文件只定迁移与守卫；改态名 = 同时改两处，属违 L1 层内版。

## 1. 状态集与初态

| SM | 态数 | 态集（`TYP-ENCUMBRANCE-BAND` 成员） | 初态（新游戏） | 初态依据 |
|---|---|---|---|---|
| `SM-ENCUMBRANCE` | 3 | `NORMAL` / `OVERLOADED` / `IMMOBILE` | `NORMAL` | ↑ `需/24-equip-item 第 1.5 节`（起始装束总重远低于上限）；初态**同样由查表得出**，不写死 |

- **完备且互斥**：三态覆盖整个负重值域，任一时刻恰属一态；两个边界的区间开闭写在 `ENC-BAND-*` 行里（由 `Kind`／`Lower`／`Upper` 列表达），**不在本文件复述**。
- **无 `UNKNOWN`**：查表缺行 = 配置未就绪 → `SEQ-BOOT` 断言失败并报号（同 `GWT-ATTR-08` 手法），**不得**默认 `NORMAL`。
- **无中间档**：需求层只给两个边界（超重、绝对上限）⇒ 玩测想加档须先回需求层补阈值口径（L3／R6），本文件不预留成员。

## 2. 迁移表

**通用列口径**：`触发` 只允许三类源——`API-ITEM-001`~`003`（容器进出）、`API-ITEM-007`/`008`（穿脱）、`API-CHR-005` 的**上限变化**（属性修改器经 `API-CHR-004` 增删 ⇒ 同一负重也可能换档）。`守卫` 必须是**可判定谓词**，写成"读数落入某行"，禁止"玩家觉得沉"这类不可判定条件（L3）。

| 现态 | 触发 | 守卫 | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 任一态 | `API-ITEM-001`~`003` | `API-ITEM-005` 重算后的 `CarriedKg` 落入另一 `ENC-BAND-*` 行 | **只发沿**（`EVT-ITEM-002`）；惩罚由订阅方各自应用 | 按新行重查档 | ↑ `INT-WEIGHT-CAP` |
| 任一态 | `API-ITEM-007`/`008` | 同上（穿戴件同样计重，↑ 第 1.5 节"背包 + 穿戴 + 腰带挂载"） | 同上 | 同上 | ↑ `INT-WEIGHT-CAP` |
| 任一态 | `API-CHR-005` 的上限变化 | 上限下调而负重未变 ⇒ 读数可能上跨档 | 同上；**当前负重不自动截断**（丢弃是玩家动作；✅已解除〔`ADR-0028`〕`OPEN-0227` 的处置口径对负重量同样适用） | 同上 | ↑ `INT-WEIGHT-CAP` · ✅已解除〔`ADR-0028`〕`OPEN-0227` |
| `NORMAL` | 任一写入口 | 读数落入 `ENC-BAND-OVERLOADED` 行 | 向移速池投一条**比率型**贡献项（`SourceId` = 该行 ID）＋置"超重扣体力"标记位供 `JOB-PRESSURE-TICK` 读（扣减经 `API-CHR-009`） | `OVERLOADED` | ↑ `需/24-equip-item 第 1.5 节` · `FORM-STACK-01` |
| `OVERLOADED` | 任一写入口 | 读数落入 `ENC-BAND-IMMOBILE` 行 | **追加**一条千分比为 0 的比率贡献项（比率连乘自然得零 ⇒ "不能移动"**不是**第二套输入闸门） | `IMMOBILE` | ↑ 同节（绝对上限）· `ADR-S-0011` D-1 |
| `OVERLOADED` / `IMMOBILE` | 任一写入口 | 读数回落至较低档行 | 按 `SourceId` 撤销本档贡献项 ＋ 清标记位 | 回落到查得的档 | ↑ `FORM-STACK-01` |

## 3. 禁区（不允许的迁移及理由）

1. **禁止把态或合计写进存储**：`RUN-ITEM-*`／`RUN-INVENTORY`／`RUN-EQUIPPED` 出现 `Band`／`State`／`CarriedKg`／`WeightTotal` 字段即违 `ADR-S-0011` D-7（`GWT-ITEM-03` 的 grep 项）。
2. **禁止逐级爬行**：一次入包可使负重跨两档（拾起一件超重物）。沿检测的定义是**首末档比较**（`前档 != 现档` → 发一条 `EVT-ITEM-002`），中间档不发事件（同 `40-STATE/41` 禁区②）。
3. **禁止在本机复算上限**：负重上限式（力量 × 系数 + 腰带扩容 + 背包扩容 + 增益）的**唯一出口是 `API-CHR-005`**；本文件与 `MOD-ITEM` 出现该式的任何片段即违例（`GWT-ITEM-01`）。
4. **禁止为"不能移动"新开输入闸门**：它只是移速比率池里千分比为 0 的一条贡献项，合算仍走 `API-CHT-003`；**应用点归 B10**，本机不碰移动组件。
5. **禁止本机扣体力**：超重周期扣体力的**节拍归 `JOB-PRESSURE-TICK`（B3）**、扣减归 `API-CHR-009`；本机只出"是否处档"的标记位（`ADR-S-0011` D-1，本模块零 `JOB-*`）。
6. **禁止用帧或实时秒驱动任何迁移**：只有第 2 节列的三类源能触发（同 `ADR-S-0009` D-1 备选 A 的否决理由）。
7. **禁止引入体积轨守卫**：⛔`OPEN-0133` 未裁 ⇒ 首版守卫只看重量一轨、容器容积**零字段**；关闭后守卫改为"两轨任一超限"，**态成员与惩罚数值都不另开一套**（`ADR-S-0011` 复判触发 1）。

## 4. 存档面

- 本机**零持久化字段**（态与合计都不落盘）。读档后首次查 `API-ITEM-005` 得到的档即为正确档——这是 D-1 换来的"读档即自洽"。
- 支撑本机迁移的存储全在 `60-DATA-MODEL/66-structs-container.md`：`RUN-ITEM-INSTANCE`（逐件重量来自内容行，实例只存身份与件数）、`RUN-INVENTORY`（哪些件在哪个容器）、`RUN-EQUIPPED`（穿戴件同样计重）。
- 上限侧的存储面在 `62-structs.md` 的 `RUN-CHR-ATTRIBUTES`（力量基础值与修改器集合），**本机不复制任何一份**（`INV-07`：派生量越少落盘，改公式时的迁移面越小）。
- ⛔ 未定：两个档边界的值（`ENC-BAND-*` 行留空即断言）；体积轨（`OPEN-0133`）；上限下调时当前负重是否强制丢弃（`OPEN-0227`，本层固定"断言 + 报号、不自动截断"）。
