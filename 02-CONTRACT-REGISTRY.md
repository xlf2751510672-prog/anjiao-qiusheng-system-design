<!--HEAD id="DOC-CONTRACT-REGISTRY" kind="map" status="框架已定" max_lines="270"
  upstream="INT-GAME-DAY INT-UNIT-SCALE INT-FOOTPRINT INT-ZONE-DIFFICULTY INT-ATTR-MOD INT-WEIGHT-CAP INT-HUNGER INT-VIGOR INT-SANITY INT-AC INT-DIE-ROLL INT-DAMAGE-PIPELINE INT-ACTION-SPEED INT-STAND-STILL INT-COMBAT-STATE INT-SLOT INT-STACK INT-INVENTORY INT-SPOILAGE-MODEL INT-RARITY-LADDER INT-QUALITY-TIER INT-PRICE INT-FACTION-DIPLOMACY INT-SPELL-SLOT INT-BUFF-SLOT INT-DURA-MODEL INT-SC-TRAILEFFECT INT-TIER INT-BODY-SIZE INT-SAVE INT-PROFICIENCY INT-SPELL-DC INT-DAMAGE-TYPE INT-CONCENTRATION INT-SPELL-COOLDOWN INT-RING-TIER INT-HALF-CASTER INT-DISEASE INT-LEVEL-CAP INT-PROJECTILE INT-DRIVE INT-CRAFT-MULT INT-HUNGER-RATE INT-PRICE-BUY INT-PRICE-SELL INT-HOSTILITY INT-GATHER-METHOD INT-CARCASS-SPOIL INT-BLACK-MARKET INT-DEMAND-DRIFT INT-RESTAURANT-PREMIUM INT-SANITY-POOL"
  req_src="需/40-INTERFACE.md"
  provides="API-* EVT-* SM-* SEQ-* TYP-* RUN-* JOB-*" consumes="INT-*"
  load_with="00-ENTRY 01-MODULE-MAP" blocks="OPEN-0008 OPEN-0024 OPEN-0235 OPEN-0248 OPEN-0249 OPEN-0250 OPEN-0251 OPEN-0252 OPEN-0253 OPEN-0254"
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
| `INT-CHUNK` | ✅**已定**（需求层 `ADR-0028` 第 1 条）`[已定 · 边长初值待校准]` | `API-WRL-010` + `FAnjiaoChunkKey` + `CAL-SPACE-CHUNK` 行 | ~~⛔ 无上游接口~~ **已立项**（`OPEN-0221` ✅）：边长唯一来源 `CAL-SPACE-CHUNK.CellsPerEdge` ↑ `INT-CHUNK`，**本层不复述值**（L1）；键形状与取整规则原样不动 |
| **季长**（口径在 ↑ `需/23-ecology 第 1.8 节`，非独立 `INT-*`） | ✅**已定**（需求层 `ADR-0028` 第 2 条）`[已定 · 季长初值待校准]` | `API-WRL-005` + `EVT-WRL-004` + `CAL-SEASON-*` 行 | ~~⛔ 需求层未定义~~ **已定义**（`OPEN-0222` ✅）：季长走 `CAL-SEASON-*` ↑ 该节；`TYP-SEASON` 仍禁加 `UNKNOWN` 成员 |

### `30-CONTRACT/32-attributes.md` — 归属 `MOD-CHR` ｜ API-CHR-001~099（已用 001~016 + `API-CHR-DAILY`）｜ EVT-CHR-001~099（已用 001~002）｜ `status=[契约已定]`（B3；**B10 补 014、B12 补 015、B15 补 016 生命骰**）

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-ATTR-MOD` | `[已定]` | 纯函数 `API-CHR-002` + 读写口 `API-CHR-001`/`003`/`004` + **`API-CHR-014 GrantDistributablePoints`（B10 补）** | 六属性→调整值唯一实现；**不钳上界**（↑ 需求层"不设硬顶"）；004 首版无人调用，接口先行。**014 是 `DistributablePoints` 的唯一写入口**（`MOD-CLS` 升级时**请求**加点、不自己写，`ADR-S-0016` D-4；原双 writer 表述同批收窄）；加点量走 `DT_ClassCfg` 行 ⛔`OPEN-0008` |
| `INT-WEIGHT-CAP` | `[已定 · 派生数值待定]` | `API-CHR-005` `GetCarryCapacityKg()`（**上限侧，B3**）+ `API-ITEM-005`／`SM-ENCUMBRANCE`（**占用与惩罚档侧，B5 已交**，`30-CONTRACT/34` + `40-STATE/42`） | 首版只重量轨；`VolumeTrack` 恒 `NOT_IMPLEMENTED`。**体积轨** ⛔`OPEN-0133`（`INT-SLOT` 未立项）不实装；两侧不得各算一遍（`GWT-ITEM-01`） |
| `INT-HUNGER` / `INT-VIGOR` / `INT-SANITY` | `[已定]` | `RUN-CHR-PRESSURES`（`62-structs` 第 2.9 节）+ `SM-HUNGER` `SM-VIGOR` `SM-SANITY`（`40-STATE/41`）+ `API-CHR-006`~`009` | 三压力 = 本层三条**派生档位**状态机（态不落盘，`ADR-S-0009` D-2）；`API-CHR-007` 是全工程唯一压力闸门 |
| `INT-HUNGER-RATE` | `[已定]` | `API-CHR-DAILY`（= `SEQ-DAILY-TICK` **S4**）+ `DT_PressureCfg` 周期行 | 日代谢数值 owner 在 `需/22-food 第 3.1 节`（B5），本组只按口径应用 |
| `INT-SANITY-POOL` | ⛔`[待立项]` | `API-CHR-010`/`011` + `TYP-SANITY-CONTRIBUTION`（`62-structs` 第 2.9 节） | 池结构、容器形状与入口已定；**各池贡献值与封顶数值不猜**（需求层 `OPEN-0050` `OPEN-0058` 仍 ⏳） |
| `INT-RING-TIER` | `[已定]` | 纯函数 `API-CHR-012` `GetRingTierSplit()` | 归 CHR 定义、MGC 引用；奇数归偏高阶由 ↑ 决定 |
| `INT-AC` | `[已定]` | `API-CHR-013` `GetArmorClassInputs()`（**只出来源，不求和**） | 合计与判定归 `MOD-CHT`（B4，↑ `13-combat 第 3.3.3 节`） |
| `FORM-STACK-01` | `[已定]` | `API-CHR-004` 只注入／撤销 | 叠加求值服务归 `MOD-CHT`（`30-CONTRACT/33`，B4）；本组零叠加规则 |
| **体力恢复取整**（口径在 ↑ `需/12-character 第 3.5.2 节`「取整口径：定点累加」） | ✅**已定**（需求层 `ADR-0028` 第 3 条）`[已定]` | `API-CHR-009` 恢复侧 + `DT_PressureCfg.RoundingMode` + `TYP-ROUNDING-MODE` | ~~⛔ 需求层 `[待定]`~~ **已定＝定点累加**（`OPEN-0223` ✅）：`RoundingMode` 取定点累加档，`RegenAccumulators` 字段形状与存档面**一字不动**（B7 已确认不改字段面） |

### `30-CONTRACT/33-dice-damage.md` — 归属 `MOD-CHT` ｜ API-CHT-001~099 ｜ EVT-CHT-001~099 ｜ `status=[契约已定]`（B4；**B15 `API-CHT-006` 按 `OPEN-0224` 已决转正 ⇒ 八条全数可交实装**）

| 上游 | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-DIE-ROLL` | `[已定]`（定义体由需求层 `ADR-0017` 转正；`OPEN-0079` ✅已结） | **`API-CHT-DIE` 全库唯一随机入口** + `TYP-DICE-EXPR`/`TYP-DICE-RESULT`（`65-structs-combat` 第 2.2 节）+ `TYP-RNG-DOMAIN` | `INV-01` 的实现落点；分域流水与种子注入归 `ARC-RNG`（`10-ARCH/16`，B4 已 `[契约已定]`） |
| `INT-DAMAGE-PIPELINE` | `[已定]` | **`API-CHT-DAMAGE`** + `API-CHT-004`（抗性注入）+ `API-CHT-005`（HP 扣减） | `INV-02`；装备/法术/职业能力只以加值注入，食物与种族不给。**固定减伤一步的数值 owner 需求层未指派** ⇒ `RUN-CHT-MITIGATIONS` 首版为空集 |
| `FORM-STACK-01` | `[已定]` | `API-CHT-003` `EvaluateStacks()`（**全库唯一实现**）+ `TYP-STACK-CONTRIBUTION`/`TYP-STACK-OUTCOME` | 共享给 CHR/MGC/ITEM/FOOD/BLD；B3 的 `API-CHR-004`/`013` 等的就是它；比率走千分比定点（`ADR-S-0010` D-4） |
| `INT-AC` | `[已定]`（定义体 `需/13-combat 第 3.3.3 节`，`ADR-0020`/`OPEN-0201` ✅） | `API-CHT-001` `GetArmorClass(Inputs)` | 合计与状态合成在此一处；**来源仍由 `API-CHR-013` 出**（B3 只出来源不求和）；结果不落盘 |
| `INT-PROFICIENCY` | `[已定]` | `API-CHT-002` `ProficiencyBonusOf(Level)` | 玩家与怪物同一实现；档位数值 ↑ 需求层，本组不重抄 |
| `INT-DAMAGE-TYPE` | `[已定]` | `API-CHT-004` 的类型域 + `TYP-DAMAGE-TYPE`（13 成员，`61-enums` 第 2.4 节）+ `TYP-MITIGATION-KIND` | 抗性四档与易伤 ×2 一律 ↑ 需求层；**食物渠道不给抗性也不给易伤**（↑ `OPEN-0115` 作废口径） |
| `INT-SPELL-DC` | `[已定]` | **不在本组**：DC 纯函数归 `30-CONTRACT/36`（B11）；本组只被它作为调用方引用 | 依赖 `INT-ATTR-MOD`/`INT-PROFICIENCY` |
| `INT-ACTION-SPEED` | `[已定 · 初值待校准]` | **不在本组**：`SM-ACTION-LOCK` 与输入门控 **B10 已交** = `MOD-INP` 门控侧（`30-CONTRACT/40`，见下节）。**留痕**：原写 `MOD-AGI`／"归 `MOD-CHT` 的时序面"是命名漂移与归属错写，B10 修正 | 本组零动作锁定实现；初值 `[待玩测]` 不写进代码常量（⛔`OPEN-0016`） |
| `INT-STAND-STILL` | `[已定 · 细则待定]` | **不在本组**：判定 **B10 已交** = `API-INP-004`（门控只出来源位）；本组只把"是否因此劣势"做成 `API-CHT-006` 的**输入位**（`TYP-ADVANTAGE-SOURCE.STAND_SHORT`） | ⛔`OPEN-0024` 只卡细则，不卡骰子实现 |
| **暴击与大失误**（定义体 ↑ `需/13-combat 第 2.3.7 节`「暴击与大失误」） | ✅**已定**（需求层 `ADR-0028` 第 4 条）`[已定]` | `API-CHT-006` **解除阻塞、转 `[契约已定]`** + `DT_CombatCfg` 的 `CRIT-*` 组（按 ↑ 填行） | ~~⛔ 需求层未合成、本条不准入实装~~ **已合成五条**（`OPEN-0224` ✅）：nat20 自动命中／范围是能力参数／骰数×2 且固定加值不翻／必定暴击仍过命中／nat1 仅失手（「大失误」已作废）。**本层只填表，签名与调用方一字不动** |
| **HP 上限式的力量加成**（定义体 ↑ `需/15-class 第 5.1 节`「力量加成」） | ✅**已定**（需求层 `ADR-0028` 第 5 条）`[已定]` | `API-CHT-005` 的**上限侧**解除阻塞 + `DT_CombatCfg` 的 `HP-TERM-STR` 组（按 ↑ 填行） | ~~⛔ 同句双名词无定义体~~ **已给公式**（`OPEN-0225` ✅）：`floor(力量调整值÷2)`、负记 0。**上限仍现算不落盘**，存档面零影响 |
| ✅ **固定减伤步已裁决**：`INT-DAMAGE-PIPELINE` 第③步"固定减伤"的数值 owner | ✅已定（需求层 `ADR-0028` 第 6 条：六步对齐＋玛瑙戒改判减半＋**首版空集**） | `API-CHT-DAMAGE` 第③步 + `API-CHT-004` 的 `FLAT_REDUCE` 档 + `DT_CombatCfg` 的 `MITIG-*` 组（**空列**） | `OPEN-0226` ✅；减伤条目首版空集（＝无来源的忠实表达），将来新增须走 ADR 指派唯一 owner（第三十六批同步） |
| ✅ **上限下调越界处置已裁决** | ✅已定（需求层 `ADR-0028` 第 7 条：**不自动截断、下次结算钳回**，五量统一） | `API-CHT-005` 与 `API-CHR-008` 的失败语义 + `DT_CombatCfg` 的 `TRUNC-*` 组（**空列**） | `OPEN-0227` ✅；本层"断言 + 报号、不静默截断"与裁决一致（第三十六批同步） |
| ✅ **周期性状态扣血归属已裁决** | ✅已定（需求层 `ADR-0028` 第 8 条：**经统一入口、类型「内部衰竭」第 14 类、四步减免不适用**） | `MOD-CHR`（`API-CHR-007` 归零扣血位）→ `API-CHT-DAMAGE` 的**一条调用路径** + `TYP-DAMAGE-TYPE` 的类型实参 | `OPEN-0228` ✅；类型实参＝`INTERNAL_FAILURE`（`61` 第 2.4 节第 14 成员，第三十六批补入）；该调用路径可交实装（~~原"标 [设计中]、不加第 14 成员"~~ 作废留痕） |

