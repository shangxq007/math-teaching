"""在任意目录用 Python 3 运行，校验索引和依赖。"""
import csv
import re
from graphlib import TopologicalSorter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(name):
    with (ROOT / 'curriculum' / (name + '.csv')).open(encoding='utf-8') as f:
        return list(csv.reader(f))[1:]


def source(path):
    return (ROOT / path).read_text(encoding='utf-8')


def codes(prefix, size):
    return {f'{prefix}{i:02}' for i in range(1, size + 1)}


deps = rows('CONCEPT_DEPENDENCIES')
graph = {code: pre.split() for code, _, pre in deps}
assert len(graph) == len(deps)
order = tuple(TopologicalSorter(graph).static_order())
assert set(order) == set(graph)
print('先修拓扑序', *order)
families = rows('TRAINING_COVERAGE')
assert len(families) == 25 and {r[0] for r in families} == codes('T', 25)
assert all(set(r[2].split()) <= graph.keys() for r in families)
print('规划容量', sum(int(r[7]) for r in families))
formal = codes('S', 3) | codes('Q', 6) | codes('F', 83)
pilot = codes('PC', 12) | codes('PT', 24) | {f'D{i}{x}' for i in (1,2,3) for x in 'AB'}
blocks = rows('CURRENT_CONTENT_INVENTORY')
listed = re.findall(r'[SQF]\d\d', ' '.join(r[5] for r in blocks))
assert len(listed) == len(formal) and set(listed) == formal
assert all(set(r[7].split()) <= graph.keys() for r in blocks)
cross = rows('EXERCISE_CROSSWALK')
assert len(cross) == 134 and {r[0] for r in cross} == formal | pilot
for num, concepts, loc, key, space, body, family, level in cross:
    assert set(concepts.split()) <= graph.keys()
    if num in formal:
        for ref, tag in [(loc, 'ClassExercise'), (key, 'ClassKey')]:
            path, anchor = ref.split('#')
            marker = '\\'+tag+'{'+num+'}'
            assert anchor==num and source(path).count(marker)==1, ref
        if num.startswith('F') and int(num[1:])<=23:
            assert ''.join((r'\ClassExercise{%s}{%s}{%s}'%(num,body,space)).split()) in ''.join(source(loc.split('#')[0]).split()), num
        assert any(num+' '+key in row[-1] for row in blocks)
    else:
        assert family in codes('T', 25) and level in list('12345')
        problem = r'\Problem{%s}{%s}{%s}' % (num, body, space[:-2])
        assert source(loc.split('#')[0]).count(problem) == 1, num
        assert source(key.split('#')[0]).count(r'\Key{'+num+'}') == 1
base = 'guide/classroom/pilot/composition/'
learn = source(base+'learn.tex')
assert sorted(re.findall(r'\\Sub\{例 (\d+)', learn)) == list('12345678')
for doc, tag in [(learn+source('training/composition.tex'), 'Problem'),
                 (source('answer/pilot-composition.tex'), 'Key')]:
    ids = re.findall(r'\\'+tag+r'\{(P[CT]\d+|D[123][AB])\}', doc)
    assert len(ids) == len(pilot) and set(ids) == pilot
for num, macro, concept, _, _, _, example, exercise, path in rows('FORMULA_REGISTRY'):
    assert concept in graph and exercise in pilot and '例 '+example in learn
    assert '\\'+macro in source(path) and num in source(path)
    assert '\\'+macro in source(base+'reference.tex')
print('库存块', len(blocks), '正式题', len(formal), '试点题', len(pilot), '索引检查通过')

# 用实际授课顺序核验课表。概念表允许多种拓扑序，不能以任意拓扑序替代课表。
course = next((ROOT/'curriculum').glob('02_*.md')).read_text()
sections = re.findall(r'^### (\w+)　[^\n]+\n\n先修 ([^。]+)。(.+?)(?=^##|\Z)', course, re.M|re.S)
assert len(sections) == 25 and len(re.findall(r'^## [IV]+　',course,re.M)) == 6
sequence = [n for n in graph if n.startswith(('S','Q'))] + [s[0] for s in sections] + [f'G{i}' for i in range(1,9)]
assert len(sequence)==len(set(sequence))==len(graph)
available = {}
taught = set()
for n in sequence:
    assert set(graph[n]) <= taught, n
    taught.add(n)
    available[n] = taught.copy()
