# 数学导学案·高观点系列（教师备课稿）

本册只面向教师，独立编排第 0–9 章和附录 A–C。理论按概念依赖展开，浅显例题、分步追问、课堂投放图和讲评保留在同一本稿中，可直接取用。附录 C「备课札记」收录暂不进课堂的想法，与可投放素材分开。

## 编译

在 `math/hv-guide/` 运行：

```bash
latexmk -xelatex main.tex
```

唯一成品是 `math/hv-guide/main.pdf`。本册不再另编学生稿或按难度导出副本。配套高观点题库在 `../hv-bank/`，
课件大纲在 [classroom/](classroom/README.md)；常规讲义与教案仍分别维护。

## 修改入口

- `main.tex` 装配封面、目录、各章与附录，也是唯一编译入口。
- `chapters/*.tex` 维护理论、例题与课堂取用材料；`drill_master_chNN.tex` 是各章的递进母题与讲评。
- `chapters/appC_teaching_notes.tex` 维护仅供教师阅读的备课札记。
- `teacher_layout.tex` 定义本册解析框、答案高亮、题目编号和课堂提示。通用宏包和命令继续从 `../common/` 加载。

教师取用素材时可先选题面、投放底图和提示，解答用于讲评。第 1 章先用有理数与实数对照说明舞台为何重要，再讲数对、点、关系和映射。九点活动和独立检测可单独取用。具体写作及编译规范见 `ARCHITECTURE.md`。
