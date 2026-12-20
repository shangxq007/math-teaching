"""在本目录执行。参数为基线和一数原评审压缩包所在目录及空的库外产物目录。"""
from pathlib import Path
import csv, hashlib, io, json, re, subprocess, sys, unicodedata, zipfile
import pymupdf as pdf

def sha(data):
    return hashlib.sha256(data).hexdigest()

def compact(s):
    return ''.join(unicodedata.normalize('NFKC',s).split())

def build(archive,out):
    assert __debug__ and not out.exists() and Path('../../..').resolve() not in out.resolve().parents
    out.mkdir(parents=True)
    teacher=out/'教师'
    preview=out/'预览'
    preview.mkdir()
    dirs=['01_首次学生发放','02_按需诊断_教师保管','03_基础教学_教师选择','04_教师手册与答案','05_封存复测_禁止提前发放','06_记录空表']
    for d in dirs:
        (teacher/d).mkdir(parents=True)
    rows=[]
    def add(k,name,data,key,condition,collect,risk,eligible,copies='按人'):
        dest=teacher/dirs[k-1]/name
        assert not dest.exists() and condition
        dest.write_bytes(data)
        pages='电子' if name.endswith('.csv') else len(pdf.open(stream=data,filetype='pdf'))
        who='教师' if k in (4,6) else '学生（教师逐面发）'
        nums=[n if copies=='按人' else copies for n in (1,10,30)]
        rows.append([str(dest.relative_to(teacher)),key,pages,who,'必印' if k==1 else '按需',*nums,condition,collect,risk,eligible,sha(data)])
    refs=[('CLASSROOM_BASELINE_R1_F1_REVIEW','7ce9b6683822b79512365d6c460146c7172f90efffc25045640856575ffe5c9e'),
          ('YISHU_SOURCE_R1_F1_REVIEW','a8ee9e12ca5e46693bf9c83da6a0a0531f57ce9dc930be1241b5a1c19510e03e')]
    for tag,digest in refs:
        raw=(archive/(tag+'.zip')).read_bytes()
        assert sha(raw)==digest
        z=zipfile.ZipFile(io.BytesIO(raw))
        for path in sorted(z.namelist()):
            if not path.endswith('.pdf') and not path.endswith('/材料/空白记录.csv'):
                continue
            name=Path(path).name
            page=Path(path).stem
            folder=Path(path).parent.name
            data=z.read(path)
            key=tag+'/'+path.split('/',1)[1]
            collect='当面收齐，核份数再换页'
            danger='不提示；泄露近解或答案降练习'
            ok='仅核未见、已教、先修、首笔、全程零帮助后'
            if folder=='入口':
                k=1
                rule={'A01':'清板后首发','A04':'收齐A01页','A07':'收齐A04页'}[page]
                if page=='A07':
                    ok='仅题A09另核，题A07和A08仅练习'
            elif folder=='选发':
                k=2
                pairs=[l.split('|')[:2] for l in Path('../baseline-r1/pairs.txt').read_text().splitlines()[1:]]
                prior=[a for a,b in pairs if b==page]
                rule='按需，同批目标升序先收'
                if prior:
                    rule='同批目标全收后再发，关联目标'+'、'.join(prior)
                    ok='否，对照'
            elif folder=='另日封存':
                k=5
                rule='相关回补与披露后至少三整日，核未见且遮非选题'
                danger='可见全记接触，互相提示降级'
            elif folder=='pdf' and page.startswith('S'):
                k=3
                rule={'SA':'收答后按缺口逐面教学','SB':'S0与展开均有独立正确过程后分面教学','S0':'I2后单收，须在SZ和提示之前','SZ':'收S0后，已有可核独立展开可免','SD':'另次，完成S0与展开环节后；收一再发二','SC':'SD两面都收完且未讲评时','S1':'教学后清板撤资料时'}[page]
                if page in ['SA','SB','SC']:
                    ok='否，仅练习或对照'
                if page=='S1':
                    ok='核接触后只看当堂执行'
                if page=='S0':
                    danger='SD在先只练习；核基线提示'
            else:
                k=6 if page in ['班级汇总','个人观察','空白记录'] else 4
                rule='仅教师备课，收齐相关原答才讲解' if k==4 else '教师私下登记'
                collect='课后锁存'
                danger='禁止发放或投屏'
                ok='否'
            add(k,name,data,key,rule,collect,danger,ok,'按人' if k not in [4,6] or page=='个人观察' else 0 if page=='空白记录' else 1)
    assert len(rows)==50
    for f in sorted(Path('.').glob('0*.md')):
        code=f.name[:2]
        lines=f.read_text().splitlines()
        body=['''#set page(paper:"a4", margin:(x:18mm,y:19mm),
 header:[#text(size:9pt,fill:luma(70))[高一数学    /    首次试教     #h(1fr) 教师留用    ·    协调稿 R1] #line(length:100%,stroke:0.6pt)],
 footer:[#line(length:100%,stroke:0.4pt) #text(size:9pt)[原答、追问与订正分开保存 #h(1fr) 课堂协调    /    '''+code+'''    ·    #context counter(page).display()]])
#set text(font:("Noto Sans CJK SC","DejaVu Sans"),lang:"zh",size:11.8pt)
#set par(leading:0.65em,spacing:0.85em,justify:true)
''']
        for l in lines:
            if not l:
                continue
            if l.startswith('08　') or l.startswith('## F　'):
                body.append('#pagebreak()\n')
            style='size:18pt,weight:"bold",' if l.startswith('# ') else 'size:14pt,weight:"bold",' if l.startswith('##') else ''
            body.append('#text('+style+json.dumps(l.lstrip('# '),ensure_ascii=False)+')\n\n')
        source=out/(code+'.typ')
        source.write_text(''.join(body))
        proc=subprocess.run(['typst','compile','--creation-timestamp','1797724800',source,'-'],capture_output=True,check=True)
        assert not proc.stderr,proc.stderr
        doc=pdf.open(stream=proc.stdout,filetype='pdf')
        total=''
        for n,p in enumerate(doc,1):
            assert abs(p.rect.width-595.28)<1 and abs(p.rect.height-841.89)<1
            assert all(doc.extract_font(a[0])[3] for a in p.get_fonts())
            assert all(p.rect.contains(pdf.Rect(b[:4])) for b in p.get_text('blocks'))
            for span in p.get_texttrace():
                assert all(ch[1]!=0 for ch in span['chars'])
            total+=p.get_text(clip=pdf.Rect(0,48,595,794))
            p.get_pixmap(matrix=pdf.Matrix(1.7,1.7),colorspace=pdf.csGRAY).save(preview/f'{code}-{n}.png')
        print(code,len(doc),len(compact(total)))
        assert compact(total)==compact(''.join(l.lstrip('# ') for l in lines)),(total[:80],total[-60:])
        add(4,code+'_'+lines[0][2:].split('｜')[0]+'.pdf',proc.stdout,'FOUNDATION/R1/'+f.name,'只供教师备课','课后收存','含判断依据，不投屏','否',1)
    for pattern in ['02*csv','04*csv']:
        f=next(Path('.').glob(pattern))
        (teacher/f.name).write_bytes(f.read_bytes())
    with (teacher/'打印清单.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow('文件 原件 页数 对象 必选 1人份 10人份 30人份 发放条件 收回条件 曝光限制 独立资格 SHA256'.split())
        w.writerows(sorted(rows))
    for who,folder in [('TEACHER',teacher),('STUDENT',teacher/dirs[0])]:
        with zipfile.ZipFile(out/('CLASSROOM_FOUNDATION_FIRST_TRIAL_'+who+'.zip'),'x',compression=zipfile.ZIP_DEFLATED) as z:
            for f in sorted(folder.rglob('*')):
                if f.is_file():
                    member=zipfile.ZipInfo(str(f.relative_to(folder)),(2026,12,20,0,0,0))
                    z.writestr(member,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
