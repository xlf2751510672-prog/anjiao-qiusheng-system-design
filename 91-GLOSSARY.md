<!--HEAD id="DOC-GLOSSARY" kind="rules" status="框架已定" max_lines="140"
  upstream="INT-STACK INT-SLOT INT-FOOTPRINT INT-GAME-DAY INT-DIE-ROLL INT-DAMAGE-PIPELINE FORM-STACK-01 INT-DAMAGE-TYPE INT-WEIGHT-CAP INT-DURA-MODEL INT-SPOILAGE-MODEL INT-QUALITY-TIER INT-SAVE INT-DRIVE INT-TIER INT-CRAFT-MULT INV-07"
  req_src="需/02-GLOSSARY.md 需/10-CORE/11-world.md 第 6.2.4 节"
  provides="-" consumes="-"
  load_with="00-ENTRY" blocks="-"
-->

# 91-GLOSSARY · 本层术语增量与口径差异

> **只收本层新词**。需求层已裁决的词（尤其 `格` 三义、`份/个/kg/金币/日`）以 `需/02-GLOSSARY.md` 为准，本文件**不复述其定义**，只登记本层因工程需要新增的说法，以及"需求层的一个词在本层拆成几个技术对象"的对应关系。
> 需求层 R7 判定：本层新词若与本层之外（需求层）同形且异义 → 必须改名，不许靠上下文消歧。

## 一、本层新增术语