assert {'II1','II3'} <= set(graph['VI1'])
items = {r[0]:r for r in cross}
for stage, pre, lesson in sections:
    assert pre.split() == graph[stage], stage
    for item in re.findall(r'P[CT]\d\d|D[123][AB]|[FQ]\d\d',lesson):
        if (stage,item) in {('VI1','F58'),('IV1','PT04')}:
            assert ('完成 V3 后' if item=='F58' else '待 IV2') in lesson
            continue
        assert set(items[item][1].split()) <= available[stage], (stage,item)
for n in ('F59','F60'):
    assert items[n][1]=='VI1'
assert next(b for b in blocks if b[0]=='functions.bisection')[7]=='VI1'
assert 'PT10 为三级' in course and 'PT10' in next(line for line in next((ROOT/'curriculum').glob('06_*md')).read_text().splitlines() if line.startswith('|3 '))
print('六部分、25 节、全部概念先修与课表所列任务核验通过')

def manifest():
    with (ROOT/'curriculum/RELEASE.csv').open() as f:
        reader=csv.DictReader(f)
        require(reader.fieldnames=='编号 版本 先修 首发 次序 用途 支持 既往接触 关联解 对象 单页 册 页 层级 独测候选 发放条件'.split(),'清单列名异常')
        data=list(reader)
        require(all(None not in row and None not in row.values() for row in data),'清单列数异常')
        return data

# 清单中的封存条件只能使用对应操作码，发放单不拼接任意说明。
locked = {
    'PC11': ('IV4','C11','独测','私查先修'),
    'PC12': ('V5','C12','独测','综合例后'),
    'PC10': ('VI2','C13','独测','参数例前'),
    'PT24': ('VI3','T12','独测','研究课开场'),
    'D1B': ('IV3','T13','复测','延迟三天以上'),
    'D2B': ('VI1','T14','复测','延迟三天以上'),
    'D3B': ('IV4','T15','复测','延迟三天以上'),
}

