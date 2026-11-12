# 状态机：装备本体耐久状态机 ｜ `SM-EQUIP-DURA`

<!--HEAD id="SM-EQUIP-DURA" kind="state" status="契约已定" max_lines="150"
  upstream="INT-DURA-MODEL INT-QUALITY-TIER INT-DAMAGE-TYPE INV-02 INV-07"
  req_src="需/20-SYSTEM/24-equip-item.md 第 3 节 第 5.4 节 需/40-INTERFACE.md 第四节"
  provides="SM-EQUIP-DURA" consumes="MOD-ITEM MOD-CHT MOD-WRL MOD-BLD"
  load_with="00-ENTRY 02-CONTRACT-REGISTRY 30-CONTRACT/34-container-item.md 40-STATE/44-facility-equip-dura.md 60-DATA-MODEL/61-enums.md 60-DATA-MODEL/66-structs-container.md 95-DECISION/51-ADR/ADR-S-0011-item-container-durability.md"
  blocks="-"
-->

> 状态：`[契约已定]`（2026-11-10 · B5）。
> **本机自本批起独立成文**：装备本体耐久（百分比轴）与设施侧（L2 耗材税 + L3 状态衰减）**不共用 HP、不共用公式、不共用状态机**（↑ `需/24-equip-item 第 3.5 节`、↑ `ADR-0006`、`OPEN-0096` ✅）。`SM-FACILITY-STATE` 仍在 `40-STATE/44-facility-equip-dura.md`（保持 `[未开工]` 等 B8）——节点 ID 不变，本次是**定义位置迁移**，不是改派。
> **派生档位机**（`ADR-S-0011` D-4，手法同 `ADR-S-0009` D-2）：态 = `API-ITEM-012` 用 `当前耐久 ÷ 耐久上限` 查 `DURA-BAND-*` 行算出的标签，**不落盘**；"迁移"的唯一意义是**沿** = `EVT-ITEM-001` 的发布点。
> 表内**不写任何数字**（L1）：四个档边界与全部损耗量一律以 `DURA-BAND-*`／`WEAR-*` 行 ID 表达，语义 ↑ `需/24-equip-item 第 3.2 节`／第 3.3 节。
> 态名在 `61-enums` 第 2.5 节的 `TYP-DURA-BAND` 定死。**本机是逐件的**：每一件有耐久轴的物品各自一台，态与沿都带 `InstanceId`。

## 1. 状态集与初态

| SM | 态数 | 态集（`TYP-DURA-BAND` 成员） | 初态（新获得一件） | 初态依据 |
|---|---|---|---|---|
| `SM-EQUIP-DURA` | 5 | `GOOD` / `WORN` / `DAMAGED` / `FAILING` / `BROKEN` | `GOOD` | ↑ `需/24-equip-item 第 3.3 节`（新件满耐久）；初态**同样由查表得出**，不写死 |

- **完备且互斥**：五态覆盖 `[0, 上限]` 整个值域，任一时刻恰属一态；边界的区间开闭写在 `DURA-BAND-*` 行里，**不在本文件复述**。
- **无 `UNKNOWN`**：查表缺行 = 配置未就绪 → `SEQ-BOOT` 断言失败并报号，**不得**默认 `GOOD`。
- **无耐久轴的类别不进本机**：消耗品／弹药／戒指护符／颈槽披风腰带（↑ 第 3.1 节）⇒ `API-ITEM-012` 返回"无耐久轴"标记，本机对它们**不建态**。
- **第二条轴不在本机**：「工具兼武器」的次数轴是 ↑ 第 3.5 节要求"两套数值各自独立显示"的另一条量，✅已解除〔`ADR-0028`〕`OPEN-0230`（规则与 N 值无定义体）⇒ 本批只留 `ToolUseCount` 字段，**本机不为它增设态**。

## 2. 迁移表

**通用列口径**：`触发` 只允许两类源——`API-ITEM-011 ApplyWear`（**全工程唯一耐久 writer**，`GWT-ITEM-02`）、维修执行成功后回写 `RepairCount`（报价归 `API-ITEM-014`，执行归 B8）。`守卫` 必须是**可判定谓词**：写成"读数落入某行"或"某原因行存在"，禁止"看起来快坏了"这类不可判定条件（L3）。