### `30-CONTRACT/34-container-item.md` — 归属 `MOD-ITEM` ｜ API-ITEM-001~099（已用 001~020）｜ EVT-ITEM-001~099（已用 001~005）｜ `status=[契约已定]`（B5；**B14 补 `API-ITEM-020 QuoteSwap` 只读报价面**）

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-WEIGHT-CAP` | `[已定 · 派生数值待定]` | `API-ITEM-005`（占用合计 + 三档读数）+ `SM-ENCUMBRANCE`（`40-STATE/42`）+ `TYP-ENCUMBRANCE-BAND` | **上限侧在 `API-CHR-005`（B3）、占用侧在本组**，两处不各算一遍（`GWT-ITEM-01`）；`IMMOBILE` = 一条千分比为 0 的比率贡献项，**不是第二套输入闸门** |
| `INT-STACK` | ⛔`[待立项 · 首版不实装]` | `API-ITEM-004` + `TYP-STACK-KEY`（三段 `(RowId, Quality, DuraState)`）+ `STACK-KEY-*` FLAG 行 | 件数堆叠实装、**体积轨零字段**（`OPEN-0133`，`TYP-VOLUME-TRACK ≡ NOT_IMPLEMENTED`）；品质是否合并堆叠 ⛔`OPEN-0066` 关闭后**只改 FLAG 行** |
| `INT-SLOT` | ⛔`[待立项 · 首版不实装]` | `API-ITEM-006`/`007`/`008` + `TYP-SLOT`（13 成员）+ `RUN-EQUIPPED` + `RUN-ITEM-PRESET` + `SWAP-*` 行 | 本组只答"能不能进这个槽 + 进了给什么"，**不答"合起来是多少"**；动作锁定与输入门控 **B10 已交**（`30-CONTRACT/40` 的 `API-INP-001`；换装链的"先报价后起锁"顺序归 **B14**）；"格"字三义 ⛔`OPEN-0010` 的消歧见 `91-GLOSSARY` |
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

### `30-CONTRACT/35-economy-faction.md` — 归属 `MOD-ECON` ｜ API-ECON-001~099（**已用 001~007 + `API-ECON-DAILY`，B12 写实**）｜ EVT-ECON-001~099（已用 001~004）｜ `status=[契约已定]`（**B12 转正**；号段 `API-ECON-*`/`EVT-ECON-*` 由 B12 自声明，L10）

> 占位名兑现：原 `API-ECON-PRICE`（"三口径同函数"）⇒ **`API-ECON-001 QuotePrice`**（原行留痕、号不回收，同 B10 `API-CLS-XP` 手法）。

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-PRICE` / `-BUY` / `-SELL` | `[已定 · 局部待定]` / `[已定]` | `API-ECON-001 QuotePrice`（**唯一定价服务，三口径同函数**）+ `API-ECON-002 ExecuteTrade` | 买/卖/黑市由 `TYP-PRICE-KIND` 区分；好感折扣与限购**只作用正规渠道**（`ADR-S-0018` D-1）；卖价适用范围 `OPEN-0032` ⛔（按"仅注册商人"保守实现） |
| `INT-FACTION-DIPLOMACY` | `[已定 · 数值部分待定]` | `SM-SETTLEMENT-RELATION`（`40-STATE/45`）+ `API-ECON-003`/`004`/`005`/`006`/`007` + `API-ECON-DAILY` + **`JOB-RAID-ROLL`**（T3 相位档） | 定义 WRL、执行 ECON、后果落 BLD/ITEM；好感落盘事实/派生轴（D-2）；袭击唯一掷骰（D-3）；🧊 **第三十一批阵营机制冻结**（`ADR-S-0019`）：`API-ECON-003~007`/`DAILY`/`JOB-RAID-ROLL`/`SM-SETTLEMENT-RELATION` 停跑留痕，`OPEN-0245`/`0137`/`0138` 冻结归档、`OPEN-0244` ✅中心格（冻结期仅商人归属用）；保留定价/交易/黑市/金币（第三十六批同步） |
| `INT-BLACK-MARKET` | `[已定]`（`OPEN-0040`/`OPEN-0106` ✅已决） | `API-ECON-001`（`BLACK_MARKET` 口径）+ `API-ECON-002`（被骗骰经 `API-CHT-DIE`） | **本批撤除陈旧 ⛔**：卖出 ×0.65、8% 被骗、奇物三倍价限量走 `PRICE-*` 行（结构已定只等玩测值） |
| `INT-DEMAND-DRIFT` | ⛔`[待立项]` | 接缝：`DRIFT-*` 整组空列 | `OPEN-0071`；判定归 `MOD-ECO`（B9） |
| `INT-RESTAURANT-PREMIUM` | ⛔`[待立项]` | 接缝：`PREMIUM-*` 整组空列 | `OPEN-0052` |
| `INT-ATTR-MOD`(CHA) / `INT-RARITY-LADDER` | `[已定]` | `API-ECON-001` 读魅力调整值（`API-CHR-001`/`002`）与稀有度档 | 魅力折扣只作用买价、不改好感档；稀有度→金币对照 ⛔`OPEN-0004`/`OPEN-0008` |
| `INT-GAME-DAY`（经济侧） | `[已定]` | 账单/同盟挡袭周期经 `API-WRL-007` 换绝对模拟秒；账单到期投 `EXP-BILL` | **袭击每游戏夜判走相位档、不在日结算链**（I-9）；零新 `EXP-*` |
| ~~`INT-EXPOSURE`~~ | `[作废]` | **禁止实现**，留痕即可 | `ADR-0007`/`0012` |
| `INT-DAILY-BALANCE` | `[已上提 INV-*]` | 归 `MOD-WRL` 校验断言 | 不单独成 API（第三十六批拼写更正，原误作 INT-DAAILY-BALANCE） |

### `30-CONTRACT/36-magic-facility.md` — 归属 `MOD-MGC` + `MOD-BLD` ｜ API-MGC-001~099（**已用 001~015，B11 写实**）｜ EVT-MGC-001~099（已用 001~004）｜ API-BLD-001~199（已用 001~020 + `API-BLD-DAILY`／`API-BLD-DAILY-ASSESS`）｜ EVT-BLD-001~099（已用 001~004）｜ `status=[契约已定]`（**B11 整组转正**：BLD 半边 B8 + MGC 半边 B11；号段 `API-MGC-*`/`EVT-MGC-*` 由 B11 自声明，L10）

