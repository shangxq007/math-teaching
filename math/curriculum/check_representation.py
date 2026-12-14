"""用函数入口冻结候选作直接对照，独立于 F1.1 的历史验收。"""
import csv,hashlib,sys,re,unicodedata
from pathlib import Path
from itertools import product
import pymupdf as pdf
from check import rows,graph,available,items

out,parent=map(Path,sys.argv[1:])
for name in ('RELEASE','CONCEPT_DEPENDENCIES','TRAINING_COVERAGE','EXERCISE_CROSSWALK','UNIT1_EXIT','UNIT1_RECORD','FORMULA_REGISTRY'):
    p=Path('curriculum')/(name+'.csv')
    assert p.read_bytes()==(parent/'source/math'/p).read_bytes(),p
for file in ('guide/classroom/unit-one-exit.tex','answer/classroom.tex','formula/chapters/01.tex'):
    assert Path(file).read_bytes()==(parent/'source/math'/file).read_bytes()
for row in rows('REPRESENTATION_EXERCISE_COVERAGE'):
    assert len(row)==7 and row[0] in graph
    for i in row[1].split():
        if i.startswith('X'):
            assert i=='X0'+row[0][-1]
        else:assert set(items[i][1].split())<=available[row[0]]
matrix=rows('REPRESENTATION_INFORMATION_LOSS_MATRIX')
assert {r[0][0] for r in matrix}==set('ABCDE') and all(len(r)==7 for r in matrix)
assert len(rows('REPRESENTATION_EXERCISE_COVERAGE'))>=20
assert (out/'题页对照.csv').read_bytes()==(parent/'题页对照.csv').read_bytes()
def signature(p):
    t=''.join(unicodedata.normalize('NFC',p.get_text()).split())
    return [hashlib.sha256(z).hexdigest() for z in [t.encode(),*[p.get_pixmap(matrix=pdf.Matrix(1.6,1.6),colorspace=c).samples for c in (pdf.csGRAY,pdf.csRGB)]]]
files={p.relative_to(out) for p in out.rglob('*.pdf') if p.relative_to(out).parts[0] in ['formal','master','教师专用','学生选印','单面印件']}
expect={p.relative_to(parent) for p in parent.rglob('*.pdf') if p.relative_to(parent).parts[0] in ['formal','master','教师专用','学生选印','单面印件']}
assert files==expect|{Path('学生选印/representation-notes.pdf')}
changes={'guide':{4,5,7,8},'function-intro':{1,2,4,5},'function-reading-monotonicity':{1}}
with (out/'逐页比对.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow('路径 页码 结论 原文本 原灰度 原彩色 新文本 新灰度 新彩色'.split())
    for path in sorted(files):
        curr=pdf.open(out/path)
        prev=pdf.open(parent/path) if path in expect else []
        assert len(curr)==len(prev)+int(path.stem in ('function-unit-one','representation-notes'))
        for p in curr:
            j=p.number
            current=signature(p)
            prior=signature(prev[j]) if j<len(prev) else ['']*3
            change=j+1 in changes.get(path.stem,set())
            if j<len(prev):
                assert prev[j].rect==p.rect and all((x!=y)==change for x,y in zip(current,prior)),(path,j+1)
            if change or j>=len(prev):
                assert all(20<b[0]<b[2]<p.rect.width-20 and 14<b[1]<b[3]<p.rect.height-12 for b in p.get_text('blocks'))
            w.writerow([path,j+1,'新增' if j>=len(prev) else '修订' if change else '相同',*prior,*current])
            if path.parts[0]=='学生选印':
                assert not re.search(r'X0[1-4]|教师用|参考答案|D[123]B|PC1[012]|PT24',p.get_text())
print('直接父版逐页核对通过，历史清单、题页映射和独立页不变')
# 穷举所有从三个输入到 0,1,2 的函数，按两轴投影分组。
domain={1,2,3}
proj=lambda g: (frozenset(x for x,y in g),frozenset(y for x,y in g))
classes={}
for ys in product(range(3),repeat=3):
    g=set(zip(sorted(domain),ys))
    classes.setdefault(proj(g),[]).append(g)
    assert (2 in proj(g)[1])==any(y==2 for x,y in g)
pairs=classes[frozenset(domain),frozenset({0,1})]
assert len(pairs)==6 and {(3,0) in g for g in pairs}=={True,False}
assert [(1-(i-1)*(i-2)/2) for i in range(1,4)]==[1,1,0]
print('27 个函数，7 类投影，指定投影有六种配对；指定高度可判、指定点不可判')
# 穷尽每一个点可能取到的合法输出集。
def cell(rows):return {y for x,y in rows if x==0}
assert [len(cell(g)) for g in [[(0,1),(0,1)],[(0,1),(0,2)],[]]]==[1,2,0]
a,b=[dict(enumerate(v)) for v in [(1,3,0),(2,0,1)]]
def join(p,q):return {(x,z) for x,y in p.items() for u,z in q.items() if y==u}
assert join(a,b)=={(0,0),(2,2)} and join(b,a)=={(0,0),(1,1),(2,3)}
assert all(b[b[b[i]]]==i for i in b)
print('零列三种重合、冲突、遗漏已核对；复合关系双向配接、乙三次回原位通过')
