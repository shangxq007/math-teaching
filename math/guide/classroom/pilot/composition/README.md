# 复合函数试点 F1

五个 PILOT 入口只生成教师审阅母本。学生只拿当次单页，禁止发送整本、源码、题目对照表、清单或审阅包。各页沿用母本页码与中性编号，分发时无需重排。

## 从仓库根目录复现

使用 TeX Live 2026、Fandol、DejaVu Sans Mono、newtx、Biber、latexmk，以及 Python 3.13、PyMuPDF 2.2 和 SymPy 1.14。下列 41 页原样回归只在冻结 F1.1 工作树运行，先解压冻结的 R1 审阅包。正式迁移后改按 [第一批说明](../../../../curriculum/FUNCTION_R1.md) 分开核验。构建目录须为仓库外的新路径。

    python3 -B math/curriculum/check.py
    bash math/curriculum/build_f1.sh /tmp/课堂试点复核
    python3 -B math/curriculum/print_f1.py /tmp/课堂试点复核 "$HOME/Documents/CLASSROOM_ARCH_R1_REVIEW"
    python3 -B math/curriculum/math_f1.py

构建脚本把所需源文件复制到新临时目录，保留诊断日志。正式稿与五个入口分别按原相对目录编译。单册调试时，从 math/guide 执行以下命令，将文件名换成对应入口。

    latexmk -xelatex -outdir=classroom/pilot/composition classroom/pilot/composition/PILOT_02_CLASSROOM.tex

## 印前检查

只维护 math/curriculum/RELEASE.csv 一份发放清单。先修列为该页开始作答时必须掌握的内容，允许本节先教后练。页面按次序发放，页号仅用于定位。生成的单面发放单列出当前可取文件。单页从母本按清单直接抽取，逐像素复核，不另写题面。试点的讲解页与训练页有留白，教师记录表为 L03。

独测与复测另存“教师封存”。发前逐人登记接触史，待核不能直接计分。复测前不得讲解 B 的关键结构。曾见过题面、答案或透露做法的近似解时改作普通练习，换未见题再评。解析只供教师讲评，不能把含后续答案的合页给学生。纸质试印和学生试用需另行安排。
