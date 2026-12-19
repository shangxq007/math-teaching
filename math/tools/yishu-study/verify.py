"""审阅包离线检查。可选用外部素材逐格复核并导出带来源的标注。"""

import argparse
import csv
import hashlib
import re
import subprocess
import unicodedata
from pathlib import Path

import audit
from study import AREAS, bind, digest, read, require, save, timing

TAGS = {
    "FIRST_PARTY_DOCUMENT",
    "FIRST_PARTY_SUBTITLE",
    "VERIFIED_AUDIO_VISUAL",
    "VERIFIED_VISUAL",
    "AUDIO_ONLY",
    "OCR_ONLY",
    "SECONDARY_NOTES",
    "FORMULA_UNCERTAIN",
    "DIAGRAM_REQUIRED",
    "CATALOGUE_ONLY",
    "UNAVAILABLE",
}
TYPES = {
    "INTRODUCTION",
    "PREREQUISITE_REVIEW",
    "CONCEPT_INTRODUCTION",
    "INTUITIVE_EXPLANATION",
    "FORMAL_DEFINITION",
    "WORKED_EXAMPLE",
    "GUIDED_PRACTICE",
    "INDEPENDENT_ATTEMPT",
    "QUESTION_VARIATION",
    "COMMON_ERROR",
    "COUNTEREXAMPLE",
    "METHOD_SUMMARY",
    "KNOWLEDGE_REVISIT",
    "TRANSFER",
    "HOMEWORK",
    "OTHER",
}


def read_csv(folder, prefix):
    with next(folder.glob(prefix + "*.csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        rows = list(csv.DictReader(f))
    require(
        rows and all(None not in r and None not in r.values() for r in rows), "表列缺失"
    )
    return rows


def numbered(rows, column, letter, size):
    require(
        [s[column] for s in rows] == [f"{letter}{i:02}" for i in range(1, size + 1)],
        "编号缺漏、重复或错序",
    )


def evidence(source, label, verified, kind="片段"):
    require(source in TAGS and label in TAGS, "未知证据")
    if source in ("UNAVAILABLE", "CATALOGUE_ONLY"):
        require(
            kind == "目录" and label == source and not verified, "目录不能推出教学行为"
        )
    if label.startswith("FIRST_PARTY"):
        require(source == label, "二手或未知来源不能升级")
    if verified:
        require(
            source
            in ("VERIFIED_VISUAL", "VERIFIED_AUDIO_VISUAL", "FIRST_PARTY_DOCUMENT")
            and label == source,
            "未经复核不能上调证据",
        )


def norm(s):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s).replace("−", "-"))


def consistent(item, expected):
    require(
        norm(item["规范LaTeX"]) == norm(expected["规范LaTeX"])
        and norm(item["独立计算与条件"]) == norm(expected["独立计算与条件"]),
        f"{item.get('编号', '')} 表达式或限制与审定条目不同",
    )


def page_text(code, text):
    text = norm(text)
    require("学生用" in text and "教师" not in text and "YD-C" not in text, "师生混页")
    forbidden = {
        "S0": ["=-5", "3×(-1)", "答案", "先代", "先乘", "代入"],
        "S1": ["=-4", "3a+5", "3a+3", "w(2)无定义", "先查", "答案"],
        "SD": ["=6a-3", "=2a-1", "x=5", "答案", "解答"],
    }
    require(
        not any(s in text for s in forbidden.get(code, [])),
        f"{code} 独答页出现提示或答案",
    )
    if code == "S0":
        approved = (
            "高一数学/函数入门试用稿·S0请你试一试代号日期已知p(t)=3t-2,t可以是任何实数。"
            "求p(-1),并写出你的想法。先保留原来的写法。写到哪一步,就交到哪一步。学生用单面印发1/1"
        )
        require(text == approved, "S0 首答页出现未审定文字或代入提示")


def outcome(text):
    require(
        not re.search(
            r"保证提分|必提\d+分|实测提分|实测提高\d+分|学习效果已证实|实际提分\d+",
            text,
        ),
        "把估计写成实测",
    )


def gray_sha(path, n):
    # 对实际页面重新渲染，覆盖公式上下标、无文字层插图及空白区。
    pixels = subprocess.check_output(
        [
            "pdftoppm",
            "-scale-to",
            "1310",
            "-gray",
            "-f",
            str(n),
            "-l",
            str(n),
            "-singlefile",
            str(path),
        ]
    )
    require(pixels.startswith(b"P5\n"), "缺灰度栅格")
    return hashlib.sha256(pixels).hexdigest()