| 上游 INT-* | 需求层状态 | 本层形态 | 备注 |
|---|---|---|---|
| `INT-SPELL-SLOT` | `[已定 · 校准待定]` | `RUN-SPELL-SLOTS` + `API-MGC-003`/`004`/`005`/`006`（读数/扣/还） | **存"已用"派生剩余**（`ADR-S-0017` D-1）；建造侧不占法术位（`OPEN-0075`）；恢复调度 ✅`OPEN-0242` 已决（串行低→高＋长休全环位绕阈值，需求库第三十一批 D-2；第三十六批同步） |
| `INT-SPELL-DC` | `[已定]` | `API-MGC-001 SpellSaveDC`/`002 SpellAttackBonus`（纯函数） | 熟练转调 `API-CHT-002`、施法属性经 `API-CHR-001`/`002`、类别读 `API-CLS-009` |
| `INT-CONCENTRATION` | `[已定]` | `SM-CONCENTRATION`（`40-STATE/46`）+ `API-MGC-008`/`011` | 同时仅一个、新专注替换、死亡清空；受击中断**单次 ≥20% MaxHp 即触发**（✅`OPEN-0241` 已决，需求库第三十一批 D-1：30%→20%、单次不累计、无窗口；~~原单次 ≥30% 下界~~ 作废留痕，第三十六批同步） |
| `INT-SPELL-COOLDOWN` | `[已定]` | ~~`JOB-COOLDOWN-TICK`~~ → **`JOB-EXPIRY-TICK` 的 `EXP-COOLDOWN` 类别**（留痕，号不改派）+ `API-MGC-009`/`010` | 非全局 CD；加速只缩冷却、施放时定值；档位/宿主以 `ARC-TICK` 3.1 为准 |
| `INT-HALF-CASTER` | `[已定]` | `API-MGC-003`（半施法者逐环减半四舍五入、最高 3 环） | 入参「全施法者同等级数量」由 B11 从 `SLOT-CAP-*` 表提供；`API-CLS-009` 签名不动 |
| `INT-BUFF-SLOT` | `[已定]` | `RUN-BUFF-SLOTS` + `API-MGC-012`~`015`（唯一入料口）+ `FORM-STACK-01` 求值 | 三独立来源槽 + 法术列表；`MOD-FOOD`/`MOD-ITEM` 只转交 `BuffRowId`（`GWT-FOOD-10`） |
| `INT-RING-TIER` | `[已定]` | `API-MGC-005`（恢复阻断档读 `API-CHR-012` + `API-CHR-007`） | 偏高/偏低阶划分归 CHR，本组只引用 |
| `INT-DISEASE` | `[已定 · 后果数值待校准]` | `API-MGC-011 DispelDisease`（解除类法术入口） | 定义体 ↑ `需/21-building 第 4.10 节`；疾病态本体归 B8/内容批次，本组只交解除入口（`OPEN-0233` ✅已解除） |
| `INT-FOOTPRINT` | `[已定]` | **`API-BLD-001 CanPlaceAt`（占地判定唯一入口，B8 写实）** | 格键**形状**来自 `API-WRL-011`，判定不在 `MOD-WRL`（`ARC-OWNERSHIP` D-4） |
| `INT-DRIVE` | `[已定]` | `TYP-DRIVE` 五类枚举 + `API-BLD-008`/`010`（B8 写实） | 设施驱动唯一取值域；驱动类是行常量、不落盘 |
| `INT-TIER` | `[已定]` | `TYP-FACILITY-TIER` + `API-BLD-002`（新建／升级同一报价口） | 无损耗层 L1（`ADR-0006`）；**升级不吃同类递增项**，`N` 现算 |
| `INT-DURA-MODEL`(设施层) | `[已定 · 两层]` | `SM-FACILITY-STATE`（**损耗层 L2 耗材税 + L3 衰减**；`40-STATE/44` 自 B5 起收为设施独占，**B8 写实**）+ **`API-BLD-014 SettleWear`（L3 唯一 writer）** | 无结构耐久（`ADR-0006`）；装备层已独立成文 → `SM-EQUIP-DURA`（`40-STATE/47`，B5），**两套不共用 HP／公式／状态机**；**损耗层 L2 零字段**（余量 = 燃料物品实例的 `Quantity`，`ADR-S-0014` D-3） |
| `INT-CRAFT-MULT`（设施侧） | `[已定]`★ | `API-BLD-011`~`013` + `RUN-FACILITY-SLOTS`（**非料理生产链**） | 料理侧归 `30-CONTRACT/39`（`RUN-CRAFT-SLOTS`，两张槽表按 writer 分家，`ADR-S-0014` D-5）；工艺档在本组只作分类标签、**不参与乘法** |
| `INT-SPOILAGE-MODEL` ③（仓储乘算） | `[已定]` | **`API-BLD-015 GetStorageSlowdown` + `RUN-FACILITY-STORAGE`** | **只出来源行 ID、不出倍率值**；✅已解除〔`ADR-0028`〕`OPEN-0231`（作用轴）／`OPEN-0232`（逐件倍率）⇒ 本组不写 `RUN-SPOILAGE`（writer 唯一 = `MOD-ITEM`） |
| `INT-PROJECTILE` | `[已定 · 初值待校准]` | **`API-BLD-017 SettleProjectileRecovery`（回收产出结算）** | `[契约已定]`：回收率 ↑ `需/21-building 第 5.1 节 链 E` 已 `[已定]`（40% 未损箭矢），行值随内容批次落 `RECOVERY-*`（⛔`OPEN-0008`）；**叠加上限 ⛔`OPEN-0026` 不在本组**（归 `MOD-ITEM` 的 `PROJ-CAP-*`）；消耗判定唯一入口在 `API-ITEM-017`（B5）。**留痕**：本行原写"⛔`OPEN-0026` ⇒ 整条停 `[设计中]`"，B8 复核撤除（原文不删，R10 同规） |
| `INT-HUNGER` / `INT-VIGOR`（建造侧成本） | `[已定]` | `API-BLD-003`~`007`/`010`/`018`/`019` → `API-CHR-008`／`API-CHR-009` | 本组**不写任何压力值**，只报 `CauseId`；**饥饿仅落成时扣、体力按实际工时结算**（↑ `需/21-building 第 3.4 节`） |
| `INT-GAME-DAY`（设施侧） | `[已定]` | 一切工时／周期经 `API-WRL-007` 换绝对模拟秒；落成投 **`EXP-BUILD`**、周期完成投 **`EXP-PRODUCTION`** | **本组零新 `JOB-*`**；B2 在 `ARC-TICK` §3.2 预登记的「生产链进度推进 T2」由这两类别兑现、**不发新号**（`ADR-S-0014` D-3） |
| ⛔ 装备维修与保养的**执行侧** | 报价侧 `[已定]`（B5） | **`API-BLD-018`/`019`** | 报价在 `API-ITEM-014`／`API-ITEM-015`；本组只执行并回写 `RepairCount`（**只能加一**）；✅已解除〔`ADR-0028`〕`OPEN-0230` ⇒ 不重置 `ToolUseCount` |
| ⛔ 医疗与防疫四件的**效果侧** | 需求层无定义体（B8 的 L4 新立） | **`API-BLD-020 GetMedicalReadout`（只读产能）** | ✅已解除〔`ADR-0028`〕`OPEN-0233` ⇒ 效果侧一律不实现、`MEDICAL-*` 留空列；需求层「疾病系统唯一的落点」与中毒条款并存，**本层不裁决**（R12） |

### `30-CONTRACT/37-ecology-gathering.md` — 归属 `MOD-ECO` ｜ API-ECO-001~099（已用 001/003/005/008/009 + `API-ECO-GATHER`/`-TRAIL`/`-CARCASS`/`-THERMAL`/`-DAILY`）｜ EVT-ECO-001~099（已用 001~003）｜ `status=[契约已定]`（B9；**B14 补 `EVT-ECO-003` 索敌沿**）

| 上游 INT-* | 需求层状态 | 本层形态 | 备注 |
|---|---|---|---|
| `INT-BODY-SIZE` | `[已定]` | `TYP-BODY-SIZE` 枚举（复用 B2）→ `CORPSE-SPAN-*` 查尸体存在时长 | 影响 AC/伤害骰；本组不建第二套体型枚举 |
| `INT-SC-TRAILEFFECT`(结算) | `[已定 · 数值口径待定]` | `API-ECO-TRAIL` 索敌结算（**结算 owner**） | 消费 `API-ITEM-009` 合计 + EVT-WRL 昼夜；口径 `OPEN-0175` ✅生态口径；掠食者筛选 ⛔`INT-HOSTILITY` |
| `INT-HOSTILITY` | ⛔`[待立项]`（`OPEN-0210` 降级） | 接缝：`TYP-HOSTILITY` **零成员**（`61` 第 2.6 节），`API-ECO-TRAIL` 读 `Hostility` `FName` 占位 | 敌意七类取值域待重列、"夜袭"随暴露度作废 ⇒ **不冻结成员**（`ADR-S-0015` 否决项 C，显式推翻 B8 回执三第 7 项展望） |
| `INT-GATHER-METHOD` | ⛔`[待立项]`（`OPEN-0210` 降级） | 接缝：`API-ECO-GATHER` 六路径用 `FName GatherPath` 占位、**不冻结路径枚举** | 刀具定义 **✅已决**（`OPEN-0041`/`0195` 第五批结，DT1/DT2/DT3 + 品质档 +1）⇒ 原"刀具定义缺"标注属状态漂移、B9 撤除；植物采集 + 尸体处理两条基础链可交 |
| `INT-CARCASS-SPOIL` | ⛔`[待立项]`（内容已并入 ① `[已定]`，`OPEN-0210` 降级） | 经 `INT-SPOILAGE-MODEL` ① 消费（`API-ECO-CARCASS`），**不消费独立条目** | 独立链待并链立项（R7 术语唯一）；① 层 `[已定]` ⇒ 尸体四阶段计时可交（与 `39` 组同口径） |

