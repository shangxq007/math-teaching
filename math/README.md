# 数学教学文档

## 现行入口

| 目录 | 用途 |
| --- | --- |
| [guide/](guide/README.md) | 学生双栏课堂学案，包含集合、一元二次和函数（含三角函数），可按页印发。 |
| [lesson/](lesson/README.md) | 教师教案，含示范顺序、错因回补、复测和板书。章节可按学情拆课。 |
| [handout/](handout/README.md) | 课后自学、缺课回补。有完整解释、例题和自检。成篇选读在 [reading/](handout/reading/README.md)。 |
| [answer/](answer/README.md) | 双栏学案、整册检测与讲义自检的配套解析。和题面分开使用。 |
| [formula/](formula/README.md) | 公式汇总与专题速查。速查保留会改变答案的条件，必要时配短例，不画整套流程图。 |
| [bank/](bank/README.md) | 普通题库。按错因选题、补练、出未见复测题，不整册发给学生。 |
| [exam/](exam/README.md) | 仓库试卷及命题细目表，独立于实际学校考试的原卷和学生答卷。 |
| [hv-guide/](hv-guide/README.md) | 高观点单册教师稿。保留理论动机、严谨推导、反例和教师可直接取用的课堂素材。 |
| [hv-bank/](hv-bank/README.md) | 高观点配套题库，章号自成体系，与普通题库不混排。 |
| [manim/](manim/README.md) | 动画源文件和渲染说明。按需要投放；教师用课件大纲在 [hv-guide/classroom/](hv-guide/classroom/README.md)。 |
| [common/](common/README.md)、[figures/](figures/README.md) | 多册共享的样式、宏、封面和插图。六幅课程插图的 TikZ 源文件在 `figures/src/`NaN`formula/chapters/quadratic.tex` 维护，导学案第 2 章前直接引用。

## 高观点章次

| 章 | 内容 |
| --- | --- |
| 0 | 集合、逻辑与证明 |
| 1 | 函数、实数舞台、数对及图象变换 |
| 2 | 三角、解三角形与复平面旋转 |
| 3 | 平面向量与空间向量 |
| 4 | 立体几何与圆锥曲线 |
| 5 | 数列与离散动力系统 |
| 6 | 导数与局部线性化 |
| 7 | 计数、概率与统计 |
| 8 | 齐次化与比例 |
| 9 | 不动点、迭代与几何变换 |

教师稿和配套题库均保留第 0–9 章。四视角互译和全书脉络图已在教师稿第 0 章，旧图谱不再维护第二份。
正文归属、选讲材料与编译入口见 [高观点架构](hv-guide/ARCHITECTURE.md)。

## 编译和共享文件

在对应目录运行 `latexmk -xelatex main.tex`。试卷细目表另用 `latexmk -xelatex blueprint.tex`。
《集合之美》在 `handout/` 下运行 `latexmk -xelatex -jobname=reading-01 reading/01.tex`，引文由 Biber 处理。
共用插图由 `sh math/tools/build-figures.sh`（从仓库根目录运行）重建，不从归档读图。
LaTeX 使用 TeX Live、XeLaTeX 与相应 ElegantLaTeX 模板；Manim 需让同一套 TeX Live 的 `latex` 和 `dvisvgm` 进入 PATH。

旧笔记、理论概要、错题本、反思、图谱、专题、建模、拓展册、课件和打样的完整源码在
[归档索引](../archive/math/README.md)。现行入口不依赖这些目录。
