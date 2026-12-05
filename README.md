# Teaching

高中数学教学与备课资料库。日常上课用可书写的导学案，课后按需要发学生讲义，独立作答后再看解析。
高观点系列单独保留为教师备课和教研材料，不是普通学生的必读教材。

- [数学现行目录与入口](math/README.md)
- [历史资料归档及迁移索引](archive/math/README.md)

各 LaTeX 工程在其目录运行 `latexmk -xelatex main.tex`。试卷细目表另编译 `math/exam/blueprint.tex`。
其他入口和共享插图的构建方法见数学目录说明。Manim 场景、渲染方法及配套课件位置见其 [README](math/manim/README.md)。

LaTeX 中间文件、正式 PDF 及 Manim 渲染产物默认不入库。被正文引用的矢量插图及其源文件保留在 `math/figures/`。