| 术语 | 本层含义 | 不是什么 |
|---|---|---|
| **施工包（WP）** | 一次会话的固定加载清单 + 行数预算（`90-LAYER-RULES` 第三章） | 不是需求层的"任务简报"（那个不落盘）；本层 WP 是**表**，简报是**单次填好的实例** |
| **自足头（HEAD）** | 文件第 0 节的 `<!--HEAD ... -->` 块，声明身份/上游/依赖/预算 | 不是文档摘要，是机器读的装配信息 |
| **接缝（seam）** | 需求层未定处，本层预留的调用点/字段位（带 `⛔OPEN`） | 不是"待定规则"。接缝可以有实现形状，**不可以有实现值** |
| **号段** | 某命名空间预留给某模块的 ID 区间（如 `API-ITEM-001~099`） | 不是已分配的 ID。分配即登记，永不改派 |
| **频率档** | 本层调度的五档节拍 `T0 帧内 / T1 10Hz / T2 1Hz / T3 游戏节拍 / T4 事件驱动`（`ADR-S-0004`，预算为 `[技术值]`） | 不是需求层的"游戏日/小时"，那是 `↑ INT-GAME-DAY`，本层只是消费；每个 `JOB-*` 必须声明落在哪一档 |
| **快照（snapshot）** | 供 UI/AI 读取的只读**运行时状态**副本（`RUN-*` 的读数） | 不是存档。存档走 `RUN-*` → 第四层；也不是下一条的**内容快照**——两者一个随玩局变、一个随包静态，词形相同而义异（R7），必须带限定语使用 |
| **内容快照（`RUN-CONTENT-SNAPSHOT`）** | `SEQ-BOOT` 里由每张 `DT_*` 一次性转出的**不可变静态内容**集合，按 `FName` 行 ID 索引、只暴露 `const` 读数（`ARC-DATAPIPELINE` D-3、`ADR-S-0012` D-2） | 不是运行时状态副本（那个随玩局变、要进存档）、不是 `UDataTable*` 引用（交出表对象 = 交出改表入口，违 `GWT-DATA-02`）、不进存档（`GWT-DATA-06`） |
| **权威（authority）** | 某字段/判定唯一的写入方模块 | 与需求层"唯一数值源"同构，但指**运行时写入权**，不是文本归属 |
| **灰盒（greybox）** | 用引擎默认几何 + 正确尺寸/碰撞表达的"能玩但不好看"资产（`ADR-S-0007` D-3 的 L0/L1 档） | 不是"临时凑数后删掉的东西"。灰盒是**永久保留的回退档**，资产缺失时运行时自动落回它 |
| **绑定键（`asset_id`）** | 内容行 ↔ 呈现资产之间唯一的引用符号 | 不是资产路径，不是 `UObject` 引用。改外观 = 改绑定，**永不**改代码（`60-DATA-MODEL/64`） |
| **资产台账（ledger）** | 记录每行内容当前处于哪一档、缺哪些呈现槽的只读快照 | 不是美术排期表。它只回答"还剩多少方块 / 哪个系统还全是方块" |
| **原子替换** | 一次替换只产生"资产文件 + 绑定一行 + 台账一行"的 diff | 不是"顺手把逻辑也改一下"。diff 里出现代码或数值 = 违规（`ADR-S-0007` D-6） |
| **装配根（composition root）** | 唯一把 `AnjiaoSim` 实现注入 `AnjiaoCore` 接口的地方（`AnjiaoGame`） | 不是业务逻辑宿主。它只装配，出现规则即违 B-4 |
| **冒烟构建（smoke）** | 提交前跑一次的 `Build.bat` + `RunUAT BuildCookRun` 组合 | 不是完整回归。判据只有"能编译、能起、能进主界面、GWT 用例可跑"（`10-ARCH/17` 第 5 节） |
| **回填实测** | 文档里钉了版本钉子后，装机时把**真实版本号**写回该列的动作 | 不是"我记得是多少"。列未填满 = 工作站准备未完成（GWT-TOOL-02） |
| **模拟秒（`SimSeconds`）** | 全库唯一的时间真源：累计的模拟经过秒数（`ADR-S-0008` D-1，`RUN-GAME-CLOCK`） | 不是引擎实时秒、不是 `double`、不是"游戏时"。日序/时刻/相位/季全部**从它算出**，绝不另存一份 |
| **相位窗口** | 某相位在**给定游戏日内**的起止时刻（`API-WRL-006` + `CAL-PHASE-*` 表行） | 不是常量、不是代码里的 6/18/21 点。跨日界的相位（首版口径无此情况）按"先尾后头"两段拼，**不在代码里造第三种表示** |
| **绝对截止时刻** | 周期/延时事项的唯一登记形式：一个 `SimSeconds` 值（`API-WRL-007`、`RUN-EXPIRY-ENTRY.DeadlineSimSeconds`） | 不是倒计时、不是"还剩几秒"。暂停即自然冻结，读档无需重建计时器 |
| **统一到期队列** | 按截止时刻排序的到期项集合，由 `JOB-EXPIRY-TICK` 驱动、按 `EXP-*` 类别回调各权威模块 | 不是"各模块自己的计时器之和"。它只判到没到，**不含任何规则** |
| **快进（catch-up）** | 把时钟推进到目标时刻时**逐段跑同一条结算链**（`API-WRL-008` → `SEQ-DAILY-TICK`） | 不是"跳过结算"、不是乘一个系数。快进 N 日的结果必须与逐帧推进 N 日逐项相等（GWT-TICK-04）；**离线时间不推进** |
| **区块键（`FAnjiaoChunkKey`）** | 世界坐标 → 大格（管理/持久化单元）的整数键，边长来自 `CAL-SPACE-CHUNK` 表行 | 不是需求层的「格」（那是三义，见 `需/02-GLOSSARY` 与本文件第二章）；边长**未立项**（`✅已解除〔`ADR-0028`〕OPEN-0221`），故本层只定形状不定值 |
| **派生档位机** | 本层三条压力状态机（`SM-HUNGER`/`SM-VIGOR`/`SM-SANITY`）的形态：态 = 当前值查 `DT_PressureCfg` 阈值行算出的**标签**，迁移的唯一意义是**沿**（`EVT-CHR-001` 的发布点）（`ADR-S-0009` D-2） | 不是"把当前档存起来"。存档 = 第二事实源，读档后必然与真实值不一致；`RUN-CHR-*` 出现 `Band`/`Effects` 字段即为违例 |
| **批量补算** | 周期规则的一次推进算法：`n = floor((SimSeconds − LastApplied)/Period)`，**一次应用 n 次**再把 `LastApplied += n × Period`（`ADR-S-0009` D-1） | 不是 `while (还有时间) 扣一次` 的逐次循环（长休一夜会转上万次），也不是"乘一个系数"。掉帧、快进、读档三条路径共用同一段代码 |
| **next-due（下次到期时刻）** | 每条周期规则在 `RUN-CHR-PRESSURES` 里只存的**一个绝对模拟秒**（`PRS-PERIOD-*` 行的载体） | 不是倒计时、不是"距下次恢复还有几秒"。与 `ADR-S-0008` D-5 同构，暂停即自然冻结 |
| **压力闸门** | `API-CHR-007` 的别称：全工程**唯一**"某档压力导致能不能做某事"的位出口（阻断/降效/劣势位集合） | 不是"各消费方自己去比阈值"。消费方比较阈值 = 同一规则两地实现（`SEQ-DAILY-TICK` I-10），`GWT-CHR-03` 是可 grep 的判据 |
| **池贡献项（`TYP-SANITY-CONTRIBUTION`）** | 理智四池的存储单元（`Pool`/`Value`/`Mode`/`SourceId`/可选到期），**列表本身是事实源**，"每池最优"只是可重算缓存（`ADR-S-0009` D-3） | 不是"理智值的一个加数"。若实现成直接写进总值，那条来源一消失就找不到该退到哪一档（`GWT-ATTR-06`） |
| **定点累加器** | 恢复量除法余数的存储形态：`int32` 分子/分母累计，**攒满 1 点才进位**（`ADR-S-0009` D-5） | 不是 `float` 余数（浮点会让同种子两次跑差 1 点）。它同时是 `OPEN-0223` 三种取整口径的**共同容器**：裁决后只改 `RoundingMode` 一列 |
| **注入式修改器（`API-CHR-004`）** | 属性加值的登记动作：本模块只入列表并要求 `SourceId` 唯一，**合算语义交给 `MOD-CHT` 的叠加服务**（`ADR-S-0009` D-4） | 不是"本模块算好了再存结果"。列表内出现 `Order`/`StackRule` 字段 = 把 B4 的规则偷抄进 B3（R1/L1） |
| **随机域（`TYP-RNG-DOMAIN`）** | 一条独立随机流水的身份（`COMBAT`／`LOOT`／`SPAWN`／`GENERATION`／`SAMPLING`），域种子由 `BaseSeed` + 域序数一次性派生（`ARC-RNG` 1.2） | 不是"模块 ID"、不是"调用方名字"；新增域 = 存档迁移（补一条计数），不是加个字符串 |
| **流水步数（`DrawsUsed`）** | 某域已消耗的抽取次数；一次掷几颗就加几，优势/劣势恒为 2（`ARC-RNG` 1.3） | 不是全局计数器、不是"随机数版本号"。不落盘则读档后重放旧序列，玩家可用存档刷暴击 |
| **拒绝采样** | 把一个定长随机词无偏地映射到 `[1, M]` 的手法（`ARC-RNG` 1.3） | 不是"多掷一次看是否有效"、不是 `% M`。目的是**换面数不换实现**，用例可跨面数复用 |
| **同步纯链（管线）** | `API-CHT-DAMAGE` 的执行形态：调用返回即终态，`MOD-CHT` 因此零 `JOB-*`（`ADR-S-0010` D-2） | 不是"性能更好"。是"命中与倒下的因果不许跨帧"与"快进等价"两条判据的唯一实现方式 |
| **决胜键（`InjectedAtSimSeconds` + `InjectionSeq`）** | "同目标同类型取较新注入的一条"的可重放实现：先比绝对模拟秒，相等再比单调序号（`ADR-S-0010` D-5） | 不是数组尾索引、不是注册先后、不是指针地址——四者读档后都可能与真实顺序不一致 |
| **千分比定点** | 比率型加值与倍率的存储形态：`int32` 表示千分之几，乘法链按 `SourceId` 字典序枚举（`ADR-S-0010` D-4） | 不是 `float` 百分比（浮点会让同种子两次跑差出点数）；字典序是为整型除法的舍入定序，不是审美 |
| **逐池明细（`TYP-STACK-DETAIL`）** | 叠加求值输出的一部分：胜出行 + 被压制的行集合，使"同型词条互相压制"可向玩家解释 | 不是"最终值"、不是调试日志。需求层 `FORM-STACK-01` 的"须向玩家可解释"就是靠它落地 |
| **暴击档接缝（`DT_CombatCfg.CritRule`）** | `OPEN-0224` 在本层的形状：六个开关全部做成表列，**列空即启动断言** | 不是"还没填的默认值"。填它 = 需求层关闭该号之后的动作，本层无权填（L3） |
| **堆叠键（`TYP-STACK-KEY`）** | "这两件能不能并成一堆"的唯一判据：`(RowId, Quality, DuraState)` 三段（`ADR-S-0011` D-2） | 不是内容行 ID、不是名字、不是重量。三段任缺一段即启动断言；`Quality` 是否参与 = `OPEN-0066`，接缝列 `STACK-KEY-*` |
| **实例号（`InstanceId`）** | 逐件身份：`int64` 单调发号，发号器随 `RUN-ITEM-INSTANCE` 落盘（`ADR-S-0011` D-7） | 不是数组下标、不是 `UObject` 指针、不是 `FGuid`。前三者读档后都会改号，而 `RUN-SPOILAGE`／耐久／预设全靠它寻址 |
| **双轴（工具次数轴 / 武器百分比轴）** | 损耗的两套计量：工具类扣**整数次数**、武器类扣**千分比**（`ADR-S-0011` D-3） | 不是"耐久统一换算成一个数"。混用即丢余数（`OPEN-0230` 卡的就是 `TOOL_USE` 这一路走哪根轴） |
| **贡献项 ≠ 闸门** | 超重、损毁这类"能不能做某事"的结论，本模块只出**比率/状态贡献项**，闸门在 `API-CHR-007`／`API-CHT-*`（`ADR-S-0011` D-4） | 不是"再加一个入口位"。`IMMOBILE` 表达为千分比 **0** 的一条比率贡献项，而不是第二个开关；两处各判一遍 = 第二事实源 |
| **空列接缝（`DT_ItemCfg`）** | B5 四组列：`CW-*`／`WP-*`（✅已解除〔`ADR-0028`〕`OPEN-0229`）、`TOOL-WEAR-*`（✅已解除〔`ADR-0028`〕`OPEN-0230`）、`MITIG-*`（✅已解除〔`ADR-0028`〕`OPEN-0226`）、`PROJ-CAP-*`（⛔`OPEN-0026`） | 与 `CritRule` 同型：**列空即 `SEQ-BOOT` 断言并报号**，本层一行不填（L3） |
| **存档面（`SEC-*`）** | 一组同 writer 的 `RUN-*` 在一个存档槽里的**落盘单元**（`10-ARCH/15` 第 2 节清单的行）；已交 **21 面**（B2~B5 十二 + B8 #13/#14 + B9 #15 + B10 #16/#17 + B11 #18 + B12 #19 + **B13 #20 `SEC-UNIQUE`／#21 `SEC-DUN`**）；**待交面清零**（B13 起；原写"19 面 + 待交 2 面"是 B12 口径，B16 校正留痕）。**B14/B15 只加字段不新增面**，当前 `schema_version` = **9**。**一面可多节点**（按 writer 分册，B8 `SEC-FACILITY` 四节点／B9 `SEC-WORLD` 两节点先例）；**同批两面可共用一次版本递增**（B8 与 B10 两次先例） | 不是模块、不是结构体、不是"存档文件夹"。新增一面必须同批交**三件套**（清单行 + `schema_version` 递增 + 该级迁移函数），缺一即 `SEQ-BOOT` 断言（`ADR-S-0013` D-3） |
| **第四层派生视图（术语 `DB-*`）** | 存档槽的**逻辑布局**，落 `60-DATA-MODEL/74`（B16）；**节点 ID 走既有 `TYP-*`**：`TYP-SAVE-SLOT-LAYOUT`（header + 21 面）／`TYP-SAVE-INDEX-LAYOUT`／`TYP-SAVE-SETTINGS-LAYOUT`／`TYP-SAVE-CFG-ROW`；**`DB-SLOT`/`DB-INDEX`/`DB-SETTINGS` 只是术语泛称、不是新 ID 命名空间**（L10 白名单一次锁死）；每字段只给**指回指针**，类型与取值域的权威仍在 `62`/`65`~`73`（`ADR-S-0023` D-1） | **不是数据库表**（首版无数据库，载体是 `USaveGame` 二进制槽）、**不是第二套字段名**（槽内名照抄 `UPROPERTY`）、**不含 SQL DDL**；SQLite 只是预留升级路径，届时物理表由它派生 |
| **面清单（manifest）** | "存档里有哪些面、谁是 writer、哪批交、迁移函数谁写"的唯一权威表，也是**第四层（B16）的唯一输入面** | 不是目录、不是索引文件（那是 `RUN-SAVE-INDEX`，只管"有哪些槽"）。`60-DATA-MODEL` 与 B16 都指向它，**不各写一份** |
| **一致点（consistency point）** | 上一次 `SEQ-SAVE-WRITE` W6 成功落盘时的全部状态；链内（`SEQ-DAILY-TICK` S1~S8）**禁止**调用任何存档写入口 | 不是"每帧"、不是"S8 内部"、不是"退出时"。崩溃后回到的一致点只能是它（`50-SEQ/53` 第 3 节） |
| **幂等键（存档侧）** | `API-SAV-001 RequestSave(Trigger, Key)` 的 `Key`：一个 `SimSeconds` 值（实时档例外，用进程内单调序号且**不落盘**）；同键重复投递只保留一条 | 不是"今天存过了吗"的布尔位（读档后不可靠），也不是触发种类。拂晓的 `PHASE_CHANGE` 与 `DAILY_ANCHOR` 同刻 ⇒ **键相等 ⇒ 只写一次盘、槽只轮转一格**（`GWT-SAV-01`） |
| **迁移链（migration chain）** | 从档内 `schema_version` 逐级升到当前版本的纯函数序列 `Migrate_vN_to_vN+1`；**只进不退、禁跳级、禁降级**，体内不掷骰／不结算／不发 `EVT-*` | 不是"版本转换器"、不是 JSON 中转（`ADR-S-0006` D-1 已定 JSON 单向）、不是一套按结构分派的并行迁移（那是被否决的备选 A）。同一旧档升级 N 次结果逐项相同 |
| **版本冗余副本** | `62`/`65`/`66`/`67`/`68`/`69`/`70`/`71`/`72` 里 **18 处**逐结构 `SchemaVersion`（B7 七处 → B8 八 → B9 十 → B10 十二 → B11 十四 → B12 十五 → **B13 十八**；B14/B15 只加字段不增副本，**B16 对账校正**，逐分册明细见 `74` 第 3.1 节）的**新语义**：写档时由 `MOD-SAV` 从 `RUN-SAVE-HEADER.schema_version` 盖章，读档只做"≠ header 即断言报号"的自检 | **不是**该结构的独立版本号、**不参与**迁移分派（`ADR-S-0013` D-1）。全局只有一个版本键；计数权威在 `10-ARCH/15` D-2，本行只作提示 |
| **终结档（`TERMINATED_READ_ONLY`）** | 硬核死亡后由 `API-SAV-009` 转成只读的纪念槽：可列、可读 header、**拒绝 `API-SAV-004` 载入** | 不是删除、不是另存新档、不是"难度选项"。`bTerminated` 与 `Difficulty` 都在 header（属**进度面**，因为死亡后果随难度不同 ⇒ 不能进跨存档共用的设置面） |
| **损耗层 L2／L3（记号冲突）** | 需求层 `21-building` 并存两套 `L` 记号：**升级线 `L1~L23`**（设施等级）与**损耗层 `L1/L2/L3`**（其中损耗层 L1 已由 `ADR-0006` 取消 ⇒ 本层只有两层）；本层一律写"损耗层 L2"／"火源线（L1 线）" | **禁止裸写 `L1`／`L2`／`L3`**（↑ `需/21-building 第 4.0.5 节` 命名冲突警示）。损耗层 L2 = 运转耗材（"槽空了就不出活"，**零字段**、只读库存）；损耗层 L3 = 状态衰减（逐维度独立数值，唯一 writer = `API-BLD-014`） |
| **停产（派生态）** | "这座设施现在出不出活"的结论，由守卫现算：**损耗层 L2 槽空 ∨ 损耗层 L3 衰减到停**（`ADR-S-0014` D-3） | **不是状态位、不落盘、不进 `SM-FACILITY-STATE` 的四态**。落盘即第二事实源，且读档后与库存／L3 值可能对不上（`GWT-BLD-03`） |
| **设施实例号（`FacilityInstanceId`）** | 设施身份 = `int64` 单调实例号 + `FName` 行 ID；**第二台发号器** `NextFacilityInstanceId`，与 `SEC-ITEM.NextInstanceId` 各自单调、互不影响（`ADR-S-0014` D-4） | 不是格键、不是数组下标、不是 `TObjectPtr<AActor>`。**备选 E「用格键当身份」已否决**（一座设施可跨多格、可被拆除后原格再建 ⇒ 格键会复用旧身份）。`MOD-BLD` 是**设施 Actor** 的唯一 `SpawnActor` 调用方（**B10 收窄**：角色 Pawn 归 B15、怪物与地牢物件归 B13；全工程口径只剩"`AnjiaoSim` 内零 spawn"） |
| **来源行 ID 接缝（`SlowdownSourceRowId`）** | B8 的"只准交一半"形状：**读写来源行 ID 可交实装**，倍率值与作用轴 ✅已解除〔`ADR-0028`〕`OPEN-0231`／`OPEN-0232` ⇒ `SLOWDOWN-*` 组**零字段** | 与 `CritRule` 同型但多一层：**行 ID 为空是合法态**（＝无仓储减缓、无仓储路径照常可跑）；一旦要向 `SLOWDOWN-*` **取值**而列为空 ⇒ `SEQ-BOOT` 断言并报号（`GWT-BLD-07`），不得按默认值继续 |
| **尸体四阶段（`TYP-CARCASS-STAGE`）** | 新鲜／待腐／腐坏／白骨四档，**阶段 = `f(now, Deadline, span)` 纯派生**（span = 体型档 `CORPSE-SPAN-*` × 减缓，野外空减缓）；结算唯一入口 `API-ECO-CARCASS`（`EXP-SPOILAGE` 的 `Settler = MOD-ECO` 回调，镜像 `API-FOOD-013`、不经 `EVT-ITEM-004` 订阅）（`ADR-S-0015` D-2） | 不是存档字段、不是死亡时刻计数器。`RUN-*` 出现 `CarcassStage`/`DeathSimSeconds` 即违例；**到白骨仍持久不删实例**（取空判定需骨架在）；**基地卫生"每晚扣理智"已取消**（`OPEN-0234`），四阶段计时与卫生惩罚解耦 |
| **区块种群（`RUN-ECO-POPULATION`）** | 按区块键 × 物种行 ID 存的**聚合计数**（当前数 + 补刷/枯竭绝对秒 + 窗口击杀计数），上限/枯竭/可采一律派生；补刷走 `EXP-RESPAWN`（`ADR-S-0015` D-3） | 不是逐生物个体实例（**无发号器**，养殖个体归后续批次）；区块边长 ✅已解除〔`ADR-0028`〕`OPEN-0221` ⇒ 分母待回填、密度不可算，但键形状与存档面已交（`SEC-WORLD` #15，writer `MOD-ECO`；探索面 `RUN-WORLD-STATE` writer `MOD-WRL`） |
| **失温档接缝（`API-ECO-THERMAL`）** | B9 的"只准交一半"形状：消费 `API-ITEM-010` 的 CW/WP 合计 + 环境需求档**比较形状可交**，失温四档后果 ✅已解除〔`ADR-0028`〕`OPEN-0229` ⇒ `THERMAL-*` 组**零值**、不建 `TYP-CW-BAND`/`TYP-WETNESS` | 与 `CritRule`/`SlowdownSourceRowId` 同型：缺值即 `SEQ-BOOT` 断言报号，**不得按"需求档 = 0"续跑**（那等于宣布永不失温）；后果侧不动 `API-CHR-007` 三压力闸门 |
| **门控侧 / 采集侧（`MOD-INP` 一分为二）** | 一个逻辑模块两个物理宿主：**门控侧** = `AnjiaoSim` 的 `UAnjiaoActionGateSubsystem : UTickableWorldSubsystem`（持 `RUN-INP-ACTION-GATE`、六条 `API-INP-*` 全在此、跑 T1 `JOB-ACTION-TICK`）；**采集侧** = `AnjiaoPresentation` 的 `UAnjiaoInputCollectorComponent`（Enhanced Input 绑定，**零 `RUN-*`、零 `API-*`**，只把按键译成 `TYP-ACTION-INTENT` 后调一次 `API-INP-001`）（`ADR-S-0003` D-1） | 不是"输入模块 = 表现层"、也不是"输入模块 = 模拟层"。**秒数与判定一律在门控侧**：采集侧带秒数就等于把规则搬进可被裁剪的表现层（Shipping 无 UI 的自动化测试跑不了规则）。门控是 **World 级不是 GameInstance 级**（进地牢不换 World，`ARC-TOPOLOGY` D-4）⇒ `ARC-OWNERSHIP` D-2 白名单零新增 |
| **动作锁定态 ≠ 战斗态** | 两个**互不等价**的派生读数：`TYP-ACTION-LOCK-STATE`（`IDLE`/`LOCKED`，由 `ActiveActionRowId` 是否为空派生，`API-INP-003`）↔ `TYP-COMBAT-STATE`（`OUT_OF_COMBAT`/`IN_COMBAT`，`API-INP-005`，判据 ✅已解除〔`ADR-0028`〕`OPEN-0238`） | **不是同一个状态位、不许互推**。采集/制作/换装也持锁但**不算战斗中**；被怪追击时**没持锁也可能在战斗中**。两者都不落盘（`40-STATE/43` 零持久化字段）；`API-SAV-007` 只读战斗态那一位，**不读锁定态** |
| **执行窗口 ≠ 攻击间隔（两个互不合成的绝对截止时刻）** | `ExecEndSimSeconds`（这一次动作做完的时刻，**恒定、不接受任何比率项**）↔ `CooldownEndByAction[动作行]`（下一次能再出手的时刻，加速类效果**只缩这一段**）（`ADR-S-0016` D-1，↑ `需/13-combat:89`/`:90`） | 不是"一个总时长拆两半"、不是同一个字段。**加速不缩执行**（否则动作动画与判定会脱节）；✅已解除〔`ADR-0028`〕`OPEN-0237`（基准值与合成式两读互斥）⇒ 冷却表**本批永不写入**，首版只有执行窗口。⛔`OPEN-0205` ⇒ 执行/冷却/收招**不拆三段** |
| **战斗态下界口径（B10 的"只交一半"）** | `API-INP-005` 唯一可实现的进入条件 = **门控持锁 ∧ `ACTION-EXEC-*.bIsAttack`**；脱战延迟／受击锚点／索敌锚点 ✅已解除〔`ADR-0028`〕`OPEN-0238` ⇒ `DT_ActionCfg.COMBAT-*` **整组空列**、不建脱战计时字段 | 与 `CritRule`/`SlowdownSourceRowId`/`API-ECO-THERMAL` 同型但**方向相反**：那三处是"缺值即断言"，本处是**缺值时退到一个可证明成立的下界**（"我正在出手"必然在战斗中）。⇒ `INT-SAVE` 硬规则①首版覆盖面**窄于需求层意图**（两次攻击之间仍可存档），是**已报用户的验收报告项**，不是本层可填的规则 |
| **一次性经验键（`OnceXpKeys`）** | 四条一次性经验来源（配方／设施／地牢房间／群系）的**已授予键集**，键 = `XP-SRC-*` 行 ID × 对象行 ID；**集中存在 `RUN-CLS-PROGRESSION` 一处**，`GrantXpOnce` 靠它幂等短路（`ADR-S-0016` D-8 推论五） | 不是四家调用方各存一份"我给过没"（那是四份事实源）；不是可减的计数（**只增不减**）。可重复来源（击杀等）走 `GrantXp(SourceRowId, Times)`，**不进本键集** |
| **难度（`TYP-DIFFICULTY`）≠ 区域危险档（`TYP-REGION-DIFFICULTY`）** | 前者 = 玩家选的**游戏模式**（`HARDCORE`/`SIMPLE`，两成员，**落盘**在 `RUN-SAVE-HEADER.Difficulty`，因死亡后果随难度不同）↔ 后者 = 按位置查得的**区域档**（B2，↑ `INT-ZONE-DIFFICULTY`，**不落盘**） | **禁止互填**（R7 同形异义）。难度属**进度面**不属设置面（设置面跨存档共用，`10-ARCH/15` D-4/D-8）；B7 的 `FName` 占位已由 B10 兑现 |
| **先攻（已作废）** | 用户 2026-11-12 裁定「**本作没有先攻概念**」（⛔`OPEN-0235` ✅已决）⇒ 本层**零节点**：不建枚举、不建字段、不建入口、不建接缝；`DT_ClassCfg` 无先攻行 | 本行**只作禁用留痕**（R10 同型）。战士 Lv7「战斗直觉」的**「被偷袭时 AC +2」保留**（走 `FEATURE-*` → `API-CHT-004`），其「遭遇开始 3s」窗口起点并入 ⛔`OPEN-0018`；实时制战斗（↑ `需/13-combat 第 2.3.1 节`）本就无回合排序 |
| **法术位"已用"（`SpentSlots`）** | 法术位面存**已用数**（`TMap<环位,int32>`），**剩余 = 上限 − 已用**派生（上限查 `DT_MgcCfg.SLOT-CAP-*` 按等级 + 施法者类别现算）；迁移补空 `TMap` 即满法术位（`ADR-S-0017` D-1） | 不是"剩余法术位"（存剩余则迁移须反推配置表算上限，违 `ADR-S-0013` D-4）；不是状态机（剩余是派生读数）。**建造侧不占法术位**（`OPEN-0075`，`MOD-BLD` 零赋值） |
| **增益三独立槽＋法术列表（`RUN-BUFF-SLOTS`）** | `SourceSlots`（料理/药剂/灵药三独立槽，各 0 或 1，同槽顶替、三槽互不顶替）+ `SpellBuffs`（法术增益列表，**无固定槽数**，共存由 `FORM-STACK-01` 约束）；唯一入料口 `API-MGC-012`（`ADR-S-0017` D-4） | 不是"法术增益也设槽"（设槽数是发明规则）；不是 `MOD-FOOD`/`MOD-ITEM` 自持槽（两家只转交 `BuffRowId`）；合算唯一 `API-CHT-003`，本模块零求值 |
| **专注态（`TYP-CONCENTRATION-STATE`）** | 两态 `NONE`/`CONCENTRATING`，由 `ConcentrationSpellRowId` **派生**（空 ⇒ NONE），零持久化状态位；同时仅一个、新专注替换、死亡/到期清空（`SM-CONCENTRATION`，`ADR-S-0017` D-3） | 不是落盘状态位；受击中断首版只交**单次 ≥30% MaxHp 下界**（⛔`OPEN-0241` 窗口未定，不自定 N 秒） |
| **法术位恢复（`EXP-RECOVERY`）** | 第八类到期项：显式请求 `API-MGC-006` 扣 2×N 饥饿后投此项（截止 now+5×N），到点 `API-MGC-005` 回调 `SpentSlots[环]--`；**恢复非自动**（↑ `需/13-combat:269`）（`ADR-S-0017` D-2） | 不是 `EXP-COOLDOWN`（恢复≠冷却，复用会造隐性第二分类）；不是新 `JOB-*`（走统一到期队列）；多请求调度/长休批量 ⛔`OPEN-0242` |
| **记忆法术（`MemorizedSpellRowIds`）** | 记忆法术行 ID 集，容量 = 等级+施法调整值+4（取整下限，派生）；**选取/更换窗口 ⛔`OPEN-0243`**（`API-MGC-007` 只交容量校验、本批零调用方） | 不是"已知法术数"枚举（行 ID 集）；窗口未定前不接调用方（同 B10 `GrantXpOnce` 先例） |
| **升环（已取消）** | ↑ `需/14-magic 第 4.6 节` 已定"升环机制取消"⇒ 本层**零升环入口、无高环位消耗低环法术路径**；`TYP-SPELL-ROW.UpcastNote` 照映射不参与结算（`OPEN-0240`） | 本行只作禁用留痕；低阶补偿靠"法术位低阶多高阶少 + 恢复成本低阶便宜 + 戏法成长档位"（戏法成长是伤害骰轴，不占法术位） |
| **`DT_MgcCfg`（第十张技术配置表）** | 本层技术配置表：`SLOT-CAP-*`/`SLOT-RECOVERY-*`/`CONCENTRATION-*`/`BUFF-*`/`MEMORIZE-*`/`CD-*`/`SPELL-FLAG-*` 七组行；承载法术位/恢复/冷却/专注/增益/记忆规则参数（`ADR-S-0017` D-7） | 不是业务表（七类业务表的 `SPELLS` 归 `63` `TYP-SPELL-ROW` 派生、不新建）；反应/仪式分类落本表（业务表无此列，L1 不补列）；值留空 ⛔`OPEN-0008`/`OPEN-0021` |
| **意图通路（`EVT-UI-*`）** | 表现层 → 模拟层的**单向**意图事件：`MOD-UI` 把玩家操作译成 `EVT-UI-001~005`（动作/地牢/死亡选择/存档/换装），模拟层权威订阅后**转调既有写入口**（`ADR-S-0021` D-2）；载荷只带"要做哪件事 + 目标是谁"，零秒数/零判定结论/零派生数值 | 不是"UI 直调写入口"（那违 `ADR-S-0003` D-2 零写入口）；不是状态变更事件（意图只表达"想做"，能否做成由写入口准入决定）；`MOD-UI` 零 `API-UI-*`、provides 只有 `EVT-UI-*` + `RUN-SETTINGS` |
| **设置面（`RUN-SETTINGS`）** | 机器本地偏好：`SettingsVersion`/`MasterVolume`/`KeyOverrides`/`UiPrefs` 三组容器，**独立文件、独立小版本号、不进迁移链**（`ADR-S-0003` D-5／`ADR-S-0021` D-6）；writer `MOD-UI`，损坏重建为出厂值（`50-SEQ/51`）；具体项 ⛔`OPEN-0253`/`OPEN-0248` | 不是进度面（难度属 `RUN-SAVE-HEADER.Difficulty`，B7 D-8，**不进设置面**）；不是 `RUN-INP-ACTION-GATE`（键位映射是本地偏好、不是进度事实，两类不混面）；不是存档槽（跨存档共用） |
| **战斗态完整判据（B14）** | `API-INP-005` 按 `INT-COMBAT-STATE`（`ADR-0028` 第 16 条）写实：**三锚点进入**（① 攻击门控自察 ② 受击 ③ 索敌，②③经 `API-INP-007 ReportCombatAnchor` 直调）+ **最后锚点后脱战秒数**（值走 `COMBAT-*` 行）；锚点事实 `LastCombatAnchorSimSeconds`/`CombatEntryAnchorSimSeconds` 落盘（`SEC-INP` 7→8），态本身派生不落盘（`ADR-S-0021` D-4） | 不是 B10 的"下界口径"（那只覆盖攻击执行期间，已作废留痕）；门控**零订阅**（锚点直调，不订阅 `EVT-CHT-001`/`EVT-ECO-003`）；「敌对」筛选 ⛔`INT-HOSTILITY` 占位（取值域未立项）；脱战秒数 `[初值]` 待校准 |
| **生命骰已用数（`HitDiceSpent`）** | HD 的**已用颗数**落盘（`RUN-CHR-ATTRIBUTES`，writer `MOD-CHR` 经 `API-CHR-016`）；**总数 = 等级、剩余 = 总数 − 已用，全派生**；短休消耗一颗、长休清零；恢复值 = **固定值 + 体质调整值、不掷骰**（↑ `需/15-class:42`）⇒ 与回气治疗骰不同型（`ADR-S-0022` D-5） | 不是"HD 总数落盘"（总数派生自等级，落盘即第二事实源）；不是可回滚的临时量（短休花掉后读档必须仍是花掉的，否则可刷 HP）；**不另立存档面**（随 #3 `SEC-CHR-ATTR`，同 `GoldBalance` 手法，8→9） |
| **五条基础链全绿（第二层收口）** | 需求层「可运行」判据：①进游戏（`SEQ-BOOT`/`SEQ-LOAD`）②建角色（`SEQ-CHAR-CREATE`）③采集（`API-ECO-GATHER`→`API-INP-001`→`API-ITEM-001`）④战斗（`SEQ-ATTACK` 全链）⑤存档（`SEQ-SAVE-WRITE` + 完整战斗闸门）——五条**契约齐备且可机械校验**（`GWT-FIVE-CHAINS-01/02`，落 `50-SEQ/52` 第 5.2 节） | **≠ 已实装、≠ 能玩**：`[已实现]` 由 Windows 侧回填、`[已验证]` 由用户验收（L7）；行值仍留空（⛔`OPEN-0008` 等）⇒ 判的是"技术契约支撑完整"，不是"可玩版本" |

