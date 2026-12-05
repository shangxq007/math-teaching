# 速查表章节写法

## 文件命名

`01.tex`、`02.tex`……按主题分页，不按课次。
新增页后在 `../main.tex` 加 `\input{chapters/03}`。

## 骨架

```latex
% 第 N 页：主题
\clearpage
\begin{multicols}{3}

\begin{fastcard}{专题名}
\begin{itemize}[leftmargin=1.2em, topsep=0.2ex, itemsep=0.1ex, parsep=0pt]
\item 结论一
\item 结论二
\end{itemize}
\end{fastcard}

...
\end{multicols}
```

## 取舍原则

- 一栏只答一个查找问题，保留会改变结论的条件，长推导留在学生讲义。
- 需要时加一个短例或小图，优先说明规则在哪个边界会变。不要把步骤画成流程图。
- 专题单页先筛内容，再调整栏数；不靠缩小正文字号硬挤，不要求把空白填满。

## 调整密度

常规汇总页用现行 10pt 和三栏。`quadratic.tex` 单独采用双栏，文件内不分页，便于普通导学案复用。
