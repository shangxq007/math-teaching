"""按人、题和日期读完整历史。只输出核验结果，原始记录保持只读。"""
from collections import defaultdict
from datetime import date
from pathlib import Path
import csv
import unicodedata
import build as b
from schema import LEGACY, FIELDS, STEPS, qualified

MISSING = {'', '待核', '未计', '不详'}
EMPTY = {'', '空白', '未答', '未观察', '无'}
EXPOSURE = ('原题接触','答案接触','泄题近解')
LEVELS = {'未观察','练习','E0','E1','待核'}
RETEST = {'C01':{'B25'}, 'C05':{'B18'}, 'C13':{'B26'}}
CONTROLS = defaultdict(set)
for target, control, _ in b.pairs:
    CONTROLS[target].add(control)

def require(ok, message):
    if not ok:
        raise ValueError(message)

def observation(raw,cause,state):
    if raw.strip() in EMPTY:
        require(state.strip()!='确认' and cause.strip() in ('','12','待查'),'空白越界归因')

def independent(i,first,exposures,help_max,taught,ready,days=None):
    """仅检查本次的必要条件，历史条件在评定前逐人合并。"""
    return (i in b.items and i not in b.controls and first=='是' and
            exposures==['否']*3 and help_max=='0' and taught==ready=='是' and
            (not i.startswith('C') or (days is not None and days>=3)))

def parse_date(value):
    if value in MISSING or value in ('模拟日一','模拟日五'):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError('日期须为有效年月日或待核') from None

def identity(r,legacy):
    student=unicodedata.normalize('NFKC',r['匿名代号']).casefold()
    require(student not in MISSING|EMPTY and not any(c.isspace() for c in student),'缺稳定匿名代号')
    i=r['题号']
    require(i in b.items and r['技能']==b.items[i][0],'题号或技能不符')
    if legacy:
        r['完整编号']=qualified(b.groups,i,'R1')
    else:
        require(r['完整编号'] in {qualified(b.groups,i,v) for v in ('R1','F1')},'项目、版本、页号或题号不符')
        dest=r['复测题']
        if dest not in ('另拟','待核','无',''):
            require(dest in {qualified(b.groups,k,v) for k in b.items if k.startswith('C')
                             for v in ('R1','F1')},'复测题须用完整编号')
    return student

def evidence(r,legacy):
    observation(r['原始首答'],r['疑因'],r['确认状态'])
    if r['确认状态']=='确认':
        require(r['追问及核验'] not in EMPTY|MISSING|{'待查','未核验','未核实'},'缺核验，不能确认错因')
        require(r['疑因'] not in EMPTY|MISSING|{'待查'},'缺疑因')
    h,h0=r['最高帮助'],r['首次帮助']
    require(all(x in ('0','1','2','3','待核','') for x in (h,h0)) and
            (h in MISSING or h0 in MISSING or h0<=h),'帮助等级矛盾')
    for k in (*EXPOSURE,'已教','先修核实','首次'):
        require(r[k] in ('是','否','待核',''),k+'标记无效')
    level=r['证据']
    if legacy:
        r['整题资格']='独立执行' if level=='独立执行' else ('未观察' if level=='未观察' else '练习')
        if level=='独立执行':
            level='E1'
    require(level in LEVELS,'证据层次越界，本卷不支持 '+level)
    claim=r['整题资格']
    require(claim in {'独立执行','练习','未观察','待核'},'整题资格类别无效')
    if not legacy:
        for k in STEPS:
            require(r[k] in ('','未观察','独立','仍缺','提示后','待核'),k+'步骤类别无效')
            require(not (r[k]=='提示后' and h=='0'),'分步提示与零帮助矛盾')
            require(not (r[k]=='独立' and r['原始首答'] in EMPTY),'空白不能作分步独立证据')
    if claim=='独立执行':
        require(level=='E1','独立执行须有 E1 执行记录')
        require(r['原始首答'] not in EMPTY|MISSING and r['首笔'] not in EMPTY|MISSING
                and r['正误']!='未观察','空白或缺首笔不得判整题独立')
        require(not any(r[k] in ('1','2','3') for k in ('首次帮助','最高帮助')),'整题已有帮助，只能练习')
    return claim

def order(r,prior):
    day=r['_date']
    if not day:
        return None
    if not prior['_date']:
        return None
    require(day>=prior['_date'],'作答日期倒序')
    if day!=prior['_date']:
        return True
    if not r['_seq'] or not prior['_seq']:
        return None
    require(r['_seq']>prior['_seq'],'同日次序重复或倒序')
    return True

def related(p,r):
    i=r['题号']
    return (p['技能']==r['技能'] or p['题号'] in RETEST.get(i,set()) or
            p['复测题'].split('/')[-1]==i)

