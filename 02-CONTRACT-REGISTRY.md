<!--HEAD id="DOC-CONTRACT-REGISTRY" kind="map" status="框架已定" max_lines="200"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-AC INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-ACTION-SPEED INT-STAND-STILL INT-SLOT INT-STACK INT-INVENTORY INT-SPOILAGE-MODEL INT-RARITY-LADDER INT-QUALITY-TIER INT-PRICE INT-FACTION-DIPLOMACY INT-SPELL-SLOT INT-BUFF-SLOT INT-DURA-MODEL INT-SC-TRAILEFFECT INT-TIER INT-BODY-SIZE INT-SAVE INT-PROFICIENCY INT-SPELL-DC INT-DAMAGE-TYPE INT-CONCENTRATION INT-SPELL-COOLDOWN INT-RING-TIER INT-HALF-CASTER INT-LEVEL-CAP INT-PROJECTILE INT-DRIVE INT-CRAFT-MULT INT-HUNGER-RATE INT-PRICE-BUY INT-PRICE-SELL INT-HOSTILITY INT-GATHER-METHOD INT-CARCASS-SPOIL INT-BLACK-MARKET INT-DEMAND-DRIFT INT-RESTAURANT-PREMIUM INT-SANITY-POOL"
  req_src="需/40-INTERFACE.md"
  provides="API-* EVT-* SM-* SEQ-* TYP-* RUN-* JOB-*" consumes="INT-*"
  load_with="00-ENTRY 01-MODULE-MAP" blocks="OPEN-0008 OPEN-0024 OPEN-0179 OPEN-0221 OPEN-0222 OPEN-0223 OPEN-0224 OPEN-0225 OPEN-0226 OPEN-0227 OPEN-0228 OPEN-0229 OPEN-0230 OPEN-0231 OPEN-0232 OPEN-0233"
-->

# 02-CONTRACT-REGISTRY · 本层契约注册表

> **本表是"需求层接口 → 本层技术契约"的唯一映射**。用法与需求层 `40-INTERFACE` 同构：先看本表有没有，没有再立，立了才准在别处引用。
> **列义**：`上游 INT-*` 的状态**照抄需求层**（那是它的事实，不是本层的）；`落点` = 契约正文所在文件；`API 段` = 预留号段（号段内的具体 ID 由该文件分配，**号段本身即唯一预留，永不改派**）；`⛔` = 需求层未 `[已定]`，本层只能写接缝（L3）。

## 一、按契约组分表

### `30-CONTRACT/31-time-space.md` — 归属 `MOD-WRL` ｜ API-WRL-001~099 ｜ EVT-WRL-001~099 ｜ `status=[契约已定]`（B2）

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-GAME-DAY` | `[已定]` | `API-WRL-001`（模拟秒）`002`（日序）`003`（日内时刻）`004`（相位查询）`005`（季，⛔）`006`（相位窗口）`007`（绝对截止时刻）`008`（快进）+ `EVT-WRL-001` 跨日 `002` 拂晓 `003` 黄昏 `004` 换季 ⛔ | 全库时钟唯一来源；调度见 `ARC-TICK` 第 3 节四件套 |
| `INT-UNIT-SCALE` | `[已定]` | `API-WRL-012` `GetUnitScale()` + `FAnjiaoUnitScale`（`62-structs`） | 换算系数唯一出口，禁止各处自写 |
| `INT-FOOTPRINT` | `[已定]` | `API-WRL-011` 格键（`FAnjiaoCellKey`）+ **占地校验归 `API-BLD-*`（B8）** | 本模块只给"哪一格"与基准，不给占位判定（`ARC-OWNERSHIP` D-4） |
| `INT-ZONE-DIFFICULTY` | `[已定]` | `API-WRL-009` + `TYP-REGION-DIFFICULTY`（`61-enums`，只列成员名） | 下游 ECO/DUN/CLS |
| ⛔ **无上游接口：区块边长**（需求层未按 R6 立项，本层不得自立编号） | 需求层未立项 | `API-WRL-010` + `FAnjiaoChunkKey` + `CAL-SPACE-CHUNK` 行 | `OPEN-0221`；表空则启动断言失败（GWT-TS-07），**不准入实装** |
| ⛔ **无 `INT-*`：一季多少游戏日** | 需求层未定义 | `API-WRL-005` + `EVT-WRL-004` + `CAL-SEASON-*` 行 | `OPEN-0222`；同上 |

### `30-CONTRACT/32-attributes.md` — 归属 `MOD-CHR` ｜ API-CHR-001~099 ｜ EVT-CHR-001~099 ｜ `status=[契约已定]`（B3）

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-ATTR-MOD` | `[已定]` | 纯函数 `API-CHR-002` + 读写口 `API-CHR-001`/`003`/`004` | 六属性→调整值唯一实现；**不钳上界**（↑ 需求层"不设硬顶"）；004 首版无人调用，接口先行 |
| `INT-WEIGHT-CAP` | `[已定 · 派生数值待定]` | `API-CHR-005` `GetCarryCapacityKg()`（**上限侧，B3**）+ `API-ITEM-005`／`SM-ENCUMBRANCE`（**占用与惩罚档侧，B5 已交**，`30-CONTRACT/34` + `40-STATE/42`） | 首版只重量轨；`VolumeTrack` 恒 `NOT_IMPLEMENTED`。**体积轨** ⛔`OPEN-0133`（`INT-SLOT` 未立项）不实装；两侧不得各算一遍（`GWT-ITEM-01`） |
| `INT-HUNGER` / `INT-VIGOR` / `INT-SANITY` | `[已定]` | `RUN-CHR-PRESSURES`（`62-structs` 第 2.9 节）+ `SM-HUNGER` `SM-VIGOR` `SM-SANITY`（`40-STATE/41`）+ `API-CHR-006`~`009` | 三压力 = 本层三条**派生档位**状态机（态不落盘，`ADR-S-0009` D-2）；`API-CHR-007` 是全工程唯一压力闸门 |
| `INT-HUNGER-RATE` | `[已定]` | `API-CHR-DAILY`（= `SEQ-DAILY-TICK` **S4**）+ `DT_PressureCfg` 周期行 | 日代谢数值 owner 在 `需/22-food 第 3.1 节`（B5），本组只按口径应用 |
| `INT-SANITY-POOL` | ⛔`[待立项]` | `API-CHR-010`/`011` + `TYP-SANITY-CONTRIBUTION`（`62-structs` 第 2.9 节） | 池结构、容器形状与入口已定；**各池贡献值与封顶数值不猜**（需求层 `OPEN-0050` `OPEN-0058` 仍 ⏳） |
| `INT-RING-TIER` | `[已定]` | 纯函数 `API-CHR-012` `GetRingTierSplit()` | 归 CHR 定义、MGC 引用；奇数归偏高阶由 ↑ 决定 |
| `INT-AC` | `[已定]` | `API-CHR-013` `GetArmorClassInputs()`（**只出来源，不求和**） | 合计与判定归 `MOD-CHT`（B4，↑ `13-combat 第 3.3.3 节`） |
| `FORM-STACK-01` | `[已定]` | `API-CHR-004` 只注入／撤销 | 叠加求值服务归 `MOD-CHT`（`30-CONTRACT/33`，B4）；本组零叠加规则 |
| ⛔ **无接口级口径：体力恢复的取整**（`需/12-character 第 3.5.2 节` 明写 `[待定]`） | 需求层 `[待定]` · 本层按 L4 新立 | `API-CHR-009` 恢复侧 + `DT_PressureCfg.RoundingMode` + `TYP-ROUNDING-MODE` | `OPEN-0223`；缺值即启动断言失败并报号（`GWT-ATTR-08`），**不准入实装、本层不择一** |