### `30-CONTRACT/38-progression-dungeon.md` — 归属 `MOD-CLS` + `MOD-DUN` ｜ API-CLS-001~099（已用 001~013）｜ EVT-CLS-001~099（已用 001~002）｜ API-DUN-001~099（已用 001~008）｜ EVT-DUN-001~099（已用 001~003）｜ `status=[契约已定]`（**整组转正**：CLS 半边 B10、DUN 半边 B13 写实）

> 号段由 B10 自己声明（L10）。**两处占位名同批处置**（原行留痕、号不回收）：第 127 行的 `TYP-LEVEL` ⇒ **不建枚举**（`int32` 值域包装成枚举零信息量，`ADR-S-0016` D-8），上限由 `API-CLS-001` 查 `CLASS-CAP-*` 行派生；第 128 行的 `API-CLS-XP` ⇒ 兑现为 **`API-CLS-002 GrantXp`**。

| 上游 | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-LEVEL-CAP` | `[已定]` | `API-CLS-001 GetLevelReadout`（`LevelCap`/`XpToNext` **派生**）+ `API-CLS-003 HpFixedPerLevel`（纯查表）+ `RUN-CLS-PROGRESSION.Level`/`XpTotal` | 12 级封顶；~~`TYP-LEVEL`~~ **不建枚举**（占位处置见上）；生命骰**不掷骰**取固定值（↑ `需/15-class:42`）⇒ 本组零随机 |
| `INT-ZONE-DIFFICULTY` → 经验曲线 | `[已定]`（曲线已定、**七来源值 `[初值]`**） | ~~`API-CLS-XP`~~ → **`API-CLS-002 GrantXp(SourceRowId, Times)`** + **`GrantXpOnce(SourceRowId, OnceKey)`** + `DT_ClassCfg.XP-*`／`XP-SRC-*` 行 + `RUN-CLS-PROGRESSION.OnceXpKeys` | ⛔`OPEN-0019`（来源值）／`OPEN-0008`（行值）；**本批唯一 XP 调用方 = `SEQ-ATTACK` 击杀沿**，其余六来源调用点在 B8/B9/B12/B13（待接清单在 `20-MODULE/25` 第 8 节）；`GrantXpOnce` **本批零调用方** |
| `INT-PROFICIENCY` | `[已定]` | `API-CLS-004 GetProficiencyBonus`（**转调 `API-CHT-002`**）+ `API-CLS-010 IsProficient`/`SetProficiencies`/`GetProficiencyRows` + `PROF-*` 行 | 本组**不第二次实现**加值公式（L1）；只存选择、加值派生 |
| `INT-HALF-CASTER` | `[已定]` | `API-CLS-009 GetCasterReadout` + `HalfCasterRings(FullCasterEquivalentLevel)` + `TYP-CASTER-KIND`（四成员，`61` 第 2.10 节） | 入参「全施法者同等级数量」**由 B11 提供** ⇒ 不反向依赖 `MOD-MGC`；法术位表归 B11 `SEC-MGC` |
| （无 `INT-*`：职业／子职／风格三处一次性选定） | ↑ `需/15-class 第 5.1/5.4 节` `[已定]`（子职**具体分档 `[待定]`**） | `API-CLS-005 SelectSubclass`/`SelectFightingStyle`/`SelectWeaponMastery` + `API-CLS-007 GetStyleContributions` + `CLASS-*`／`SUBCLASS-*`／`STYLE-*` 行 | **七类业务表里没有职业表** ⇒ `DT_ClassCfg` 是**本层技术配置表**（`69` 第 3.1 节）；选定终身不可改，只存行 ID |
| （无 `INT-*`：职业能力「每次长休 N 次」） | ↑ `需/15-class 第 5.4 节` `[已定]` · `需/13-combat 第 2.3.8 节` | `API-CLS-006 GetFeatureReadout`/`GetUnlockedFeatures` + `API-CLS-011 ResetFeatureUses(TYP-REST-KIND)` + `API-CLS-012 SpendFeatureUse` + `FEATURE-*` 行 + `RUN-CLS-PROGRESSION.FeatureUses` | **只存已用次数**（↑ `需/15-class:145`），上限/剩余派生；`TYP-REST-KIND` **B3 已建**、本批只引用；「战斗中仅 1 次」✅已解除〔`ADR-0028`〕`OPEN-0238` **本批不实现** |
| `FORM-STACK-01` | `[已定]` | `API-CLS-007`／`API-CLS-013 GetAttackIntervalContribution`（**只出 `TYP-STACK-CONTRIBUTION`**） | 合算全部外包 `API-CHT-003`；✅已解除〔`ADR-0028`〕`OPEN-0237` ⇒ 013 的**消费侧**（冷却段）本批无合法消费方，只交贡献项出口 |
| `INT-SAVE` | `[已定]` | `RUN-CLS-PROGRESSION` → **`SEC-CLS`（#16）**；`schema_version` **3→4**（与 `SEC-INP` 同批一次递增） | `ADR-S-0016` D-6；`Migrate_v3_to_v4` 补等级 1／经验 0／四选定空／两数组空集／`FeatureUses` 空 `TMap` |
| ⛔ **武器专精档位序**（Lv12 只写「+1 档」） | 需求层未裁 · 本层按 L4 新立（本层第二十六批） | `API-CLS-008 GetWeaponMasterySelection` **只回选择、不回效果** + `MASTERY-*` 组（**整组空列**） | `OPEN-0236`；缺行即 `SEQ-BOOT` 断言报号；**不得借用生物骰梯当玩家武器梯**（`ADR-S-0016` 否决项 F） |
| ⛔ **先攻** | 需求层 `15-class:138` 原文 `[已定]`，**用户 2026-11-12 裁定取消** | **零节点**：不建枚举／字段／入口／接缝；`DT_ClassCfg` 无先攻行 | `OPEN-0235` **✅已决**（同 `OPEN-0153`/`0220`/`0234` 手法）；「被偷袭时 AC +2」保留、「遭遇开始 3s」窗口并入 ⛔`OPEN-0018`；需求库正文作废留痕**待用户授权另批处理** |
| ⛔ **HP 上限式的"力量加成"项**（升级 HP 回满的下游面） | 需求层同句双名词（B4 已立） | `API-CLS-002` → `API-CHT-005` 的**一条调用路径**停 `[设计中]` | `OPEN-0225`；`API-CLS-003` 每级固定值读数**照常可交**，`API-CHT-005` 签名不动 |
| `SEQ-EXTRACT` / 逐层掉落概率表 / 保险定价 | 需求层 `26-dungeon 第 5 节` 已定 / `OPEN-0139` ✅已决（骰式）/ `OPEN-0203` ✅已决（200/300+13%·8%/15% 按实际带出） | **DUN 半边，B13 已写实**：`API-DUN-001~008` + `EVT-DUN-001~003`（`38` 第 4/5 节）；`50-SEQ/56` 已转正 | 掉落唯一数值源 `24-equip-item 第 4.6 节`（经 `TYP-CREATURE-ROW.Drops`）；保险按实际带出基准价值；口径 `ADR-S-0020`；🧊 袭击队 Actor 已移除（`ADR-S-0019` D-4） |
| `INT-ZONE-DIFFICULTY` / `INT-DIE-ROLL` / `INT-RARITY-LADDER` / `INT-SAVE`（地牢侧） | `[已定]` | `API-DUN-001`（种子 `GENERATION` 域）/`002`（三层难度）/`006`（掉落 `LOOT` 域）+ `RUN-DUN-INSTANCE`/`RUN-DUN-INSURANCE` → `SEC-DUN` #21、`RUN-UNIQUE-MARKS` → `SEC-UNIQUE` #20；`schema_version` **6→7**（两面共用一次递增） | `ADR-S-0020` D-1/D-5/D-6；`Migrate_v6_to_v7` 补实例空/保险窗口哨兵/唯一性空集；`SEC-ECON` #19 冻结保留不动 |

### `30-CONTRACT/40-input-action.md` — 归属 `MOD-INP` ｜ API-INP-001~099（已用 001~007）｜ EVT-INP-001~099（已用 001~002）｜ `status=[契约已定]`（**整组转正**：B10 交六条、B14 新增 `API-INP-007` 并把 `API-INP-005` 写实为完整判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`）

