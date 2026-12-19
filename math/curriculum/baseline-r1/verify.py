"""在构建后执行。对题库、实际 PDF 和灰度输出逐项核验。"""
import csv, re, hashlib, subprocess, sys, unicodedata
from pathlib import Path
from fractions import Fraction
import build as b

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def compact(s):
    return ''.join(unicodedata.normalize('NFC',s).split())

def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))

def unique(ids):
    check(len(ids)==len(set(ids)),'编号重复')

def dependencies(rows):
    seen=set()
    for i,name,p,k in rows:
        check((i=='R0' and p=='无') or (p.strip() and set(p.split())<=seen),'先修缺失或逆序')
        seen.add(i)

def independent(i,first,exposures,help_max,taught,ready,days=None):
    return (i in b.items and i not in b.controls and first=='是' and
            exposures==['否']*3 and help_max=='0' and taught==ready=='是' and
            (not i.startswith('C') or (days is not None and days>=3)))

def observation(raw,cause,state):
    if raw.strip() in ('','空白','未答'):
        check(state!='确认' and cause in ('','12','待查'),'空白越界归因')

def evidence(text):
    check(not re.search('实测.{0,8}(分钟|秒|提高|提分)|平均提高|验证有效|显著提分|已证实有效|提高了?[0-9]+分',text),'虚构实效')

def safe(text):
    check(not re.search('提示|先令|先把|先算|答案|首笔|解析|教师|回补|诊断|建议|练习级|难度|待核|角度一|分配律',text),'泄题')

def records(path,blank):
    header,*rows=table(path)
    check(header==table(blank)[0],'请保留表头')
    for n,row in enumerate(rows,2):
        check(len(row)==len(header),f'第{n}行列数')
        r=dict(zip(header,row))
        i=r['题号']
        check(i in b.items and r['技能']==b.items[i][0] and r['匿名代号'].strip(),f'第{n}行题号、技能或代号')
        observation(r['原始首答'],r['疑因'],r['确认状态'])
        if r['确认状态']=='确认':
            check(r['追问及核验'] not in ('','未观察','待查'),f'第{n}行缺核验')
        h=r['最高帮助']
        h0=r['首次帮助']
        check(h in ('0','1','2','3','待核') and h0 in ('0','1','2','3','待核') and
              (h=='待核' or h0<=h),f'第{n}行帮助等级')
        ev=r['证据']+r['分维记录']
        if '独立' in ev or re.search('E[345]',ev):
            d=r['间隔整日']
            check(independent(i,r['首次'],row[11:14],h,r['已教'],r['先修核实'],int(d) if d.isdigit() else None)
                  and r['首笔'] not in ('','无','空白','未观察') and r['原始首答'] not in ('','空白','未答')
                  and not re.search('E[345]',ev),f'第{n}行独立资格或层级越界')
    print('记录结构通过',len(rows),'行')

def verify_key(i,sol):
    check(audit[i] in sol and sol==b.items[i][4],i+' 解答不符')

def negative(label,fn,*args):
    try: fn(*args)
    except ValueError: print('拒绝通过',label)
    else: raise RuntimeError(label+' 未阻止')

def tests():
    for i,err in [('A02','−10'),('B13','x > 3'),('B06','全体实数'),('B05','x < 5'),('B04','固定 x，a 改变'),('A01',b.items['A02'][4])]:
        negative(i+err,verify_key,i,err)
    negative('题面泄题',safe,'请先算分母')
    negative('重复',unique,['A01','A01'])
    negative('断链',dependencies,[['D1','示例','不存在','先修']])
    negative('空白判不会',observation,'空白','01','确认')
    negative('实效断言',evidence,'学生平均提高20分')
    for label,i,h,e,d in [('对照','B17','0','否',5),('已助','A02','1','否',5),('已见','A02','0','是',5),('待核','A02','0','待核',5),('过早','C01','0','否',2)]:
        negative(label,check,independent(i,'是',['否','否',e],h,'是','是',d),label)
    check(independent('C01','是',['否']*3,'0','是','是',3),'正对照')
    observation('空白','12','待查')