### `30-CONTRACT/33-dice-damage.md` — 归属 `MOD-CHT` ｜ API-CHT-001~099 ｜ EVT-CHT-001~099 ｜ `status=[契约已定]`（B4）

| 上游 | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-DIE-ROLL` | `[已定]`（定义体由需求层 `ADR-0017` 转正；`OPEN-0079` ✅已结） | **`API-CHT-DIE` 全库唯一随机入口** + `TYP-DICE-EXPR`/`TYP-DICE-RESULT`（`65-structs-combat` 第 2.2 节）+ `TYP-RNG-DOMAIN` | `INV-01` 的实现落点；分域流水与种子注入归 `ARC-RNG`（`10-ARCH/16`，B4 已 `[契约已定]`） |
| `INT-DAMAGE-PIPELINE` | `[已定]` | **`API-CHT-DAMAGE`** + `API-CHT-004`（抗性注入）+ `API-CHT-005`（HP 扣减） | `INV-02`；装备/法术/职业能力只以加值注入，食物与种族不给。**固定减伤一步的数值 owner 需求层未指派** ⇒ `RUN-CHT-MITIGATIONS` 首版为空集 |
| `FORM-STACK-01` | `[已定]` | `API-CHT-003` `EvaluateStacks()`（**全库唯一实现**）+ `TYP-STACK-CONTRIBUTION`/`TYP-STACK-OUTCOME` | 共享给 CHR/MGC/ITEM/FOOD/BLD；B3 的 `API-CHR-004`/`013` 等的就是它；比率走千分比定点（`ADR-S-0010` D-4） |
| `INT-AC` | `[已定]`（定义体 `需/13-combat 第 3.3.3 节`，`ADR-0020`/`OPEN-0201` ✅） | `API-CHT-001` `GetArmorClass(Inputs)` | 合计与状态合成在此一处；**来源仍由 `API-CHR-013` 出**（B3 只出来源不求和）；结果不落盘 |
| `INT-PROFICIENCY` | `[已定]` | `API-CHT-002` `ProficiencyBonusOf(Level)` | 玩家与怪物同一实现；档位数值 ↑ 需求层，本组不重抄 |
| `INT-DAMAGE-TYPE` | `[已定]` | `API-CHT-004` 的类型域 + `TYP-DAMAGE-TYPE`（13 成员，`61-enums` 第 2.4 节）+ `TYP-MITIGATION-KIND` | 抗性四档与易伤 ×2 一律 ↑ 需求层；**食物渠道不给抗性也不给易伤**（↑ `OPEN-0115` 作废口径） |
| `INT-SPELL-DC` | `[已定]` | **不在本组**：DC 纯函数归 `30-CONTRACT/36`（B11）；本组只被它作为调用方引用 | 依赖 `INT-ATTR-MOD`/`INT-PROFICIENCY` |
| `INT-ACTION-SPEED` | `[已定 · 初值待校准]` | **不在本组**：`SM-ACTION-LOCK` 与输入门控归 B10（`MOD-AGI`/`MOD-CHT` 的时序面） | 本组零动作锁定实现；初值 `[待玩测]` 不写进代码常量 |
| `INT-STAND-STILL` | `[已定 · 细则待定]` | **不在本组**：判定归 B10；本组只把"是否因此劣势"做成 `API-CHT-006` 的**输入位**（`TYP-ADVANTAGE-SOURCE.STAND_SHORT`） | ⛔`OPEN-0024` 只卡细则，不卡骰子实现 |
| ⛔ **无接口级口径：暴击与大失误如何合成**（需求层三处各写一半） | 需求层未合成 · 本层按 L4 新立 | `API-CHT-006`（**本批唯一不准入实装的契约条**；第十九批另有一条**调用路径**停在 `[设计中]`，见下表 `OPEN-0228`）+ `DT_CombatCfg` 的 `CRIT-*` 组（**空列**） | `OPEN-0224`；缺值即 `SEQ-BOOT` 断言并报号（`GWT-CHT-07`），**本层不择一口径** |
| ⛔ **无定义体：HP 上限式里的"力量加成"**（`需/15-class 第 2 节` 2 级起） | 需求层同句双名词 · 本层按 L4 新立 | `API-CHT-005` 的**上限侧** + `DT_CombatCfg` 的 `HP-TERM-STR` 组（**空列**） | `OPEN-0225`；只卡上限式，`CurrentHp`／扣减／治疗／沿事件不受影响 |
| ⛔ **接口写了这一步、内容层没给来源**：`INT-DAMAGE-PIPELINE` 第③步"固定减伤"的数值 owner | 需求层未指派 · 本层按 L4 新立（第十九批） | `API-CHT-DAMAGE` 第③步 + `API-CHT-004` 的 `FLAT_REDUCE` 档 + `DT_CombatCfg` 的 `MITIG-*` 组（**空列**） | `OPEN-0226`；减伤条目首版空集，**不编来源表**；真正等它的是 B8 装备注入 |
| ⛔ **接口只定公式与值域、没写越界处置**：上限下调时当前值是否截断 | 需求层五量同型无条文 · 本层按 L4 新立（第十九批） | `API-CHT-005` 与 `API-CHR-008` 的失败语义 + `DT_CombatCfg` 的 `TRUNC-*` 组（**空列**） | `OPEN-0227`；本层择"断言 + 报号、不静默截断"（最保守的不动作） |
| ⛔ **接口说"所有伤害"走入口，内容层那行只说"扣 HP"**：周期性状态扣血的管线归属与类型 | 需求层未表态 · 本层按 L4 新立（第十九批） | `MOD-CHR`（`API-CHR-007` 归零扣血位）→ `API-CHT-DAMAGE` 的**一条调用路径** + `TYP-DAMAGE-TYPE` 的类型实参 | `OPEN-0228`；**该路径标 `[设计中]`、不准入**；管线本体与其余调用方照常 `[契约已定]`；不加第 14 个类型成员 |

### `30-CONTRACT/34-container-item.md` — 归属 `MOD-ITEM` ｜ API-ITEM-001~099（已用 001~019）｜ EVT-ITEM-001~099（已用 001~005）｜ `status=[契约已定]`（B5）

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-WEIGHT-CAP` | `[已定 · 派生数值待定]` | `API-ITEM-005`（占用合计 + 三档读数）+ `SM-ENCUMBRANCE`（`40-STATE/42`）+ `TYP-ENCUMBRANCE-BAND` | **上限侧在 `API-CHR-005`（B3）、占用侧在本组**，两处不各算一遍（`GWT-ITEM-01`）；`IMMOBILE` = 一条千分比为 0 的比率贡献项，**不是第二套输入闸门** |
| `INT-STACK` | ⛔`[待立项 · 首版不实装]` | `API-ITEM-004` + `TYP-STACK-KEY`（三段 `(RowId, Quality, DuraState)`）+ `STACK-KEY-*` FLAG 行 | 件数堆叠实装、**体积轨零字段**（`OPEN-0133`，`TYP-VOLUME-TRACK ≡ NOT_IMPLEMENTED`）；品质是否合并堆叠 ⛔`OPEN-0066` 关闭后**只改 FLAG 行** |
| `INT-SLOT` | ⛔`[待立项 · 首版不实装]` | `API-ITEM-006`/`007`/`008` + `TYP-SLOT`（13 成员）+ `RUN-EQUIPPED` + `RUN-ITEM-PRESET` + `SWAP-*` 行 | 本组只答"能不能进这个槽 + 进了给什么"，**不答"合起来是多少"**；动作锁定与输入门控归 B10；"格"字三义 ⛔`OPEN-0010` 的消歧见 `91-GLOSSARY` |
| `INT-INVENTORY` | ⛔`[待立项 · 首版不实装]` | `API-ITEM-001`/`002`/`003` + `RUN-INVENTORY` + `RUN-ITEM-INSTANCE`（实例号 `int64`、World 级发号、**发号器落盘**） | 逐件身份**需求层已定**（↑ `需/11-world 第 6.2.1 节`），工程形状由 `ADR-S-0011` D-7 自决，并接管 `65-structs-combat` 第 2.6 节原留给 B10/B13 的指针 |
| `INT-SPOILAGE-MODEL` | `[已定]` | `API-ITEM-018`（绑定／解绑）+ `RUN-SPOILAGE` + `EVT-ITEM-004`；~~`JOB-SPOILAGE-TICK`~~ → **`JOB-EXPIRY-TICK` 的 `EXP-SPOILAGE` 类别**（留痕，号不改派） | 档位/宿主以 `ARC-TICK` 3.1 为准；**ITEM 持数据、FOOD 结算（食材三层，定义体自 B8 起在 `30-CONTRACT/39`）、ECO 结算（尸体四阶段，B9）、BLD 给仓储减缓倍率（`30-CONTRACT/36` 的 `API-BLD-*`）**；本批零新 `JOB-*`（`GWT-ITEM-04`） |
| `INT-DURA-MODEL`(装备层) | `[已定 · 设施两层]` | **`API-ITEM-011` = 全工程唯一耐久 writer** + `API-ITEM-012`/`014`/`015` + `SM-EQUIP-DURA`（`40-STATE/47`）+ `TYP-DURA-BAND`（5 档）+ `TYP-WEAR-CAUSE`（11 成员）+ `WEAR-*`/`DURA-BAND-*`/`REPAIR-*`/`MAINT-*` 行 | 设施层归 BLD（`SM-FACILITY-STATE` 留在 `40-STATE/44`，`[未开工]` 等 B8），**两套不共用 HP／公式／状态机**（↑ `ADR-0006`、`OPEN-0096` ✅）；`BROKEN` ≠ 删实例；伤害类型**复用 `TYP-DAMAGE-TYPE`**（B4 十三成员），不建第二套 |
| `INT-QUALITY-TIER` | ⛔`[待定]` | `TYP-QUALITY`（4 档，**落盘**）+ `API-ITEM-001` 的入参 | 品质系数走表；是否合并堆叠 ⛔`OPEN-0066`（`[待实装期]`） |
| `INT-RARITY-LADDER` | `[已定]` | `TYP-RARITY`（5 档，**行标签、不落盘**）+ 倍率查表 | 值在 `需/36a`/`36b`，本层不重抄（L1） |
| `INT-SC-TRAILEFFECT`(数值) | `[已定 · 数值口径待定]` | `API-ITEM-009`（合计读数）+ `SC-*` 行 | 结算归 ECO（`API-ECO-TRAIL`，B9）；口径 `OPEN-0175` **✅已决**（2026-11-08 取生态口径：鞣制后 SC 归 0、遮蔽 −1／1 游戏日）⇒ **本行原 ⛔ 属状态漂移，B5 撤除** |
| `INT-PROJECTILE` | `[已定 · 上限初值]` | `API-ITEM-017`（消耗判定唯一入口）+ `EVT-ITEM-005` + `PROJ-CAP-*` 行 | 叠加上限 `[初值]` ⛔`OPEN-0026` 走表（**B8 复核收窄**：回收率不在本号）；**回收产出结算归 B8 `API-BLD-017`**（回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`，行值 ⛔`OPEN-0008`），本批只给"消耗一次判定 + 库存读数" |
| `FORM-STACK-01` / `INT-AC` / `INT-ATTR-MOD` | `[已定]` | `API-ITEM-013`（**单件**贡献项产出）→ 合算全部外包 `API-CHT-003`；AC 来源经 `API-CHR-013`、属性经 `API-CHR-004`、抗性经 `API-CHT-004`（`EQUIP` 渠道）、治疗经 `API-CHT-005` | 本组**零叠加规则**（`GWT-ITEM-05`）；损毁件 → 贡献项空集、来源项**缺席**（与"值为 0"区分） |
| ⛔ **无接口条目：五类消耗品与保养**（内容层已定，非接口级，无需立项） | ↑ `需/24-equip-item 第 3.4.2 节` + `第 7.1 节` | `API-ITEM-016`（使用判定）+ `API-ITEM-015`（保养）+ `TYP-CONSUMABLE-KIND`（5）+ `TYP-MAINT-ACTION` + `MAINT-*` 行 | **增益一律以贡献项交出，本模块不持增益位**（`RUN-BUFF-SLOTS` 归 B11）；保养改到期时刻、**不改耐久上限** |
| ⛔ **CW／WP 无接口条目、无结算 owner**（跨四稿共享字段） | 需求层真缺 · 本层按 L4 新立（第二十批） | `API-ITEM-010`（**只读合计，首版无合法消费方**）+ `DT_ItemCfg` 的 `CW-*`／`WP-*` 组（**空列**） | `OPEN-0229`；失温档判定与后果**不实现**，缺行即 `SEQ-BOOT` 断言（`GWT-ITEM-07`）。↑ `需/24-equip-item 第 2.6 节` 明写 CW **首版全量实装**且为验收口径第一条 ⇒ **owner 已指派 = B9 `MOD-ECO`**（用户 2026-11-11），结算侧交付件见 `04-BACKLOG` 第二章 B9 行第③件 |
| ⛔ **「工具兼武器」次数轴无定义体、N 无值无 owner**（两稿互指） | 需求层真缺 · 本层按 L4 新立（第二十批） | `RUN-ITEM-INSTANCE.ToolUseCount`（**字段照落盘**）+ `API-ITEM-011` 的 **`TOOL_USE` 一条原因路径 = `[设计中]`** + `TOOL-WEAR-*` 组（**空列**） | `OPEN-0230`；不猜 N、不猜磨料作用哪条轴；百分比轴与其余十条原因**不受影响** |
| ⛔ **装备逐件抗性档位值**（`OPEN-0226` 的下游面） | 需求层未指派（B4 第十九批已立） | `API-CHT-004` 的 `EQUIP` 渠道**只打通不填值** + `MITIG-*` 组（**空列**） | 归 B8；渠道通即本批交付，**不编来源表** |

### `30-CONTRACT/35-economy-faction.md` — 归属 `MOD-ECON` ｜ API-ECON-001~099

| 上游 INT-* | 需求层状态 | 本层形态 | 备注 |
|---|---|---|---|
| `INT-PRICE` / `-BUY` / `-SELL` | `[已定 · 局部待定]` / `[已定]` | `API-ECON-PRICE` **唯一定价服务**（三口径同函数） | 卖价适用范围 `OPEN-0032` ⛔ |
| `INT-FACTION-DIPLOMACY` | `[已定 · 数值部分待定]` | `SM-SETTLEMENT-RELATION` + `JOB-RAID-ROLL` | 定义 WRL、执行 ECON、后果落 BLD |
| `INT-BLACK-MARKET` | ⛔`[待立项]` | 接缝 | `OPEN-0040` `OPEN-0106` |
| `INT-DEMAND-DRIFT` | ⛔`[待立项]` | 接缝 | `OPEN-0071` |
| `INT-RESTAURANT-PREMIUM` | ⛔`[待立项]` | 接缝 | `OPEN-0052` |
| ~~`INT-EXPOSURE`~~ | `[作废]` | **禁止实现**，留痕即可 | `ADR-0007`/`0012` |
| `INT-DAAILY-BALANCE` | `[已上提 INV-*]` | 归 `MOD-WRL` 校验断言 | 不单独成 API |

### `30-CONTRACT/36-magic-facility.md` — 归属 `MOD-MGC` + `MOD-BLD` ｜ API-MGC-001~099（**B11 未开工**）｜ API-BLD-001~199（已用 001~020 + `API-BLD-DAILY`／`API-BLD-DAILY-ASSESS`）｜ EVT-BLD-001~099（已用 001~004）｜ `status=[设计中]`（**分裂交付**：BLD 半边 `[契约已定]` B8，MGC 半边 `[未开工]` B11）

| 上游 INT-* | 需求层状态 | 本层形态 | 备注 |
|---|---|---|---|
| `INT-SPELL-SLOT` | `[已定 · 校准待定]` | `RUN-SPELL-SLOTS` + `API-MGC-*` 扣/还 | 建造侧资源税不占法术位 |
| `INT-SPELL-DC` | `[已定]` | 纯函数，调用方 ECO/CHT | 依赖 `INT-ATTR-MOD`/`INT-PROFICIENCY` |
| `INT-CONCENTRATION` | `[已定]` | `SM-CONCENTRATION`（同时仅一个） | 受击中断走 EVT-CHT |
| `INT-SPELL-COOLDOWN` | `[已定]` | ~~`JOB-COOLDOWN-TICK`~~ → **`JOB-EXPIRY-TICK` 的 `EXP-COOLDOWN` 类别**（留痕，号不改派） | 非全局 CD；档位/宿主以 `ARC-TICK` 3.1 为准 |
| `INT-HALF-CASTER` | `[已定]` | `TYP-CASTER-KIND` 派生规则 | CLS 表驱动 |
| `INT-BUFF-SLOT` | `[已定]` | `RUN-BUFF-SLOTS` + `FORM-STACK-01` 求值 | FOOD/MGC/BLD 共用 |
| `INT-FOOTPRINT` | `[已定]` | **`API-BLD-001 CanPlaceAt`（占地判定唯一入口，B8 写实）** | 格键**形状**来自 `API-WRL-011`，判定不在 `MOD-WRL`（`ARC-OWNERSHIP` D-4） |
| `INT-DRIVE` | `[已定]` | `TYP-DRIVE` 五类枚举 + `API-BLD-008`/`010`（B8 写实） | 设施驱动唯一取值域；驱动类是行常量、不落盘 |
| `INT-TIER` | `[已定]` | `TYP-FACILITY-TIER` + `API-BLD-002`（新建／升级同一报价口） | 无损耗层 L1（`ADR-0006`）；**升级不吃同类递增项**，`N` 现算 |
| `INT-DURA-MODEL`(设施层) | `[已定 · 两层]` | `SM-FACILITY-STATE`（**损耗层 L2 耗材税 + L3 衰减**；`40-STATE/44` 自 B5 起收为设施独占，**B8 写实**）+ **`API-BLD-014 SettleWear`（L3 唯一 writer）** | 无结构耐久（`ADR-0006`）；装备层已独立成文 → `SM-EQUIP-DURA`（`40-STATE/47`，B5），**两套不共用 HP／公式／状态机**；**损耗层 L2 零字段**（余量 = 燃料物品实例的 `Quantity`，`ADR-S-0014` D-3） |
| `INT-CRAFT-MULT`（设施侧） | `[已定]`★ | `API-BLD-011`~`013` + `RUN-FACILITY-SLOTS`（**非料理生产链**） | 料理侧归 `30-CONTRACT/39`（`RUN-CRAFT-SLOTS`，两张槽表按 writer 分家，`ADR-S-0014` D-5）；工艺档在本组只作分类标签、**不参与乘法** |
| `INT-SPOILAGE-MODEL` ③（仓储乘算） | `[已定]` | **`API-BLD-015 GetStorageSlowdown` + `RUN-FACILITY-STORAGE`** | **只出来源行 ID、不出倍率值**；⛔`OPEN-0231`（作用轴）／`OPEN-0232`（逐件倍率）⇒ 本组不写 `RUN-SPOILAGE`（writer 唯一 = `MOD-ITEM`） |
| `INT-PROJECTILE` | `[已定 · 初值待校准]` | **`API-BLD-017 SettleProjectileRecovery`（回收产出结算）** | `[契约已定]`：回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`（40% 未损箭矢），行值随内容批次落 `RECOVERY-*`（⛔`OPEN-0008`）；**叠加上限 ⛔`OPEN-0026` 不在本组**（归 `MOD-ITEM` 的 `PROJ-CAP-*`）；消耗判定唯一入口在 `API-ITEM-017`（B5）。**留痕**：本行原写"⛔`OPEN-0026` ⇒ 整条停 `[设计中]`"，B8 复核撤除（原文不删，R10 同规） |
| `INT-HUNGER` / `INT-VIGOR`（建造侧成本） | `[已定]` | `API-BLD-003`~`007`/`010`/`018`/`019` → `API-CHR-008`／`API-CHR-009` | 本组**不写任何压力值**，只报 `CauseId`；**饥饿仅落成时扣、体力按实际工时结算**（↑ `需/21-building 第 3.4 节`） |
| `INT-GAME-DAY`（设施侧） | `[已定]` | 一切工时／周期经 `API-WRL-007` 换绝对模拟秒；落成投 **`EXP-BUILD`**、周期完成投 **`EXP-PRODUCTION`** | **本组零新 `JOB-*`**；B2 在 `ARC-TICK` §3.2 预登记的「生产链进度推进 T2」由这两类别兑现、**不发新号**（`ADR-S-0014` D-3） |
| ⛔ 装备维修与保养的**执行侧** | 报价侧 `[已定]`（B5） | **`API-BLD-018`/`019`** | 报价在 `API-ITEM-014`／`API-ITEM-015`；本组只执行并回写 `RepairCount`（**只能加一**）；⛔`OPEN-0230` ⇒ 不重置 `ToolUseCount` |
| ⛔ 医疗与防疫四件的**效果侧** | 需求层无定义体（B8 的 L4 新立） | **`API-BLD-020 GetMedicalReadout`（只读产能）** | ⛔`OPEN-0233` ⇒ 效果侧一律不实现、`MEDICAL-*` 留空列；需求层「疾病系统唯一的落点」与中毒条款并存，**本层不裁决**（R12） |

