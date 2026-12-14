# 函数入口第一批使用与复核

## 教师取页

保留 3.1 至 3.11 的板块号便于查旧题，授课顺序由 I1 至 I4 决定。九步在四节内完成。主讲稿和独立页的讲评在 lesson/function-unit-one.tex，正式题按编号回查 answer/classroom.tex。

|节|合订页与步骤|撤提示后的观察|
|---|---|---|
|I1|第 4 页左栏。辨有序数对，列候选积|能否列全并检查交换后的两项|
|I2|第 4 页右栏至第 6 页左栏。选关系，查映射，限定实函数|先查越界还是先数箭头，能否区分缺配、多配、多对一|
|I3|第 6 页右栏至第 7 页。互译四种表示，比较完整函数|能否说明第一种做法的理由，是否保留原定义域|
|I4|第 8 页。先按条件选段，再做两次查表|能否独立判断端点、顺序和接续失败|

第一张只先板书诊断。甲乙丙先遮判断语。分段先收端点判断再揭例题。若用试点，按已有发放单收 C01 再发 C02，最后看新查表例。未用试点时按纸面替代流程。3.10 的三个题只计一次。入门第 5 页与表示选印第 1 页相同。后一本第 2 至 3 页属于后续单调性。合订第 9 至 10 页留作后续回访，III1 用 F16、F20，IV2 用 F17 至 F19。题源中的 GivenLine 在每道题内展开。

学生只拿当前选页。四张节末题 X01 至 X04 单列，依 UNIT1_EXIT.csv 取教师专用目录下的封存单面，教师保管四页母本和讲评，不把整册给学生。每张 A4 原大灰度单面，背面空白。按 UNIT1_RECORD.csv 逐人留痕，既往接触不清、已见或有帮助的原答均不记独立。后续若公开含题或讲评的源码，先复核接触史。不得把相同任务换排后当成新证据。

## 复现

使用试点 README 所列环境。以下命令从本仓库 math 目录运行，另需解压的 F1.1 审阅包。新目录位于仓库外。保留原 print_f1.py 的严格 41 页检查，只在冻结父树执行。新稿用独立对照检查，不覆盖原基准。不要使用 Python 优化模式。

    d=$(mktemp -d)
    p="$HOME/Documents/CLASSROOM_ARCH_R1_F1_1_REVIEW"
    git worktree add --detach "$d/old" 8f299330b93db224e529f4240d8ff78f5a87d27a
    (cd "$d/old/math" && bash curriculum/build_f1.sh "$d/base" && python3 -B curriculum/print_f1.py "$d/base" "$p")
    bash curriculum/build_function.sh "$d/current"
    python3 -B curriculum/check.py
    python3 -B curriculum/math_f1.py
    python3 -B curriculum/math_function.py
    python3 -B "$p/复核脚本/guard.py" "$p"
    python3 -B curriculum/print_f1.py "$d/current"
    python3 -B curriculum/check_function.py "$d/current" "$d/base" "$p"

课堂选印从 math/guide 编译，使用 latexmk -xelatex -outdir=classroom，依次指定 classroom/function-intro.tex、classroom/function-reading-monotonicity.tex、classroom/unit-one-exit.tex 或 ../lesson/function-unit-one.tex。最后两项只供教师操作。早期稿试印和学生实测均需另行记录。

## 表示与调查的增量使用

原有四节与练习次序不变。I1 板书两行，收下投影判断才发纸。I2 比较箭头、点集和变化。I3 先按教师第 4 页呈现作品题（朗读、常显原文或两者并用），清板、白纸，收答后才追问丢失的信息和发纸。I4 只给表和第一问，收答后口述共同起点问题，另收理由，再发第 8 页。教师第 3 页给两条路径和草稿核对，第 4 页供判读。I3 只板书当段，不露 I4。全部首答含边界和换序两问收齐后，才可用整张 representation-notes.tex 复习，一次任选一两段。只发当前任务，草稿不与独立检测同场出现。

- REPRESENTATION_MAP_ZH.md 指向原章节，后续插入点均为建议。
- INVESTIGATION_METHOD_FRAMEWORK_ZH.md 供备课选问。REPRESENTATION_COGNITIVE_DESIGN_ZH.md 给出教师数学说明和文献依据。
- REPRESENTATION_INFORMATION_LOSS_MATRIX.csv 对照目标和损失，REPRESENTATION_EXERCISE_COVERAGE.csv 供教师对照题号和课堂证据。延迟复测归原 RELEASE.csv 管理。
- SYMMETRY_DISCOVERY_EXTENSION_ZH.md 只供下一批备课评议，未新增必修任务。

本轮可直接用已核验的函数入口父包复现。设 p 为 F1.1 解压目录，q 为 CLASSROOM_FUNCTION_R1_REVIEW 解压目录，d 为仓库外尚不存在的输出目录。从 math 运行下列命令。第一份检验保留历史迁移约束，第二份直接对比 e7e8f3e 的成品与索引。保留父包内的基线目录。另设 r 为 REPRESENTATION-R1 冻结包解压目录。

    bash curriculum/build_function.sh "$d"
    python3 -B curriculum/check.py
    python3 -B curriculum/math_function.py
    python3 -B curriculum/math_f1.py
    python3 -B "$p/复核脚本/guard.py" "$p"
    python3 -B curriculum/print_f1.py "$d"
    python3 -B curriculum/check_function.py "$d" "$q/基线" "$p"
    python3 -B curriculum/check_representation.py "$d" "$q" "$r"
