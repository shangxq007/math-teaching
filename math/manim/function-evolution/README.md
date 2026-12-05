# 函数的概念与结构演化 · Manim 动画

配套 `../../hv-guide/chapters/01.tex`（高观点教师稿）与 `../../hv-guide/classroom/outline-function.md`（PPT 大纲）。

## 场景

| 文件 | 场景类 | 内容 | 草稿时长 |
| --- | --- | --- | --- |
| `scene1_concept.py` | `FunctionConceptEvolution` | 先从两个有限集合各取一项，记成数对、描成一个点，再画出九个候选点，比较三份关系，回顾互译 | 以实际渲染为准 |
| `scene2_order.py` | `GraphOrderFromChaos` | 从两个区间各取一项，再描点、生成一列、铺满正方形；在同一舞台筛成条带及对角线，抛物线为选讲 | 以实际渲染为准 |
| `scene2_explog.py` | `ExpLogSetSymmetry` | 指数曲线关键点 → 对称轴 \(y=x\) → 点 \((x,y)\) 翻转到 \((y,x)\) → 连成对数曲线 | ~22 s |
| `scene3_composition.py` | `CompositionChain` | 三个角色、两段箭头、同一个中间值。再用平方根阻断和边界输入说明定义域 | ~23 s |
| 同上 | `CompositionGraphEffects` | 先固定输入比较两种顺序，再固定旧点比较纵向上移与横向左移 | ~18 s |

## 渲染

```bash
cd math/manim/function-evolution
manim -qh scene1_concept.py FunctionConceptEvolution
manim -qh scene2_order.py GraphOrderFromChaos
manim -qh scene2_explog.py ExpLogSetSymmetry
manim -qh scene3_composition.py CompositionChain CompositionGraphEffects
```

按上级 README 配置 TeX Live。成品在 `media/videos/<脚本名>/1080p60/`。

## PPT 对应

有限集合动画的第 1–2 幕配合大纲第 1–3 页，第 3 幕复核第 4–5 页。独立检测与有限定义域、区间的对照使用教师稿的图。连续舞台动画对应「逐步加条件」，建议在描出 `(1,3/2)` 后暂停，问固定第一项时第二项能怎样取，必要时播到对角线即止。末尾抛物线只是收窄一个不等式的容许误差，不是把散点连成曲线。指数与对数的互逆动画在对应两族都学完后（大纲第 15 页）使用。

复合函数接在第 11 页后，可停在动画中提示「暂停」的画面。第一段问「负的中间值能进平方根吗」，第二段问「要让平方仍收到 1，新输入是什么」。放完用教师稿的 $p(x)=2x$、$h(x)=x-3$ 做独立迁移，学生答完再给解析。

课堂默认无声，让教师按学生的反应停讲和追问。若用于课后自学，可另配短旁白并保留屏幕文字；旁白只提示学生当前要看哪个值，或解释一个不易从图上看出的变化。不必逐字读公式，也不在设问画面提前念答案。