### `30-CONTRACT/37-ecology-gathering.md` — 归属 `MOD-ECO` ｜ API-ECO-001~099（已用 001/003/005/008/009 + `API-ECO-GATHER`/`-TRAIL`/`-CARCASS`/`-THERMAL`/`-DAILY`）｜ EVT-ECO-001~099（已用 001~002）｜ `status=[契约已定]`（B9）

| 上游 INT-* | 需求层状态 | 本层形态 | 备注 |
|---|---|---|---|
| `INT-BODY-SIZE` | `[已定]` | `TYP-BODY-SIZE` 枚举（复用 B2）→ `CORPSE-SPAN-*` 查尸体存在时长 | 影响 AC/伤害骰；本组不建第二套体型枚举 |
| `INT-SC-TRAILEFFECT`(结算) | `[已定 · 数值口径待定]` | `API-ECO-TRAIL` 索敌结算（**结算 owner**） | 消费 `API-ITEM-009` 合计 + EVT-WRL 昼夜；口径 `OPEN-0175` ✅生态口径；掠食者筛选 ⛔`INT-HOSTILITY` |
| `INT-HOSTILITY` | ⛔`[待立项]`（`OPEN-0210` 降级） | 接缝：`TYP-HOSTILITY` **零成员**（`61` 第 2.6 节），`API-ECO-TRAIL` 读 `Hostility` `FName` 占位 | 敌意七类取值域待重列、"夜袭"随暴露度作废 ⇒ **不冻结成员**（`ADR-S-0015` 否决项 C，显式推翻 B8 回执三第 7 项展望） |
| `INT-GATHER-METHOD` | ⛔`[待立项]`（`OPEN-0210` 降级） | 接缝：`API-ECO-GATHER` 六路径用 `FName GatherPath` 占位、**不冻结路径枚举** | 刀具定义 **✅已决**（`OPEN-0041`/`0195` 第五批结，DT1/DT2/DT3 + 品质档 +1）⇒ 原"刀具定义缺"标注属状态漂移、B9 撤除；植物采集 + 尸体处理两条基础链可交 |
| `INT-CARCASS-SPOIL` | ⛔`[待立项]`（内容已并入 ① `[已定]`，`OPEN-0210` 降级） | 经 `INT-SPOILAGE-MODEL` ① 消费（`API-ECO-CARCASS`），**不消费独立条目** | 独立链待并链立项（R7 术语唯一）；① 层 `[已定]` ⇒ 尸体四阶段计时可交（与 `39` 组同口径） |

