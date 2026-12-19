"""在新目录生成教师审阅包。"""
from pathlib import Path
import csv, json, subprocess, sys

def read(f):
    return [line.split('|') for line in Path(f+'.txt').read_text().splitlines()[1:]]

skills={s:(n,p,k) for s,n,p,k in read('skills')}
items={i:r for i,*r in read('items')}
pairs=read('pairs')
controls={b for a,b,_ in pairs}
groups=[['A01','A02','A03'],['A04','A05','A06'],['A07','A08','A09']]
groups += [[i] for i in items if i.startswith('B')]
groups += [['C01','C02','C03'],['C04','C05','C06'],['C07','C08','C09','C10'],['C11','C12','C13']]
tables={'B10':[['x','−2','−1','1','2'],['m(x)','4','3','5','4']],
        'B11':[['x','−3','0','2','4'],['n(x)','1','4','4','7']],
        'B24':[['第一项','−1','2','3'],['第二项','2','−3','1']],
        'C12':[['x','−3','−1','1','3'],['d(x)','−2','1','0','5']]}
graph={'B08','B09','C11'}
def typ(t):
    return '#text('+json.dumps(t,ensure_ascii=False)+')'
def grid(width,rows,h=3):
    return f'#table(columns: ({width}), stroke: 0.5pt, inset: (x: 2mm, y: {h}mm),'+','.join('['+typ(t)+']' for row in rows for t in row)+')\n'
def figure(i):
    if i in tables:
        return grid('27mm,20mm,20mm,20mm,20mm' if i!='B24' else '27mm,20mm,20mm,20mm',tables[i],1.5)
    if i not in graph: return ''
    return '#image("'+("new" if i=="C11" else "points")+'.svg", width: 78mm)\n'
def drawing(new=False):
    body='<svg xmlns="http://www.w3.org/2000/svg" width="360" height="260">'
    for x in range(40,321,40):
        body+=f'<path d="M{x} 20V240" stroke="#bbb"/>'
    for y in range(40,241,40):
        body+=f'<path d="M40 {y}H320" stroke="#bbb"/>'
    body+='<path d="M30 160H340l-8 -4m8 4l-8 4M160 247V10l-4 8m4 -8l4 8" stroke="black" fill="none" stroke-width="2"/>'
    for i in range(-2,4):
        body+=f'<text x="{160+i*40-7}" y="181" font-size="18">{i}</text>'
        if i: body+=f'<text x="133" y="{166-i*40}" font-size="18">{i}</text>'
    for x,y in ([(-2,2),(2,-1),(1,3)] if new else [(-1,3),(2,1),(3,2)]):
        body+=f'<circle cx="{160+x*40}" cy="{160-y*40}" r="6"/>'
    return body+'<text x="344" y="154" font-size="18">x</text><text x="173" y="19" font-size="18">y</text></svg>'
def page(title,code,student=False):
    label='代号 ＿＿＿＿＿    日期 ＿＿＿＿＿' if student else '教师专用    /    请勿随卷发放'
    return f'''#set page(paper:"a4", margin:(x:18mm,y:18mm), footer:[#text(size:9pt)[高一数学    /    R1 #h(1fr) {code}    ·    #context counter(page).display()]])
#set text(font: ("Noto Sans CJK SC","DejaVu Sans"), lang:"zh", size:{14 if student else 11}pt)
#set par(leading:0.65em)
#text(size:10pt)[{code} #h(1fr) {label}]
#line(length:100%,stroke:1pt)
#text(size:19pt,weight:"bold")[{title}]
#v(3mm)
'''
def block(i):
    s,t,q,first,ans,eq,err,why,probe,fix=items[i]
    return f'''#block(width:100%,inset:3mm,stroke:(left:1pt))[
*{i}　{skills[s][0]}*　{t} 秒（估）　{typ(q)}

*首笔*　{typ(first)}　 *解*　{typ(ans)}

*也可答*　{typ(eq)}　 *可能误答*　{typ(err)}

*待查*　{typ(why)}　 *追问*　{typ(probe)}

*回补*　{typ(fix)}
]
'''
def prerequisites(i):
    # 仅取完成该题所需的直接条件，完整技能的准备要求见矩阵。
    return {'A03':'G1 A1','B07':'G1 A2','C04':'E1','C08':'B3 E2',
            'B16':'G1 C2','B18':'G1 B1','B02':'G1 B1 C2','C05':'G1 B1 C2',
            'B03':'G1 C2','B17':'G1 A1','B21':'G1 C2','B13':'E1',
            'B11':'J1 G1 A1','C12':'J1 G1 A1','A04':'R0 A2'}.get(i,skills[items[i][0]][1])

