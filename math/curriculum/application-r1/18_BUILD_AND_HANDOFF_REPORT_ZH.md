# 构建与本地移交

## 冻结身份

在 shangxq007/math-teaching 执行 git fetch origin 后核对 origin/main，未发现预期整合点之后的提交。父提交 027e37b3ae8e0734440733084d5b8df77f5e11c9，树 d33e4fb2a8f660d42e170b1c5248e7ea76eb8b91。它的直接父提交 60f580dc8eba136c1a21d06a70ecfe2234b3967a，树 4ba8c76c69b23b20ad1863a4abf4ee2b35b709b6。另建独立工作树 /home/user/Documents/classroom-application-audit-r1，分支 task/classroom-application-audit-r1。建立前 10 棵工作树见 git/冻结现场.txt。试教候选 0d4d5dcd1ad6096d5f84ee03fb07933c2f750bf6 及高观点候选 da0df88e78f1cbd9a49642d92649db1caf07ff6a 都未并入冻结树。所有增量在 math/curriculum/application-r1。同批补充到达时尚未提交，统一冻结，未覆盖原候选。

原件在 Downloads，实测摘要如下，原件均未入库。

* 高中抽象函数与数列联动解题手册-v6.pdf　2e69a04ed708b53a38695198d04cb4bc553f4cac5a05f80f98c49bcc32664b1c
* Pasted text.txt　1e6afe6691581ccd073c60248f4fa023758081c87f62c665599cf8fc11d3ec17

## 复核方法

现场 Python 3.13.18、sympy 1.14.0、typst 0.15.2、pymupdf 2.3，系统字体 Noto Sans CJK SC。因未找到 XeLaTeX，用独立 Typst 源，不接原 TeX 主文或共享样式。包根与源码目录均可运行下列命令，使用新建的外部输出目录，不加优化参数。

    out=$(mktemp -d)
    python3 -B checks/verify.py
    python3 -B checks/supplement.py
    python3 -B checks/build.py "$out"
    python3 -B checks/sheets.py "$out"
    python3 -B checks/artifacts.py "$out"

另两条须在提交后的候选源码目录执行，需能读取本地 Git 对象。trace 检查基线现行文件，replay 不动正式索引。

    python3 -B checks/trace.py "$out/files.csv"
    python3 -B checks/replay.py "$out/git"

现场还从 math 运行 curriculum/check.py，在已有整合输出副本上运行 curriculum/check_representation.py。整合回执对应冻结提交，原包 57 份正式、母版和选印 PDF 对照原 SHA256SUMS 通过。使用副本避免历史输出被重写。结合基线跟踪路径零差异和独立构建，原入口、印件与发放次序不变。未在本机重新编译历史 TeX 正册。

## 审阅包

包根保留源目录相对结构，另放 pdf、gray、tests 和 git。git/Git身份.txt 为提交后生成的作者、提交、父树、候选树回执，git/变更清单.tsv 逐项列路径。git/candidate.patch 是从父提交到候选的全索引二进制兼容差异。独立临时索引先核父树，再检查并应用补丁，写树与候选逐字比较，见 git/独立回放.txt。原分支与远端未合并、未推送。

外层在压缩包所在目录运行 sha256sum -c CLASSROOM_APPLICATION_AUDIT_R1_REVIEW.zip.sha256。另解压至空目录，在包根执行 sha256sum -c SHA256SUMS。内清单涵盖除自身外的全部文件。归档、回执、编译件与临时文件只留仓库之外。

基线数学脚本 math_f1.py、math_function.py 亦从 math/curriculum 取用，结果与本轮验证分存。tests/印件汇总.csv 按成品逐页汇总纸张、字体和字形检查。补充 31–33 中的索引核对只在现场进行，未附原始媒体。