def answer_lines(key, page_no, page):
    # 按页与题号核对，防止别处的相同数字掩盖错答。
    if key == "TD":
        expected = [
            "-4+7=3。",
            "(-3)2=9,-32=-(32)=-9。",
            "5-(-2)=7。",
            "6a-3。",
            "2x=10,x=5。",
            "u表示函数,4是输入,9是输出。",
            "4-(-2)=6。",
            "2(a+2)-5即对。化简得2a-1。",
            "除3以外的实数。分母不得为零。",
            "-2不可取,v(-1)=0=0。",
        ]
        rows = re.findall(r"^ *(\d+) +(.+?) +YD-C", page, flags=re.MULTILINE)
        require(len(rows) == len(expected), "TD 核对表有缺行或重复")
        for num, ((label, answer), approved) in enumerate(zip(rows, expected), 1):
            require(
                str(num) == label and norm(answer).startswith(approved),
                f"TD 第{num}题答案与核准值不符，预期 {approved}",
            )
    checks = {
        ("SD", 2): ["7已知p(x)=4-x,求p(-2)。", "8已知g(t)=2t-5,求g(a+2)。"],
        ("SB", 2): ["8先求f(f(0)),再求f(f(-1))。", "10已知m(t)=t2+t。"],
        ("TK", 1): ["SZ应写出2b-6。", "4.w(-1)=3,2不在规定范围内,w(2)无定义。"],
        ("TK", 2): [
            "8.f(0)=1,再算f(1)=2×1+1=3。",
            "f(-1)=-1,再算f(-1)=2×(-1)+1=-1。",
            "m(a+1)=(a+1)2+(a+1)已答对。",
            "qa2+2a+2a2+2仅a=0",
        ],
    }
    lines = [norm(line) for line in page.splitlines()]
    for fragment in checks.get((key, page_no), []):
        require(
            sum(line.startswith(fragment) for line in lines) == 1,
            f"{key} 第{page_no}页题号或核对行不符，须复查 {fragment}",
        )


def check_pdfs(folder, doc):
    sizes = {
        "S0": 1,
        "S1": 1,
        "SA": 2,
        "SB": 3,
        "SZ": 1,
        "SC": 1,
        "SD": 2,
        "TA": 1,
        "TB": 1,
        "TD": 1,
        "TK": 2,
    }
    approved = read_csv(doc, "21_")
    refs = {(r["印件"], int(r["页码"])): r for r in approved}
    require(len(refs) == len(approved) == sum(sizes.values()), "印件审阅页不全")
    require({p.stem for p in folder.glob("*.pdf")} == set(sizes), "印件多出或缺失")
    for key, n in sizes.items():
        path = folder / (key + ".pdf")
        info = subprocess.check_output(["pdfinfo", str(path)]).decode()
        require(
            "(A4)" in info and int(re.search(r"Pages:\s+(\d+)", info)[1]) == n,
            "页型或页数",
        )
        contents = subprocess.check_output(
            ["pdftotext", "-layout", str(path), "-"]
        ).decode()
        pages = contents.strip().split("\f")
        require(len(pages) == n, "缺页")
        for page_no, page in enumerate(pages, 1):
            if key[0] == "S":
                page_text(key, page)
            else:
                require("教师留用" in page, "缺教师页标记")
            answer_lines(key, page_no, page)
            ref = refs[key, page_no]
            require(
                hashlib.sha256(norm(page).encode()).hexdigest() == ref["文字SHA256"],
                f"{key} 第{page_no}页文字变更，须人工复查",
            )
            require(
                gray_sha(path, page_no) == ref["灰度SHA256"],
                f"{key} 第{page_no}页渲染差异，须复查字体、版本和实页",
            )
        if key == "TK":
            require(
                all(
                    x in norm(contents)
                    for x in ["=-5", "=-4", "4a-1", "3a+3", "3a+5", "4x+3"]
                ),
                "答案缺项",
            )
        print(key, n, "页 A4 通过")


