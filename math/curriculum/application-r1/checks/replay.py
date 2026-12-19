"""从冻结父树生成完整补丁，在独立索引回放。只在已提交的独立工作树运行。"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("请开启断言")
base="694b944b0bbe8ffff1fcd4671dc041ff9336bfee"
up="027e37b3ae8e0734440733084d5b8df77f5e11c9"
branch="task/classroom-application-audit-r1-f1"
project=Path(__file__).resolve().parents[1]
repo=project.parents[2]
out=Path(sys.argv[1]).resolve()
assert out!=repo and repo not in out.parents
out.mkdir(exist_ok=True,parents=True)


def git(*args,env=None):
    return subprocess.check_output(["git","-c","core.quotepath=false",*args],cwd=repo,env=env)


def rev(name):
    return git("rev-parse",name).decode().strip()


assert git("branch","--show-current").decode().strip()==branch
assert not git("status","--porcelain=v1","--untracked-files=all")
assert rev("HEAD^")==base and rev(base+"^")==up
assert rev(base+"^{tree}")=="d2d95c0dfbbb54b1f99bab0de94a396c7f888596"
assert rev(up+"^{tree}")=="d33e4fb2a8f660d42e170b1c5248e7ea76eb8b91"
git("merge-base","--is-ancestor",up,base)
ident=git("show","-s","--format=作者 %an <%ae>%n提交者 %cn <%ce>%n时间 %cI%n提交 %H%n父提交 %P%n候选树 %T","HEAD").decode()
receipt=f"分支 {branch}\n冻结父树 {rev(base+'^{tree}')}\n来源跟踪引用 {rev('origin/main')}\n"+ident
(out/'Git身份.txt').write_text(receipt)
print(receipt)
changes=git("diff","--name-status","--no-renames",base,"HEAD")
lst=changes.decode().splitlines()
assert lst and all(l[0] in "AM" and l[1:].startswith('\tmath/curriculum/application-r1/') and l.endswith(('.py','.typ','.md','.csv')) for l in lst)
git("diff","--check",base,"HEAD")
assert not git("diff","--name-only",base,"HEAD","--",".",":(exclude)math/curriculum/application-r1/**")
(out/'变更清单.tsv').write_bytes(changes)
(out/'工作树.txt').write_bytes(git("worktree","list"))
patch=out/'candidate.patch'
patch.write_bytes(git("diff","--no-ext-diff","--no-textconv","--binary","--full-index","--no-renames",base,"HEAD","--"))
with tempfile.TemporaryDirectory() as temp:
    ev=dict(os.environ,GIT_INDEX_FILE=str(Path(temp)/"index"))
    git("read-tree",base,env=ev)
    assert git("write-tree",env=ev).decode().strip()==rev(base+"^{tree}")
    git("apply","--cached","--check",str(patch),env=ev)
    git("apply","--cached",str(patch),env=ev)
    tree=git("write-tree",env=ev).decode().strip()
    assert tree==rev('HEAD^{tree}')
    print("独立临时索引从父树读入，检查补丁、缓存应用并写树，相等",tree)
assert not git("status","--porcelain=v1","--untracked-files=all")
print("变更文件",len(lst),"保护目录差异 0，未跟踪及未提交差异 0")
