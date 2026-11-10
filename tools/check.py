#!/usr/bin/env python3
# tools/check.py · 系统设计层机械校验（90-LAYER-RULES L1-L9）
# 用法：
#   python3 tools/check.py              # 全量校验，退出码 0 = 通过
#   python3 tools/check.py --trace      # 重新生成 03-TRACEABILITY.md（L6）
#   python3 tools/check.py --registry   # 只查需求层 INT-* 覆盖度
import os, re, sys, glob, datetime

LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- 需求层库定位（跨设备：环境变量 > 常见相对位置）----
def find_req_lib():
    env = os.environ.get("ANJIAO_REQ_LIB")
    if env and os.path.isdir(env):
        return env
    parent = os.path.dirname(LIB)
    for cand in ("暗窖求生-设计文档库",
                 os.path.join("游戏设计归档", "暗窖求生-设计文档库")):
        p = os.path.join(parent, cand)
        if os.path.isdir(p):
            return p
    return None

REQ = find_req_lib()

KEYS = ["id","kind","status","max_lines","upstream","req_src",
        "provides","consumes","load_with","blocks"]
CONTENT_KINDS = {"module","contract","state","seq","arch","model"}
ALL_KINDS = CONTENT_KINDS | {"rules","map","meta","adr"}
NODE_NS = r"(?:MOD|API|EVT|SM|SEQ|TYP|RUN|JOB|ARC|ADR-S|DOC)"
CONTENT_STATUS = {"未开工","设计中","契约已定","已实现","已验证"}
FRAMEWORK_STATUS = {"框架已定"}
ADR_STATUS = {"提议","已接受","已作废"}

HEAD_RE = re.compile(r"<!--HEAD\s+(.*?)\s*-->", re.S)
FENCE_RE = re.compile(r"^```.*?^```", re.S | re.M)

def blank_fences(text):
    """把代码围栏内容替换为空行：围栏里的示例 HEAD / 示例数值不参与判定，但行号保持不变
    （90-LAYER-RULES 第五章与契约模板都在围栏内举例）。"""
    out=[]
    inf=False
    for line in text.split("\n"):
        if line.startswith("```"):
            inf = not inf
            out.append(line)
            continue
        out.append("" if inf else line)
    return "\n".join(out)

def parse_head(text):
    m = HEAD_RE.search(blank_fences(text))
    if not m:
        return None
    kv = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
    return kv if kv else None

def toks(v):
    v = (v or "").strip()
    return [] if v in ("", "-") else v.split()

def upstream_ids(v):
    """只收需求层命名空间（INT/REQ/TAB/INV/FORM/OPEN）。ADR-S-* 属本层，不进跨库校验。"""
    out = []
    for t in toks(v):
        if re.fullmatch(r"(?:INT|REQ|TAB|INV|FORM)-[A-Z0-9]+(?:-[A-Z0-9]+)*", t) or \
           re.fullmatch(r"OPEN-\d{4}", t):
            out.append(t)
    return out

# ---- 需求层 ID 全集 ----
def req_id_universe():
    ids = set()
    if not REQ:
        return ids
    for f in glob.glob(os.path.join(REQ, "**", "*.md"), recursive=True):
        if os.sep + ".git" + os.sep in f:
            continue
        try:
            t = open(f, encoding="utf-8").read()
        except Exception:
            continue
        ids |= set(re.findall(r"\b(?:INT|REQ|TAB|FORM)-[A-Z0-9-]+\b", t))
        ids |= set(re.findall(r"\bINV-\d{2}\b", t))
        ids |= set(re.findall(r"\bOPEN-\d{4}\b", t))
        ids |= set(re.findall(r"\bADR-\d{4}\b", t))
    return ids

DEAD_INT = {"INT-EXPOSURE"}   # 需求层已作废接口：本层只准留痕，不要求覆盖，也不算幽灵


def interface_ids():
    """需求层 40-INTERFACE 定义体里的 INT-*（含待立项清单行）。"""
    if not REQ:
        return set()
    p = os.path.join(REQ, "40-INTERFACE.md")
    if not os.path.isfile(p):
        return set()
    t = open(p, encoding="utf-8").read()
    ids = set()
    for m in re.findall(r"^#{2,4}\s+(INT-[A-Z0-9-]+(?:\s*/\s*INT-[A-Z0-9-]+)*)", t, re.M):
        ids |= set(re.findall(r"INT-[A-Z0-9-]+", m))      # 定义体标题（含一行合并多个 ID 的情形）
    ids |= set(re.findall(r"`(INT-[A-Z0-9-]+)`", t))       # 正文与文末「待立项清单」的行内 ID
    return {i for i in ids if i != "INT-EXPOSURE"}          # 作废接口不要求覆盖