def release_text(row):
    if row['编号'] not in locked:
        return row['发放条件']
    when = {'私查先修':'私下查既往记录确认先修','综合例后':'综合例结束后',
            '参数例前':'本节参数例前','研究课开场':'研究课开始时',
            '延迟三天以上':'与对应练习至少相隔三天，另日复测'}
    return when[row['发放条件']]+'，收起资料，单发'+row['单页']+'，只读题，收齐原答'

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def validate(data):
    by_id = {}
    groups = {}
    for r in data:
        i, stage, packet = r['编号'], r['首发'], r['单页']
        require(i not in by_id,'重复投放')
        by_id[i]=r
        groups.setdefault(packet,[]).append(r)
        require(r['版本'] and r['发放条件'],'空字段')
        if i in items:
            require(i in pilot and r['层级']==items[i][-1] and (i!='PT10' or r['层级']=='3'),'层级冲突')
            require(r['先修']==items[i][1] and r['关联解']!='—','先修或关联解缺失')
        if i in locked:
            require(r['既往接触']=='待核','复测已曝光')
            stage_expected,sheet,role,action = locked[i]
            require(stage==stage_expected,'提前投放')
            require(packet==sheet,'封存页错配')
            require(r['用途']==role,'封存用途错误')
            require(r['发放条件']==action,'封存发放条件错误')
            require(r['对象']=='教师封存' and r['支持']=='无' and r['独测候选']=='待核','独测隔离失败')
        else:
            require(r['独测候选']=='否' and r['对象']==('教师' if packet[0] in 'KL' else '学生'),'用途错误')
        if r['对象']!='教师':
            require(set(r['先修'].split())<=available[stage],'提前投放')
        require(packet==' RCTKL'[int(r['册'])]+r['页'].zfill(2),'页码冲突')
    require(by_id.keys() & pilot == pilot,'缺题')
    for packet,group in groups.items():
        require(len({(x['首发'],x['次序'],x['对象'],x['发放条件']) for x in group})==1,'同页提前曝光')
        if group[0]['对象']=='教师封存':
            require(len(group)==1,'独测拼页')
    order=lambda i:int(by_id[i]['次序'])
    require(sorted({int(r['次序']) for r in data})==list(range(1,len(groups)+1)),'发放次序重复')
    stages=[sequence.index(r['首发']) for r in sorted(data,key=lambda r:int(r['次序'])) if r['对象']!='教师']
    require(stages==sorted(stages),'阶段倒置')
    for a,b in [('C01','PC01'),('PC06','PC08'),('PC08','PC07'),('PC11','C10'),('PC12','R01'),('PC10','PT18'),('PT18','PT19'),('PT24','C14')]+[(f'D{i}A',f'D{i}B') for i in (1,2,3)]:
        require(order(a)<order(b),'收发倒置')
    for i,role in [('PT22','练习'),('PC05','例后练习'),('PT07','练习'),('PT11','练习'),('PT18','带做'),('PC06','预测'),('PC08','首答')]:
        require(by_id[i]['用途']==role,'支持角色错误')
    require(by_id['PT22']['支持']=='撤卡' and by_id['PT22']['既往接触']=='教学公开','公开练习误标')
    require(by_id['PT18']['首发']=='VI2' and by_id['PT19']['首发']=='VI2','参数题提前')
    for n,filename in enumerate([base+'reference.tex',base+'learn.tex','training/composition.tex','answer/pilot-composition.tex','lesson/pilot-composition.tex'],1):
        for j,chunk in enumerate(source(filename).split(r'\Page{')[1:],1):
            packet=chunk[:3]
            require(packet==' RCTKL'[n]+str(j).zfill(2) and packet in groups,'源页不符')
            actual=re.findall(r'\\Problem\{([^}]+)',chunk)
            require(actual==[r['编号'] for r in groups[packet] if r['编号'] in pilot],'同页题号不符')
            if n<=3:
                offered=available[groups[packet][0]['首发']]
                for _,macro,node,*_rest in rows('FORMULA_REGISTRY'):
                    if '\\'+macro in chunk:
                        require(node in offered,'公式提前曝光')
                if packet[0]=='C':
                    for ex in re.findall(r'\\Sub\{例 (\d+)',chunk):
                        require(['I4','IV2','IV2','IV3','IV3','IV3','IV4','III1'][int(ex)-1] in offered,'示范提前曝光')
    return groups

def evidence(item, seen, help_level, history):
    """接触状态由教师逐人核验，历史含已发同题、答案和足以泄题的近似解所对应的题号。"""
    return item in locked and seen=='未见' and help_level==0 and item not in history

if __name__=='__main__':
    validate(manifest())
    print('发放清单与源页核验通过')

def check_unit_one():
    assert sum(int(r[7]) for r in families)==412
    for block in blocks:
        if block[2].startswith('functions.tex#'):
            assert block[2]=='functions.tex#'+block[0]
            assert source('guide/classroom/functions.tex').count('Block{'+block[0]+'}{'+block[1]+'}')==1
    exits=rows('UNIT1_EXIT')
    assert len(exits)==4
    for n,(num,version,stage,page,audience,support,seen,loc,key,revisit) in enumerate(exits,1):
        assert [num,version,stage,page,audience,support,seen]==[f'X0{n}','1',f'I{n}',str(n),'教师封存','无','待核']
        assert num not in items and all(set(items[i][1].split())<=available[stage] for i in revisit.split())
        for ref,cmd in [(loc,'ExitSheet'),(key,'Plan')]:
            file,tag=ref.split('#')
            assert tag==num and source(file).count('\\'+cmd+'{'+tag+'}')==1
    for file,tag in [('guide/classroom/unit-one-exit.tex','ExitSheet'),('lesson/function-unit-one.tex','Plan')]:
        assert re.findall(r'\\'+tag+r'\{(X\d+)\}',source(file))==sorted(codes('X',4))
    print('四张独立页单列，未复用正式题或试点编号')

if __name__=='__main__':
    check_unit_one()
