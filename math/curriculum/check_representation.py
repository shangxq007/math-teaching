"""从 math 运行，参数依次为候选输出、函数入口冻结包、表示 R1 冻结包。"""
import csv,hashlib,sys,re,unicodedata
from pathlib import Path
from itertools import product
import pymupdf as pdf
from check import rows,graph,available,items

out,function,parent=map(Path,sys.argv[1:])
for frozen in (function,parent):
    for name in ('RELEASE','CONCEPT_DEPENDENCIES','TRAINING_COVERAGE','EXERCISE_CROSSWALK','UNIT1_EXIT','UNIT1_RECORD','FORMULA_REGISTRY'):
        p=Path('curriculum')/(name+'.csv')
        assert p.read_bytes()==(frozen/'source/math'/p).read_bytes(),p
    for file in ('guide/classroom/unit-one-exit.tex','answer/classroom.tex','formula/chapters/01.tex'):
        assert Path(file).read_bytes()==(frozen/'source/math'/file).read_bytes()
    assert (out/'题页对照.csv').read_bytes()==(frozen/'题页对照.csv').read_bytes()
for row in rows('REPRESENTATION_EXERCISE_COVERAGE'):
    assert len(row)==7 and row[0] in graph
    for i in row[1].split():
        if i.startswith('X'):
            assert i=='X0'+row[0][-1]
        else:assert set(items[i][1].split())<=available[row[0]]
matrix=rows('REPRESENTATION_INFORMATION_LOSS_MATRIX')
assert {r[0][0] for r in matrix}==set('ABCDE') and all(len(r)==7 for r in matrix)
assert len(rows('REPRESENTATION_EXERCISE_COVERAGE'))>=20
def signature(p):
    t=''.join(unicodedata.normalize('NFC',p.get_text()).split())
    return [hashlib.sha256(z).hexdigest() for z in [t.encode(),*[p.get_pixmap(matrix=pdf.Matrix(1.6,1.6),colorspace=c).samples for c in (pdf.csGRAY,pdf.csRGB)]]]
files={p.relative_to(out) for p in out.rglob('*.pdf') if p.relative_to(out).parts[0] in ['formal','master','教师专用','学生选印','单面印件']}
changes={'guide':{4,5,7,8},'function-intro':{1,2,4,5},'function-reading-monotonicity':{1}}
def compare(parent,changes,added,report):
    before={p.relative_to(parent) for p in parent.rglob('*.pdf') if p.relative_to(parent).parts[0] in ['formal','master','教师专用','学生选印','单面印件']}
    assert files==before|({Path('学生选印/representation-notes.pdf')} if parent==function else set())
    with (out/report).open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow('路径 页码 结论 原文本 原灰度 原彩色 新文本 新灰度 新彩色'.split())
        for path in sorted(files):
            curr=pdf.open(out/path)
            prev=pdf.open(parent/path) if path in before else []
            assert len(curr)==len(prev)+added.get(path.stem,0)
            for p in curr:
                j=p.number
                current=signature(p)
                prior=signature(prev[j]) if j<len(prev) else ['']*3
                change=j+1 in changes.get(path.stem,set())
                if j<len(prev):
                    assert prev[j].rect==p.rect and all((x!=y)==change for x,y in zip(current,prior)),(path,j+1)
                if change or j>=len(prev):
                    assert all(20<b[0]<b[2]<p.rect.width-20 and 14<b[1]<b[3]<p.rect.height-12 for b in p.get_text('blocks'))
                if report=='逐页比对.csv' and (change or j>=len(prev)):
                    folder=out/'修订前后'
                    folder.mkdir(exist_ok=True)
                    for label,doc in [('原',prev),('新',curr)]:
                        if j<len(doc):
                            doc[j].get_pixmap(matrix=pdf.Matrix(1.6,1.6),colorspace=pdf.csGRAY).save(folder/f'{path.stem}-{j+1}-{label}.png')
                w.writerow([path,j+1,'新增' if j>=len(prev) else '修订' if change else '相同',*prior,*current])
                if path.parts[0]=='学生选印':
                    assert not re.search(r'X0[1-4]|教师用|参考答案|D[123]B|PC1[012]|PT24',p.get_text())

compare(function,{**changes,'function-unit-one':{1}},{'function-unit-one':2,'representation-notes':1},'函数入口对照.csv')
compare(parent,{'guide':{8},'function-intro':{5},'function-reading-monotonicity':{1},
                'representation-notes':{1},'function-unit-one':{1,3,4}},{'function-unit-one':1},'逐页比对.csv')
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

# 先逐项求值，再用数对连接独立核对。None 专指未定义。
def composition(a,b):
    assert a.keys()==b.keys()
    d=set(a)
    left={x:b.get(a[x]) for x in d}
    right={x:a.get(b[x]) for x in d}
    for table,p,q in [(left,a,b),(right,b,a)]:
        assert {(x,y) for x,y in table.items() if y is not None}==join(p,q)
    dl={x for x in d if left[x] is not None}
    dr={x for x in d if right[x] is not None}
    common=dl&dr
    bad_p={x for x in d if x not in common or left[x]!=right[x]}
    bad_q={x for x in common if left[x]!=right[x]}
    result=(left,right,dl,dr,common,not bad_p,not bad_q,bad_p,bad_q)
    print('甲后乙、乙后甲、各域、交域、P、Q、各自反例',result)
    return result

