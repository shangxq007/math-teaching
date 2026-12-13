"""从五册母本按唯一清单导出单页，验证隔离和正式版逐页回归。"""
from collections import Counter
from pathlib import Path
import hashlib
import re
import sys
import pymupdf as pdf
from check import release_text, ROOT, base, source, validate, manifest, require, locked, pilot, evidence, items

ID = r'P[CT]\d\d|D[123][AB]'
def compact(s):
    return ''.join(s.split())

def digest(p):
    return hashlib.sha256(p.get_pixmap(matrix=pdf.Matrix(1.6,1.6)).samples).hexdigest()

def neutral(p, name):
    s=compact(p.get_text())
    require('请独立作答' in s and not re.search(
        '提示|解析|答案|解法|参考|示范|方法|题型|层级|建议|先令|可先|注意|训练|课堂|回访|核验|T1[678]型|B0[345]|A0[1267]',s),'答案或提示泄漏')
    require(re.findall(ID,s)==[name],'提前出现其他题目')
    require(not p.parent.get_toc() and not p.get_links() and not list(p.annots()) and not p.parent.embfile_count(),'附加信息泄漏')

def negative():
    def reject(reason, fn):
        try: fn()
        except ValueError as e:
            if str(e)!=reason: raise
            print('按预期拦截',reason)
        else: raise AssertionError(reason)
    for i,key,value,reason in [
        ('D1B','既往接触','已讲','复测已曝光'),
        ('PC12','首发','IV4','提前投放'),
        ('PC11','用途','带做','封存用途错误'),
        ('PC11','发放条件','教师先示范该题的关键步骤','封存发放条件错误'),
        ('PC11','发放条件','口述原像定义后撤卡单发','封存发放条件错误'),
        ('PT10','层级','2','层级冲突'),
        ('PT07','独测候选','待核','用途错误')]:
        bad=manifest()
        next(x for x in bad if x['编号']==i)[key]=value
        reject(reason,lambda:validate(bad))
    x=manifest()
    x.append(next(r for r in x if r['编号']=='PT24'))
    reject('重复投放',lambda:validate(x))
    require(evidence('D1B','未见',0,[]),'未见条件误判')
    for seen,helped,exposed in [('未见',0,['D1B']),('已见答案',0,[]),('见过近似解',0,[]),('未知',0,[]),('未见',1,[])]:
        require(not evidence('D1B',seen,helped,exposed),'独测资格误判')
    print('重复答题、已见答案、近似解、未知和提示后均不可计独立')
    # 在临时副本插入真实文字层，确保读到泄漏内容后才拒绝。
    doc=pdf.open(next((out/'master').glob('PILOT_03*pdf')))
    for text,reason in [('提示','答案或提示泄漏'),('答案','答案或提示泄漏'),('PC12','提前出现其他题目')]:
        tmp=pdf.open()
        tmp.insert_pdf(doc,from_page=12,to_page=12)
        p=tmp[0]
        neutral(p,'D1B')
        p.insert_text((55,520),text,fontname='china-s' if not text.isascii() else 'helv')
        require(text in p.get_text(),'注入失败')
        reject(reason,lambda:neutral(p,'D1B'))

def preview(page, name):
    pix=page.get_pixmap(matrix=pdf.Matrix(1.6,1.6), colorspace=pdf.csGRAY)
    pix.save(out/'gray'/(name+'.png'))
    # 检查四边最外 3 mm 无印迹，另查全部文本框。
    w,h=pix.width,pix.height
    data=pix.samples
    require(min(data[:12*w]+data[-12*w:])>238 and
            all(min(data[y*w:y*w+12]+data[(y+1)*w-12:(y+1)*w])>238 for y in range(h)),'贴近裁边 '+name)

