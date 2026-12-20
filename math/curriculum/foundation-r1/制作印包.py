"""在本目录执行。参数为基线和一数原评审压缩包所在目录及空的库外产物目录。"""

from pathlib import Path
import csv, hashlib, io, json, subprocess, sys, unicodedata, zipfile
import pymupdf as pdf
from 发放规则 import 目录, 元数据


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(s):
    return "".join(unicodedata.normalize("NFKC", s).split())


def build(archive, out):
    assert __debug__ and not out.exists() and Path("../../..").resolve() not in out.resolve().parents
    out.mkdir(parents=True)
    teacher = out / "教师"
    preview = out / "预览"
    preview.mkdir()
    dirs = 目录
    for d in dirs:
        (teacher / d).mkdir(parents=True)
    rows = []

    def add(key, data):
        row = 元数据(key)
        dest = teacher / row["文件"]
        assert not dest.exists()
        dest.write_bytes(data)
        row["页数"] = "电子" if dest.suffix == ".csv" else len(pdf.open(stream=data, filetype="pdf"))
        row["SHA256"] = sha(data)
        rows.append(row)

    refs = [
        (
            "CLASSROOM_BASELINE_R1_F1_REVIEW",
            "7ce9b6683822b79512365d6c460146c7172f90efffc25045640856575ffe5c9e",
        ),
        ("YISHU_SOURCE_R1_F1_REVIEW", "a8ee9e12ca5e46693bf9c83da6a0a0531f57ce9dc930be1241b5a1c19510e03e"),
    ]
    for tag, digest in refs:
        raw = (archive / (tag + ".zip")).read_bytes()
        assert sha(raw) == digest
        z = zipfile.ZipFile(io.BytesIO(raw))
        for path in sorted(z.namelist()):
            if not path.endswith(".pdf") and not path.endswith("/材料/空白记录.csv"):
                continue
            add(path, z.read(path))
    assert len(rows) == 50
    for f in sorted(Path(".").glob("0*.md")):
        code = f.name[:2]
        lines = f.read_text().splitlines()
        body = [
            """#set page(paper:"a4", margin:(x:18mm,y:19mm),
 header:[#text(size:9pt,fill:luma(70))[高一数学    /    首次试教     #h(1fr) 教师留用    ·    协调稿 R1 F1] #line(length:100%,stroke:0.6pt)],
 footer:[#line(length:100%,stroke:0.4pt) #text(size:9pt)[原答、追问与订正分开保存 #h(1fr) 课堂协调    /    """
            + code
            + """    ·    #context counter(page).display()]])
#set text(font:("Noto Sans CJK SC","DejaVu Sans"),lang:"zh",size:11.8pt)
#set par(leading:0.65em,spacing:0.85em,justify:true)
"""
        ]
        expected = []
        table_open = False
        for l in lines:
            if table_open and not l.startswith("|"):
                body.append(")\n\n")
                table_open = False
            if not l:
                continue
            if l.startswith("|"):
                if l.startswith("|---"):
                    continue
                if not table_open:
                    body.append(
                        "#table(columns:(24mm, 1.2fr, 1fr), inset:6pt, stroke:0.5pt, fill:(x,y)=>if y==0 {luma(223)} else if calc.even(y) {luma(247)},\n"
                    )
                    table_open = True
                for cell in l.strip("|").split("|"):
                    expected.append(cell)
                    body.append("[#text(size:11pt," + json.dumps(cell, ensure_ascii=False) + ")],\n")
                continue
            if l.startswith("08　") or (expected and l.startswith("# ")):
                body.append("#pagebreak()\n")
            expected.append(l.lstrip("# "))
            style = (
                'size:18pt,weight:"bold",'
                if l.startswith("# ")
                else 'size:14pt,weight:"bold",'
                if l.startswith("##")
                else ""
            )
            body.append("#text(" + style + json.dumps(l.lstrip("# "), ensure_ascii=False) + ")\n\n")
        source = out / (code + ".typ")
        source.write_text("".join(body))
        proc = subprocess.run(
            ["typst", "compile", "--creation-timestamp", "1797724800", source, "-"],
            capture_output=True,
            check=True,
        )
        assert not proc.stderr, proc.stderr
        doc = pdf.open(stream=proc.stdout, filetype="pdf")
        total = ""
        for n, p in enumerate(doc, 1):
            assert abs(p.rect.width - 595.28) < 1 and abs(p.rect.height - 841.89) < 1
            assert all(doc.extract_font(a[0])[3] for a in p.get_fonts())
            assert all(p.rect.contains(pdf.Rect(b[:4])) for b in p.get_text("blocks"))
            for span in p.get_texttrace():
                assert all(ch[1] != 0 for ch in span["chars"])
            total += p.get_text(clip=pdf.Rect(0, 48, 595, 794))
            p.get_pixmap(matrix=pdf.Matrix(1.7, 1.7), colorspace=pdf.csGRAY).save(
                preview / f"{code}-{n}.png"
            )
        print(code, len(doc), len(compact(total)))
        assert compact(total) == compact("".join(expected)), (total[:80], total[-60:])
        add("FOUNDATION/F1/" + f.name, proc.stdout)
    for pattern in ["02*csv", "04*csv"]:
        f = next(Path(".").glob(pattern))
        (teacher / f.name).write_bytes(f.read_bytes())
    with (teacher / "打印清单.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        w = csv.DictWriter(
            fp,
            fieldnames="文件 原件 页数 对象 必选 1人份 10人份 30人份 发放条件 收回条件 曝光限制 独立资格 SHA256".split(),
        )
        w.writeheader()
        w.writerows(sorted(rows, key=lambda row: row["文件"]))
    for who, folder in [("TEACHER", teacher), ("STUDENT", teacher / dirs[0])]:
        with zipfile.ZipFile(
            out / ("CLASSROOM_FOUNDATION_FIRST_TRIAL_F1_" + who + ".zip"),
            "x",
            compression=zipfile.ZIP_DEFLATED,
        ) as z:
            for f in sorted(folder.rglob("*")):
                if f.is_file():
                    member = zipfile.ZipInfo(str(f.relative_to(folder)), (2026, 12, 20, 0, 0, 0))
                    z.writestr(member, f.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
