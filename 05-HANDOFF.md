<!--HEAD id="DOC-HANDOFF" kind="meta" status="框架已定" max_lines="90"
  upstream="INT-GAME-DAY"
  req_src="需/PROJECT-BRIEF.md 需/00-INDEX.md"
  provides="DOC-HANDOFF" consumes="DOC-ENTRY DOC-BACKLOG"
  load_with="00-ENTRY" blocks="-"
-->

# 05-HANDOFF · 过程快照 → 下一步 → 下次开场话术

> **用途**：跨会话/跨设备的"接着干"入口，只回答三件事：**做到哪了 / 下一步做什么 / 下次对新会话说什么**。
> **边界**：规则事实源 = 需求库 `暗窖求生-设计文档库/`；进度事实源 = 本库 `04-BACKLOG` 第二/四章；决策事实源 = `95-DECISION/`。本文件**只指路不重抄**，一旦开始写规则数值就是错位（L5/L1）。

## 一、做到哪了（2026-11-10 收工快照）

| 库 | 仓库 | HEAD | 状态 |
|---|---|---|---|
| 需求层 | `anjiao-qiusheng-design` | `decfe68` **（本地已提交、尚未 push）** | 52-OPEN **185** 条 = ✅143 / ❌7 / ⏳35；ADR-0001~**0027** 全接受（`0027` = `OPEN-0220` 裁 A+C 落库）；`decfe68` = 第十八批，B4 按 L4 新立 `OPEN-0224`/`OPEN-0225`；origin 仍停在第十七批 `736453b` |
| 系统设计层 | `anjiao-qiusheng-system-design` | 本批 = **B4 提交**（哈希见 `98-CHANGELOG-S` 末行）；上一批 B3 = `f4ce072`（已 push） | B0~B4 **已完成**，`tools/check.py` 退出码 0（65 份文件、接口覆盖 51/51）。B4 交付件＝契约组 `33` + `ARC-RNG` + `ADR-S-0010` + `MOD-CHT` + `65-structs-combat` + `61` 第 2.4 节 + `91` 术语 |

> 上一行的 HEAD 是**批次提交**（不是分支最新值）：本文件自身的后续提交会让本层 HEAD 前移，**不必回填**——认分支最新请用 `git log -1 --oneline`。

- **已 `[契约已定]` 可交 Windows 实装**：`10-ARCH/11,12,13,16,17,18` · `30-CONTRACT/31` `32` `33` · `40-STATE/41` · `50-SEQ/53` · `20-MODULE/21` `22` `23` · `60-DATA-MODEL/64` `65`。
- **本层决策件**：`ADR-S-0001`/`0002`/`0004`~`0010` 共 10 件全 `[已接受]`；**`ADR-S-0003`（UI 与输入的开工前提）尚未写**，B14 之前必须补（`20-MODULE/32` 的 `blocks` 挂着它）。
- **故意不准入实装**：① `60-DATA-MODEL/61`、`/62` 留 `[设计中]`——里面有 `⛔` 接缝（区块边长 `OPEN-0221`、季长 `OPEN-0222`、体力恢复取整 `OPEN-0223`）；`API-CHR-009` 恢复侧与 `API-CHR-010`/`011` 的池内数值同属不准入。② B4 新增一条：`API-CHT-006`（`ResolveAttack`）停在 `[设计中]`，暴击六问全走 `DT_CombatCfg` 空列（`OPEN-0224`）；`API-CHT-005` 只卡上限侧（`OPEN-0225`）、`API-CHT-DAMAGE` 的固定减伤一步留空集。
- **待用户拍板**：`OPEN-0179`（制作域账目，已约定延后）＋ **B4 新发现的四项是否立项**（见 `04-BACKLOG` 第三章末尾：固定减伤无数值 owner／HP 归零后果未定义／上限下调是否截断／同内容行多实例身份）。**另有两处需求库滞后待授权**：`10-CORE/13-combat.md` 接口小结表里 `INT-DIE-ROLL`/`INT-DAMAGE-PIPELINE` 两行仍标 ⚠`[待立项] OPEN-0079`（该号已由 `ADR-0017` 结案，属 `OPEN-0215` 漏同步）、`52-OPEN` L 组那行"需用户拍板（全库仅 `OPEN-0179` 与 `OPEN-0200` 两项）"仍把已决的 `OPEN-0200` 计在内（与本表首行"1 项"自相矛盾）。~~`OPEN-0220`~~ 第十六批已裁 A+C 并落库。
- **用户侧待办（不是决策）**：B18 = 在家里 Windows 跑 `10-ARCH/17` 第 2 节校验并回填 `ADR-S-0005` D-1；若那台 VS 是 2026/MSVC 14.51，改装 VS 2022 17.14 工具集。

## 二、下一步 = 一个动作：开 **B5**

> ✅ **上一批（B4）已完成**（2026-11-10 · 本会话）：`ADR-S-0010` 已接受（分域随机流且计数落盘 / 同步纯链零 `JOB-*` / HP 当前值归 CHT·`MaxHp` 现算 / 叠加求值单点 + 千分比定点 / 注入决胜键 / 暴击参数全表化）；`10-ARCH/16` `ARC-RNG`、`30-CONTRACT/33`、`20-MODULE/23`、`60-DATA-MODEL/65`（新建，按面分家）四件转 `[契约已定]`；`61-enums` 补第 2.4 节战斗枚举。缺口按 L4 回流 = 需求库 `OPEN-0224`/`OPEN-0225`（第十八批）+ 本层 `97-OPEN-S` 镜像。`check.py` 退出码 0。本节只留未做的事。

### 开 **B5** 批次「物品与容器：重量轨 + 堆叠接缝 + 耐久两层」

