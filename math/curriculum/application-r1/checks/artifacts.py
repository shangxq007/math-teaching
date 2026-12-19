"""核对外部印件和灰度稿，生成逐页清单。"""
import csv
import sys
from pathlib import Path
from build import independent, pdf, root
from approved import inspect_page

if not __debug__:
    raise RuntimeError("请开启断言")
out=Path(sys.argv[1]).resolve()
assert root not in out.parents and root!=out
rows=[]
png=set()
names={p.stem for p in (root/"prototypes").glob("*.typ")}-{"page","collection"}|{"teacher-collection"}
assert len(names)==32 and names=={p.stem for p in (out/"pdf").glob("*.pdf")}
for name in sorted(names):
    doc=pdf.open(out/"pdf"/(name+".pdf"))
    for i,p in enumerate(doc,1):
        if name=="teacher-collection":
            picture=f"teacher-{i:02}.png"
        elif name.startswith(("S3","chain","shell")):
            picture=f"{name}-{i}.png"
        else:
            picture=f"{name}.png"
        png.add(picture)
        preview=pdf.Pixmap(str(out/"gray"/picture))
        inspect_page(name,i,preview)
        assert preview.n==1 and preview.samples==p.get_pixmap(colorspace=pdf.csGRAY,dpi=128).samples
        fonts=p.get_fonts()
        assert all(doc.extract_font(f[0])[3] for f in fonts)
        assert any("NotoSansCJK" in f[3] for f in fonts)
        assert all(g[1]!=0 for z in p.get_texttrace() for g in z["chars"])
        assert abs(p.rect.width-595.276)<.1 and abs(p.rect.height-841.89)<.1
        w=p.get_text()
        category="教师"
        if name.endswith("-response"):
            assert independent(w) and len(doc)==1
            category="单发"
        if name.endswith("-student"):
            assert "学习页" in w and "教师讲解" not in w and "答案与核验" not in w
            category="学习"
        rows.append([name+".pdf",i,category,picture,round(p.rect.width,2),round(p.rect.height,2),
                     "、".join(sorted(set(f[3].split("+")[-1] for f in fonts))),"通过"])
assert len(rows)==56 and len(png)==56 and png=={f.name for f in (out/"gray").glob("*.png")}
for kind,total in zip(("单发","学习","教师"),(12,19,25)):
    assert sum(r[2]==kind for r in rows)==total
    print(kind,total)
(out/"tests").mkdir(exist_ok=True)
with (out/"tests"/"印件汇总.csv").open("w") as stream:
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow("文件 页次 使用 灰度图 宽pt 高pt 嵌入字体 非零字形与灰度复渲".split())
    writer.writerows(rows)
print("全部 32 份 PDF 与 56 张灰度稿逐像素对应，角色、字形及纸张通过")