def tables(folder):
    inv = read_csv(folder, "02_")
    require(
        len(inv)
        == len({r["稳定键"] for r in inv})
        == len({r["课次"] for r in inv})
        == 281,
        "目录重复或漏行",
    )
    sources = {r["课次"]: r for r in inv}
    for k, r in sources.items():
        require(
            r["稳定键"] == r["BV号"] + "-" + r["cid"]
            and r["UID"] == "14229967"
            and r["课程"] == "Y" + k[0]
            and re.fullmatch("[a-f0-9]{64}", r["目录SHA256"]),
            "课程身份",
        )
        evidence(r["本轮证据"], r["本轮证据"], False, "目录")
    anchors = read_csv(folder, "19_")
    index = audit.anchors_index(anchors, sources)
    segs = read_csv(folder, "06_")
    numbered(segs, "段号", "S", 46)
    windows = {}
    last = {}
    for r in segs:
        k = r["课次"]
        src = sources[k]
        evidence(src["本轮证据"], r["证据"], True)
        a, b = [int(r[z]) for z in ["起点附近秒", "终点附近秒"]]
        require(
            r["课程"] == src["课程"]
            and last.get(k, 0) <= a < b < int(src["秒"])
            and b - a == int(r["锚距秒"]),
            "观察窗倒序或越界",
        )
        require(
            int(r["首格"]) < int(r["末格"])
            and r["活动类型"] in TYPES
            and all(r.values()),
            "缺片段要素",
        )
        require(
            index.get((k, r["首格"])) == str(a) and index.get((k, r["末格"])) == str(b),
            "首末格与索引不符",
        )
        last[k] = b
        windows[r["段号"]] = r
    formulas = read_csv(folder, "07_")
    numbered(formulas, "编号", "M", 46)
    for f in formulas:
        s = windows[f["段号"]]
        require(
            s["课次"] == f["课次"] and int(s["首格"]) <= int(f["格"]) <= int(s["末格"]),
            "公式脱离原格",
        )
        require(
            index.get((f["课次"], f["格"])) == f["定位秒"],
            f"{f['编号']} 格号与定位秒不符",
        )
        verified = f["数学复核"] == "已独核"
        evidence(s["证据"], f["证据"], verified)
        require(
            verified == bool(f["规范LaTeX"]) and bool(f["独立计算与条件"]), "公式状态"
        )
        if not verified:
            require(
                f["证据"] in ("FORMULA_UNCERTAIN", "DIAGRAM_REQUIRED")
                and f["类"] == "疑",
                "不确定性丢失",
            )
    pairs = read_csv(folder, "08_")
    lookup = {f["编号"]: f for f in formulas}
    require(
        len(pairs) == len({(p["前项"], p["后项"]) for p in pairs}) == 27,
        "转场缺失或重复",
    )
    for key, formula, condition in [
        (
            "M11",
            r"f(\frac{x}{x+1})=x-1\Rightarrow f(t)=\frac{t}{1-t}-1",
            "x≠−1，t≠1，反解x=t/(1−t)，代回分母为1/(1−t)",
        ),
        (
            "M25",
            r"D_{x\mapsto f(x+2)}=[-3,2],\quad D_{x\mapsto f(2x-1)}=[0,5/2]",
            "按自然复合，x+2取遍[−1,4]，再解−1≤2x−1≤4",
        ),
    ]:
        consistent(lookup[key], {"规范LaTeX": formula, "独立计算与条件": condition})
    for p in pairs:
        a, b = [lookup[p[z]] for z in ["前项", "后项"]]
        require(
            a["课次"] == b["课次"] == p["课次"]
            and int(a["格"]) <= int(b["格"])
            and a["数学复核"] == b["数学复核"] == "已独核"
            and all(p.values()),
            "转场证据",
        )
        audit.verify_pair(p, a, b, index)
    endpoints = read_csv(folder, "20_")
    audit.validate_endpoints(endpoints, formulas, windows)
    audit.check_snapshots(folder)
    require(len(read_csv(folder, "11_")) == 17, "课程对照缺项")
    for path in folder.glob("*.md"):
        outcome(path.read_text())
    print(
        "目录",
        len(inv),
        "观察窗",
        len(segs),
        "例项",
        sum(f["类"] == "例" for f in formulas),
        "待查",
        sum(f["类"] == "疑" for f in formulas),
        "转场",
        len(pairs),
    )
    return sources, segs, formulas, pairs, anchors, endpoints