| **定价单函数（`API-ECON-001 QuotePrice`）** | 买/卖/黑市三口径由 `TYP-PRICE-KIND` 入参区分、**同一函数**；好感折扣（友善 ×0.6）与限购约束**只作用正规渠道**，黑市不受好感约束——作用域判别在函数内一处完成（`ADR-S-0018` D-1） | 不是三个定价函数（分函数会让好感折扣漏进黑市）；占位名 `API-ECON-PRICE` 已兑现为 `001`（原行留痕） |
| **好感档 ≠ 戒备期（两轴分立）** | 好感档 `RelationTier`（int32 0–4，关系轴，任务 +1/拒许可 −1）↔ 戒备期 `bAlertActive`（欠费轴，拒缴置真/缴清清零）；概率表"戒备期"读后者、"敌视且 F3"读前者（`ADR-S-0018` D-2） | **不是同一个枚举**（合成即丢一轴：可好感中立但欠费戒备）；好感档**不建枚举**（int32 + 表行，同 B10 等级先例） |
| **F 档（派生结论）** | 基地规模 F0–F3 = 双因子（占地格 + Tier 总和）每日 S6 现算的结论（`API-BLD-DAILY-ASSESS`），**不落盘、不是状态机的态**；袭击守卫读它（F2/F3） | 不是存档字段（落盘即第二事实源，拆一件设施 F 档不降）；阈值唯一权威在 `DT_FacilityCfg.ASSESS-*`，`DT_EconCfg` 不建第二份 |
| **袭击判定（`JOB-RAID-ROLL`）** | 本层第七个 `JOB-*`，T3 相位档、进程级，订阅 `EVT-WRL-003`（黄昏）每游戏夜判一次；守卫（F2/F3 ∧ 归属 ∧ 欠费/戒备）→ 经 `API-CHT-DIE`（`SAMPLING` 域）掷一次 → 同盟挡袭或命中转交（`ADR-S-0018` D-3） | 不在日结算链内（I-9，账单在 S7、袭击在相位档）；不自掷骰（`INV-01`）；级别↔触发映射 ⛔`OPEN-0245`、归属判定 ⛔`OPEN-0244` |
| **金币账本（`GoldBalance`）** | 金币是角色资源，落 `RUN-CHR-ATTRIBUTES.GoldBalance`（writer `MOD-CHR`），唯一写入口 `API-CHR-015 ApplyGoldDelta`；`MOD-ECON` 交易/缴费、B13 死亡惩罚都经它请求（`ADR-S-0018` D-6） | 不是 `MOD-ECON` 的账本（ECON 自持即第二份金币账）；初始 20 金由创建链 B15 注入、迁移补 0 |
| **`DT_EconCfg`（第十一张技术配置表）** | 本层技术配置表：`FACTION-*`/`PRICE-*`/`BILL-*`/`RELATION-*`/`RAID-PROB-*`/`QUOTA-*`/`SCALE-*` 七组 + 四组空列（`RAID-COMP-*`/`QUEST-*`/`DRIFT-*`/`PREMIUM-*`）；承载定价/账单/好感/袭击/限购规则参数（`ADR-S-0018` D-8） | 不是业务表（七类业务表无商人表/任务表 ⛔`OPEN-0247`）；F 档阈值不在此（在 `DT_FacilityCfg.ASSESS-*`）；值留空 ⛔`OPEN-0008` |