### `30-CONTRACT/38-progression-dungeon.md` — 归属 `MOD-CLS` + `MOD-DUN` ｜ API-CLS/DUN-001~099

| 上游 | 需求层状态 | 本层形态 | 备注 |
|---|---|---|---|
| `INT-LEVEL-CAP` | `[已定]` | `TYP-LEVEL` 上限约束 + XP 查表 | 12 级封顶 |
| `INT-ZONE-DIFFICULTY` → 经验曲线 | `[已定]` | `API-CLS-XP` | 数据在 `15-class 第 5.3/5.4 节` |
| `SEQ-EXTRACT` | 需求层 `26-dungeon 第 5 节` 已定 | 撤离判定权威时序 | 本层第一个 SEQ |
| ⛔ 逐层掉落概率表 | `[待系统设计]` `OPEN-0139` | **接缝**：`API-DUN-LOOT` 输入形状先定，表待需求层出 | 不得自创概率 |
| ⛔ 保险定价 | `[待系统设计]` `OPEN-0203` | 接缝 | 同上 |

### `30-CONTRACT/39-food-craft.md` — 归属 `MOD-FOOD` ｜ API-FOOD-001~099（已用 001~016 + `API-FOOD-DAILY`）｜ EVT-FOOD-001~099（已用 001~004）｜ `status=[契约已定]`（B8）