def local(dataset, root, output=None):
    inv, segs, formulas, pairs, anchors, endpoints = dataset
    p = [root / f"{i:02}_{name}" for i, name in enumerate(AREAS)]
    reports = []
    checked = []
    evidence_rows = []
    cache = {}
    for key, src in inv.items():
        file = p[0] / (key[0] + ".json")
        if file not in cache:
            cache[file] = (digest(file), read(file)["data"])
        sha, v = cache[file]
        require(sha == src["目录SHA256"], "目录摘要")
        pg = v["pages"][int(src["当前P"]) - 1]
        require(
            v["bvid"] == src["BV号"]
            and str(pg["cid"]) == src["cid"]
            and pg["part"] == src["分集原题"]
            and pg["duration"] == int(src["秒"])
            and str(v["owner"]["mid"]) == src["UID"],
            "目录身份",
        )
    for k in sorted({s["课次"] for s in segs}):
        src = inv[k]
        meta = bind(p[0] / (k + ".spec.json"), p, persist=False)
        tl = read(p[7] / (k + ".json"))
        require(
            meta["id"] == k
            and meta["identity"] == tl["identity"]
            and tl["spec"] == meta["spec_sha"]
            and meta["video"] == src["BV号"]
            and str(meta["cid"]) == src["cid"],
            "版本与时间线冲突",
        )
        if tl["rows"]:
            timing(tl["rows"], meta["duration"] + 0.001)
        index = read(p[0] / (k + "videoshot.json"))["data"]["index"]
        visuals = {int(v["index"]): v for v in tl["visuals"]}
        require(len(visuals) == len(tl["visuals"]), "重复帧")
        for i, v in visuals.items():
            require(
                v["sec"] == index[i] and digest(p[4] / v["file"]) == v["sha256"],
                "画面摘要或时间",
            )
            require(
                v["text_rows"]
                == [j for j, (x, y, _) in enumerate(tl["rows"]) if x <= v["sec"] < y],
                "错配转写",
            )
            evidence_rows.append(
                [
                    k,
                    src["稳定键"],
                    i,
                    index[i],
                    v["sha256"],
                    digest(p[0] / (k + "videoshot.json")),
                    meta["assets"]["sheet" + str(i // 100)]["sha256"],
                    meta["assets"].get("media", {}).get("sha256", "未取"),
                ]
            )
        old = read(p[9] / (k + ".json"))
        timeline_sha = digest(p[7] / (k + ".json"))
        require(
            old["identity"] == meta["identity"] and old["timeline"] == timeline_sha,
            "父版时间线不匹配",
        )
        previous = {n["segment"]["段号"]: n for n in old["notes"]}
        notes = []
        for s in (s for s in segs if s["课次"] == k):
            a, b = int(s["首格"]), int(s["末格"])
            require(
                visuals[a]["sec"] == int(s["起点附近秒"])
                and visuals[b]["sec"] == int(s["终点附近秒"]),
                "首末格定位",
            )
            ids = audit.anchor_rows(tl["rows"], index[a], index[b])
            require(
                all(
                    set(v["text_rows"]) <= set(ids)
                    for i, v in visuals.items()
                    if a <= i <= b
                ),
                "窗内漏掉画面关联语句",
            )
            terms = [f for f in formulas if f["段号"] == s["段号"]]
            for f in terms:
                require(visuals[int(f["格"])]["sec"] == int(f["定位秒"]), "公式错格")
            parent = previous[s["段号"]]
            require(
                parent["segment"] == s and parent["formulas"] == terms,
                "父版片段或公式有异",
            )
            checked.extend(audit.endpoint_rows(s, terms, tl, parent["rows"], ids))
            if ids != parent["rows"]:
                print(s["段号"], "末锚补入行号", sorted(set(ids) - set(parent["rows"])))
            notes.append(
                {
                    "segment": s,
                    "frames": [v for i, v in visuals.items() if a <= i <= b],
                    "rows": ids,
                    "formulas": terms,
                }
            )
        reports.append(
            (
                k,
                {
                    "identity": meta["identity"],
                    "timeline": timeline_sha,
                    "notes": notes,
                },
            )
        )
        print(k, "转写行", len(tl["rows"]), "格", len(visuals), "窗口", len(notes))
    require(
        [[str(x) for x in row] for row in evidence_rows]
        == [list(r.values()) for r in anchors],
        "原始索引、拼图或音轨摘要不符",
    )
    checked.sort(key=lambda r: r["编号"])
    require(checked == endpoints, "末锚复算与20表不符")
    print("本机身份、索引、画面、公式及末锚复核通过", len(evidence_rows))
    if output is not None:
        dest = audit.export_area(root, output)
        for k, report in reports:
            save(dest[9] / (k + ".json"), report)
            save(dest[8] / (k + ".json"), [f for f in formulas if f["课次"] == k])
            save(dest[10] / (k + ".json"), [q for q in pairs if q["课次"] == k])
        audit.write_rows(dest[12] / "anchors.csv", anchors)
        audit.write_rows(dest[12] / "endpoints.csv", checked)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--output", type=Path, help="独立新目录，省略时只读")
    opts = parser.parse_args()
    if opts.output and not opts.data:
        parser.error("--output 需配合 --data")
    dataset = tables(opts.folder)
    if opts.data:
        local(dataset, opts.data, opts.output)
    if opts.pdf:
        check_pdfs(opts.pdf, opts.folder)