main=composition(a,b)
assert main==({0:0,1:None,2:2},{0:0,1:1,2:3},{0,2},{0,1,2},{0,2},False,False,{1,2},{2})
assert composition({0:0,1:2},{0:0,1:1})==({0:0,1:None},{0:0,1:2},{0},{0,1},{0},False,True,{1},set())
assert composition({0:1},{0:1})[4:7]==(set(),False,True)

# 固定甲至戊顺序，保留所有实际用过 2、3、4 的指派。
from collections import Counter
base=(4,2,4,3,2)
swap=(2,4,4,3,2)
other=(4,3,4,3,2)
def groups(xs):
    return {v:''.join(k for k,x in zip('甲乙丙丁戊',xs,strict=True) if x==v) for v in set(xs)}
assert groups(base)=={4:'甲丙',2:'乙戊',3:'丁'}
family=[v for v in product((2,3,4),repeat=5) if set(v)==set(base)]
counts=lambda v: tuple(v.count(i) for i in (2,3,4))
types=Counter(map(counts,family))
assert len(family)==150 and len(types)==6 and types[counts(base)]==30
assert swap in family and counts(base)==counts(swap) and groups(base)!=groups(swap)
assert other in family and counts(base)!=counts(other)
assert all(3 in v for v in family)
print('作品分配',groups(base),'同像分配数',len(family),'按次数分组',types)

# 分段端点和 F15 的判同
f={x:x*x for x in (-1,0,1)}
h={x:1-x*x for x in f}
assert f!=h and set(f.values())==set(h.values())=={0,1}
assert (f,{0,1})!=(f,{0,1,2})
assert {2+x for x in [-1]}=={1} and 1-0==1 and 2+0==2
assert all(cell(g)==expected for g,expected in [([(0,1),(0,1)],{1}), ([(0,1),(0,2)],{1,2}),([] ,set())])

# 八种错误各须被指定判据拒绝。数学判据用独立枚举作反证。
def reject(label,valid,wrong):
    assert not valid(wrong),label
    print('按预期拒绝',label)
reject('断路写成零',lambda table:set(table.items())==join(a,b),{0:0,1:0,2:2})
reject('断路充当共同域反例',lambda x:x in main[4] and main[0][x]!=main[1][x],1)
reject('一列同值推出全体',lambda claim:claim==all(x in main[4] and main[0][x]==main[1][x] for x in a),main[0][0]==main[1][0])
reject('用像还原配对',lambda guess:all(v==guess for v in family),base)
reject('用像还原次数',lambda guess:all(counts(v)==guess for v in family),counts(base))
reject('次数相同即配对相同',lambda guess:all(v==guess for v in family if counts(v)==counts(base)),base)
coverage=rows('REPRESENTATION_EXERCISE_COVERAGE')
for code in ('F12','F13','F14','F15'):
    assert [r[5].split()[0] for r in coverage if code in r[1].split()]==['E1']
records={r[2]:r for r in coverage}
def acceptable(row):
    level={'草稿首段':'E1','作品首问':'E3','作品追问':'E1','I4.lookup':'E4','草稿末段':'E0'}
    return row[5].split()[0]==level[row[2]] and (row[2] not in ('作品首问','草稿首段') or row[6]=='公开练习')
for key in ('草稿首段','作品首问','作品追问','I4.lookup','草稿末段'):
    assert acceptable(records[key])
reject('指定列表记无提示',acceptable,records['草稿首段'][:5]+['E3 无提示首答','公开练习'])
reject('已用公开题记未见',acceptable,records['作品首问'][:6]+['未见独立测验'])

# 将复算数据与实际题面相连，文字检查仅防止已知的提示回流。
lookup=Path('guide/classroom/functions.tex').read_text().split('I4.lookup}',1)[1].split('\\ifdefined',1)[0]
for label,table in [('甲',a),('乙',b)]:
    assert label+'&'+'&'.join(str(table[x]) for x in range(3)) in lookup
def page_text(name,index):
    with pdf.open(out/name) as doc:
        return ''.join(doc[index-1].get_text().split())
for name,index in [('formal/guide.pdf',8),('学生选印/function-intro.pdf',5),('学生选印/function-reading-monotonicity.pdf',1)]:
    t=page_text(name,index)
    assert all(part in t for part in ('每个起点','下一步由你选','交答后再问','只比两种顺序都能走完的起点'))
    assert '查过1' not in t and '合上示范' not in t
sheet=page_text('学生选印/representation-notes.pdf',1)
assert '甲输出1,3,0' in sheet and '乙输出2,0,1' in sheet and '自选下一步' in sheet
talk=page_text('教师专用/function-unit-one.pdf',4)
assert '、'.join(map(str,base)) in talk and '白纸' in talk
print('两行机器数据、作品编号及三个入口的两问文字定位通过')
