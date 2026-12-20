"""在本目录生成两张表。可选参数为独立输出目录。"""

import sys
from 发放规则 import 一数, 复测, 上限, 选测, 入口
from pathlib import Path
import re, csv, hashlib

dest = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
root = Path("../../..")
c = Path("..")


def read(f):
    return list(csv.DictReader(open(c / f, encoding="utf-8-sig")))


def table(name, head, rows):
    with open(dest / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        w.writerows(rows)


index = {}
meta = {}


def item(i, key, src, anchor, role, release):
    p = root / src
    lines = p.read_text().splitlines()
    n = anchor if type(anchor) == int else next(n for n, l in enumerate(lines, 1) if anchor in l)
    assert key not in meta and i not in index
    index[i] = key
    meta[key] = [key, src, n, hashlib.sha256(lines[n - 1].encode()).hexdigest(), role, release]


def basefile(f):
    return (c / "baseline-r1" / f).read_text().splitlines()[1:]


pairs = [l.split("|") for l in basefile("pairs.txt")]
controls = {l[1] for l in pairs}
for l in basefile("items.txt"):
    i = l[:3]
    n = int(i[1:])
    page = (
        i
        if i.startswith("B")
        else i[0] + "%02d" % max(j for j in ([1, 4, 7] if i[0] == "A" else [1, 4, 7, 11]) if j <= n)
    )
    role, release = (
        ("封存", 复测)
        if i.startswith("C")
        else ("对照", "入口按原页序或同批B目标全收后，仅练习")
        if i in controls
        else ("入口", 入口[page] + "，未教跳过")
        if i.startswith("A")
        else ("选测", 选测)
    )
    item(i, "CBR1/F1/" + page + "/" + i, "math/curriculum/baseline-r1/items.txt", i + "|", role, release)
ys = "math/curriculum/yishu-source-r1/print/lesson.typ"
for page, num in dict(S0=1, SZ=1, SC=1, SA=7, SB=11, SD=10, S1=4).items():
    rule = 一数[page]
    lines = (root / ys).read_text().splitlines()
    start = next(n for n, l in enumerate(lines) if 'mode == "' + page + '"' in l)
    end = next(n for n, l in enumerate(lines) if n > start and "else if mode" in l)
    for j in range(1, num + 1):
        n = next(
            n + 1
            for n in range(start, end)
            if (num == 1 and "#space(" in lines[n])
            or re.search(r"#q\(?\[" + str(j) + r"\]", lines[n])
            or (j == 11 and "*11*" in lines[n])
        )
        code = page if num == 1 else page + "." + str(j)
        suffix = "单题" if num == 1 else "YD-%02d" % j if page == "SD" else str(j)
        item(
            code,
            "YISHU-SOURCE-R1-F1/" + page + "/" + suffix,
            ys,
            n - 3 if num == 1 and page == "S0" else n - 1 if num == 1 else n,
            {"SA": "基础练习", "SB": "标准练习", "SC": "对照", "S1": "离堂观察"}.get(page, "分流观察"),
            rule,
        )
item("SA.加练", "YISHU-SOURCE-R1-F1/SA/有余力再做", ys, "求 $f(2a-1)$", "基础练习", "SA第二面收束时按需")
s3 = "math/curriculum/application-r1/prototypes/S3-"
for j in (
    ["示范一", "示范二", "示范三", "示范四"] + ["诊 " + str(n) for n in range(1, 9)] + ["独立甲", "独立乙"]
):
    solo = j.startswith("独立")
    item(
        j.replace(" ", ""),
        "CLASSROOM-APPLICATION-AUDIT-R1-F1/S3/" + j.replace(" ", ""),
        s3 + (("1" if j.endswith("甲") else "2") + "-response.typ" if solo else "student.typ"),
        3 if solo else "#sub[" + j,
        "独立候选" if solo else "示范" if j.startswith("示范") else "带练",
        "另期核先修、原题及近解接触后单收" if solo else "收相关目标后按原型教学",
    )
for letter in "甲乙丙丁":
    item(
        "母" + letter,
        "CLASSROOM-APPLICATION-AUDIT-R1-F1/S3/学习页05/母题" + letter,
        s3 + "student.typ",
        "#sub[" + letter + "　",
        "带练",
        "四题同页记接触，先核与试点共有子问",
    )
for n, page in enumerate(["03", "02", "03", "04"], 1):
    item(
        "简" + str(n),
        "CLASSROOM-APPLICATION-AUDIT-R1-F1/S3/学习页" + page + "/简" + str(n),
        s3 + "student.typ",
        "#sub[简 " + str(n),
        "带练",
        "按原页练习，简4另期选做",
    )
rel = {r["编号"]: r for r in read("RELEASE.csv")}
for r in read("EXERCISE_CROSSWALK.csv"):
    i = r["题号"]
    if i in rel:
        a = rel[i]
        role = "封存" if "封存" in a["对象"] else "试点" + a["用途"]
        key = "PILOT/" + a["版本"] + "/" + a["单页"] + "/" + i
        rule = a["首发"] + " " + a["发放条件"]
    elif i in "F01 F02 F03 F04 F05 F07 F10 F12 F13 F14 F20 F21 F23 F54 F56 F70".split():
        key = "FORMAL/027e37b3ae8e0734440733084d5b8df77f5e11c9/" + r["主概念"] + "/" + i
        role = "正式练习"
        rule = r["主概念"] + "按原先修"
    else:
        continue
    item(i, key, "math/" + r["题源"].split("#")[0], i, role, rule)
for r in read("UNIT1_EXIT.csv"):
    i = r["编号"]
    item(
        i,
        "UNIT1/" + r["版本"] + "/" + r["先修及首发节末"] + "/" + i,
        "math/" + r["题源"].split("#")[0],
        i,
        "封存",
        r["先修及首发节末"] + "节末核未见，单收",
    )
refs = {}
for file in ("RELEASE.csv", "UNIT1_EXIT.csv"):
    for line, r in enumerate(read(file), 2):
        if r["编号"] not in index:
            continue
        if file == "RELEASE.csv":
            fields = [
                r["先修"],
                r["关联解"],
                r["首发"] + " " + r["发放条件"],
                r["对象"] + "；" + r["支持"] + "；独测候选" + r["独测候选"],
            ]
        else:
            fields = [
                r["先修及首发节末"],
                r["收卷后回访"],
                r["先修及首发节末"] + "节末单收",
                r["对象"] + "；" + r["支持"],
            ]
        refs[index[r["编号"]]] = [file + "#" + str(line), *fields]
for key, row in meta.items():
    row.extend([上限(row[4]), *refs.get(key, ["—"] * 5)])
table(
    "02_MATERIAL_INDEX.csv",
    "完整编号 仓库源文件 起行 行摘要 角色 首发条件 资格上限 原表行含表头 原表先修 关联解或收卷后回访非先修 原表首发 原表对象与支持",
    meta.values(),
)
notes = {(r["完整源号"], r["完整目标号"]): r["边界"] for r in read("foundation-r1/使用边界.csv")}
types = "完全重复 换记号同任务 换数变式 同技能不同推理 目标与对照 先修 教学后独测候选 可能泄露答案或方法 延迟复测候选 无实质干扰".split()
out = []


def edge(i, j, t, skill, reason):
    a, b = index[i], index[j]
    t = int(t)
    first, action = {
        1: ("两版择一", "同题只留首次，另一版并记接触"),
        2: ("择一收答", "核对换名对应，只算一次"),
        3: ("先左后右", "分记熟悉度，核查是否已示范"),
        4: ("先左后右", "另存不同推理与答案形态"),
        5: ("先收左，再发右", "对照只练习，逆序目标降级"),
        6: ("先核左项再进右项", "撤提示，再核右项实际起笔"),
        7: ("先教左，撤资料另收右", "先核先修、未见和无提示"),
        8: ("先收左再展示右", "如已看右且泄露关键步，左降练习"),
        9: ("左后另日单发右", "按原首发节与复测规则"),
        10: ("各按原节", "独立记录，不相互替代"),
    }[t]
    if i == "B03" and j == "B19":
        action += "，先保留代入"
    if j == "SZ":
        action = 一数["SZ"]
    if i == "A02" and j == "S0":
        action += "；不得直接替代S0"
    if i == "S0" and j == "SD.7":
        action += "；SD另次，逆序S0只练习"
    if j == "SC":
        action += "；两面都收后再发"

    if j == "PT19":
        first = "先收左，右按原节后发"
    risk = (
        "高"
        if (i, j) in [("SB.10", "C05"), ("B25", "C01"), ("A04", "C10")] or t in [1, 2, 5, 8]
        else "低"
        if t in [6, 10]
        else "中"
    )
    reuse = (
        "只认同一原答一次"
        if t in [1, 2]
        else "可核原答替SZ，禁重复计数"
        if j == "SZ"
        else "只参考左项，不代答右项"
    )
    if j.startswith("C") and j[1:].isdigit():
        action = 复测
    if (i, j) == ("B17", "示范二"):
        first = "先收B03等目标，再取B17对照，最后示范"
        action = "B17始终只作对照，示范二只作教学，两项均不得升级"
    if (i, j) == ("SA.5", "示范四"):
        first = "需保留原答时先收SA第5题练习，再展示示范四"
        action = "示范记接触。仅首问同构，第二问由等式反求规则，另记"
        reuse = "练习保留未展开行与化简结果，示范不计作答"
    if (i, j) == ("母丁", "PT21"):
        first = "按原课择用，先见共有首问就记接触"
        action = "仅首问重复，另存限制到非负输入后的回答；均不计陌生迁移"
    if (i, j) == ("PC06", "PC08"):
        first = "收整页保留PC06预测，再发C08，收PC08原答后才帮助"
    if (i, j) == ("母丁", "母丙"):
        first = "同页按原序，均为教学"
    if i in ("母甲", "母乙", "母丙", "简1", "简2", "简3"):
        first = "各按原课次，登记先见项；封存页按原表核准才发"
        action = "核查先见内容是否透露后题关键步骤，保留两项原使用上限"
    if i != "B17" and t == 8 and meta[a][4] in ("带练", "对照", "基础练习", "标准练习"):
        action += "；左项本就只作练习"
    if i.startswith("SA.") and j.startswith("SB."):
        first = "两版择用，若先用基础版则记接触"
    possible = "左：" + meta[a][6] + "。右：" + meta[b][6]
    boundary = notes.pop((a, b), "按两端原限制执行，未列关系不能证明未见")
    out.append(
        [
            a.split("/")[0],
            a,
            b.split("/")[0],
            b,
            types[t - 1],
            skill,
            reason,
            risk,
            first,
            reuse,
            possible,
            action,
            meta[b][5],
            meta[a][5],
            meta[a][4],
            meta[b][4],
            boundary,
        ]
    )


for (i, j, note), skill in zip(
    pairs,
    "负数乘加 减负积 记号与求值 分母限制 正代与反求 多处替换 数式输入 加一位置 分配律 固定参数 零边界 点与值 全称判断 等价变形".split(),
    strict=True,
):
    edge(i, j, 5, skill, note)
for line in Path(__file__).with_name("对读.txt").read_text().splitlines():
    if line:
        edge(*line.split(" ", 4))
assert not notes, notes
assert set(index.values()) == {r[k] for r in out for k in (1, 3)}, [
    i for i in index if index[i] not in str(out)
]
table(
    "04_OVERLAP_AND_EXPOSURE.csv",
    "来源 完整源号 去向 完整目标号 分类 共同技能 推理差别与判据 风险 顺序 原证据复用 独立资格 教师动作 右项原发放限制 左项原发放限制 左项角色 右项角色 使用边界",
    out,
)
print(len(index), len(out))
