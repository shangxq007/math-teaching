"""本次冻结样本的人工审定依据。离线查格号与数学条目，本地再读原表和原格。"""

import csv
from pathlib import Path

from study import area, digest, require

# 两个编号的后两位及共同格。0 表示只作跨段设计比较。
# 依据是逐图审读，不能由两个代表格的距离推断。
COMMON = {
    (3, 4): 37,
    (4, 5): 39,
    (5, 6): 46,
    (6, 7): 46,
    (7, 8): 54,
    (8, 10): 0,
    (10, 11): 108,
    (12, 13): 148,
    (14, 15): 183,
    (15, 16): 0,
    (17, 18): 23,
    (18, 19): 23,
    (19, 20): 23,
    (24, 25): 112,
    (26, 27): 155,
    (28, 29): 30,
    (29, 30): 54,
    (30, 31): 0,
    (31, 32): 0,
    (32, 33): 70,
    (34, 35): 54,
    (35, 36): 0,
    (36, 37): 99,
    (38, 39): 0,
    (40, 42): 0,
    (42, 43): 0,
    (44, 45): 140,
}

# 仅锁定审定批次。遇到新证据先核原件，不能自动重写参照值。
FROZEN = {
    "02": "c35d2a41c944652bcd61f7d391f97be459999e6d4ec8b3458000f59711feb280",
    "06": "045200652b5e1f2857499e657c87aab3c38f0b086aa476dc05317450f2df9c5c",
    "07": "ae1122a2da0e6cf30c1337e39f19238366ba120b81845e34c124ad394dc6e1bf",
    "08": "efab49657110935217f46a1b7a1628726f9885b4a38b8d11a8066b63254a7f9d",
    "19": "4f7ca467761a1eaa5cd953de319df63d704290a38bf10fd8e992633e8e768868",
    "20": "6a693ffd216ea541d4f55712548bd7c10af430b78f78d8647828c469a308d8e2",
    "21": "a07a17513faad659bcba668e5e17b12a93df558b7adecd9a4c5a4f671108ffd8",
}


def anchors_index(rows, sources):
    index = {}
    for row in rows:
        k = row["课次"]
        key = (k, row["格"])
        require(
            key not in index
            and sources[k]["稳定键"] == row["稳定键"]
            and 0 <= int(row["秒"]) < int(sources[k]["秒"]),
            f"{key} 来源或时间冲突",
        )
        index[key] = row["秒"]
    require(len(index) == 150 and len({k for k, _ in index}) == 8, "索引规模")
    return index


def verify_pair(p, a, b, index):
    pair = int(a["编号"][1:]), int(b["编号"][1:])
    frame = COMMON.get(pair)
    msg = f"{a['编号']}→{b['编号']} 共同格、代表格或证据分类不符"
    require(frame is not None, msg)
    if not frame:
        kind = "跨段"
    elif a["格"] == b["格"] or pair == (6, 7):
        kind = "同帧共现"
    else:
        kind = "板书递增"
    require(
        p["邻接依据"] == kind
        and p["父版标记"] == ("同屏" if frame else "跨段")
        and p["前代表格"] == a["格"]
        and p["后代表格"] == b["格"]
        and p["共同格"] == (str(frame) if frame else "未据")
        and p["共同格秒"] == (index.get((p["课次"], str(frame))) if frame else "未据")
        and p["授课相邻性"] == "未核实",
        msg,
    )


def anchor_rows(rows, first, last):
    """画面锚点集合的跨度为闭区间，语句为左闭右开。"""
    require(first <= last, "观察锚倒序")
    return [i for i, (x, y, _) in enumerate(rows) if x <= last and first < y]


def endpoint_rows(segment, terms, timeline, before, after):
    """与冻结 09 中实存行号逐窗对读。只导出索引，不含语句。"""
    a, b = (int(segment[key]) for key in ("起点附近秒", "终点附近秒"))
    records = timeline["rows"]
    require(
        before == [i for i, (x, y, _) in enumerate(records) if x < b and a < y],
        "父版行集异常",
    )
    at_end = [i for i, (x, y, _) in enumerate(records) if x <= b < y]
    require(sorted(set(before + at_end)) == after, "新旧差异超出末锚")
    ids = lambda seq: "|".join(str(i) for i in seq) or "无"
    for f in terms:
        if f["格"] == segment["末格"]:
            yield {
                "编号": f["编号"],
                "课次": f["课次"],
                "段号": f["段号"],
                "格": f["格"],
                "定位秒": str(b),
                "覆盖": segment["自动转写"],
                "末锚命中行号从零计": ids(at_end),
                "行区间秒": "|".join(
                    f"[{records[i][0]},{records[i][1]})" for i in at_end
                )
                or "无",
                "父窗行数": str(len(before)),
                "修订窗行数": str(len(after)),
                "新增行号": ids(sorted(set(after) - set(before))),
                "核对": "无覆盖"
                if not at_end
                else "补入"
                if before != after
                else "原含",
                "数学复核": f["数学复核"],
            }


def validate_endpoints(rows, formulas, windows):
    expected = [r for r in formulas if r["格"] == windows[r["段号"]]["末格"]]
    require(len(rows) == len(expected) == 31, "末锚条数")
    for r, f in zip(rows, expected):
        require(
            all(
                r[key] == f[key]
                for key in ("编号", "课次", "段号", "格", "定位秒", "数学复核")
            )
            and r["覆盖"] == windows[r["段号"]]["自动转写"],
            "末锚来源不符",
        )
        missing = {"M14": "563", "M30": "142"}.get(f["编号"], "无")
        require(
            r["新增行号"] == missing
            and int(r["修订窗行数"]) - int(r["父窗行数"]) == int(missing != "无")
            and r["核对"]
            == (
                "补入"
                if missing != "无"
                else "原含"
                if r["覆盖"] == "交叉定位"
                else "无覆盖"
            ),
            f"{f['编号']} 末锚差异",
        )
    print("末锚 31，转写交叉定位 18（原含 16、补入 2），仅图 13")


def check_snapshots(folder):
    for name, sha in FROZEN.items():
        files = list(folder.glob(name + "_*.csv"))
        require(
            len(files) == 1 and digest(files[0]) == sha,
            f"{name} 表与逐项复核版有差异，须人工重审",
        )


def export_area(root: Path, output: Path):
    root, output = root.resolve(), output.resolve()
    require(
        root != output and root not in output.parents and output not in root.parents,
        "派生输出须与原始研究目录隔离",
    )
    output.mkdir(parents=True, exist_ok=False)
    return area(output)


def write_rows(path, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