> 号段由 B10 自己声明（L10）。**命名漂移同批修正**：本表第 51 行与 `63-table-mapping` 第 115 行原写的 `MOD-AGI`／`API-AGI-*` 在全库**无此命名空间**，一律改为 `MOD-INP`／`API-INP-*`（原行留痕）。模块卡 `20-MODULE/33` **B14 整卡转正**（门控半边 B10 已交、采集侧半边 B14 写实）。

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-ACTION-SPEED` | `[已定 · 初值待校准]` | `API-INP-001 BeginAction`（准入四查 + 起锁）+ `API-INP-002 EndAction` + `API-INP-003 GetActionLockReadout` + `RUN-INP-ACTION-GATE` + `SM-ACTION-LOCK`（`40-STATE/43`）+ `ACTION-EXEC-*`／`ACTION-RELOAD-*` 行 + **T1 `JOB-ACTION-TICK`** | **执行窗口恒定、不接受任何比率项**（加速只缩冷却，↑ `需/13-combat:89`/`:90`）；秒级时长**直接映射 `SimSeconds`、不经 `API-WRL-007`**（`ADR-S-0008` D-1）；⛔`OPEN-0016`（初值） |
| `INT-STAND-STILL` | `[已定 · 细则待定]` | `API-INP-004 CollectAdvantageSources`（出 `TYP-ADVANTAGE-SOURCE.STAND_SHORT`）+ `STAND-*` 行（阈值 + 弩免站定豁免位） | ⛔`OPEN-0024` 只卡**成立边界**；门控**不掷骰、不判命中**，只交来源位给 `API-CHT-006` 的调用方；弩免站定 ↑ `OPEN-0191` ✅ |
| `INT-DURA-MODEL`（准入一项） | `[已定]` | `API-INP-001` 读 **`API-ITEM-012 GetDuraReadout`** 判「损毁件不可攻击」 | ↑ `需/24-equip-item:557` `[已定]`；**判定落点由 B10 从 `MOD-CHT` 改派到门控准入**（`API-CHT-006` 整条 ✅已解除〔`ADR-0028`〕`OPEN-0224` 会连带卡住）；本组**只读档位、不写耐久** |
| `INT-SAVE`（硬规则①） | `[已定]` | `API-INP-005 GetCombatStateReadout` → `TYP-COMBAT-STATE-READOUT.bBlocksSave` → **`API-SAV-007 CanSaveNow()` 唯一闸门消费方** | **完整判据 B14 已交**（✅`OPEN-0238`，`INT-COMBAT-STATE` `[已定]`）：三锚点进入 + 最后锚点后脱战（值走 `COMBAT-*` 行）；`SEC-INP` 加两锚点字段 7→8（`ADR-S-0021` D-4）；原"首版只覆盖下界"验收报告项已关闭 |
| `INT-COMBAT-STATE`（锚点②③） | `[已定 · 脱战秒数待校准]` | **`API-INP-007 ReportCombatAnchor`**（B14 新增，受击/索敌锚点直调）+ `EVT-ECO-003`（索敌沿） | 门控零订阅（直调，同 `API-INP-006` 手法）；「敌对」筛选 ⛔`INT-HOSTILITY` 占位 |
| `FORM-STACK-01` | `[已定]` | 本组**零叠加规则**：移速比率只出 `API-INP-003` 读数，合算外包 `API-CHT-003` | `IMMOBILE` 那条千分比 0 的贡献项**产出方是 `MOD-ITEM`／`SM-ENCUMBRANCE`**；**执行与合算应用点归 B14 移动组件**（`20-MODULE/33` 第 8.1 节第 9 行） |
| `INT-SAVE`（存档面） | `[已定]` | `RUN-INP-ACTION-GATE` → **`SEC-INP`（#17）**；与 `SEC-CLS` 同批一次递增 3→4 | 只存行 ID + 四个绝对秒，**零倒计时**；锁定态由 `ActiveActionRowId` 派生（`43` 零持久化字段） |
| ⛔ **攻击间隔的基准值与合成式**（两条 `[已定]` 互斥 → ✅已裁） | 需求层 ✅已决（`ADR-0028` 第 15 条：间隔=冷却、执行独立、乘法式成立） | `RUN-INP-ACTION-GATE.CooldownEndByAction`（**形状先交、写入归后续批次**）+ `ACTION-INTERVAL-*` 组（逐武器间隔初值表 ↑ `需/13-combat 第 3.2.6 节`） | `OPEN-0237` ✅；本批 `CooldownEndByAction` 仍不写入；行值 `[初值]` ⛔`OPEN-0008` |
| `INT-COMBAT-STATE` **战斗态进入/退出判据** | ✅`[已定 · 脱战秒数待校准]`（`ADR-0028` 第 16 条新立） | **`API-INP-005` 完整判据 + `API-INP-007` 锚点直调** + `COMBAT-*` 组（脱战秒数） | `OPEN-0238` ✅；三锚点进入 + 最后锚点后 5 秒脱战；`TYP-COMBAT-STATE` 两成员；`SEC-INP` 7→8（`ADR-S-0021` D-4） |
| ⛔ **执行/冷却/收招三段拆分** | 需求层未裁（既有 ⏳） | 本批**只交单段执行窗口** | `OPEN-0205`；将来加字段须**递增 `schema_version`**（`ADR-S-0013` D-3） |
| （换装准入的**读数缺口**，非需求层缺口） | ↑ `需/24-equip-item 第 5.2 节` `[已定]` | `SWAP-LOCK-*` 行只存"槽位 → 动作行 ID + 指向 `DT_ItemCfg.SWAP-*` 的引用列"，**不复制秒数、不复制准入位** | **B14 已补只读报价面 `API-ITEM-020 QuoteSwap`**（`30-CONTRACT/34`）；"先报价后起锁"经 `EVT-UI-005` → `MOD-ITEM`（`ADR-S-0021` D-5）；护甲饰品非战斗才可换消费 `API-INP-005`（完整判据已交） |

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
| `INT-DIE-ROLL` / `INT-DAMAGE-PIPELINE` | `[已定]` | `API-FOOD-010` 的**风险掷骰** → `API-CHT-DIE`；**毒素伤害** → `API-CHT-DAMAGE`（类型实参恒 `POISON`） | `INV-01`／`INV-02` 本组零绕过（`GWT-FOOD-04`）；✅已解除〔`ADR-0028`〕`OPEN-0233` 使"饮水风险 → 患病"一条后果路径停 `[设计中]`：**只掷骰、不投递后果、不建状态、不加枚举成员** |
| `INT-GAME-DAY` | `[已定]` | `API-FOOD-003`/`010`/`013` 一切时长经 `API-WRL-007` 换绝对模拟秒 | `ADR-S-0008` D-3/D-5：禁实时秒、禁倒计时字段；"小时/游戏时"一律读作**游戏小时**（`ADR-S-0014` D-1） |
| `FORM-STACK-01` | `[已定]` | 撑胀 → **移速比率贡献项** → `API-CHT-003`；体力恢复修正 → `API-CHR-009` | 本组零叠加规则、零求和、零阈值比较；**撑胀不占增益位** |
| ⛔ **仓储减缓倍率的作用轴与数值** | 需求层未指派 · B5 已立 | `API-FOOD-013` 的 span 合成式 + `SlowdownSourceRowId` 入参 + `DT_FacilityCfg` 减缓列组（**空列**） | `OPEN-0231`／`OPEN-0232`；`SlowdownSourceRowId` **为空即无减缓**⇒ 无仓储路径**照常可跑**，非空而缺行即断言报号，**禁止**按"倍率 = 1"续跑 |
| ⛔ **行数据导入的执行面** | `[已决 · 未开工]` | `DT_FoodCfg` 全部行组的**列与行 ID 形状本批已定、值一律留空** | `OPEN-0008`；缺行即 `SEQ-BOOT` 断言报号（`GWT-FOOD-07`），**不猜值**（`ADR-S-0012` D-2） |
| ~~⛔ **制作域账目**~~ ✅已决 | 需求库第三十一批 `ADR-0030` D-11 | 本组无节点占位 | `OPEN-0179` ✅已收敛（七块 205 条）；数据管线按"表为准"，待拍板项清零 |
| ⛔ **体力恢复的取整口径** | 需求层 `[待定]` · B3 已立 | `API-FOOD-015`/`010` 交出的千分比与整型量**不自行取整** | `OPEN-0223`；取整只在 `MOD-CHR` 一处按 `DT_PressureCfg.RoundingMode` 落 |

### `30-CONTRACT/41-ui-intent.md` — 归属 `MOD-UI` ｜ EVT-UI-001~099（已用 001~008）｜ `status=[契约已定]`（**B14 新建**，号段本批自声明，L10；**B15 补 006~008 创建/休息/加点意图**）

> **本组零 `API-UI-*`**（`MOD-UI` 纯只读、零写入口，`ADR-S-0003` D-2／`ADR-S-0021` D-2）；provides 只有八条意图事件（`EVT-UI-001~008`，B15 补创建/休息/加点三条；第三十六批同步）。意图是表现层 → 模拟层的**单向**通路，订阅方转调既有写入口，本组不新建任何写入口。

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-ACTION-SPEED` | `[已定 · 初值待校准]` | `EVT-UI-001 OnActionIntent` → 采集侧 `API-INP-001` | 动作意图，载荷零秒数（时长门控查表） |
| `INT-SAVE` | `[已定]` | `EVT-UI-004 OnSaveIntent` → `API-SAV-003`/`004` | 手动/读档；存档按钮亮灭只读 `API-SAV-007` |
| `INT-SLOT` | ⛔`[待立项 · 首版不实装]`（结构已交 B5） | `EVT-UI-005 OnSwapIntent` → `API-ITEM-020`→`API-INP-001`→`API-ITEM-007`/`008` | 先报价后起锁（`ADR-S-0021` D-5） |
| （地牢/死亡，无独立 `INT-*`） | ↑ `需/26-dungeon`／`需/11-world 第 6.2.3 节` | `EVT-UI-002 OnDungeonIntent` → `API-DUN-008`/`001`/`003`；`EVT-UI-003 OnDeathChoiceIntent` → `API-DUN-004` | UI 不自算保费/不判死亡；三选一唯一调用方仍是 `SEQ-EXTRACT` |
| ⛔ **HUD/界面清单/设置项** | 需求层 `[待系统设计]`（U 组） | 本组只定意图通路，界面内容不实现 | `OPEN-0249`（HUD）/`OPEN-0253`（设置）/`OPEN-0248`（键位）/`OPEN-0250`（镜头）/`OPEN-0251`（引导） |

### 需求层 `ADR-0028` 新立六接口 → 本层落点（2026-11-12 第二十七批同步）

> 需求层第二十七批一次性裁决 Q 组十六项，**新立 6 条 `INT-*`**。本表按 L1 只登记映射与落点，**不复述任何数值**；六条的定义体与验收条件均在需求层 `40-INTERFACE`。