## 二、需求层词 → 本层技术对象的拆分对照

需求层一个词常常在本层裂成多个技术对象。**这是本层最容易造出第二事实源的地方**，故逐条锁死。

| 需求层词 | 本层拆成 | 权威模块 |
|---|---|---|
| `格`（需求层 R7 已拆三义，⛔`OPEN-0010`） | 三个**不得互借**的名字：`StackSlot`（堆叠位，`66` 第 2.4 节）↔ `TYP-CELL-KEY`（空间格，`31` `API-WRL-011`）↔ 容器容积（**首版无字段**，⛔`OPEN-0133`） | `MOD-ITEM`（堆叠位）／`MOD-WRL`（空间格）／无人（容积） |
| 「饥饿/体力/理智」 | `RUN-CHR-PRESSURES`（状态，`62-structs` 第 2.9 节）+ `SM-HUNGER`/`SM-VIGOR`/`SM-SANITY`（派生档位迁移）+ `API-CHR-006`/`007`（读数与闸门）+ `EVT-CHR-001`（广播） | `MOD-CHR`（唯一 writer；**只有日代谢数值 owner 在 `MOD-FOOD`**） |
| 「负重」 | 上限侧 = `API-CHR-005 GetCarryCapacityKg()`（B3）；占用与档侧 = `API-ITEM-005 GetEncumbranceReadout()` + `SM-ENCUMBRANCE`（`40-STATE/42`，B5）；体积轨 = 接缝，不实装 | `MOD-CHR`（上限）／`MOD-ITEM`（占用与档）。**两侧不得各算一遍**（`GWT-ITEM-01`） |
| 「耐久」 | 装备一层 = `SM-EQUIP-DURA`（`40-STATE/47`）+ `API-ITEM-011 ApplyWear`（**全工程唯一 writer**）；设施两层 = `SM-FACILITY-STATE`（`40-STATE/44`，B8）；**两套不共用 HP 条、不共用公式、不共用状态机** | `MOD-ITEM`（装备）／`MOD-BLD`（设施） |
| 「腐坏 / 到期」 | `RUN-SPOILAGE`（明细面，ITEM 持）+ `API-ITEM-018 BindExpiry`（绑定）+ 折算成绝对截止时刻后投 `RUN-EXPIRY-QUEUE` 的 `EXP-SPOILAGE` 类别（队列归 `MOD-WRL`） | `MOD-ITEM` 持数据、`MOD-FOOD`／`MOD-ECO` 出结算规则、`MOD-BLD` 给减缓倍率值。**本层不设 `JOB-SPOILAGE-TICK`**（`ADR-S-0011` D-5） |
| 「掉落」 | `API-DUN-LOOT`（输入形状）+ 概率表（需求层未出，`⛔OPEN-0139`） | `MOD-DUN` 出流程，`MOD-ITEM` 出物 |
| 「价格」 | `API-ECON-001 QuotePrice` 单函数三口径（买/卖/黑市，`TYP-PRICE-KIND`；占位名 `API-ECON-PRICE` 已兑现） | `MOD-ECON` |
| 「保护费 / 好感 / 袭击」 | `RUN-ECON-RELATION`（好感档/欠费/账单/戒备期，`71`）+ `SM-SETTLEMENT-RELATION`（`40-STATE/45`）+ `API-ECON-004`/`006`/`007` + `JOB-RAID-ROLL`（相位档）+ `EXP-BILL`（账单到期）；金币经 `API-CHR-015`、后果转交 BLD/ITEM | `MOD-ECON`（关系与判定）／`MOD-CHR`（金币）／`MOD-BLD`/`MOD-ITEM`（后果） |
| 「一次攻击」 | `SEQ-ATTACK`（时序）内只调 `API-CHT-DIE` + `API-CHT-DAMAGE`，任何模块不得自算 | `MOD-CHT` |
| 「抗性 / 免疫 / 易伤 / 固定减伤」 | `RUN-CHT-MITIGATIONS` 注入集合（事实源）+ `API-CHT-004` 注入口 + 管线内的互斥与顺序（派生合成）；**档位是表列取值，不是枚举成员** | `MOD-CHT`（注入与结算唯一）；逐件数值 owner 在 `36a`/`31-spells-*`（B8/B11） |
| 「叠加 / 同类不叠加」 | `API-CHT-003` 单点无状态求值 + `TYP-STACK-KIND` 二值 + 逐池明细；池名以 `FName` 承载，**本层不建池枚举** | `MOD-CHT` 实现、各 owner 模块投递（CHR／MGC／ITEM／FOOD／BLD） |
| 「暴击 / 大失误」 | ⛔ **本层不合成**：`API-CHT-006` 停在 `[设计中]` + `DT_CombatCfg.CritRule` 空列 + 缺值断言（`OPEN-0224`） | 需求层 `13-combat 第 2.3.7 节` 补定义体后才谈实装 |
| 「存档」（需求层一个词，本层拆四段） | ① `INT-SAVE` + `需/11-world 第 6.2.1~6.2.4 节`（**存什么**，需求层字段面）→ ② `RUN-*`（运行时面，各模块唯一 writer）→ ③ **存档面 `SEC-*` + `RUN-SAVE-HEADER`/`INDEX`/`SETTINGS`**（落盘单元与槽模型，`10-ARCH/15`）→ ④ 第四层 `DB-*`（表结构面，B16 派生） | `MOD-SAV`（**只搬运与迁移，零业务写入**）；各面 writer 仍是其权威模块（`ARC-OWNERSHIP` D-5） |
| `save_version`（需求层词，↑ `需/11-world 第 6.2.4 节`） | **≡ 本层 `RUN-SAVE-HEADER.schema_version`**（同义异名，**不是两个版本号**）；需求层"缺字段默认补齐"≡ `ADR-S-0006` D-3、"类型变更写迁移函数"≡ `ADR-S-0013` D-3 第一行 | `MOD-SAV`。等价关系在此登记 ⇒ **不构成 L4 冲突、不新立 `OPEN-*`**（R7 消歧在本层内可完成） |
| 「资产/外观」（需求层 `TAB-ASSETS`，`ADR-0026` 已立项） | `asset_id`（绑定键）+ `TYP-ASSET-BINDING`（绑定表行）+ `RUN-ASSET-LEDGER`（台账快照）+ `.uasset`（本体，走 LFS） | 绑定归数据，本体归 `Content/`；**任何模块都不得自己持有资产路径** |
| 「数据库」（用户提问，答案：**首版没有**） | 静态值 = DataTable（只读）· 进度 = `USaveGame` 版本化槽 · 调试 = JSON 单向导出 | `MOD-SAV`（写入唯一）；SQLite 只在 `ADR-S-0006` D-4 触发条件成立后评估 |
| 「时间/昼夜/季」（需求层 `INT-GAME-DAY` 三样都要） | **一个** `RUN-GAME-CLOCK.SimSeconds`（落盘）+ 日序/时刻/相位/季（纯派生，不落盘）+ `DT_GameCalendar` 边界行（`CAL-PHASE-*`/`CAL-ANCHOR-DAILY`/`CAL-SEASON-*` ⛔） | `MOD-WRL`（唯一 writer）；其余模块只读或订阅 `EVT-WRL-*` |
| 「游戏日结算」「到期」（需求层在多个系统各写一次周期） | `SEQ-DAILY-TICK`（步序权威，S0~S8）+ `JOB-EXPIRY-TICK` + `EXP-*` 七类到期（`SPOILAGE`/`COOLDOWN`/`BUFF`/`RESPAWN`/`BILL`/`BUILD`/`PRODUCTION`）；周期一律折成绝对截止时刻 | 顺序归 `50-SEQ/53`；**每一步的规则与数值归该步的权威模块**（BLD/CHR/ECO/ECON/FOOD…），本层日结算体不含规则 |
| 「表 / `30-DATA` 八类表」（需求层一个词指整张业务表，本层按四段拆开） | ① **列契约**（需求层 `30-SCHEMA`，唯一事实源，本层不改列名/不补列）→ ② **RowStruct 字段**（七类业务表落 `63`，`TAB-ASSETS` 落 `64`）→ ③ **`Content/Data/DT_*.uasset`**（行值由内容批次 B8/B9/B12/B13 填）→ ④ **`RUN-CONTENT-SNAPSHOT`**（启动期只读快照） | 派生与快照的**唯一 writer = `ARC-DATAPIPELINE`**；各模块只经 `API-*` 取读数，**无人可写**（`GWT-DATA-02`） |

