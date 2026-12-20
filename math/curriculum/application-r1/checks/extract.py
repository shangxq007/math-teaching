"""按冻结源中的宏参数逐字符核验，跳过转义的花括号。"""
from pathlib import Path
import csv,re,subprocess
root=Path(__file__).resolve().parents[1]
parent='694b944b0bbe8ffff1fcd4671dc041ff9336bfee'


def argument(src,start):
    assert src[start]=='{'
    depth=1
    for i in range(start+1,len(src)):
        if src[i] not in '{}':continue
        if (i-len(src[:i].rstrip('\\')))%2:continue
        depth+=1 if src[i]=='{' else -1
        if not depth:return ' '.join(src[start+1:i].split())
    raise ValueError("括号未闭合")


def originals():
    result={}
    for name in ['quad-roots-sheet','sets','quadratics','functions','trigonometry','unit-one-exit']:
        path='math/guide/classroom/'+name+'.tex'
        s=subprocess.check_output(['git','show',parent+':'+path],cwd=root).decode()
        for m in re.finditer(r'\\(?:ClassExample(?:\[[^\]]*\])?|ExitSheet\{X0[1-4]\})\s*(?=\{)',s):
            result[path,s.count('\n',0,m.start())+1]=argument(s,m.end())
    assert len(result)==69
    return result


if __name__=='__main__':
    data=originals()
    for row in csv.DictReader(next(root.glob('05*csv')).open()):
        if row['索引'].startswith(('课例','先例','X0')):
            expected=data.pop((row['题源'],int(row['起行'])))
            assert row['条件与原题']==expected,row['索引']
            print(row['索引'],row['起行'],'平衡参数逐字通过')
    assert not data
    def frozen(path):
        return subprocess.check_output(['git','show',parent+':'+path],cwd=root)
    source=frozen('math/guide/classroom/functions.tex').decode()
    key=frozen('math/answer/classroom.tex').decode()
    def fetch(s,tag):
        start=s.index(tag)+len(tag)
        return argument(s,start)
    f29=next(r for r in csv.DictReader(next(root.glob('05*csv')).open()) if r['索引']=='F29')
    assert fetch(source,r'\ClassExercise{F29}')==f29['条件与原题']
    assert '[1,3/2)' in fetch(key,r'\ClassKey{F29}')
    print('F29 冻结题文、正差商与答案区间通过')
    records=next(root.glob('33*csv'))
    assert records.read_bytes()==frozen('math/curriculum/application-r1/'+records.name)
    print('23 条观察记录逐字未变')