| 项 | 内容 |
|---|---|
| 交付件 | `MOD-ITEM` 模块卡（`20-MODULE/29`）+ `30-CONTRACT/34-container-item` 契约 + `40-STATE/42` `SM-ENCUMBRANCE` + 数据模型 B5 子集（按 B4 惯例新开 `60-DATA-MODEL/66-structs-container.md`，`62` 保持 ≤300 行）+ `ADR-S-0011` |
| 施工包（只加载这些） | 本文件 + `00-ENTRY` + `20-MODULE/29` + `30-CONTRACT/34` + `40-STATE/42` + 需求库 `20-SYSTEM/24-equip-item` 相关节 + `40-INTERFACE` 的 `INT-STACK`/`INT-SLOT`/`INT-INVENTORY`/`INT-WEIGHT-CAP`/`INT-RARITY-LADDER`/`INT-QUALITY-TIER`/`INT-DURA-MODEL`/`INT-SPOILAGE-MODEL` |
| 完成判据 | 见 `04-BACKLOG` 第二章 B5 行：超载惩罚三档可测；**体积轨不实现、只留接缝**（`OPEN-0133`，`TYP-VOLUME-TRACK` 恒 `NOT_IMPLEMENTED`，禁补第二轨字段）；`SM-ENCUMBRANCE` 的"占用侧"归本批、"上限侧"已在 B3（`API-CHR-005`）——**两处不得各算一遍** |
| 上游锚点 | B3 已交 `API-CHR-005`（只出上限）与 `SM-ENCUMBRANCE` 接缝；B4 已交 `API-CHT-003`（词条/加值一律走它，本批禁止自建叠加）、`API-CHT-004`（装备抗性注入渠道 = 三值之一 `EQUIP`）、`API-CHT-005`（耐久归零是否扣 HP 只能转交管线） |
| 别顺手做 | B6（数据管线）虽可并行，但另开会话；B5 不碰经济定价（B12）、不碰设施两层耐久的 BLD 侧（B8） |

## 三、每次会话都生效的红线

1. **分工**：MacBook 只处理文档，**不装 UE、不碰 `.uasset`**；代码/资产/构建只在家里的 Windows 做。
2. **不代决**：需求层非 `[已定]` 处只留接缝 + `⛔OPEN-*`（L3）；发现缺口走 L4 三步——回需求库 `52-OPEN` 登记（提出方=系统设计层）→ `97-OPEN-S` 镜像 → 报告用户，**绝不在本层裁决**；本层不得新增 `INT-*`（L10）。
3. **不重抄**：数值一律 `↑ INT-*` 引用（L1），复述需 `[技术值]` + ADR。
4. **不塞全量**：只加载施工包；需求库整库约 1.8 万行，**禁止一次读入**。
5. **收口三件**：`python3 tools/check.py` 退出码 0 → `98-CHANGELOG-S` 三份回执（L8）→ `git commit` + 用户确认后才 `push`。
6. **网络**：**两库的 `git`（fetch/push）一律直连**，勿设 `HTTPS_PROXY`——走 Clash `127.0.0.1:7897` 会 `SSL_ERROR_SYSCALL`（本会话实测）。只有 `brew`/官方站点下载才需要代理。

## 四、下次开场话术（复制下面整段给新会话）

```
继续《暗窖求生》项目。本机是 MacBook，只处理文档；代码在家里的 Windows 另开会话。
先按顺序只读这三份，禁止整库读入：
1. /Users/xiaolingfeng/Desktop/暗窖求生-系统设计文档库/00-ENTRY.md
2. /Users/xiaolingfeng/Desktop/暗窖求生-系统设计文档库/05-HANDOFF.md  ← 做到哪、下一步、纪律都在这
3. 需要规则细节时才读 /Users/xiaolingfeng/Desktop/游戏设计归档/暗窖求生-设计文档库/ 的对应小节

本次做一件事：开 **B5**「物品与容器：重量轨 + 堆叠接缝 + 耐久两层」批次，交付件与判据见 `04-BACKLOG` 第二章 B5 行，施工包在 `05-HANDOFF` 第二节。
（上一批已收口：B4 骰子与伤害唯一管线 = `ADR-S-0010` + `30-CONTRACT/33`（8 条 API + 2 条 EVT）+ `10-ARCH/16` `ARC-RNG` + `20-MODULE/23` + 新建 `60-DATA-MODEL/65-structs-combat`，其中 7 条 `[契约已定]` 可交实装、`API-CHT-006` 因 ⛔`OPEN-0224` 停在 `[设计中]`；
 并按 L4 在需求库新立 `OPEN-0224`（暴击与大失误未合成）、`OPEN-0225`（HP 上限式"力量加成"无定义体）= 第十八批，**该提交 `decfe68` 尚未 push，开场先问我要不要推**。
 需求层 `OPEN-0220` 早已裁 A+C 落库 = `ADR-0027`。当前**待我拍板的是 `OPEN-0179`（已约定延后）＋ B4 新发现的四项要不要立项**（清单见 `04-BACKLOG` 第三章末尾）；
 `OPEN-0221`/`0222`/`0223`/`0225` 都不需要拍板，`OPEN-0224` 已由本层停在 `[设计中]` 处理，不要重复提问。）

纪律：需求层未 [已定] 处只留接缝 + ⛔OPEN，缺口按 L4 回需求库登记并向我报告，不在本层裁决、
不新增 INT-*；改完跑 `python3 tools/check.py` 必须退出码 0，并补 `98-CHANGELOG-S` 三份回执；
动手前先给我改动清单，提交后 push 前问我。
```

## 五、本文件怎么维护

每完成一个批次：改写第一节快照（含两库 HEAD 与计数）+ 换成下一个任务 + 更新第四节话术。**超过 90 行 = 它开始重抄规则**，删内容、留指针。