> 号段由 B8 自己声明（L10）。建组前的登记缺口行已撤（原「⛔ 未建组」2026-11-11 查出 → 同批闭合）；`63-table-mapping` 第 2.2 节的占位读方名 `API-FOOD-CRAFT` 同批换成 `API-FOOD-003`。

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-CRAFT-MULT` | `[已定]`★ | `API-FOOD-001`~`005` + `TYP-RECIPE-ROW.CraftMult`（**只作分类与过滤标签，不参与运行时乘法**） | 工艺倍率**已在 `TYP-FOOD-ROW.HungerRecover` 的生成口径里**（↑ `需/22-food 第 6.0 节`）⇒ 再乘一次即重复计（`GWT-FOOD-03`） |
| `INT-HUNGER-RATE` | `[已定]`★ | `API-FOOD-016` `GetDailyMetabolism()`（**只出四参数**）→ `API-CHR-DAILY` 应用与计账 | 结算在 `MOD-CHR`（S4）、数值 owner 在本组；本组**不计当日总量**（I-9） |
| `INT-SPOILAGE-MODEL` | `[已定]` | `API-FOOD-013` `SettleSpoilage()` + `API-FOOD-014` `GetFreshnessReadout()` + `API-FOOD-DAILY`（S2 对账补算，**同一入口**） | 数据面在 `MOD-ITEM` 的 `RUN-SPOILAGE`（B5，**本组只读不写**，`ARC-OWNERSHIP` D-5）；三层与剩余比例**全派生、本组零腐坏字段**（`ADR-S-0014` D-2）；① 尸体层归 B9、③ 仓储减缓归 `API-BLD-*` |
| `INT-CARCASS-SPOIL` | ⛔`[待立项]`（内容已并入 ① `[已定]`，`OPEN-0210` 降级） | **不在本组**：归 B9 `MOD-ECO`（`API-ECO-CARCASS`） | 本组只管"食材三层"；独立条目待立项、① 层内容已定，**与 `37` 组同口径**（原写"`[已定]`"系把独立条目与 ① 层内容混读，B9 校正） |
| `INT-BUFF-SLOT` | `[已定]` | `API-FOOD-006` `EvaluateMeal()` 只出**增益请求**（空集亦合法） | 增益位面归 **B11**：本组**零字段、不持槽、不判共存、不做到期清空**（`GWT-FOOD-10`）；"吃无增益料理不清 buff"不由本组实现 |
| `INT-HUNGER` / `INT-VIGOR` / `INT-SANITY` | `[已定]` | `API-FOOD-015` `GetHungerBandContributions()`（三类贡献项）+ `API-FOOD-010` 的理智修正（`SUSTAINED` 模式） | 档成员一律复用 B3 的 `TYP-PRESSURE-BAND`，**本组不建第二套饥饿档枚举**；⛔ 归零扣 HP **不在本组**（`OPEN-0228`，归 B4/B3） |
| `INT-DIE-ROLL` / `INT-DAMAGE-PIPELINE` | `[已定]` | `API-FOOD-010` 的**风险掷骰** → `API-CHT-DIE`；**毒素伤害** → `API-CHT-DAMAGE`（类型实参恒 `POISON`） | `INV-01`／`INV-02` 本组零绕过（`GWT-FOOD-04`）；⛔`OPEN-0233` 使"饮水风险 → 患病"一条后果路径停 `[设计中]`：**只掷骰、不投递后果、不建状态、不加枚举成员** |
| `INT-GAME-DAY` | `[已定]` | `API-FOOD-003`/`010`/`013` 一切时长经 `API-WRL-007` 换绝对模拟秒 | `ADR-S-0008` D-3/D-5：禁实时秒、禁倒计时字段；"小时/游戏时"一律读作**游戏小时**（`ADR-S-0014` D-1） |
| `FORM-STACK-01` | `[已定]` | 撑胀 → **移速比率贡献项** → `API-CHT-003`；体力恢复修正 → `API-CHR-009` | 本组零叠加规则、零求和、零阈值比较；**撑胀不占增益位** |
| ⛔ **仓储减缓倍率的作用轴与数值** | 需求层未指派 · B5 已立 | `API-FOOD-013` 的 span 合成式 + `SlowdownSourceRowId` 入参 + `DT_FacilityCfg` 减缓列组（**空列**） | `OPEN-0231`／`OPEN-0232`；`SlowdownSourceRowId` **为空即无减缓**⇒ 无仓储路径**照常可跑**，非空而缺行即断言报号，**禁止**按"倍率 = 1"续跑 |
| ⛔ **行数据导入的执行面** | `[已决 · 未开工]` | `DT_FoodCfg` 全部行组的**列与行 ID 形状本批已定、值一律留空** | `OPEN-0008`；缺行即 `SEQ-BOOT` 断言报号（`GWT-FOOD-07`），**不猜值**（`ADR-S-0012` D-2） |
| ⛔ **制作域账目** | 已约定延后 | 本组无节点占位 | `OPEN-0179`；待用户拍板，本批不推进 |
| ⛔ **体力恢复的取整口径** | 需求层 `[待定]` · B3 已立 | `API-FOOD-015`/`010` 交出的千分比与整型量**不自行取整** | `OPEN-0223`；取整只在 `MOD-CHR` 一处按 `DT_PressureCfg.RoundingMode` 落 |

## 二、横切件（不属于单模块，落 `10-ARCH` / `60-DATA-MODEL`）

| 节点 | 落点 | 上游 |
|---|---|---|
| `RUN-WORLD-STATE`（writer=`MOD-WRL`，只存已探索区块集） | `60-DATA-MODEL/68-structs-ecology.md` 第 2.1 节（**B9 已交**，原预登记在 `62`、同批迁出；区块边长 ⛔`OPEN-0221`） | `INT-SAVE` `INV-07` `INT-ZONE-DIFFICULTY` |
| `RUN-ECO-POPULATION`（writer=`MOD-ECO`，种群／补刷／枯竭／采集节点；与上一行按 writer 分家＝`SEC-WORLD` 一面两节点） | `60-DATA-MODEL/68-structs-ecology.md` 第 2.2 节（**B9 已交**；上限／枯竭／可采／再生剩余**一律派生不落盘**，分母 ⛔`OPEN-0221`、值 ⛔`OPEN-0008`） | `INT-BODY-SIZE` `INT-SPOILAGE-MODEL` `INT-GAME-DAY` `INT-SAVE` `INV-07` `ADR-S-0015` |
| `RUN-GAME-CLOCK` `RUN-EXPIRY-QUEUE` | `60-DATA-MODEL/62-structs.md`（B2 已定，writer=`MOD-WRL`） | `INT-GAME-DAY` `INT-SAVE` |
| `RUN-CHR-ATTRIBUTES` `RUN-CHR-PRESSURES` | `60-DATA-MODEL/62-structs.md` 第 2.8/2.9 节（B3 已定，writer=`MOD-CHR`；档位与效果**不落盘**） | `INT-ATTR-MOD` `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-SAVE` |
| `RUN-CHT-VITALS` `RUN-CHT-MITIGATIONS` `RUN-RNG-STREAMS` | `60-DATA-MODEL/65-structs-combat.md`（B4 已定，writer=`MOD-CHT`；AC 合计/MaxHp/结果快照**不落盘**） | `INT-DAMAGE-PIPELINE` `INT-DIE-ROLL` `INT-AC` `INT-SAVE` |
| `RUN-ITEM-INSTANCE` `RUN-INVENTORY` `RUN-EQUIPPED` `RUN-SPOILAGE` `RUN-ITEM-PRESET` | `60-DATA-MODEL/66-structs-container.md`（B5 已定，writer=`MOD-ITEM`；负重合计/耐久上限/两台档/CW·WP·SC 合计/堆叠键**一律不落盘**） | `INT-WEIGHT-CAP` `INT-STACK` `INT-SLOT` `INT-INVENTORY` `INT-DURA-MODEL` `INT-SPOILAGE-MODEL` `INT-SAVE` `INV-07` |
| `RUN-FACILITY-INSTANCE` `RUN-FACILITY-SLOTS` `RUN-FACILITY-WEAR` `RUN-FACILITY-STORAGE`（writer=`MOD-BLD`）+ `RUN-CRAFT-SLOTS` `RUN-FOOD-MONOTONY`（writer=`MOD-FOOD`） | `60-DATA-MODEL/67-structs-facility.md`（B8 已定；口径在 `95-DECISION/51-ADR/ADR-S-0014-facility-production.md`；**状态档／进度／剩余工时／L2 余量／鲜度层／单调系数／F 档判定结果一律不落盘**） | `INT-FOOTPRINT` `INT-TIER` `INT-DRIVE` `INT-DURA-MODEL` `INT-CRAFT-MULT` `INT-SPOILAGE-MODEL` `INT-HUNGER-RATE` `INT-SAVE` `INV-04` `ADR-S-0014` |
| `TYP-*` 枚举全集 | `60-DATA-MODEL/61-enums.md`（B2 时间空间 · B3 属性压力 · B4 战斗与随机＝第 2.4 节 · **B5 物品与容器＝第 2.5 节十条** · **B6 内容表派生子集＝第 2.6 节十条**，其中 `TYP-HOSTILITY` 留接缝零成员 · **B8 设施与食物＝第 2.8 节** · **B9 生态＝第 2.9 节 `TYP-CARCASS-STAGE` 四成员**；`TYP-HOSTILITY` 仍零成员、采集六路径与失温后果不建枚举） | 各 `INT-*` 取值域 |
| `DT_ItemCfg`（`ENC-*`／`WEAR-*`／`DURA-BAND-*`／`REPAIR-*`／`MAINT-*`／`STACK-*`／`PROJ-CAP-*`／`SWAP-*`／`SC-*` 九组行 + **四组空列接缝**） | `60-DATA-MODEL/66-structs-container.md` 第 4 节（B5 已定形状；**列与类型本批不变，⛔ 四组零值，其余行值由内容批次落表** —— `ARC-DATAPIPELINE` D-2） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0011` |
| `TYP-ITEM-ROW` `TYP-RECIPE-ROW` `TYP-FACILITY-ROW` `TYP-CREATURE-ROW` `TYP-SPELL-ROW` `TYP-FOOD-ROW` `TYP-EQUIP-ROW` + 内联 `TYP-ITEM-AMOUNT` `TYP-DROP-ENTRY`（需求层七类业务表逐列 → RowStruct 字段） | `60-DATA-MODEL/63-table-mapping.md` 第 2.1~2.8 节（B6 `[契约已定]`；**只交列与类型**，`slots` 不建字段、`exposure_delta` 不派生、`hostility` 零成员） | `需/30-DATA/30-SCHEMA.md` `INV-08` `ADR-S-0012` `OPEN-0008` `OPEN-0133` |
| `RUN-CONTENT-SNAPSHOT`（启动期一次成型的只读内容快照，不落盘） | `60-DATA-MODEL/63-table-mapping.md` 第 2.9 节 + `95-DECISION/51-ADR/ADR-S-0012-content-snapshot.md`（B6 `[契约已定]`；唯一 writer = `ARC-DATAPIPELINE`） | `INV-08` `INT-SAVE` `ADR-S-0006` `ADR-S-0012` |
| `DT_FacilityCfg`（`SCAN-*`／`BUILD-*`／`UPGRADE-*`／`DEMOLISH-*`／`PRODUCTION-*`／`WEAR-L3-*`（**带触发标签列**）／`STORAGE-ORDER-*`／`ASSESS-*` 八组行 + **三组空列接缝**）／`DT_FoodCfg`（`SPOIL-BAND-*`／`SPOIL-EXCEPT-*`／`MONOTONY-*`／`BURNT-*`／`MEAL-CAP-*`／`SATIETY-*`／`PREPROC-*`／`FLAVOR-*`／`RISK-*`／`INGEST-*`／`INGEST-INTERRUPT-*`／`HUNGER-EFFECT-*`／`METAB-*` 十三组行） | `60-DATA-MODEL/67-structs-facility.md` 第 3 节（B8 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；⛔`SLOWDOWN-*`＝`OPEN-0231`/`0232`、⛔`MEDICAL-*`＝`OPEN-0233`、⛔`RECOVERY-*`＝`OPEN-0026`、全部行值＝`OPEN-0008`） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0014` |
| `DT_EcoCfg`（`CORPSE-SPAN-*`／`CORPSE-STAGE-*`／`SPAWN-*`／`GATHER-*`／`REGEN-*`／`TRAIL-*` 六组行 + **两组空列接缝**） | `60-DATA-MODEL/68-structs-ecology.md` 第 3 节（B9 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；⛔`SEASON-YIELD-*`＝`OPEN-0222`、⛔`THERMAL-*`＝`OPEN-0229`、全部行值＝`OPEN-0008`、区块边长＝`OPEN-0221`） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0015` |
| `JOB-CLOCK-ADVANCE` `JOB-PHASE-TICK` `JOB-DAILY-TICK` `JOB-EXPIRY-TICK` `JOB-PRESSURE-TICK` + 帧预算五档 | `10-ARCH/13-tick-scheduling.md`（B2 已 `[契约已定]`；`JOB-PRESSURE-TICK` 由 B3 登记于第 3.2 节；**B4/B5/B8 各零新 `JOB-*`**——B5 只填 `JOB-EXPIRY-TICK` 的 `EXP-SPOILAGE` 类别，**B8 新增 `EXP-BUILD`／`EXP-PRODUCTION` 两类别**并把 §3.2 预登记的「生产链进度推进 T2」改为留痕指向 §3.1（不发新号，`ADR-S-0014` D-3）；`JOB-SPOILAGE-TICK` 号保持改派留痕） | `INT-GAME-DAY` `ADR-S-0004` `ADR-S-0008` `ADR-S-0009` `ADR-S-0011` `ADR-S-0014` |
| `SEQ-DAILY-TICK` 日结算步序 | `50-SEQ/53-daily-tick.md`（B2 已定；S4 `API-CHR-DAILY` 已由 B3 写实，**S8 `API-SAV-DAILY` 已由 B7 写实**，**S2 `API-FOOD-DAILY`／S3 `API-BLD-DAILY`／S6 `API-BLD-DAILY-ASSESS` 已由 B8 写实**，**S5 `API-ECO-DAILY` 已由 B9 写实**，其余步的 `API-*-DAILY` 归 B12/B13——**B5 不占步**，其周期项全数走到期队列） | `INT-DAAILY-BALANCE` `INV-04` |
| `API-SAV-001~010` + `API-SAV-DAILY` + `EVT-SAV-001/002` 存档管线 | `10-ARCH/15-save-pipeline.md` 第 3 节（**B7 已 `[契约已定]`＝定义体在此，不在 31~38 任一契约组**；号段 `API-SAV-001~099`／`EVT-SAV-001~099` 由 B7 自己声明（L10），`MOD-SAV` 卡只指回本行） | `INT-SAVE` `INV-07` `INV-08` `ADR-S-0006` `ADR-S-0013` |
| `RUN-SAVE-HEADER` `RUN-SAVE-INDEX` `RUN-SETTINGS` + **存档面清单（manifest）** + **迁移级登记** | `10-ARCH/15-save-pipeline.md` 第 2 节（B7 已定；**2.1 已交 15 面**＝B2~B5 的十二面 + **B8 新增 #13 `SEC-FACILITY`／#14 `SEC-FOOD`** + **B9 新增 #15 `SEC-WORLD`**（一面两节点：`RUN-WORLD-STATE` writer `MOD-WRL` + `RUN-ECO-POPULATION` writer `MOD-ECO`），**2.2 待交 5 面**＝`SEC-ECON`/`CLS`/`MGC`/`UNIQUE`/`DUN`（基地行已由 B8 拆交、世界行已由 B9 交、留痕不删）；**2.4 迁移级登记**：当前构建版本 = 3，`Migrate_v1_to_v2`／`Migrate_v2_to_v3` 均只补空集与发号器初值（B9 无新发号器）；清单是第四层 B16 的唯一输入面，新面三件套缺一即 `SEQ-BOOT` 断言） | `INT-SAVE` `INV-07` `ADR-S-0006` `ADR-S-0012` `ADR-S-0013` `ADR-S-0014` `ADR-S-0015` |
| `ARC-RNG` 随机性架构（分域流 + 种子三级来源 + 拒绝采样） | `10-ARCH/16-determinism-rng.md`（B4 已 `[契约已定]`；唯一入口的**契约正文**仍在 `30-CONTRACT/33`） | `INT-DIE-ROLL` `INT-SAVE` `ADR-S-0010` |
| `SEQ-BOOT` `SEQ-LOAD` `SEQ-SAVE-WRITE` / `SEQ-CHAR-CREATE` | `50-SEQ/51-boot-load.md`（**前三条 B7 已 `[契约已定]`**：启动期快照成型与三条断言＋面清单自检、读档三段十二步、写盘七步＝全工程唯一 `Flush` 点）｜`SEQ-CHAR-CREATE` 仍 `[未开工]`（归 B10，与 `MOD-CLS` 同批） | 五条基础链 · `INT-SAVE` `INV-07` `ADR-S-0012` `ADR-S-0013` |

## 三、注册表自检（每次改完跑）

```bash
cd ~/Desktop/暗窖求生-系统设计文档库
python3 tools/check.py --registry     # 上游 INT-* 全覆盖 / 无孤儿 / 号段无冲突
```

- 覆盖判据：需求层 `40-INTERFACE` 每个**未作废** `INT-*` 在本表 ≥1 行。
- ⛔ 判据：本表每行的"需求层状态"必须与需求层实点一致（**状态漂移是本层最危险的病**）。