## 三、单位与写法（层间口径）

- 距离/尺度：一律 `↑ INT-UNIT-SCALE` / `↑ INT-FOOTPRINT`，本层不写换算系数（L1）。
- 时间：本层只写**频率档**与 `↑ INT-GAME-DAY`；帧预算类数字标 `[技术值]` 并挂 `ADR-S-*`。**需求层正文里的"分钟／小时／日"读作游戏内刻度**，经 `API-WRL-007` 换算成绝对模拟秒；`AnjiaoSim` 内不出现实时秒（`ADR-S-0008` D-5、`ADR-S-0014` D-1，**不因此立号**）。
  > ⚠ **秒级动作时长不走 `API-WRL-007`（B10 收窄）**：`ADR-S-0008` D-1 已定**不暂停时 1 模拟秒 = 1 实时秒** `[技术值]` ⇒ 动作执行时长、站定阈值、反应周期这类**秒级**量（↑ `需/13-combat 第 2.3.1/2.3.2/2.3.3 节`）**直接映射为 `SimSeconds` 增量**；`API-WRL-007` 只管**天／游戏日**换算。原 blanket 写法"秒也经 `API-WRL-007`"会把 2 秒的动作放大成游戏内刻度，与 `INT-ACTION-SPEED` 冲突（`20-MODULE/33` 第 3 节、`69` 第 2.2 节同口径）。
- **记号**：需求层的**升级线 `L1~L23`** 与**损耗层 `L2/L3`** 是两套记号（见 §一"损耗层"行），引用时写全称、禁止裸写；引用需求层资产层级 `L1 灰盒 / L2 / L3` 时须写"资产 L1"（`ADR-S-0007`），三者互不相通。
- 引用需求层：一律 `↑ INT-*` / `↑ REQ-*` 优先，定位需要时才写 `需/<路径> 第 X.Y 节`。
