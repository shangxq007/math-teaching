# Manim 动画

教学用 Manim CE 动画工程。每个单元一个子目录，内含分场景脚本与渲染产物。

本地已汇编的成品为 `media/high-viewpoint-manim.zip`，包括 41 段动画及索引。单独的场景发布路径仍按各脚本的渲染目录取用。
教师课堂大纲见 [高观点课堂素材](../hv-guide/classroom/README.md)。

## 三角函数入门

[从弦表到正弦曲线](euler-rotation/scene0_chord_to_sine.py) 是带屏幕提示的无声短片，
供学生双栏学案 3.20–3.23 或教师讲授单位圆与周期性时选播。可在第一圈画完时暂停，问圆上的点回到哪里、图象上的点走到了哪里，再播放第二圈。
片尾用同一个圆上动点同步画两条曲线，把纵坐标作为正弦的函数值、把横坐标作为余弦的函数值。
历史背景参考 [MacTutor《三角函数》](https://mathshistory.st-andrews.ac.uk/HistTopics/Trigonometric_functions/)。
片中弦表是单位圆上的教学示意，非原始史表；同步描图是现代数学解释，不用复数。

```bash
cd math/manim/euler-rotation
manim -qh scene0_chord_to_sine.py ChordTableToSineCurve
```

## 环境与渲染

使用 Manim CE 0.22.1，并让同一套 TeX Live 的 `latex` 和 `dvisvgm` 优先进入 PATH。
可用既有的虚拟环境，也可在用户目录用 conda-forge 安装。下面是复合函数的直接渲染示例。

```bash
cd math/manim/function-evolution
export PATH=/path/to/texlive/bin/x86_64-linux:$PATH
manim -ql scene3_composition.py CompositionChain CompositionGraphEffects
manim -qh scene3_composition.py CompositionChain CompositionGraphEffects
```

点坐标换元和主被动对偶是两段可分别使用的动画。在 `math/manim/function-transform` 下按场景名渲染。

~~~bash
manim -qh active_passive_duality.py TranslationByCoordinates
manim -qh active_passive_duality.py ActiveVsPassiveDuality
~~~

TeX Live 缺少动画组件时，可在对应安装中用 `tlmgr install dvisvgm standalone preview`。
旧机器若还在用发行版的 `dvisvgm`，通过 `command -v latex dvisvgm` 确认二者不会混用。
配置过 `manim-run.sh` 的机器仍可沿用本机包装脚本。公式叠印时，检查生成的 SVG 是否误成零宽高。

## 编码约定

- 中文用已安装的 CJK 字体，例如 `Text(..., font="Noto Sans CJK SC")`。旧脚本可能指定本机等宽版本，字距和字号以实际抽帧为准。
- 数学一律 `MathTex`，且用**原始字符串** `MathTex(r"\frac{1}{2}")`。
- 每幕结束 `self.wait()`；换幕用 `ReplacementTransform` 更新标题，及时 `FadeOut` 上一幕的临时对象。
- 坐标系尺寸别顶满画幅：16:9 画幅高 8 个单位，坐标轴超过 ~6.6 就会和顶部标题打架。

## 目录

```
real-line-genesis/    第 1 章前置「舞台的诞生」：散装集合→有序代数→有理筛子→实数连续统，显微镜下零点丢失与现身
function-evolution/   第 1 章 先从集合搭出候选点再筛出函数、指对数互逆、复合函数的中间值与图象效应
logic-weapons/        第 0 章 逻辑演算与证明武器库（反证法集合图、数学归纳法多米诺）
euler-rotation/       第 2 章 三角与复平面旋转（弦表和正弦、余弦描图入门、两角和旋转投影、乘 i 诱导公式、i 与欧拉公式诞生）
vector-space/          第 3 章 平面向量与空间向量（基底分解、数量积投影、法向量与二面角）+ 换基底与相似互换律 A'=P⁻¹AP + 向量镜面反射 a'=2proj-a
affine-conics/         第 4 章 立体几何与圆锥曲线（圆仿射压缩为椭圆、Dandelin 圆锥截面）
affine-rotation/       跨章方法论：坐标轴旋转 45° 消灭交叉项 xy（xy=1→标准等轴双曲线）+ 复特征值螺旋不动点
function-transform/    第 1 章 点坐标换元解释水平平移，留竖直平移设问；主被动对偶；双镜像反射与周期；45° 镜面反射；平方和倒数变换
sequence-dynamics/     第 5 章 数列与离散动态系统（蛛网图与特征值、不动点稳定性、特征向量收敛）
local-linearization/   第 6 章 导数与局部线性化引擎（半圆射影定理证基本不等式、切线放缩）
probability-ls/          第 7 章 计数原理、概率测度与统计线性逼近（最小二乘残差平方和、条件概率缩放）
homogenization/        第 8 章 齐次化：把二元问题压成一元比例（t=y/x 代换降维、次数扫描雷达与「1 的代换」配比）
fixed-point/           第 9 章 不动点：迭代、方程与几何变换的交汇（蛛网法收拢 x*=2、共轭化 b_n=a_n-x* 化为等比）
```

## 验证

不要只跑 `--version`。改完脚本先 `-ql` 渲一遍，再抽帧确认中文与公式没乱码、没溢出，
最后才 `-qh`。