fails, warns = [], []
def fail(c, msg): fails.append(f"[{c}] {msg}")
def warn(c, msg): warns.append(f"[{c}] {msg}")

files = sorted(f for f in glob.glob(os.path.join(LIB, "**", "*.md"), recursive=True)
               if os.sep + ".git" + os.sep not in f)
heads, univ = [], req_id_universe()
NUM_UNIT = re.compile(r"\d+(?:\.\d+)?\s*(?:min|kg|g|s\b|%|金币|GP|日/游戏日|游戏日|游戏时|尺|米|m\b)")

for f in files:
    rel = os.path.relpath(f, LIB)
    text = open(f, encoding="utf-8").read()
    h = parse_head(text)
    if h is None:
        fail("H-FMT", f"{rel}：缺 HEAD 块")
        continue
    miss = [k for k in KEYS if k not in h]
    if miss:
        fail("H-FMT", f"{rel}：HEAD 缺键 {miss}")
    heads.append((rel, h, text))
    if h.get("id") in [x[1].get("id") for x in heads[:-1]]:
        fail("H-DUP", f"{rel}：id 重复 {h.get('id')}")
    # L5 行数
    try:
        budget = int(h.get("max_lines", "0"))
    except ValueError:
        budget = 0
        fail("H-FMT", f"{rel}：max_lines 非整数")
    n = text.count("\n") + 1
    if budget and n > budget:
        fail("L5-LEN", f"{rel}：{n} 行 > 上限 {budget}")
    # L7 状态词
    kind, st = h.get("kind",""), h.get("status","")
    if kind not in ALL_KINDS:
        fail("L7-KIND", f"{rel}：未知 kind={kind}")
    if kind == "adr":
        if st not in ADR_STATUS: fail("L7-STATE", f"{rel}：ADR 状态须 提议/已接受/已作废，实为 {st}")
    elif kind in ("rules","map","meta"):
        if st not in FRAMEWORK_STATUS | CONTENT_STATUS:
            fail("L7-STATE", f"{rel}：治理文件状态须 框架已定，实为 {st}")
    else:
        if st not in CONTENT_STATUS and not st.startswith("阻塞←"):
            fail("L7-STATE", f"{rel}：非法定状态词 {st}")
        if st.startswith("阻塞←") and not re.match(r"阻塞←OPEN-\d{4}", st):
            fail("L7-STATE", f"{rel}：阻塞档须写 阻塞←OPEN-xxxx")
    # L2 无孤儿 + 存在性
    ups = upstream_ids(h.get("upstream",""))
    if kind in CONTENT_KINDS and not ups:
        if "可运行必需" not in h.get("upstream","") and not toks(h.get("blocks","")):
            fail("L2-ORPHAN", f"{rel}：内容节点无上游 ID 且未标 ↑可运行必需")
    for i in univ and ups or []:
        base = re.sub(r"-\*$", "", i)
        if univ and base not in univ and not base.startswith("REQ"):
            fail("X-UNKNOWN", f"{rel}：upstream 的 {i} 在需求层查无此 ID")
    # 命名空间合法性：provides 只准本层节点；consumes 允许本层节点或需求层 ID 引用
    REQ_NS = r"(?:INT|REQ|TAB|INV|FORM|OPEN)"
    for t in toks(h.get("provides", "")):
        if not re.fullmatch(NODE_NS + r"-[A-Z0-9*-]+", t):
            fail("L10-NS", f"{rel}：provides 中 {t} 不合本层命名空间")
        if t.startswith("INT-"):
            fail("L10-NS", f"{rel}：本层不得新增 INT-*（应回需求层 40-INTERFACE 立项）")
    for t in toks(h.get("consumes", "")):
        if not re.fullmatch(r"(?:" + NODE_NS + r"|" + REQ_NS + r")-[A-Z0-9*-]+", t):
            fail("L10-NS", f"{rel}：consumes 中 {t} 既非本层节点也非需求层 ID")
    # L3/L1：数值泄漏（仅已开工文件判定）
    if kind in CONTENT_KINDS and st != "未开工":
        for ln, line in enumerate(blank_fences(text).split("\n"), 1):
            if line.strip().startswith("<!--HEAD") or "↑" in line or "[技术值]" in line:
                continue
            if NUM_UNIT.search(line) and not re.search(r"OPEN-|ADR", line):
                warn("L1-NUM", f"{rel}:{ln} 疑似复述需求数值 → 需 ↑ID 或 [技术值]+ADR-S")

