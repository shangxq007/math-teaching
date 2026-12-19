"""编译单页并检查纸面。输出目录须在源码之外。"""
from pathlib import Path
import sys
import typst
import pymupdf as pdf

root = Path(__file__).resolve().parents[1]
roles = dict(student="学习页", response="独立作答", teacher="教师讲解", key="答案与核验")


def independent(text):
    return "独立作答" in text and all(word not in text for word in
        ["答案", "教师", "学习页", "提示", "代入", "构造", "取倒数", "周期", "联立", "差商",
         "反射", "不相容", "严格增", "解集", "奇函数", "数列", "反例", "无解"])


def build(out):
    assert out != root and root not in out.parents
    for name in ("pdf", "gray"):
        (out/name).mkdir(parents=True, exist_ok=True)
    for tag in 'ABCD':
        for role, label in roles.items():
            name = tag + '-' + role
            data, warnings = typst.compile_with_warnings(str(root/'prototypes'/(name+'.typ')))
            assert not warnings, (name, warnings)
            doc = pdf.open(stream=data, filetype="pdf")
            assert len(doc) == 1, name
            p = doc[0]
            assert abs(p.rect.width-595.276)<0.1 and abs(p.rect.height-841.89)<0.1
            words = p.get_text()
            assert label in words and '�' not in words
            fonts = p.get_fonts()
            assert any('NotoSansCJK' in f[3] for f in fonts)
            assert any('Math' in f[3] for f in fonts)
            assert all(doc.extract_font(f[0])[3] for f in fonts)
            assert all(g[1] != 0 for s in p.get_texttrace() for g in s['chars']), name
            blocks = p.get_text("blocks")
            assert all(43<x0<x1<552 and 30<y0<y1<835 for x0,y0,x1,y1,*_ in blocks), (name,blocks)
            end = max(b[3] for b in blocks if b[1]<790)
            assert end<790
            if role == "response":
                assert independent(words) and end<345, (name, words)
                assert not independent(words+"教师讲解　答案与核验")
                assert not independent(words+"提示　构造辅助函数")
            (out/'pdf'/(name+'.pdf')).write_bytes(data)
            p.get_pixmap(colorspace=pdf.csGRAY, dpi=128).save(out/'gray'/(name+'.png'))
            print(f"{name}　A4 单页　字体嵌入　无缺字或编译警告　正文末端 {end:.1f} pt")
    print("通过　16 页。独立页禁词、混入答案与方法提示的负对照均通过。语义和版面仍需目检。")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("请关闭优化以执行断言")
    build(Path(sys.argv[1]).resolve())

    out = Path(sys.argv[1]).resolve()
    data, warnings = typst.compile_with_warnings(str(root/'prototypes/collection.typ'), root=str(root))
    assert not warnings, warnings
    doc = pdf.open(stream=data, filetype="pdf")
    for i,p in enumerate(doc,1):
        assert abs(p.rect.width-595.276)<0.1 and abs(p.rect.height-841.89)<0.1
        assert all(g[1]!=0 for s in p.get_texttrace() for g in s['chars']), i
        assert all(doc.extract_font(f[0])[3] for f in p.get_fonts())
        assert all(42<b[0]<b[2]<553 and b[3]<838 for b in p.get_text("blocks"))
        print("教师例集", i, p.get_text()[:32].replace("\n"," "), "A4 字体与边界正常")
        p.get_pixmap(colorspace=pdf.csGRAY, dpi=128).save(out/'gray'/f'teacher-{i:02}.png')
    assert len(doc)==9
    (out/'pdf'/'teacher-collection.pdf').write_bytes(data)