| 现态 | 触发 | 守卫 | 动作 | 次态 | 上游 |
|---|---|---|---|---|---|
| 任一态（非 `BROKEN`） | `API-ITEM-011`（战斗侧六条原因） | `WEAR-<Cause>` 行存在；`TYPED_HIT` 另按 `(材质档, DamageType)` 查抗性倍率行 | 扣当前值并钳在 `[0, 上限]`；**上限现算、不落盘** | 按新读数重查档 → 跨档发 `EVT-ITEM-001` | ↑ `需/24-equip-item 第 3.2 节`／第 3.2.1 节 |
| 任一态（非 `BROKEN`） | `API-ITEM-011`（`FALL`，由 `MOD-WRL` 报） | `WEAR-FALL` 行存在 | 同上 | 同上 | ↑ 第 3.2 节 |
| 任一态（非 `BROKEN`） | `JOB-EXPIRY-TICK` 回调 → `API-ITEM-011`（三条时间型原因） | 该实例在 `RUN-SPOILAGE` 有到期绑定 **且** 环境成立判定已由 `MOD-ECO`／`MOD-WRL` 给出（**本机不判环境**） | 同上 | 同上 | ↑ 第 3.2 节 · `ADR-S-0011` D-5 · ✅已解除〔`ADR-0028`〕`OPEN-0229` |
| `FAILING` | `API-ITEM-011`（任一原因） | `WEAR-MULT-FAILING` 行为真（**濒毁档损耗加倍由 writer 内部读表，不由调用方传**） | 加倍后扣值 | 同上 | ↑ 第 3.2 节 |
| 任一态 | `API-ITEM-011` | 扣后读数 == 0 | **只发沿**；该件停止注入贡献项（`API-ITEM-013` 返回空集）、停止可攻击判定，但**实例不删、仍占重量** | `BROKEN` | ↑ 第 3.3 节「损毁不等于消失」· `ADR-S-0011` D-4 |
| `BROKEN` 及以下各档 | 维修执行成功（B8）→ `RepairCount` 进位 | `REPAIR-*` 行存在且 `API-ITEM-014` 的报价已被 B8 落实 | 当前值恢复至上限；上限因 `RepairCount` 进位而**永久下调**（衰减档查表得出，实例上不存上限） | 按新读数重查档（通常回 `GOOD`） | ↑ 第 3.4.1 节 `[已定]` |
| `BROKEN` | `API-ITEM-002`（丢弃） | 玩家动作 | 移除实例（**与损毁完全不同的第二条路径**，两者优先级不得混用） | 本机对该实例终止 | ↑ 第 5.4 节 |
| 任一态 | `API-ITEM-015`（保养四动作） | `MAINT-*` 行存在 | 写 `MaintNextDueSimSeconds` 并投到期绑定；**不改耐久上限**（上限衰减只由维修次数触发） | 本态不变 | ↑ 第 3.4.2 节 |
| 任一态 | `API-ITEM-011`（`TOOL_USE`） | ⛔ `TOOL-WEAR-*` 行**留空**（规则与 N 值无定义体） | **本行不准入实装**：缺行即 `SEQ-BOOT` 断言并报出 `OPEN-0230`，**不猜 N**；百分比轴不受影响 | —（`[设计中]`） | ✅已解除〔`ADR-0028`〕`OPEN-0230` |

## 3. 禁区（不允许的迁移及理由）

1. **禁止第二个耐久写入口**：`CurrentDura`／`ToolUseCount` 的赋值点必须只有 `API-ITEM-011`（`GWT-ITEM-02`，与 `INV-02` 的"唯一管线"同型手法）；`MOD-UI`、B8 维修执行侧都**只能**回写 `RepairCount`。
2. **禁止把态或上限写进存储**：`RUN-ITEM-INSTANCE` 出现 `Band`／`MaxDura` 字段即违 `ADR-S-0011` D-4／D-7（`GWT-ITEM-03`）；实例上只有 `CurrentDura` 与 `RepairCount` 两个耐久相关量。
3. **禁止逐级爬行**：一次重击可跨多档 ⇒ 沿检测 = **首末档比较**，中间档不发事件（同 `40-STATE/41` 禁区②）。
4. **禁止与设施侧共用**：本机不读也不写 `SM-FACILITY-STATE`（`40-STATE/44`，B8）；两套不共用 HP、公式、状态机（↑ 第 3.5 节、↑ `ADR-0006`）。共用即把"被砸毁的墙"和"砍钝的剑"塞进同一条结算。
5. **禁止本机判环境**：锈蚀（涉水／雨中）、冻裂（极寒且 CW 不足）的**成立条件**归 `MOD-ECO`／`MOD-WRL`；✅已解除〔`ADR-0028`〕`OPEN-0229` 使"极寒且 CW 不足"首版无法判定 ⇒ 该原因的绑定可投、**判定不实现**，缺行即断言报号。
6. **禁止在本机求伤害／AC 的合算**：档的效果（武器伤害减、护甲 AC 减、盾加值减半）一律以**贡献项缺席或降额**表达，合算走 `API-CHT-003`（`ADR-S-0011` D-4／D-6）。
7. **禁止给次数轴猜值**：✅已解除〔`ADR-0028`〕`OPEN-0230`——`TOOL_USE` 这条迁移在本表**留位不留值**（第 2 节末行），缺 `TOOL-WEAR-*` 行即断言报号，**不准入实装**。
8. **禁止把 `BROKEN` 实现为删除实例**：↑ 第 3.3 节明写"物品不消失、仍可维修"；删除只能由 `API-ITEM-002`（丢弃／消耗）触发。
9. **禁止用帧或实时秒驱动任何迁移**：只有第 2 节的两类源能触发；时间型损耗一律经统一到期队列（`ARC-TICK` D-4，本模块零 `JOB-*`）。

## 4. 存档面

- 本机**零持久化字段**（态、上限、档效果都不落盘）。读档后首次查 `API-ITEM-012` 即得正确档——这是 D-4 换来的"读档即自洽"，也是"改公式不迁存档"的直接收益。
- 支撑本机迁移的存储全在 `60-DATA-MODEL/66-structs-container.md`：`RUN-ITEM-INSTANCE`（`CurrentDura`、`RepairCount`、`ToolUseCount`、两个到期时刻）、`RUN-SPOILAGE`（时间型损耗的到期绑定）；队列项本身在 `62-structs.md` 的 `RUN-EXPIRY-QUEUE`。
- 到期时刻是**绝对模拟秒**（↑ `INT-SAVE`、`INV-07`）：读档后按 `SimSeconds` 自然补算，**不需要**"重算剩余"字段，也不产生迁移规则。
- ⛔ 未定：四个档边界与全部损耗量的值（`DURA-BAND-*`／`WEAR-*` 行留空即断言）；次数轴的规则与 N（`OPEN-0230`）；环境成立判定（`OPEN-0229`）；装备逐件抗性档位值（`OPEN-0226`，归 B8）。
