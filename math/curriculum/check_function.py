"""从 math 目录运行：候选输出、同环境基线输出、已核验的 F1.1 审阅目录。"""
from pathlib import Path
import csv, sys, re, hashlib, unicodedata, shutil
import pymupdf as pdf
from check import check_unit_one, validate, manifest, formal, rows
from print_f1 import digest

out,base,frozen=map(Path,sys.argv[1:])
check_unit_one()
groups=validate(manifest())
assert Path('curriculum/RELEASE.csv').read_bytes()==(frozen/'source/math/curriculum/RELEASE.csv').read_bytes()
assert (out/'单面发放单.md').read_bytes()==(frozen/'单面发放单.md').read_bytes()
def normal(p):
    return ''.join(unicodedata.normalize('NFKC',p.get_text()).split())
def checksum(p):
    return hashlib.sha256(normal(p).encode()).hexdigest(),digest(p)
def render(p,name):
    pix=p.get_pixmap(matrix=pdf.Matrix(1.6,1.6),colorspace=pdf.csGRAY)
    assert min(p.rect.width,p.rect.height)>594
    assert all(0<=r[0]<r[2]<=p.rect.width and 0<=r[1]<r[3]<=p.rect.height for r in p.get_text('blocks'))
    pix.save(out/'gray'/(name+'.png'))
def pair(a,b):
    for x,y in zip(a,b,strict=True):
        assert x.rect==y.rect and checksum(x)==checksum(y)
        print(b.name,y.number+1,'规范文本和像素一致',*checksum(y))
for p,n in zip(sorted((out/'master').glob('*.pdf')),[1,14,15,7,3],strict=True):
    assert len(pdf.open(p))==n
    for root in (base,frozen):
        pair(pdf.open(root/'master'/p.name),pdf.open(p))
for code,g in groups.items():
    path=Path('单面印件')/g[0]['对象']/(code+'.pdf')
    pair(pdf.open(frozen/path),pdf.open(out/path))
print('试点清单、发放单及七张封存页无变化')
for p in (out/'logs').glob('*.log'):
    assert not re.search(r'Missing character|Overfull|undefined references|multiply defined|^!',p.read_text(),re.M),p
assert len(list((out/'logs').glob('*.log')))==13
def ids(d):
    result={}
    for p in d:
        for m in re.findall(r'练习\s*(\d+)(?!\d|–)',p.get_text()):
            code='S' if p.number==0 else 'Q' if p.number<3 else 'F'
            i=f'{code}{int(m):02}'
            assert i not in result,i
            result[i]=p.number+1
    assert set(result)==formal,set(result)^formal
    return result
def keyids(d):
    result={}
    prefix=None
    for p in d:
        for u,v in re.findall(r'第(?:(\d+)单元|(\d+)题)',normal(p).split('备用题')[0]):
            if u:prefix='SQF'[int(u)-1]
            else:
                i=f'{prefix}{int(v):02}'
                assert i not in result,i
                result[i]=p.number+1
    assert set(result)==formal,formal-set(result)
    return result
old,new=[pdf.open(d/'formal/guide.pdf') for d in (base,out)]
assert (len(old),len(new))==(30,31)
def body(p):
    return p.get_pixmap(matrix=pdf.Matrix(1.6,1.6),clip=pdf.Rect(0,0,p.rect.width,p.rect.height-32)).samples
for i in [1,2,3,8,*range(11,31)]:
    j=i+int(i>=8)
    assert body(old[i-1])==body(new[j-1]),(i,j)
    print('导学案正文及图形逐像素一致',i,j)
answers=[pdf.open(d/'formal/answer.pdf') for d in (base,out)]
for name,n,changes in [('formula',3,{1}),('answer',8,{2,3})]:
    a,b=[pdf.open(d/'formal'/(name+'.pdf')) for d in (base,out)]
    assert len(a)==len(b)==n
    for x,y in zip(a,b):
        if x.number+1 not in changes:assert checksum(x)==checksum(y),(name,x.number)
maps=[ids(old),ids(new),*map(keyids,answers)]
with (out/'题页对照.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['编号','原题页','新题页','原解页','新解页','阶段'])
    for i,stage,*_ in rows('EXERCISE_CROSSWALK'):
        if i in formal:w.writerow([i,*[m[i] for m in maps],stage])
    for i,_,stage,page,*_ in rows('UNIT1_EXIT'):w.writerow([i,'新增','封存 '+page,'新增','教师专用 2',stage])
assert normal(new[9]).count('的图象为依次连接')==4
assert '上例' not in normal(new[7]) and '上页' not in normal(new[9])
for name,count,ex in [('function-intro',5,[*range(1,16),21,22,23]),('function-reading-monotonicity',3,list(range(21,30)))]:
    doc=pdf.open(out/'学生选印'/(name+'.pdf'))
    assert len(doc)==count
    assert [int(n) for p in doc for n in re.findall(r'练习\s*(\d+)',p.get_text())]==ex
    for p in doc:
        assert not re.search(r'X0[1-4]|教师用|参考答案',normal(p))
assert body(pdf.open(out/'学生选印/function-intro.pdf')[4])==body(pdf.open(out/'学生选印/function-reading-monotonicity.pdf')[0])
folder=out/'教师专用'
vault=folder/'封存单面'
vault.mkdir(exist_ok=True)
doc=pdf.open(folder/'unit-one-exit.pdf')
keys=pdf.open(folder/'function-unit-one.pdf')
assert len(doc)==4 and len(keys)==4
for p in doc:
    code=f'X0{p.number+1}'
    assert re.findall(r'X\d+',normal(p))==[code] and code in normal(keys[1])
    assert not re.search('参考|答案|方法|提示|例题|复测|解析|教师|独测|先令|题型|I[1-4]|PC|PT',normal(p))
    q=pdf.open()
    q.insert_pdf(doc,from_page=p.number,to_page=p.number,links=False,annots=False)
    path=vault/(code+'.pdf')
    q.save(path,garbage=4,deflate=True)
    z=pdf.open(path)
    assert len(z)==1 and not (z.get_toc() or z[0].get_links() or list(z[0].annots()) or z.embfile_count())
    assert checksum(p)==checksum(z[0])
assert {x.stem for x in vault.iterdir()}=={'X01','X02','X03','X04'}
for name in ('UNIT1_RECORD.csv','UNIT1_EXIT.csv'):
    shutil.copyfile(Path('curriculum')/name,folder/name)
for sub in ('formal','学生选印','教师专用'):
    for path in (out/sub).glob('*.pdf'):
        for p in pdf.open(path):render(p,path.stem+str(p.number+1))
print('92 道题解及四张独立页核验通过，试点和正式迁移分开验收')