# ---- 注册表覆盖度 ----
def check_registry():
    reg = os.path.join(LIB, "02-CONTRACT-REGISTRY.md")
    if not os.path.isfile(reg) or not REQ:
        warn("REG", "跳过（缺注册表或未定位到需求层库）")
        return
    body = open(reg, encoding="utf-8").read()
    head = parse_head(body) or {}
    declared = set(toks(head.get("upstream","")))
    inline = set(re.findall(r"`(INT-[A-Z0-9-]+)`", body))
    covered = declared | inline
    need = interface_ids() - DEAD_INT
    miss = sorted(need - covered)
    ghost = sorted(covered - need - DEAD_INT)
    for m in miss:
        fail("REG-MISS", f"需求层接口 {m} 未进本层注册表")
    for g in ghost:
        warn("REG-GHOST", f"注册表 {g} 在需求层 40-INTERFACE 未立项（应先走 L4）")
    print(f"  需求层活接口 {len(need)} / 注册表覆盖 {len(covered & need)}")

# ---- L4：本层引用的 OPEN 号必须在需求层 52-OPEN 存在 ----
def check_opens():
    if not REQ:
        return
    p = os.path.join(REQ, "50-DECISION", "52-OPEN.md")
    if not os.path.isfile(p):
        warn("L4", "需求层 52-OPEN.md 未找到，跳过悬空引用检查")
        return
    real = set(re.findall(r"OPEN-\d{4}", open(p, encoding="utf-8").read()))
    for rel, h, text in heads:
        for o in toks(h.get("blocks", "")):
            if re.fullmatch(r"OPEN-\d{4}", o) and o not in real:
                fail("L4-DANGLING", f"{rel}：blocks 的 {o} 在需求层 52-OPEN 查无")
    mirror = os.path.join(LIB, "95-DECISION", "97-OPEN-S.md")
    if os.path.isfile(mirror):
        for o in set(re.findall(r"OPEN-\d{4}", open(mirror, encoding="utf-8").read())):
            if o not in real:
                fail("L4-DANGLING", f"97-OPEN-S：{o} 在需求层 52-OPEN 查无（L4 要求先回需求库登记）")

# ---- 追溯矩阵生成（L6）----
def emit_trace():
    rows = []
    for rel, h, _ in heads:
        ups = toks(h.get("upstream","")) or ["-"]
        rows.append((h.get("id","?"), h.get("kind","?"), h.get("status","?"),
                     rel, " ".join(f"`{u}`" for u in ups),
                     h.get("req_src","-") or "-", h.get("blocks","-") or "-"))
    ts = datetime.date.today().isoformat()
    out = ["<!--HEAD id=\"DOC-TRACEABILITY\" kind=\"meta\" status=\"框架已定\" max_lines=\"400\"",
           "  upstream=\"-\"",
           '  req_src="-"',
           '  provides="-" consumes="MOD-*"',
           '  load_with="00-ENTRY"',
           '  blocks="-"',
           "-->", "", "# 03-TRACEABILITY · 需求层 → 本层追溯矩阵（**脚本生成，手改无效** L6）", "",
           f"> 生成：`python3 tools/check.py --trace` ｜ 数据源 = 各文件 HEAD ｜ 生成日 {ts} ｜ 文件数 {len(rows)}",
           "",
           "| 本层节点 | kind | 状态 | 文件 | 上游 ID | 需求层定位 | 阻塞 OPEN |",
           "|---|---|---|---|---|---|---|"]
    for r in sorted(rows):
        out.append("| " + " | ".join(r) + " |")
    out += ["", "## 反向索引（上游 ID → 本层节点）", "",
            "| 上游 ID | 本层落点 |", "|---|---|"]
    rev = {}
    for rel, h, _ in heads:
        for u in upstream_ids(h.get("upstream","")):
            rev.setdefault(u, []).append(h.get("id","?") + f"({rel})")
    for u in sorted(rev):
        out.append(f"| `{u}` | {' '.join(sorted(set(rev[u])))} |")
    open(os.path.join(LIB, "03-TRACEABILITY.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"  03-TRACEABILITY.md 已生成：{len(rows)} 节点 / {len(rev)} 条反向映射")

# ---- 主流程 ----
args = sys.argv[1:]
if "--trace" in args:
    emit_trace()
if "--registry" in args or not args:
    check_registry()
if not args or "--opens" in args:
    check_opens()
if REQ is None:
    warn("LIB", "未定位到需求层库（设 ANJIAO_REQ_LIB 指定路径）：跨库校验已跳过")

if warns:
    print("\n— 提示（不阻塞）—")
    for w in warns: print(" ", w)
if fails:
    print("\n✗ 失败项")
    for x in fails: print(" ", x)
    sys.exit(1)
print(f"\n✓ check 通过（{len(files)} 份文件 / 需求层定位 {'OK' if REQ else '缺'}）")