def delay(r,history,claim,pending):
    i=r['题号']
    if not i.startswith('C'):
        return None
    stated=r['间隔整日']
    if stated in MISSING|{'不适用'}:
        pending.add('缺间隔')
        days=None
    else:
        require(stated.isdecimal(),'间隔须为非负整日数')
        days=int(stated)
        if claim=='独立执行':
            require(days>=3,'自报不足三个整日')
    dates=list(r['_dates'])
    for p in history:
        if not related(p,r):
            continue
        dates.extend(p['_dates'])
        if p['_uncertain']:
            pending.add('相关日期待核')
        if p['最高帮助'] in MISSING:
            pending.add('历史帮助待核')
        if any(p[k] in ('1','2','3') for k in ('最高帮助','首次帮助')):
            if p['_date']:
                dates.append(p['_date'])
            else:
                pending.add('历史帮助日期待核')
        if p['_legacy'] and any(p[k]!='否' for k in EXPOSURE):
            pending.add('旧表披露日期待核')
    if not dates or not r['_date']:
        pending.add('无可核的相关起算日')
    else:
        latest=max(dates)
        actual=max(0,(r['_date']-latest).days-1)
        require(days is None or days<=actual,'间隔与最近回补、披露或帮助日期矛盾')
        if days is not None and days<actual:
            pending.add('可能另有更晚接触，核实日期')
        if claim=='独立执行':
            require(actual>=3,'距最近相关事件不足三个整日')
    return days

def evaluate(r,legacy,history):
    i=r['题号']
    pending=set()
    r['_legacy']=legacy
    r['_date']=parse_date(r['日期'])
    if not r['_date']:
        pending.add('作答日期待核')
    seq=r.get('同日序','')
    require(seq in MISSING or (seq.isdecimal() and int(seq)>0),'同日序必须为正整数')
    r['_seq']=int(seq) if seq.isdecimal() else None
    r['_dates']=[]
    r['_uncertain']=False
    for k in ('相关回补日','相关披露日'):
        value=r.get(k,'无')
        if value=='无':
            continue
        event=parse_date(value)
        if event:
            require(not r['_date'] or event<=r['_date'],k+'晚于作答日期')
            r['_dates'].append(event)
        else:
            pending.add(k+'待核')
            r['_uncertain']=True
    if not legacy and r['相关披露日']=='无' and any(r[k]=='是' for k in EXPOSURE):
        pending.add('需核实已见内容的日期')
        r['_uncertain']=True
    claim=evidence(r,legacy)
    for p in history:
        known=order(r,p)
        if p['题号']==i:
            if not known:
                require(not (r['首次']==p['首次']=='是'),'同题重复首次声明')
                pending.add('同题先后待核')
                p['_pending'].add('同题先后待核')
            else:
                helped=p['最高帮助'] in ('1','2','3')
                require(r['首次']!='是' and claim!='独立执行',
                        '同题已有受助记录，不能再称首次' if helped else '同题重复首次声明')
                require(r['原题接触']!='否','同题重复却否认接触')
        associated=p['题号'] in CONTROLS[i]
        batch=(i.startswith('B') and i not in b.controls and p['题号'].startswith('B')
               and p['题号'] in b.controls and r.get('批次') not in MISSING|{None}
               and r.get('批次')==p.get('批次'))
        if associated or batch:
            if known:
                require(claim!='独立执行','对照先发，目标只能练习')
            else:
                pending.add('对照与目标先后待核')
        reverse_batch=(p['题号'].startswith('B') and p['题号'] not in b.controls
                       and i.startswith('B') and i in b.controls
                       and r.get('批次') not in MISSING|{None} and r.get('批次')==p.get('批次'))
        if not known and (i in CONTROLS[p['题号']] or reverse_batch):
            # 同日先后不明时，两端都不能提供明确的先发证明。
            p['_pending'].add('对照与目标先后待核')
    days=delay(r,history,claim,pending)
    if claim=='独立执行':
        require(i not in b.controls,'对照题仅可练习')
        require(all(r[k]=='否' for k in EXPOSURE),'接触已知或待核，不能声明独立')
        require(r['首次']!='否','非首次只能练习')
        require('否' not in (r['已教'],r['先修核实']),'未教或先修未核实')
        if not legacy and i.startswith('B') and r['批次'] in MISSING:
            pending.add('批次待核')
        if r['首次帮助'] in MISSING or not independent(i,r['首次'],[r[k] for k in EXPOSURE],
                                                       r['最高帮助'],r['已教'],r['先修核实'],days):
            pending.add('独立条件未核齐')
    r['_pending']=pending
    history.append(r)

def records(path,blank):
    with Path(blank).open(encoding='utf-8-sig',newline='') as f:
        require(list(csv.reader(f))==[FIELDS],'生产模板不是空白标准表')
    histories=defaultdict(list)
    entries=[]
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        header=next(reader,None)
        require(header in (LEGACY,FIELDS),'请保留完整表头')
        legacy=header==LEGACY
        for n,row in enumerate(reader,2):
            try:
                require(len(row)==len(header),'列数错误')
                # 仅构造核验视图，不修改文件、笔迹、叙述或订正。
                r={k:v.strip() for k,v in zip(header,row)}
                student=identity(r,legacy)
                evaluate(r,legacy,histories[student])
                entries.append((n,r))
            except ValueError as exc:
                raise ValueError(f'第{n}行 {exc}') from None
    # 日期缺失的受助记录即使录在复测之后，仍可能属于前史。
    for history in histories.values():
        for r in history:
            if not r['题号'].startswith('C'):
                continue
            for p in history:
                if p is not r and p['_date'] is None and related(p,r):
                    r['_pending'].add('相关记录日期待核')
    for n,r in entries:
        state=r['整题资格']
        if r['_pending']:
            state='待核，暂不计独立（'+'、'.join(sorted(r['_pending']))+'）'
        print(f"第{n}行 {r['完整编号']} 整题{state}")
    print('记录结构通过',len(entries),'行')