def math_check():
    check([-8+5,4*(-2)-3,(-4)**2,-4**2,4*(-3)-3,5-3*(-2),6//(-1),3*4-4,5-3*(-4),5-2*(-4),-6-2*5]==[-3,-11,16,-16,-15,11,-6,8,17,13,-16],'数值')
    check(Fraction(1,3)+Fraction(1,4)==Fraction(7,12),'分数')
    for x in map(lambda n:Fraction(n,2),range(-24,25)):
        check(all([3*(2*x-5)==6*x-15,(3*x+4==19)==(x==5),3*(x+2)-7==3*x-1,
                   (x-1)**2+2*(x-1)==x*x-1,3*(x+1)-4==3*x-1!=3*x-3,
                   (5-x>=0)==(x<=5),(5-x!=0)==(x!=5),(7-2*x>1)==(x<3),
                   8*x*x-12*x==4*x*(2*x-3),(2*x-7==9)==(2*x==16),
                   (x-1)**2==x*x-2*x+1,3*(x+2)-4==3*x+2,(3*x+2==14)==(x==4),
                   3*(x+2)-1==3*x+5,(2*x-7==11)==(x==9),5*x*x+15*x==5*x*(x+3),
                   (2+x!=0)==(x!=-2),(x+2)**2-(x+2)==x*x+3*x+2,
                   (-3*x+2<=14)==(x>=-4),(x+3>=0)==(x>=-3),x-(-1)==x+1,
                   7-2*(3*x+1)==5-6*x,(4*x+5==17)==(x==3)]),'代数抽查')
    check([x for x in range(-5,6) if -2<x<=2]==[-1,0,1,2] and
          [x for x in range(-5,6) if -3<=x<1]==[-3,-2,-1,0],'端点')
    print('数值、端点、49 个半整数格点代数交叉检验通过。全称论证另见数学复核。')

def run(path):
    inventory=table(path/'逐题清单.csv')[1:]
    ids=[r[0] for r in inventory]
    unique(ids)
    check(ids==list(b.items)==list(audit) and len(ids)==48,'题目覆盖')
    for name in ('skills','items','audit'): unique([r[0] for r in b.read(name)])
    dependencies(b.read('skills'))
    for a,c,_ in b.pairs: check(ids.index(a)<ids.index(c),'对照次序')
    for row in inventory:
        i,s=row[:2]
        check(all(row[:11]) and row[:11]==[i,*b.items[i]] and row[11]==b.prerequisites(i) and row[11].split() and set(row[11].split())<=b.skills.keys(),'题库字段')
        check(row[14]==('仅练习' if i in b.controls else '待核，至多独立执行'),'接触标签')
        verify_key(i,row[5])
    check(len(table(path/'空白记录.csv'))==1,'生产数据非空')
    for f in list(Path('.').glob('*.txt'))+list(Path('.').glob('*.md')):
        evidence(f.read_text())
    release=table(path/'唯一发放表.csv')[1:]
    unique([r[0] for r in release])
    unique([r[1] for r in release])
    check({path/r[1] for r in release}==set(path.rglob('*.pdf')),'发放差集')
    out=path/'灰度'
    out.mkdir(exist_ok=True)
    records(path/'模拟示例_非学生数据.csv',path/'空白记录.csv')
    students=[]
    pages=0
    for code,rel,who,group,gate in release:
        f=path/rel
        check(code=='CBR1-'+f.stem,'文件名')
        strings=subprocess.check_output(['pdftotext','-layout',f,'-']).decode().split('\f')[:-1]
        count={'完整解析':16,'施测手册':2}.get(f.stem,1)
        check(len(strings)==count,'页数 '+rel)
        info=subprocess.check_output(['pdfinfo',f]).decode()
        check('(A4)' in info,'纸张')
        subprocess.run(['pdftoppm','-gray','-r','110',f,out/f.stem],check=True)
        for n,t in enumerate(strings):
            t=compact(t)
            evidence(t)
            if who=='学生':
                check(group and f.parent.name==dict(A='入口',B='选发',C='另日封存')[group[0]],'学生分区')
                safe(t)
                expect=f.stem+'代号＿＿＿＿＿日期＿＿＿＿＿数学练习请保留最初的写法。暂时不会的可以留空。字母均取实数。'
                for i in group.split():
                    students.append(i)
                    check(i+('仅练习' if i in b.controls else '待核') in gate,'发放条件')
                    expect+=i+compact(b.items[i][2])
                    if i in b.tables: expect+=''.join(sum(b.tables[i],[]))
                    if i in b.graph: expect+='y321x-2-10123-1-2'
                expect+='高一数学/R1'+f.stem+'·1'
                check(t==expect,rel+' 实印文本不一致 '+t)
            else:
                check(who=='教师' and f.parent.name=='教师' and not group,'教师分区')
                if f.stem=='完整解析':
                    for i in ids[3*n:3*n+3]:
                        check(i in t and all(compact(v) in t for v in b.items[i][2:]),i+' 解析错位')
            png=out/(f.stem+'-'+str(n+1).zfill(len(str(count)))+'.png')
            pgm=png.with_suffix('.pgm')
            subprocess.run(['magick',pgm,'-strip','-define','png:color-type=0',png],check=True)
            pgm.unlink()
            data=png.read_bytes()
            check(data[25]==0 and len(data)>5000,'灰度')
            pages+=1
            print(rel,n+1,'灰度',hashlib.sha256(data).hexdigest()[:16],group)
    check(students==ids and pages==54,'覆盖')
    print('通过 48 题，38 个入口，54 页')
if __name__=='__main__':
    audit={i:s for i,s,_ in b.read('audit')}
    if len(sys.argv)==3:
        records(Path(sys.argv[2]),Path(sys.argv[1])/'空白记录.csv')
        sys.exit()
    tests()
    math_check()
    run(Path(sys.argv[1]))
