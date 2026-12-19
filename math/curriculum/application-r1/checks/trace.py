"""从独立工作树核对基线、源路径与选题。输出到外部文件。"""
from pathlib import Path
import subprocess as sp
import csv
import hashlib
import re
import sys
from collections import Counter

if not __debug__:
    raise RuntimeError("请启用断言")
root = Path(__file__).resolve().parents[1]
repo = root.parents[2]
base = '027e37b3ae8e0734440733084d5b8df77f5e11c9'
folders = "guide lesson handout answer formula bank exam curriculum hv-guide hv-bank training".split()


def git(*args):
    return sp.check_output(["git", "-c", "core.quotepath=false", *args], cwd=repo).decode().strip()


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8-sig")))


paths = git('ls-tree','-r','--name-only',base,'--',*['math/'+k for k in folders]).splitlines()
assert git('rev-parse',base+'^{tree}')=='d33e4fb2a8f660d42e170b1c5248e7ea76eb8b91'
assert not git('diff','--name-only',base,'--','.',':(exclude)math/curriculum/application-r1/**')
matrix = read(next(root.glob("05_*.csv")))
c = Counter(r["题源"] for r in matrix)
assert set(c)<=set(paths)
for r in matrix:
    line = (repo/r["题源"]).read_text().splitlines()[int(r["起行"])-1]
    i = r['索引']
    if re.fullmatch(r'(?:[SQFX]|P[CT])\d\d|D[123][AB]',i):
        assert re.search(r'\\(?:ClassExercise|ExitSheet|Problem)\{'+i+r'\}',line),i
        path,n = r["解源"].split('（')[0].split(':')
        assert '{'+i+'}' in (repo/path).read_text().splitlines()[int(n)-1],i
    if i.startswith('课例') or i.startswith('先例'):
        assert 'ClassExample' in line
    if i.startswith(('库','高')) and 'L' in i:
        assert 'begin{problem}' in line
    if i.startswith('试例'):
        assert '例 '+i[-1] in line
assert len(paths)==157
ids={r['索引'] for r in matrix}
for f,key,n in [('EXERCISE_CROSSWALK','题号',134),('TRAINING_COVERAGE','题型',25),('UNIT1_EXIT','编号',4)]:
    src=read(root.parent/(f+'.csv'))
    assert len(src)==n and all(r[key] in ids for r in src)
release=read(root.parent/'RELEASE.csv')
assert len({r["单页"] for r in release if r["对象"]=="教师封存"})==7
assert sum(int(r['建议数']) for r in read(root.parent/'TRAINING_COVERAGE.csv'))==412
out=Path(sys.argv[1]).resolve()
assert repo not in out.parents
with out.open('w') as o:
    w=csv.writer(o,lineterminator='\n')
    w.writerow(['基线路径','行数','专题词命中行','05条目数','文件SHA256'])
    for path in paths:
        raw=(repo/path).read_bytes()
        lines=raw.decode().splitlines()
        hits=sum(bool(re.search('比较|单调|函数|周期|递推|轨道|投影|奇偶|对称|差分|存在|唯一|选法|独立|迁移|复合|先修|封存',s)) for s in lines)
        w.writerow([path,len(lines),hits,c[path],hashlib.sha256(raw).hexdigest()])
print("基线文件",len(paths),"覆盖行",len(matrix),"直接源文件",len(c))
print("题源和解源编号核实 138，题型 25，规划 412，试点封存 7；工作树既有跟踪路径差异 0")
print(Counter(r["覆盖"] for r in matrix))
