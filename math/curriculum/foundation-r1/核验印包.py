"""本目录运行，参数依次为印包产物目录、原评审包目录和基线生产构建目录。"""
import csv, hashlib, os, sys, re, tempfile, zipfile
from pathlib import Path
import pymupdf as pdf

def sha(b):
    return hashlib.sha256(b).hexdigest()

def table(f):
    with f.open(encoding='utf-8-sig') as fp:
        return list(csv.DictReader(fp))

def check(cond,msg):
    if not cond:
        raise ValueError(msg)

def reject(name,fn,reason):
    try:
        fn()
    except ValueError as e:
        if str(e)==reason:
            print('拦截',name,reason)
            return
        raise
    raise RuntimeError(name)

def unpack(z,d):
    with zipfile.ZipFile(z) as a:
        assert a.testzip() is None and len(set(a.namelist()))==len(a.namelist())
        for f in a.namelist():
            assert not Path(f).is_absolute() and '..' not in Path(f).parts and not f.endswith('/')
        a.extractall(d)
    return {str(f.relative_to(d)):f.read_bytes() for f in d.rglob('*') if f.is_file()}

def verify(out,refs,base,tmp):
    assert __debug__
    student=unpack(next(out.glob('*STUDENT.zip')),tmp/'学生')
    teacher=unpack(next(out.glob('*TEACHER.zip')),tmp/'教师')
    approved={}
    for tag,digest in [('CLASSROOM_BASELINE_R1_F1_REVIEW','7ce9b6683822b79512365d6c460146c7172f90efffc25045640856575ffe5c9e'),
                       ('YISHU_SOURCE_R1_F1_REVIEW','a8ee9e12ca5e46693bf9c83da6a0a0531f57ce9dc930be1241b5a1c19510e03e')]:
        z=refs/(tag+'.zip')
        assert sha(z.read_bytes())==digest
        with zipfile.ZipFile(z) as a:
            for n in a.namelist():
                if n.endswith(('.pdf','/材料/空白记录.csv')):
                    approved[n]=a.read(n)
    first={Path(n).name:b for n,b in approved.items() if '/材料/入口/' in n}
    assert sorted(first)==['A01.pdf','A04.pdf','A07.pdf']
    def isolate(data):
        check(data==first,'首发与批准原件不符')
    isolate(student)
    isolate({n.split('/',1)[1]:b for n,b in teacher.items() if n.startswith('01_')})
    for name,pattern in [('误夹答案','完整解析.pdf'),('误夹封存页','C01.pdf')]:
        bad=dict(student)
        bad['A01.pdf']=next(v for k,v in approved.items() if k.endswith('/'+pattern))
        reject(name,lambda:isolate(bad),'首发与批准原件不符')
    t=tmp/'教师'
    manifest=table(t/'打印清单.csv')
    extras={'打印清单.csv','02_MATERIAL_INDEX.csv','04_OVERLAP_AND_EXPOSURE.csv'}
    assert set(teacher)-extras=={r['文件'] for r in manifest} and len(teacher)==58
    assert {r['原件'] for r in manifest if not r['原件'].startswith('FOUNDATION/')}==set(approved)
    assert len(manifest)==55
    def rule(row):
        check(all(v.strip() for v in row.values()),'清单条件缺失')
    reject('漏发放条件',lambda:rule(dict(manifest[0],发放条件='')),'清单条件缺失')
    pages=0
    for row in manifest:
        rule(row)
        name=row['文件']
        data=teacher[name]
        assert sha(data)==row['SHA256']
        k=name[:2]
        assert (row['对象']=='教师')==(k in ('04','06'))
        assert (row['必选']=='必印')==(k=='01')
        if row['原件'] in approved:
            assert data==approved[row['原件']]
        else:
            src=Path(row['原件'].split('/')[-1])
            assert src.is_file() and k=='04' and src.suffix=='.md'
        if name.endswith('.pdf'):
            doc=pdf.open(stream=data,filetype='pdf')
            assert len(doc)==int(row['页数'])
            for p in doc:
                pages+=1
                assert abs(p.rect.width-595.28)<1 and abs(p.rect.height-841.89)<1
                assert all(doc.extract_font(a[0])[3] for a in p.get_fonts())
                assert '\ufffd' not in p.get_text()
                if k=='01':
                    assert not re.search('教师|解析|复测|答案|封存',p.get_text())
    assert pages==77
    for n in extras-{'打印清单.csv'}:
        assert teacher[n]==Path(n).read_bytes()
    idx=table(t/'02_MATERIAL_INDEX.csv')
    keys={r['完整编号'] for r in idx}
    assert len(keys)==len(idx)==157
    for row in idx:
        rule(row)
        line=(Path('../../..')/row['仓库源文件']).read_text().splitlines()[int(row['起行'])-1]
        assert sha(line.encode())==row['行摘要']
        prefix,*_,i=row['完整编号'].split('/')
        if prefix in ['FORMAL','PILOT','UNIT1']:
            assert '{'+i+'}' in line
        if prefix=='CBR1':
            assert line.startswith(i+'|')
    def resolve(key):
        check('/' in key,'禁止短号拼接')
        check(key in keys,'项目版本或题号不符')
    reject('错版',lambda:resolve('CBR1/F2/A01/A02'),'项目版本或题号不符')
    reject('基线C01题与试点C01页混用',lambda:resolve('C01'),'禁止短号拼接')
    seen=set()
    edges=table(t/'04_OVERLAP_AND_EXPOSURE.csv')
    for r in edges:
        rule(r)
        for k,col in [('完整源号','来源'),('完整目标号','去向')]:
            resolve(r[k])
            assert r[k].split('/')[0]==r[col]
            seen.add(r[k])
    assert seen==keys and len(set(r['分类'] for r in edges))==10
    assert sum(r['角色']=='封存' for r in idx)==24
    for f in Path('.').glob('0*.md'):
        s=f.read_text()
        for i in re.findall(r'(?<![A-Z])(?:[ABCFX]\d\d|PC\d\d|PT\d\d)(?![0-9])',s):
            assert sum(key.endswith('/'+i) for key in keys)==1,(f,i)
    print('原件逐字节通过，学生3份3页，教师54份77页，索引',len(keys),'关系',len(edges))
    # 使用生产记录入口，先判定阳性对照，再检查实际拒绝原因与待核状态。
    sys.path.insert(0,str(Path('../baseline-r1').resolve()))
    base=base.resolve()
    os.chdir('../baseline-r1')
    from cases import run, FIELDS, qualified, b
    def r(i,n,**kw):
        row=dict.fromkeys(FIELDS,'')
        row.update(匿名代号='模拟甲',日期='2026-12-06',题号=i,技能=b.items[i][0],原始首答='模拟',首笔='模拟行',正误='错',首次帮助='0',最高帮助='0',原题接触='否',答案接触='否',泄题近解='否',首次='是',已教='是',先修核实='是',证据='E1',整题资格='练习' if i in b.controls else '独立执行',完整编号=qualified(b.groups,i),同日序=str(n),批次='模拟批',相关回补日='无',相关披露日='无')
        return dict(row,**kw)
    def test(name,rows,msg,code=1):
        f=tmp/(name+'.csv')
        with f.open('w',newline='') as fp:
            w=csv.DictWriter(fp,FIELDS)
            w.writeheader()
            w.writerows(rows)
        run(base,f,code,msg)
    a=r('B03',1)
    test('正常目标',[a,r('B17',2)],'整题独立执行|整题练习',0)
    test('对照早发',[r('B17',1),r('B03',2)],'对照先发')
    test('重复证据',[a,r('B03',2)],'重复首次')
    test('泄露当未见',[dict(a,泄题近解='是',相关披露日='2026-12-01')],'接触已知')
    test('回补日缺失',[r('C01',1,相关回补日='待核',间隔整日='3')],'暂不计独立',0)
    test('受助冒充独立',[dict(a,首次帮助='2',最高帮助='2')],'整题已有帮助')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        verify(*map(Path,sys.argv[1:]),Path(tmp))
