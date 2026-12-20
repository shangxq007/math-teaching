"""补充页独立构建。"""
import sys
from pathlib import Path
from build import root, roles, independent, typst, pdf
from approved import inspect_page

if not __debug__:
    raise RuntimeError("请开启断言")
out=Path(sys.argv[1]).resolve()
assert out!=root and root not in out.parents
for d in ['gray','pdf']:
    (out/d).mkdir(exist_ok=True,parents=True)
for name,n in [('chain-student',4),('S3-student',5),('S3-teacher',2),('S3-key',2),('S3-1-response',1),('S3-2-response',1),('shell-student',6),('shell-teacher',1),('shell-key',3),*[(f'shell-{j}-response',1) for j in range(1,7)]]:
    data, warnings=typst.compile_with_warnings(str(root/'prototypes'/(name+'.typ')))
    assert not warnings,warnings
    doc=pdf.open(stream=data,filetype="pdf")
    assert len(doc)==n,name
    for i,p in enumerate(doc,1):
        inspect_page(name,i,p.get_pixmap(colorspace=pdf.csGRAY,dpi=128))
        role=name.split('-')[-1]
        w=p.get_text()
        assert roles[role] in w and '�' not in w
        assert abs(p.rect.width-595.276)<.1 and abs(p.rect.height-841.89)<.1
        assert any("NotoSansCJK" in f[3] for f in p.get_fonts())
        assert all(doc.extract_font(f[0])[3] for f in p.get_fonts())
        assert all(g[1]!=0 for s in p.get_texttrace() for g in s['chars'])
        assert all(42<b[0]<b[2]<553 and b[3]<838 for b in p.get_text("blocks"))
        end=max(b[3] for b in p.get_text("blocks") if b[1]<790)
        assert end<790
        if role=='response':
            assert independent(w) and end<345 and '配方' not in w and '换元' not in w
            assert not independent(w+'教师讲解')
        p.get_pixmap(colorspace=pdf.csGRAY,dpi=128).save(out/'gray'/f'{name}-{i}.png')
        print(name,i,"A4 字体、文字边界、角色检查通过，正文末端",round(end,1))
    (out/'pdf'/(name+'.pdf')).write_bytes(data)
