"""本目录运行，参数依次为印包产物目录、原评审包目录和基线生产构建目录。"""

import csv, hashlib, os, sys, re, tempfile, zipfile
from pathlib import Path
import pymupdf as pdf
import subprocess
from 发放规则 import 元数据, 上限, 配对, 复测
from 制作印包 import compact


def sha(b):
    return hashlib.sha256(b).hexdigest()


def table(f):
    with f.open(encoding="utf-8-sig") as fp:
        return list(csv.DictReader(fp))


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def reject(name, fn, reason):
    try:
        fn()
    except ValueError as e:
        if str(e) == reason:
            print("拦截", name, reason)
            return
        raise
    raise RuntimeError(name)


def unpack(z, d):
    with zipfile.ZipFile(z) as a:
        assert a.testzip() is None and len(set(a.namelist())) == len(a.namelist())
        for f in a.namelist():
            assert not Path(f).is_absolute() and ".." not in Path(f).parts and not f.endswith("/")
        a.extractall(d)
    return {str(f.relative_to(d)): f.read_bytes() for f in d.rglob("*") if f.is_file()}


def verify(out, refs, base, tmp):
    assert __debug__
    student = unpack(next(out.glob("*STUDENT.zip")), tmp / "学生")
    teacher = unpack(next(out.glob("*TEACHER.zip")), tmp / "教师")
    approved = {}
    for tag, digest in [
        (
            "CLASSROOM_BASELINE_R1_F1_REVIEW",
            "7ce9b6683822b79512365d6c460146c7172f90efffc25045640856575ffe5c9e",
        ),
        ("YISHU_SOURCE_R1_F1_REVIEW", "a8ee9e12ca5e46693bf9c83da6a0a0531f57ce9dc930be1241b5a1c19510e03e"),
    ]:
        z = refs / (tag + ".zip")
        assert sha(z.read_bytes()) == digest
        with zipfile.ZipFile(z) as a:
            for n in a.namelist():
                if n.endswith((".pdf", "/材料/空白记录.csv")):
                    approved[n] = a.read(n)
    first = {Path(n).name: b for n, b in approved.items() if "/材料/入口/" in n}
    assert sorted(first) == ["A01.pdf", "A04.pdf", "A07.pdf"]

    def isolate(data):
        check(data == first, "首发与批准原件不符")

    for name in first:
        check(student.get(name) == first[name], name + " 首发与批准入口原件不符，禁止替换")
    isolate(student)
    check(
        sha(next(out.glob("*STUDENT.zip")).read_bytes())
        == "f2dfc96e1d8bab86f88b134d66b7869f8b8e1c5e6e019666fc49e8779d61c431",
        "学生压缩包与R1不一致",
    )
    isolate({n.split("/", 1)[1]: b for n, b in teacher.items() if n.startswith("01_")})
    for name, pattern in [("误夹答案", "完整解析.pdf"), ("误夹封存页", "C01.pdf")]:
        bad = dict(student)
        bad["A01.pdf"] = next(v for k, v in approved.items() if k.endswith("/" + pattern))
        reject(name, lambda: isolate(bad), "首发与批准原件不符")
    t = tmp / "教师"
    manifest = table(t / "打印清单.csv")
    extras = {"打印清单.csv", "02_MATERIAL_INDEX.csv", "04_OVERLAP_AND_EXPOSURE.csv"}
    sources = set(approved) | {"FOUNDATION/F1/" + f.name for f in Path(".").glob("0*.md")}
    expected = {key: 元数据(key) for key in sources}
    check(len(manifest) == len(sources) == len({r["文件"] for r in manifest}), "清单文件重复或遗漏")
    check({r["原件"] for r in manifest} == sources, "清单原件集合有误")
    check(set(teacher) == extras | {r["文件"] for r in manifest}, "包内文件与清单不符")

    def release(row):
        key = row["原件"]
        for col, value in expected[key].items():
            check(row.get(col) == value, f"{Path(key).stem} {col}错误，应为{value}")

    for row in manifest:
        release(row)

    def mutate(i, col, value):
        (row,) = [r for r in manifest if Path(r["文件"]).stem == i]
        check(row[col] != value, "突变未发生")
        reject(i + " " + col, lambda: release(dict(row, **{col: value})), f"{i} {col}错误，应为{row[col]}")

    for args in [
        ("B17", "独立资格", "可独立"),
        ("B17", "发放条件", "先于B03"),
        ("C01", "文件", "02_按需诊断_教师保管/C01.pdf"),
        ("A01", "30人份", "1"),
        ("SC", "收回条件", "可带走"),
        ("B03", "对象", "教师"),
        ("C04", "曝光限制", "可提前看"),
    ]:
        mutate(*args)
    controls = {b for a, b in 配对}
    for row in manifest:
        page = Path(row["文件"]).stem
        if page == "A07":
            check(
                "A07、A08只作对照" in row["独立资格"] and "仅题A09另核" in row["独立资格"],
                "A07页混合资格错误",
            )
        if page.startswith("B") and page in controls:
            check(
                "不计独立" in row["独立资格"] and "目标收齐" in row["发放条件"],
                page + " 对照资格或次序错误",
            )
        if page in ("C01", "C04", "C07", "C11"):
            check(row["文件"].startswith("05_") and row["发放条件"] == 复测, page + " 封存条件不符")

    def rule(row):
        check(all(v.strip() for v in row.values()), "清单条件缺失")

    reject("漏发放条件", lambda: rule(dict(manifest[0], 发放条件="")), "清单条件缺失")
    pages = 0
    for row in manifest:
        rule(row)
        name = row["文件"]
        data = teacher[name]
        check(sha(data) == row["SHA256"], name + " 摘要错误")
        k = name[:2]
        assert (row["对象"] == "教师") == (k in ("04", "06"))
        assert (row["必选"] == "必印") == (k == "01")
        if row["原件"] in approved:
            check(data == approved[row["原件"]], name + " 与原件字节不符")
        else:
            src = Path(row["原件"].split("/")[-1])
            assert src.is_file() and k == "04" and src.suffix == ".md"
        if name.endswith(".pdf"):
            doc = pdf.open(stream=data, filetype="pdf")
            check(str(len(doc)) == row["页数"], name + " 页数错误")
            if row["原件"] not in approved:
                body = "".join(p.get_text(clip=pdf.Rect(0, 48, 595, 794)) for p in doc)
                text = "".join(
                    l.lstrip("# ").replace("|", "")
                    for l in src.read_text().splitlines()
                    if not l.startswith("|---")
                )
                check(compact(body) == compact(text), name + " 正文与教师稿不符")
            for p in doc:
                pages += 1
                assert abs(p.rect.width - 595.28) < 1 and abs(p.rect.height - 841.89) < 1
                assert all(doc.extract_font(a[0])[3] for a in p.get_fonts())
                assert "\ufffd" not in p.get_text()
                if k == "01":
                    assert not re.search("教师|解析|复测|答案|封存", p.get_text())
        else:
            check(row["页数"] == "电子", name + " 应标电子")
    fresh = tmp / "重建表"
    fresh.mkdir()
    subprocess.run([sys.executable, "-B", "索引.py", str(fresh)], check=True)
    for n in extras - {"打印清单.csv"}:
        check(teacher[n] == Path(n).read_bytes() == (fresh / n).read_bytes(), n + " 与题源重建结果不同")
    idx = table(t / "02_MATERIAL_INDEX.csv")
    keys = {r["完整编号"] for r in idx}
    assert len(keys) == len(idx)
    lookup = {r["完整编号"]: r for r in idx}
    for row in idx:
        rule(row)
        check(row["资格上限"] == 上限(row["角色"]), row["完整编号"] + " 角色上限不符")
        line = (Path("../../..") / row["仓库源文件"]).read_text().splitlines()[int(row["起行"]) - 1]
        assert sha(line.encode()) == row["行摘要"]
        prefix, *_, i = row["完整编号"].split("/")
        if prefix in ["FORMAL", "PILOT", "UNIT1"]:
            assert "{" + i + "}" in line
        if prefix == "CBR1":
            assert line.startswith(i + "|")
            check((i in controls) == (row["角色"] == "对照"), i + " 与基线配对身份冲突")
            if i.startswith("C"):
                check(row["首发条件"] == 复测, i + " 起算规则不符")

    def resolve(key):
        check("/" in key, "禁止短号拼接")
        check(key in keys, "项目版本或题号不符")

    reject("错版", lambda: resolve("CBR1/F2/A01/A02"), "项目版本或题号不符")
    reject("基线C01题与试点C01页混用", lambda: resolve("C01"), "禁止短号拼接")
    seen = set()
    edges = table(t / "04_OVERLAP_AND_EXPOSURE.csv")

    def endpoints(r):
        a, b = (lookup[r[k]] for k in ("完整源号", "完整目标号"))
        for label, end in [("左", a), ("右", b)]:
            check(
                r[label + "项角色"] == end["角色"] and r[label + "项原发放限制"] == end["首发条件"],
                end["完整编号"] + " 角色或发放限制冲突",
            )
        check(r["独立资格"] == "左：" + a["资格上限"] + "。右：" + b["资格上限"], "关系两端资格越界")

    for col in ("完整源号", "完整目标号"):
        target = next(row for row in edges if row[col] == "CBR1/F1/B17/B17")
        reject(col + "对照升级", lambda: endpoints(dict(target, 独立资格="可计独立")), "关系两端资格越界")
    for r in edges:
        rule(r)
        endpoints(r)
        for k, col in [("完整源号", "来源"), ("完整目标号", "去向")]:
            resolve(r[k])
            assert r[k].split("/")[0] == r[col]
            seen.add(r[k])
    assert seen == keys and len(set(r["分类"] for r in edges)) == 10
    assert {k for k in keys if k.startswith("CBR1/")} == {
        r["完整编号"] for r in idx if r["仓库源文件"].endswith("/baseline-r1/items.txt")
    }
    for f in Path(".").glob("0*.md"):
        s = f.read_text()
        for i in re.findall(r"(?<![A-Z])(?:[ABCFX]\d\d|PC\d\d|PT\d\d)(?![0-9])", s):
            assert sum(key.endswith("/" + i) for key in keys) == 1, (f, i)
    print(
        "原件逐字节通过，学生3份3页，教师",
        sum(n.endswith(".pdf") for n in teacher),
        "份",
        pages,
        "页，索引",
        len(keys),
        "关系",
        len(edges),
    )
    # 使用生产记录入口，先判定阳性对照，再检查实际拒绝原因与待核状态。
    sys.path.insert(0, str(Path("../baseline-r1").resolve()))
    base = base.resolve()
    os.chdir("../baseline-r1")
    from cases import run, FIELDS, qualified, b

    def r(i, n, **kw):
        row = dict.fromkeys(FIELDS, "")
        row.update(
            匿名代号="模拟甲",
            日期="2026-12-06",
            题号=i,
            技能=b.items[i][0],
            原始首答="模拟",
            首笔="模拟行",
            正误="错",
            首次帮助="0",
            最高帮助="0",
            原题接触="否",
            答案接触="否",
            泄题近解="否",
            首次="是",
            已教="是",
            先修核实="是",
            证据="E1",
            整题资格="练习" if i in b.controls else "独立执行",
            完整编号=qualified(b.groups, i),
            同日序=str(n),
            批次="模拟批",
            相关回补日="无",
            相关披露日="无",
        )
        return dict(row, **kw)

    def test(name, rows, msg, code=1):
        f = tmp / (name + ".csv")
        with f.open("w", newline="") as fp:
            w = csv.DictWriter(fp, FIELDS)
            w.writeheader()
            w.writerows(rows)
        run(base, f, code, msg)

    a = r("B03", 1)
    test("正常目标", [a, r("B17", 2)], "整题独立执行|整题练习", 0)
    test("对照早发", [r("B17", 1), r("B03", 2)], "对照先发")
    test("重复证据", [a, r("B03", 2)], "重复首次")
    test("泄露当未见", [dict(a, 泄题近解="是", 相关披露日="2026-12-01")], "接触已知")
    test("回补日缺失", [r("C01", 1, 相关回补日="待核", 间隔整日="3")], "暂不计独立", 0)
    test("受助冒充独立", [dict(a, 首次帮助="2", 最高帮助="2")], "整题已有帮助")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("请勿关闭断言")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            verify(*map(Path, sys.argv[1:]), Path(tmp))
        except ValueError as exc:
            sys.exit("拒绝：" + str(exc))