| 上游 INT-* | 需求层状态 | 本层形态（具体号） | 备注 |
|---|---|---|---|
| `INT-CHUNK` | `[已定 · 边长初值待校准]` | `API-WRL-010` + `TYP-CHUNK-KEY` + `CAL-SPACE-CHUNK` | 见上第 31 组同条；生态刷新与存档 `ExploredChunks` 的分母自此有值 |
| `INT-WARMTH` | `[已定 · 后果数值待校准]` | `API-ITEM-010`（只读合计）+ **`API-ECO-THERMAL` 后果侧解除阻塞** + `DT_ItemCfg` 的 `CW-*` / `DT_EcoCfg` 的 `THERMAL-*` | **需求档合成方＝`MOD-ECO`**（↑ 需求层指派 `23-ecology`）、**后果定义源＝装备稿**，本层只转交：扣 HP → `API-CHT-DAMAGE`（类型「内部衰竭」）／扣压力 → `API-CHR-007`／移速 → `API-CHT-003`／豁免 → `INT-SAVE`。**首版验收第一条「极寒区冻伤曲线」自此可闭合** |
| `INT-WETNESS` | `[已定 · 首版最简]` | `API-ITEM-010` WP 合计 + `DT_ItemCfg` 的 `WP-*` | 首版**只做「湿透 → CW 归零」**；触发输入由 `MOD-ECO` 提供。**「背包非防水容器受潮」首版不实装**（体积轨顺延 `OPEN-0133`），不建字段 |
| `INT-DISEASE` | `[已定 · 后果数值待校准]` | **`API-FOOD-010` 饮水风险分支 + `API-BLD-020` 效果侧解除阻塞** + `DT_FacilityCfg` 防疫效果列 + `TYP-*` 疾病态（单一布尔 + 到期时刻） | 定义体 ↑ `需/21-building 第 4.10 节`。**单一离散状态**：不分病种、不叠加、不连续计量；五入口任一一次即解；**首版不做人际传染**。后果三项经 `API-CHR-007` 与 `API-CHT-003` 转交，本层不自建结算 |
| `INT-COMBAT-STATE` | `[已定 · 脱战秒数待校准]` | **`API-INP-005` 整条解除阻塞** + `DT_ActionCfg` 的 `COMBAT-*` + `TYP-COMBAT-STATE` | 三锚点进入、最后锚点后 N 秒脱战（N ↑ 需求层）；重甲持续时长为**派生绝对秒差不落盘**。`API-SAV-007` 来源单点归属不变。**首版验收不再只覆盖攻击执行期间** |
| `INT-WEAPON-DICE` | `[已定]` | **`API-CLS-008` 效果侧解除阻塞** + `DT_ClassCfg` 的 `MASTERY-*` | 玩家骰梯 ↑ `需/13-combat 第 2.3.10 节`；**与生物体型骰梯分立、禁止互引**。`36b` 不得新增或放大伤害骰规则 |

## 二、横切件（不属于单模块，落 `10-ARCH` / `60-DATA-MODEL`）

