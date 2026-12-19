"""审阅包离线检查。可选用外部素材逐格复核并导出带来源的标注。"""

import argparse
import csv
import re
import subprocess
import unicodedata
from pathlib import Path

from study import area, bind, digest, read, require, save, timing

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
        "表达式或限制与审定条目不同",
    )


def page_text(code, text):
    text = norm(text)
    require("学生用" in text and "教师" not in text and "YD-C" not in text, "师生混页")
    forbidden = {
        "S0": ["=-5", "3×(-1)", "答案", "先代", "先乘", "代入"],
        "S1": ["=-4", "3a+5", "3a+3", "w(2)无定义", "先查", "答案"],
        "SD": ["=6a-3", "=2a-1", "x=5", "答案", "解答"],
    }
    require(not any(s in text for s in forbidden.get(code, [])), "独答页出现提示或答案")


def outcome(text):
    require(
        not re.search(
            r"保证提分|必提\d+分|实测提分|实测提高\d+分|学习效果已证实|实际提分\d+",
            text,
        ),
        "把估计写成实测",
    )


def check_pdfs(folder):
    sizes = {
        "S0": 1,
        "S1": 1,
        "SA": 2,
        "SB": 2,
        "SD": 2,
        "TA": 1,
        "TB": 1,
        "TD": 1,
        "TK": 1,
    }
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
        for page in pages:
            if key[0] == "S":
                page_text(key, page)
            else:
                require("教师留用" in page, "缺教师页标记")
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
    for p in pairs:
        a, b = [lookup[p[z]] for z in ["前项", "后项"]]
        require(
            a["课次"] == b["课次"] == p["课次"]
            and int(a["格"]) <= int(b["格"])
            and a["数学复核"] == b["数学复核"] == "已独核"
            and all(p.values()),
            "转场证据",
        )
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
    return sources, segs, formulas, pairs


def local(dataset, root):
    inv, segs, formulas, pairs = dataset
    p = area(root)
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
        meta = bind(p[0] / (k + ".spec.json"), p)
        tl = read(p[7] / (k + ".json"))
        require(
            meta["identity"] == tl["identity"]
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
        notes = []
        for s in (s for s in segs if s["课次"] == k):
            a, b = int(s["首格"]), int(s["末格"])
            require(
                visuals[a]["sec"] == int(s["起点附近秒"])
                and visuals[b]["sec"] == int(s["终点附近秒"]),
                "首末格定位",
            )
            ids = [
                i
                for i, (x, y, _) in enumerate(tl["rows"])
                if x < index[b] and index[a] < y
            ]
            terms = [f for f in formulas if f["段号"] == s["段号"]]
            for f in terms:
                require(visuals[int(f["格"])]["sec"] == int(f["定位秒"]), "公式错格")
            notes.append(
                {
                    "segment": s,
                    "frames": [v for i, v in visuals.items() if a <= i <= b],
                    "rows": ids,
                    "formulas": terms,
                }
            )
        save(
            p[9] / (k + ".json"),
            {
                "identity": meta["identity"],
                "timeline": digest(p[7] / (k + ".json")),
                "notes": notes,
            },
        )
        save(p[8] / (k + ".json"), [f for f in formulas if f["课次"] == k])
        save(p[10] / (k + ".json"), [q for q in pairs if q["课次"] == k])
        print(k, "转写行", len(tl["rows"]), "格", len(visuals), "窗口", len(notes))
    with (p[12] / "anchors.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "课次",
                "稳定键",
                "格",
                "秒",
                "单格SHA256",
                "索引响应SHA256",
                "拼图SHA256",
                "音轨SHA256",
            ]
        )
        writer.writerows(evidence_rows)
    print("本机身份、索引、画面与公式关联通过", len(evidence_rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--pdf", type=Path)
    opts = parser.parse_args()
    dataset = tables(opts.folder)
    if opts.data:
        local(dataset, opts.data)
    if opts.pdf:
        check_pdfs(opts.pdf)