def produce():
    data=manifest()
    groups=validate(data)
    dest=out/'单面印件'
    (out/'gray').mkdir(exist_ok=True)
    for d in ['学生','教师封存','教师']:
        (dest/d).mkdir(parents=True,exist_ok=True)
    got=set()
    keys=[]
    teacher=source('lesson/pilot-composition.tex').split(r'\Page{')[1:]
    key_pages=source('answer/pilot-composition.tex').split(r'\Page{')[1:]
    docs=sorted((out/'master').glob('PILOT_*.pdf'))
    require(len(docs)==5,'母本错误')
    for n,path in enumerate(docs,1):
        doc=pdf.open(path)
        log=(out/'logs'/path.with_suffix('.log').name).read_text()
        require(not re.search('Overfull|Missing character|Warning:|multiply defined|undefined references|^!',log,re.M),'试点日志异常 '+path.name)
        for p in doc:
            s=p.get_text()
            code=s.split()[0]
            require(code in groups and code not in got,'未知或重复页 '+code)
            got.add(code)
            g=groups[code]
            r=g[0]
            require((int(r['册']),int(r['页']))==(n,p.number+1),'页码不符')
            require(compact(s).startswith(code+'第'+r['页']+'页学习代号日期'),'页眉缺项')
            require(abs(p.rect.width-595)<1 and abs(p.rect.height-842)<1,'非 A4')
            require(all(25<b[0] and b[2]<570 and 15<b[1] and b[3]<836 for b in p.get_text('blocks')),'页边越界 '+code)
            ids=re.findall(ID, s)
            if n==4:
                expected=re.findall(r'\\Key\{([^}]+)',key_pages[p.number])
                keys.extend(ids)
            elif n==5:
                expected=re.findall(ID,teacher[p.number])
            elif n==1:
                expected=re.findall(ID,source(base+'reference.tex'))
            else:
                expected=[x['编号'] for x in g if x['编号'] in pilot]
            require(expected==ids,'题号不符 '+code)
            if code=='T03': require('A02' in s,'配卡缺失')
            if code=='T06': require(len(p.get_drawings())>15,'缺折线图')
            if n<=3: require('教师用' not in s and '标准答案' not in s,'错发教师页')
            tmp=pdf.open()
            tmp.insert_pdf(doc,from_page=p.number,to_page=p.number,links=False,annots=False)
            file=dest/r['对象']/(code+'.pdf')
            tmp.save(file,garbage=4,deflate=True)
            one=pdf.open(file)
            require(len(one)==1 and digest(one[0])==digest(p),'单页渲染差异')
            if r['对象']=='教师封存':
                neutral(one[0],r['编号'])
            preview(one[0],code)
            print(code,r['对象'],*ids)
    require(set(groups)==got and Counter(keys)==Counter(pilot),'缺页或缺解')
    require(set(dest.rglob('*.pdf'))=={dest/g[0]['对象']/(k+'.pdf') for k,g in groups.items()},'输出混入旧页')
    lines=['# 教师保管的单面发放单','',
           '仅按本表顺序从对应目录单面印指定页，A4 原大灰度，背面空白。禁止整册或整目录发放。按清单私下查既往记录确认先修。封存页发放前不临时复习或提问。备课页可事先取用，不能交学生。',
           '封存页先逐人查验题面、答案、足以泄题的相似解与既往作答。未知、已接触、提示后均不得作为独立证据。关联解是排查线索，主题相同不等于已泄题。A 与 B 不同课次。正常前期教学本身不影响资格。提前提示时保留原答，记为有帮助，不计自主选法。收齐原答才讲评，绝不发教师合页。','',
           '|次序|阶段|目录|页号|编号及用途|发放与收卷|收卷后反馈|','|---|---|---|---|---|---|---|']
    feedback={'C11':'收卷后才请学生回忆原像定义、解释复合零点，再发 C10',
              'C07':'收 PC08 首答后发 C09 做 PC07，再发回 C07 另笔订正 PC06',
              'T01':'PT22 观察反例构造、条件修正与证明'}
    for code,g in sorted(groups.items(),key=lambda x:int(x[1][0]['次序'])):
        r=g[0]
        lines.append('|'+ '|'.join([r['次序'],r['首发'],r['对象'],code,'、'.join(x['编号']+' '+x['用途'] for x in g),release_text(r),feedback.get(code,'—')])+'|')
    (out/'单面发放单.md').write_text('\n'.join(lines)+'\n')
    print('单页与母本一致，全部题解、阶段、印件隔离通过',len(got))

def regression(old):
    parent=old/'formal' if (old/'formal').is_dir() else old/'candidate'
    for name,count in [('guide',30),('formula',3),('answer',8)]:
        a=pdf.open(parent/(name+'.pdf'))
        b=pdf.open(out/'formal'/(name+'.pdf'))
        require(len(a)==len(b)==count,'正式页数')
        log=(out/'logs'/(name+'.log')).read_text()
        require(not re.search('Overfull|Missing character|multiply defined|undefined references|^!',log,re.M),'正式稿日志异常')
        for x,y in zip(a,b):
            h=digest(y)
            require(x.rect==y.rect and h==digest(x),'回归差异 '+name+str(y.number+1))
            preview(y,name+str(y.number+1))
            print(name,y.number+1,'逐像素相同',h)
    print('正式稿 41 页回归通过')

if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    negative()
    produce()
    if len(sys.argv)>2:
        regression(Path(sys.argv[2]))