| 节点 | 落点 | 上游 |
|---|---|---|
| `RUN-WORLD-STATE`（writer=`MOD-WRL`，只存已探索区块集） | `60-DATA-MODEL/68-structs-ecology.md` 第 2.1 节（**B9 已交**，原预登记在 `62`、同批迁出；区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221`） | `INT-SAVE` `INV-07` `INT-ZONE-DIFFICULTY` |
| `RUN-ECO-POPULATION`（writer=`MOD-ECO`，种群／补刷／枯竭／采集节点；与上一行按 writer 分家＝`SEC-WORLD` 一面两节点） | `60-DATA-MODEL/68-structs-ecology.md` 第 2.2 节（**B9 已交**；上限／枯竭／可采／再生剩余**一律派生不落盘**，分母 ✅已解除〔`ADR-0028`〕`OPEN-0221`、值 ⛔`OPEN-0008`） | `INT-BODY-SIZE` `INT-SPOILAGE-MODEL` `INT-GAME-DAY` `INT-SAVE` `INV-07` `ADR-S-0015` |
| `RUN-GAME-CLOCK` `RUN-EXPIRY-QUEUE` | `60-DATA-MODEL/62-structs.md`（B2 已定，writer=`MOD-WRL`） | `INT-GAME-DAY` `INT-SAVE` |
| `RUN-CHR-ATTRIBUTES` `RUN-CHR-PRESSURES` | `60-DATA-MODEL/62-structs.md` 第 2.8/2.9 节（B3 已定，writer=`MOD-CHR`；档位与效果**不落盘**；**`DistributablePoints` 唯一 writer 由 B10 收窄为 `MOD-CHR`**，`MOD-CLS` 经 `API-CHR-014` 请求加点） | `INT-ATTR-MOD` `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-SAVE` |
| `RUN-CLS-PROGRESSION`（writer=`MOD-CLS`，逐角色一份） | `60-DATA-MODEL/69-structs-progression-input.md` 第 2.1 节（**B10 已交**＝`SEC-CLS` #16；等级上限／距下一级 XP／熟练加值／施法者类别／最高环位／能力剩余次数**一律派生不落盘**；**无发号器**、**零先攻字段**） | `INT-LEVEL-CAP` `INT-PROFICIENCY` `INT-HALF-CASTER` `INT-SAVE` `INV-07` `ADR-S-0016` |
| `RUN-INP-ACTION-GATE`（writer=`MOD-INP` **门控侧**，World 级一份；与上一行按 writer 分家＝两面同批一次版本递增） | `60-DATA-MODEL/69-structs-progression-input.md` 第 2.2 节（**B10 已交**＝`SEC-INP` #17；锁定态／战斗态／站定达标／执行剩余比例／冷却剩余**一律派生不落盘**、**零倒计时**；`CooldownEndByAction` 形状先交但 ✅已解除〔`ADR-0028`〕`OPEN-0237` **本批永不写入**） | `INT-ACTION-SPEED` `INT-STAND-STILL` `INT-SAVE` `INV-07` `ADR-S-0003` `ADR-S-0016` |
| `RUN-ECON-RELATION`（writer=`MOD-ECON`，World 级一份内含逐阵营条目；好感档/欠费/账单截止/戒备期/问询键/同盟挡袭/限购/任务键）🧊冻结保留 | `60-DATA-MODEL/71-structs-economy.md` 第 2.1 节（**B12 已交**＝`SEC-ECON` #19；F 档/缴费倍率/袭击概率/限购上限/账单金额**一律派生不落盘**；**无发号器**；金币 `GoldBalance` 在 `62` `RUN-CHR-ATTRIBUTES`，writer `MOD-CHR`；🧊 第三十一批冻结，落盘值中立、面与版本不变） | `INT-FACTION-DIPLOMACY` `INT-PRICE` `INT-SAVE` `INV-07` `ADR-S-0018` `ADR-S-0019` |
| `RUN-DUN-INSTANCE` `RUN-DUN-INSURANCE`（writer=`MOD-DUN`，World 级一份；实例种子/层序/房间装配/耗尽集/撤离点/入场时刻 + 保险涨价窗口/登记件/件数）+ `RUN-UNIQUE-MARKS`（一面两 writer：唯一清单 `MOD-ITEM`／首通鲸尸 `MOD-DUN`） | `60-DATA-MODEL/72-structs-dungeon.md` 第 2.1/2.2/2.3 节（**B13 已交**＝`SEC-DUN` #21 + `SEC-UNIQUE` #20；稀有度梯度/四路压力/撤离窗口/保费/收益基数**一律派生不落盘**；**无发号器**，战利品复用 `SEC-ITEM.NextInstanceId`；金币在 `62`、战利品本体在 `66`、HP/理智在 `65`/`62`） | `INT-ZONE-DIFFICULTY` `INT-DIE-ROLL` `INT-RARITY-LADDER` `INT-GAME-DAY` `INT-SAVE` `INV-07` `ADR-S-0020` |
| `RUN-CHT-VITALS` `RUN-CHT-MITIGATIONS` `RUN-RNG-STREAMS` | `60-DATA-MODEL/65-structs-combat.md`（B4 已定，writer=`MOD-CHT`；AC 合计/MaxHp/结果快照**不落盘**） | `INT-DAMAGE-PIPELINE` `INT-DIE-ROLL` `INT-AC` `INT-SAVE` |
| `RUN-ITEM-INSTANCE` `RUN-INVENTORY` `RUN-EQUIPPED` `RUN-SPOILAGE` `RUN-ITEM-PRESET` | `60-DATA-MODEL/66-structs-container.md`（B5 已定，writer=`MOD-ITEM`；负重合计/耐久上限/两台档/CW·WP·SC 合计/堆叠键**一律不落盘**） | `INT-WEIGHT-CAP` `INT-STACK` `INT-SLOT` `INT-INVENTORY` `INT-DURA-MODEL` `INT-SPOILAGE-MODEL` `INT-SAVE` `INV-07` |
| `RUN-FACILITY-INSTANCE` `RUN-FACILITY-SLOTS` `RUN-FACILITY-WEAR` `RUN-FACILITY-STORAGE`（writer=`MOD-BLD`）+ `RUN-CRAFT-SLOTS` `RUN-FOOD-MONOTONY`（writer=`MOD-FOOD`） | `60-DATA-MODEL/67-structs-facility.md`（B8 已定；口径在 `95-DECISION/51-ADR/ADR-S-0014-facility-production.md`；**状态档／进度／剩余工时／L2 余量／鲜度层／单调系数／F 档判定结果一律不落盘**） | `INT-FOOTPRINT` `INT-TIER` `INT-DRIVE` `INT-DURA-MODEL` `INT-CRAFT-MULT` `INT-SPOILAGE-MODEL` `INT-HUNGER-RATE` `INT-SAVE` `INV-04` `ADR-S-0014` |
| `TYP-*` 枚举全集 | `60-DATA-MODEL/61-enums.md`（B2 时间空间 · B3 属性压力 · B4 战斗与随机＝第 2.4 节 · **B5 物品与容器＝第 2.5 节十条** · **B6 内容表派生子集＝第 2.6 节十条**，其中 `TYP-HOSTILITY` 留接缝零成员 · **B8 设施与食物＝第 2.8 节** · **B9 生态＝第 2.9 节 `TYP-CARCASS-STAGE` 四成员** · **B10 成长与输入＝第 2.10 节四条**（`TYP-DIFFICULTY` 落盘／`TYP-CASTER-KIND`／`TYP-COMBAT-STATE` 只两成员 ✅已解除〔`ADR-0028`〕`OPEN-0238`／`TYP-ACTION-LOCK-STATE` 派生）；`TYP-HOSTILITY` 仍零成员、采集六路径与失温后果不建枚举；**B10 不建** `TYP-CLASS`／`TYP-SUBCLASS`／`TYP-XP-SOURCE`／`TYP-LEVEL`，`TYP-DIFFICULTY` ≠ `TYP-REGION-DIFFICULTY`；**B11 法术与增益＝第 2.11 节三条**（`TYP-BUFF-SLOT-KIND`/`TYP-BUFF-SOURCE`/`TYP-CONCENTRATION-STATE`）+ `TYP-EXPIRY-CATEGORY` 补 `RECOVERY`，法术/增益/环位不建枚举；**B12 经济与聚落关系＝第 2.12 节三条**（`TYP-PRICE-KIND`/`TYP-MERCHANT-KIND`/`TYP-RAID-TIER` 🧊冻结）；**B13 地牢与撤离＝第 2.13 节三条**（`TYP-DUN-ROOM-KIND`/`TYP-DUN-EXIT-KIND`/`TYP-DEATH-CHOICE`），层序/保险种类/唯一装备不建枚举；**B14 UI 意图＝`73` 第 2.3 节两条**（`TYP-UI-DUNGEON-KIND`/`TYP-UI-SAVE-KIND`），`TYP-COMBAT-STATE` 完整判据转正、HUD/设置项不建枚举） | 各 `INT-*` 取值域 |
| `DT_ItemCfg`（`ENC-*`／`WEAR-*`／`DURA-BAND-*`／`REPAIR-*`／`MAINT-*`／`STACK-*`／`PROJ-CAP-*`／`SWAP-*`／`SC-*` 九组行 + **四组空列接缝**） | `60-DATA-MODEL/66-structs-container.md` 第 4 节（B5 已定形状；**列与类型本批不变，⛔ 四组零值，其余行值由内容批次落表** —— `ARC-DATAPIPELINE` D-2） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0011` |
| `TYP-ITEM-ROW` `TYP-RECIPE-ROW` `TYP-FACILITY-ROW` `TYP-CREATURE-ROW` `TYP-SPELL-ROW` `TYP-FOOD-ROW` `TYP-EQUIP-ROW` + 内联 `TYP-ITEM-AMOUNT` `TYP-DROP-ENTRY`（需求层七类业务表逐列 → RowStruct 字段） | `60-DATA-MODEL/63-table-mapping.md` 第 2.1~2.8 节（B6 `[契约已定]`；**只交列与类型**，`slots` 不建字段、`exposure_delta` 不派生、`hostility` 零成员；**第二十八批同步 v2.1**：`TYP-EQUIP-ROW` 补五字段 `MaterialTier`/`Cw`/`Wp`/`Sc`/`Obtain`〔89→94 列〕+ spoils/shelf_life 驱动列口径 + 新接缝 `OPEN-0239`/`0240` 登记于第 3.2b 节；**七表行数据上游就绪**〔需求库 `ADR-0029`〕，`DT_*` 资产生成仍归 Windows 侧） | `需/30-DATA/30-SCHEMA.md`（v2.1）`INV-08` `ADR-S-0012` `OPEN-0008` `OPEN-0133` `OPEN-0239` `OPEN-0240` |
| `RUN-CONTENT-SNAPSHOT`（启动期一次成型的只读内容快照，不落盘） | `60-DATA-MODEL/63-table-mapping.md` 第 2.9 节 + `95-DECISION/51-ADR/ADR-S-0012-content-snapshot.md`（B6 `[契约已定]`；唯一 writer = `ARC-DATAPIPELINE`） | `INV-08` `INT-SAVE` `ADR-S-0006` `ADR-S-0012` |
| `DT_FacilityCfg`（`SCAN-*`／`BUILD-*`／`UPGRADE-*`／`DEMOLISH-*`／`PRODUCTION-*`／`WEAR-L3-*`（**带触发标签列**）／`STORAGE-ORDER-*`／`ASSESS-*` 八组行 + **三组空列接缝**）／`DT_FoodCfg`（`SPOIL-BAND-*`／`SPOIL-EXCEPT-*`／`MONOTONY-*`／`BURNT-*`／`MEAL-CAP-*`／`SATIETY-*`／`PREPROC-*`／`FLAVOR-*`／`RISK-*`／`INGEST-*`／`INGEST-INTERRUPT-*`／`HUNGER-EFFECT-*`／`METAB-*` 十三组行） | `60-DATA-MODEL/67-structs-facility.md` 第 3 节（B8 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；⛔`SLOWDOWN-*`＝`OPEN-0231`/`0232`、⛔`MEDICAL-*`＝`OPEN-0233`、⛔`RECOVERY-*`＝`OPEN-0026`、全部行值＝`OPEN-0008`） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0014` |
| `DT_EcoCfg`（`CORPSE-SPAN-*`／`CORPSE-STAGE-*`／`SPAWN-*`／`GATHER-*`／`REGEN-*`／`TRAIL-*` 六组行 + **两组空列接缝**） | `60-DATA-MODEL/68-structs-ecology.md` 第 3 节（B9 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；⛔`SEASON-YIELD-*`＝`OPEN-0222`、⛔`THERMAL-*`＝`OPEN-0229`、全部行值＝`OPEN-0008`、区块边长＝`OPEN-0221`） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0015` |
| `DT_ClassCfg`（`CLASS-*`／`CLASS-CAP-*`／`XP-*`／`XP-SRC-*`／`FEATURE-*`／`STYLE-*`／`SUBCLASS-*`／`PROF-*` 八组行 + **一组空列接缝**）／`DT_ActionCfg`（`ACTION-EXEC-*`／`ACTION-RELOAD-*`／`STAND-*`／`SWAP-LOCK-*`／`ACTION-INTERVAL-*`／`COMBAT-*` 六组行） | `60-DATA-MODEL/69-structs-progression-input.md` 第 3 节（B10 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；⛔`MASTERY-*`＝`OPEN-0236`、`ACTION-INTERVAL-*` ✅`OPEN-0237` 已决写入归后续批次、`COMBAT-*` 脱战秒数 ✅`OPEN-0238` 已决值 `[初值]`⛔`OPEN-0008`、全部行值＝`OPEN-0008`；**七类业务表里没有职业表**⇒ 这两张是本层技术配置表） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0016` `ADR-S-0021` |
| `RUN-SETTINGS`（writer=`MOD-UI`，进程级一份独立文件；`SettingsVersion`／`MasterVolume`／`KeyOverrides`／`UiPrefs`）+ UI 意图载荷（八条，临时不落盘；B15 补 006~008，第三十六批同步） | `60-DATA-MODEL/73-structs-ui-settings.md` 第 2.1/2.2 节（**B14 已交形状**；**独立文件、独立小版本、不进迁移链**，`ADR-S-0003` D-5／`ADR-S-0021` D-6；具体设置项 ⛔`OPEN-0253`、默认键位 ⛔`OPEN-0248`、UI 偏好 ⛔`OPEN-0249`；**难度不在此**〔属进度面 `RUN-SAVE-HEADER.Difficulty`，B7 D-8〕；**无发号器**） | `INT-SAVE` `INT-ACTION-SPEED` `INT-SLOT` `INT-COMBAT-STATE` `ADR-S-0003` `ADR-S-0021` |
| `DT_MgcCfg`（`SLOT-CAP-*`／`SLOT-RECOVERY-*`／`CONCENTRATION-*`／`BUFF-*`／`MEMORIZE-*`／`CD-*`／`SPELL-FLAG-*` 七组行） | `60-DATA-MODEL/70-structs-magic.md` 第 3 节（B11 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；`CONCENTRATION-*` 阈值行按 ✅`OPEN-0241` 已决填 20%（窗口组不再需要，单次不累计）、全部行值＝`OPEN-0008`/`OPEN-0021`；**七类业务表的 `SPELLS` 归 `63` 派生、不新建业务表**⇒ 本张是本层技术配置表） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0017` |
| `DT_EconCfg`（`FACTION-*`／`PRICE-*`／`BILL-*`／`RELATION-*`／`RAID-PROB-*`／`QUOTA-*`／`SCALE-*` 七组行 + **四组空列接缝**） | `60-DATA-MODEL/71-structs-economy.md` 第 3 节（B12 已定形状；**列与行 ID 形状本批定、值一律留空**，由内容批次落表 —— `ADR-S-0012` D-2；⛔`RAID-COMP-*`＝`OPEN-0137`/`OPEN-0138`、⛔`QUEST-*`＝`OPEN-0247`、⛔`DRIFT-*`＝`OPEN-0071`、⛔`PREMIUM-*`＝`OPEN-0052`、⛔`QUOTA-WINDOW-*`＝`OPEN-0246`、全部行值＝`OPEN-0008`；F 档阈值唯一权威在 `DT_FacilityCfg.ASSESS-*`，本表不建第二份；🧊 第三十一批关系/账单/袭击/限购/任务行组冻结，保留 `FACTION-*`/`PRICE-*`） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0018` `ADR-S-0019` |
| `DT_DunCfg`（`INS-LIFE-*`／`INS-EQUIP-*`／`GEN-*`／`ROOM-*`／`EXIT-*`／`PRESS-*` 六组行） | `60-DATA-MODEL/72-structs-dungeon.md` 第 3 节（B13 已定形状；**保险定价行写实**〔`INS-LIFE-*` 200/300+13%、`INS-EQUIP-*` 8%/15% 最多 2 件，`OPEN-0203` ✅用户拍板〕；生成规模/房间/撤离点/压力组合行值留空 —— `ADR-S-0012` D-2，⛔`GEN-*`/`ROOM-*`/`EXIT-*`/`PRESS-*`＝`OPEN-0008`；**掉落数值不在本表**，唯一源 `24-equip-item 第 4.6 节` 经 `TYP-CREATURE-ROW.Drops` 消费；本层技术配置表 B13 时**共十二张**，**B16 补 `DT_SaveCfg` 后共十三张**） | `需/30-DATA/30-SCHEMA.md` `ADR-S-0012` `ADR-S-0020` `ADR-S-0023` |
| `JOB-CLOCK-ADVANCE` `JOB-PHASE-TICK` `JOB-DAILY-TICK` `JOB-EXPIRY-TICK` `JOB-PRESSURE-TICK` `JOB-ACTION-TICK` **`JOB-RAID-ROLL`** + 帧预算五档 | `10-ARCH/13-tick-scheduling.md`（B2 已 `[契约已定]`；`JOB-PRESSURE-TICK` 由 B3 登记于第 3.2 节；**B4/B5/B8 各零新 `JOB-*`**——B5 只填 `EXP-SPOILAGE`，B8 新增 `EXP-BUILD`／`EXP-PRODUCTION`；**B10 新增 `JOB-ACTION-TICK`（T1、World 级）＝第六个、零新 `EXP-*`**；**B11 零新 `JOB-*`、新增 `EXP-RECOVERY` 第八类**；**B12 新增 `JOB-RAID-ROLL`（T3 相位档、进程级、每游戏夜判）＝本层第七个 `JOB-*`、零新 `EXP-*`**（账单复用 `EXP-BILL` 并写实；🧊 第三十一批冻结停跑），§3.2 预登记的「征税/洗劫队判定 T3」同批改留痕指向 §3 第七行；**B13 零新 `JOB-*`、零新 `EXP-*`**（地牢无周期节拍：生成/掉落/死亡全事件驱动，涨价窗口用绝对截止秒现算不投到期项，`ADR-S-0020`）；**B14 零新 `JOB-*`、零新 `EXP-*`**（UI 刷新事件驱动、采集/移动组件不进任务行、战斗态完整判据由锚点直调 + 现算派生，`ADR-S-0021` D-3/D-4），`ARC-TICK` D-1~D-9 一字未改，`ADR-S-0018` D-3） | `INT-GAME-DAY` `INT-ACTION-SPEED` `INT-SPELL-COOLDOWN` `INT-FACTION-DIPLOMACY` `ADR-S-0004` `ADR-S-0008` `ADR-S-0009` `ADR-S-0011` `ADR-S-0014` `ADR-S-0016` `ADR-S-0017` `ADR-S-0018` `ADR-S-0021` |
| `SEQ-DAILY-TICK` 日结算步序 | `50-SEQ/53-daily-tick.md`（B2 已定；S4 `API-CHR-DAILY` 已由 B3 写实，**S8 `API-SAV-DAILY` 已由 B7 写实**，**S2 `API-FOOD-DAILY`／S3 `API-BLD-DAILY`／S6 `API-BLD-DAILY-ASSESS` 已由 B8 写实**，**S5 `API-ECO-DAILY` 已由 B9 写实**，**S7 `API-ECON-DAILY` 已由 B12 写实**——**B5 不占步**，其周期项全数走到期队列；袭击每游戏夜判走 `JOB-RAID-ROLL` 相位档、不在本链；🧊 第三十一批冻结停跑） | `INT-DAILY-BALANCE` `INV-04` |
| `API-SAV-001~010` + `API-SAV-DAILY` + `EVT-SAV-001/002` 存档管线 | `10-ARCH/15-save-pipeline.md` 第 3 节（**B7 已 `[契约已定]`＝定义体在此，不在 31~38 任一契约组**；号段 `API-SAV-001~099`／`EVT-SAV-001~099` 由 B7 自己声明（L10），`MOD-SAV` 卡只指回本行） | `INT-SAVE` `INV-07` `INV-08` `ADR-S-0006` `ADR-S-0013` |
| `RUN-SAVE-HEADER` `RUN-SAVE-INDEX` `RUN-SETTINGS` + **存档面清单（manifest）** + **迁移级登记** | `10-ARCH/15-save-pipeline.md` 第 2 节（B7 已定；**2.1 已交 21 面**＝B2~B5 的十二面 + **B8 #13/#14** + **B9 #15**（一面两节点）+ **B10 #16/#17**（两面共用一次递增）+ **B11 #18**（一面两节点）+ **B12 #19 `SEC-ECON`**（🧊 冻结保留）+ **B13 #20 `SEC-UNIQUE`**（一面两 writer）／**#21 `SEC-DUN`**（一面两节点），**2.2 待交面清零**；**B14 #17 `SEC-INP` 加两战斗态锚点字段**（`LastCombatAnchorSimSeconds`／`CombatEntryAnchorSimSeconds`，`ADR-S-0021` D-4）；**B15 #3 `SEC-CHR-ATTR` 加 `HitDiceSpent`**（生命骰已用数，`ADR-S-0022` D-5）；**2.4 迁移级登记**：当前构建版本 = **9**，`Migrate_v1_to_v2`～`v7_to_v8` 均只补空集与初值，**`Migrate_v8_to_v9`（B15）补 `HitDiceSpent = 0`，无新发号器、不按等级反推**；面级版本冗余副本 **18 处**（B14/B15 均只加字段不新增面）；**`RUN-SETTINGS` B14 已定字段形状**（`73` 第 2.1 节，独立文件、独立小版本、不进迁移链，具体项 ⛔`OPEN-0253`/`OPEN-0248`）；清单是第四层 B16 的唯一输入面，新面三件套缺一即 `SEQ-BOOT` 断言） | `INT-SAVE` `INV-07` `ADR-S-0006` `ADR-S-0012` `ADR-S-0013` `ADR-S-0014` `ADR-S-0015` `ADR-S-0016` `ADR-S-0017` `ADR-S-0018` `ADR-S-0020` `ADR-S-0021` `ADR-S-0022` |
| **`TYP-SAVE-SLOT-LAYOUT` `TYP-SAVE-INDEX-LAYOUT` `TYP-SAVE-SETTINGS-LAYOUT` `TYP-SAVE-CFG-ROW`（第四层派生视图，术语 `DB-*`）** | `60-DATA-MODEL/74-schema-derivation.md`（**B16 已交**：`DB-SLOT` = header + **21 面**按面 ID 序、`DB-INDEX`/`DB-SETTINGS` 各自独立文件；**187 项持久化字段双向对账**〔含内联成员与 **18 处**版本副本；第三十六批更正原"193"含设置面旧口径〕+ v1→v9 迁移对账 + `GWT-SCHEMA-01~08`；**派生视图不是第二事实源**——字段类型/取值域权威仍在 `62`/`65`~`73`，槽内名照抄 `UPROPERTY`；**首版无数据库、零 SQL DDL**，载体 `USaveGame` 二进制槽；**`DT_SaveCfg` 第十三张技术配置表**〔`SAVE-GATE-*` 行组，闭合 B7 遗留，行值 ⛔`OPEN-0008`〕；**本批零字段增删 ⇒ `schema_version` 保持 9**） | `INT-SAVE` `INV-07` `INV-08` `ADR-S-0006` `ADR-S-0013` `ADR-S-0023` |
| `ARC-RNG` 随机性架构（分域流 + 种子三级来源 + 拒绝采样） | `10-ARCH/16-determinism-rng.md`（B4 已 `[契约已定]`；唯一入口的**契约正文**仍在 `30-CONTRACT/33`） | `INT-DIE-ROLL` `INT-SAVE` `ADR-S-0010` |
| `SEQ-BOOT` `SEQ-LOAD` `SEQ-SAVE-WRITE` / `SEQ-CHAR-CREATE` | `50-SEQ/51-boot-load.md`（**前三条 B7 已 `[契约已定]`**：启动期快照成型与三条断言＋面清单自检、读档三段十二步、写盘七步＝全工程唯一 `Flush` 点；启动断言的技术配置表数**十三张**，B16 补 `DT_SaveCfg`）｜**`SEQ-CHAR-CREATE` B15 已转正**（`50-SEQ/52`：创建五步 C1~C8 + 初始面注入 + 角色 Pawn 生成 + **五条基础链贯通判据**；原"归 B10/未开工"留痕不删，`ADR-S-0022` D-1/D-2/D-7） | 五条基础链 · `INT-SAVE` `INV-07` `ADR-S-0012` `ADR-S-0013` `ADR-S-0022` |
| `SEQ-REST` 休息结算步序 | `50-SEQ/57-rest-flow.md`（**B15 新建**：短休 S1~S6／长休 L1~L9；恢复经 `API-WRL-008` 快进 + `JOB-PRESSURE-TICK` 补算、**零新 `JOB-*`/`EXP-*`**；长休按序直调 `API-CLS-011(LONG)` 与 `API-MGC-005` 长休批量，**增益/专注清空沿用既有 `EVT-CHR-002` 订阅**；生命骰经 `API-CHR-016`） | `INT-HUNGER` `INT-VIGOR` `INT-SANITY` `INT-SPELL-SLOT` `INT-SAVE` `INV-02` `ADR-S-0009` `ADR-S-0022` |
| `SEQ-ATTACK` 命中流程步序 | `50-SEQ/54-attack-resolve.md`（**B15 整链转正**：`API-CHT-006` 按 `OPEN-0224` 已决写实〔五条合成、「大失误」作废〕⇒ A1~A8 与 F1~F6 全链可交；`TYP-ATTACK-INTENT` 加实例号两列；`CRIT-*` 行值仍 ⛔`OPEN-0008`；战斗态完整判据 B14 已交。全库唯一随机入口 `API-CHT-DIE`、唯一伤害入口 `API-CHT-DAMAGE`、击杀沿只调一次 `API-ECO-003`、投射物消耗只调一次 `API-ITEM-017`） | `INT-DIE-ROLL` `INT-DAMAGE-PIPELINE` `INT-AC` `INT-PROJECTILE` `INV-01` `INV-02` `ADR-S-0016` `ADR-S-0022` |

## 三、注册表自检（每次改完跑）

```bash
cd ~/Desktop/暗窖求生-系统设计文档库
python3 tools/check.py --registry     # 上游 INT-* 全覆盖 / 无孤儿 / 号段无冲突
```

- 覆盖判据：需求层 `40-INTERFACE` 每个**未作废** `INT-*` 在本表 ≥1 行。
- ⛔ 判据：本表每行的"需求层状态"必须与需求层实点一致（**状态漂移是本层最危险的病**）。