def records():
    header='匿名代号 日期 题号 技能 原始首答 首笔 正误 秒数 首次帮助 最高帮助 帮助位置 原题接触 答案接触 泄题近解 首次 已教 先修核实 观察事实 疑因 确认状态 追问及核验 回补路线 复测题 复测结果 证据 分维记录 订正 间隔整日'.split()
    save('空白记录',[header])
    def sample(vals):
        row=vals.split('|')
        assert len(row)==len(header)
        return row
    save('模拟示例_非学生数据',[header,
       sample('模拟甲|模拟日一|A02|G2|5|4×2−3|错|模拟80|0|0|无|否|否|否|是|是|是|少写负号|04或05|待查|另查裸算|补观察|C01|模拟日五受助完成|E1|执行仍缺|未订正|不适用'),
       sample('模拟甲|模拟日五|C01|G2|空白|无|未观察|未计|2|2|留白后提示方向|否|否|否|是|是|是|提示后写出代入行|12|待查|另题再看|补观察|另拟|待测|练习|执行提示后|模拟13|4')])
def save(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
def build():
    global out
    out=Path(sys.argv[1]).resolve()
    out.mkdir(parents=True)
    src=out/'排版'
    src.mkdir()
    (src/'points.svg').write_text(drawing())
    (src/'new.svg').write_text(drawing(True))
    release=[['唯一编号','相对文件','对象','题号','发放条件']]
    def emit(folder,code,body,ids='',rule='仅教师'):
        path=Path(folder)/(code+'.pdf')
        (out/folder).mkdir(exist_ok=True)
        f=src/(code+'.typ')
        f.write_text(body)
        subprocess.run(['typst','compile','--creation-timestamp','1700000000',f,out/path],check=True)
        release.append(['CBR1-'+code,str(path),'学生' if ids else '教师',ids,rule])
    inventory=[Path('items.txt').read_text().splitlines()[0].split('|')+['先修','性质','净留白下限毫米','资格上限','帮助','附图表']]
    for g in groups:
        code=g[0]
        phase=code[0]
        body=page('数学练习',code,True)+'#text(size:11pt)[请保留最初的写法。暂时不会的可以留空。字母均取实数。]\n#v(5mm)\n#set block(spacing:0pt)\n'
        for i in g:
            s,t,q,*_=items[i]
            height={1:190,3:65,4:47}[len(g)]
            if code=='C11': height={'C11':91,'C12':60,'C13':44}[i]
            body+=f'#block(height:{height}mm,width:100%)[*{i}*　{typ(q)}\n\n#v(3mm)\n{figure(i)}]\n'
            limit='仅练习' if i in controls else '待核，至多独立执行'
            extra='实心点 (−2,2)、(2,−1)、(1,3)' if i=='C11' else '实心点 (−1,3)、(2,1)、(3,2)' if i in graph else str(tables.get(i,''))
            inventory.append([i,*items[i],prerequisites(i),skills[s][2],height-(80 if i in graph else 48 if i in tables else 25),limit,'首答预设0，实记0至3',extra])
        emit({'A':'入口','B':'选发','C':'另日封存'}[phase],code,body,' '.join(g),
             {'A':'按页收齐再发','B':'按需单选，先收目标','C':'至少隔三整日，逐页核接触'}[phase]+'；'+' '.join(i+('仅练习' if i in controls else '待核') for i in g))
    save('逐题清单',inventory)
    for name,label in [('skills','技能矩阵'),('pairs','配对依据'),('audit','数学复核')]:
        save(label,[Path(name+'.txt').read_text().splitlines()[0].split('|')]+read(name))
    keys=list(items)
    pages=[]
    for j in range(0,len(keys),3):
        pages.append(''.join(block(i) for i in keys[j:j+3]))
    emit('教师','完整解析',page('逐题解析与追问','T1')+'#pagebreak()\n'.join(pages))
    for code,names in [('施测手册',['管理','判读']),('回补路线',['routes'])]:
        pages=[]
        for name in names:
            title,*lines=Path(name+'.txt').read_text().splitlines()
            pages.append(page(title,code)+''.join('*'+a+'*　'+b+'\n\n#v(2mm)\n' for a,b in (l.split('｜') for l in lines)))
        emit('教师',code,'#pagebreak()\n'.join(pages))
    row=['题号 / 技能','首笔与原答','正误 / 秒','帮助 / 接触']
    detail=['事实与疑因','核验 / 状态','回补','复测与结果']
    body=page('个人观察单','T4')+'代号 ＿＿＿＿＿　日期 ＿＿＿＿＿　已教与先修 ＿＿＿＿＿＿＿＿＿\n\n每题上下两行，依表头交替填写。帮助记首次与最高，接触分列原题、答案、近解及首次情况。\n\n'
    body+=grid('40mm,56mm,33mm,45mm',[row,detail]+[['']*4]*18,3.5)
    emit('教师','个人观察',body)
    body=page('班级跟进表','T5')+'日期 ＿＿＿＿＿　每格按技能填写。空白与超时单记，可并行多条路线。\n\n#set text(size:9pt)\n'
    body+=grid('15mm,23mm,36mm,34mm,33mm,33mm',[['序','代号','证据题 / 技能','待核事项','回补与撤助','复测日 / 结果']]+[[str(i),'','','','',''] for i in range(1,31)],2.15)
    emit('教师','班级汇总',body)
    save('唯一发放表',release)
    records()
if __name__=='__main__': build()
