# 教师备课：讲同一个对象时换什么、留下什么

在原有七条思想中，本轮重点用映射、表示、变换与不变性。下列四个角度用于备课，沿用原章节。取三个箭头为例，对象是带有指定输入的对应，定义要求每个合法输入有唯一合法输出。两个输入共用终点是这个例子的性质。选点是构造过程，查表是求值操作，保存全部数对才能保留每个起点和终点的配对。不要让“画图”“有解析式”“会随时间变化”替代定义。

## 结构、过程与尺度

- 看完整点集，可读出限制、未取端点和配对。按箭头走，只需查一个输入。谈共变时要比较两个或多个输入。复用同一规则时要检验能否继续。常函数、离散的三点和分段跳跃分别反驳“必变”“必连线”“必连续”。精确的静态点集可以描述连续变化，纸上的像素不能证明连续。
- 同一式子的展开、因式分解是同类写法内的处理。把一句话“前两个输入给一，第三个给零”写成箭头、表、数对集合或坐标点，是跨写法转换。加上域限制，3.8 的式子也给出这个对象。算法可以查表，也可作两次减法再乘、除以二、用一减。表达式能在第四个输入求值，不代表原函数有此输入。
- 读图从单点到点对、从分段到全域皆可。问“能否相等”先查整域，问“差在哪”可能一个点就够。方法示范见 INVESTIGATION_METHOD_FRAMEWORK_ZH.md。

## 什么时候记录够用

设允许的对象组成集合 S，记录规则 R:S→T。存在解码 L:R(S)→S 且 L∘R 为恒等当且仅当 R 单射。必要性由对相同记录应用 L 得到；充分性由每个实际记录有唯一原对象，逐一指定 L 得到。无须假设 T 的每个元素都出现。

若只关心 P:S→U，存在 Q:R(S)→U 使 P=Q∘R，当且仅当 R(s)=R(t) 必有 P(s)=P(t)。正向代入即得。反向在每个非空纤维任取一个对象的 P 值作 Q 的值，条件保证与选择无关。这里把 R 的到达集合取为实际像。结论只保证可确定，不保证查起来快。

小林小周的配对不同而两轴投影相同。“是否出现高度二”只需查第二组是否含二，故对所有配对都能回答。“是否有点 (3,0)”在同一记录下有两个答案。课堂只问这两句。另把带目标的映射忘掉目标，目的是按本册约定比较函数；如需讨论满射就须恢复目标。更多例见信息矩阵。B 类所说可恢复指所问数学信息，未承诺复原原稿笔序。

## 文献与本册采用方式

书目信息由 DOI 注册元数据核对。以下仅概述研究视角和本册设计选择，不声称复制过原研究或验证过教学效果。

1. Anna Sfard（1991），On the Dual Nature of Mathematical Conceptions: Reflections on Processes and Objects as Different Sides of the Same Coin，Educational Studies in Mathematics 22，1–36。[DOI](https://doi.org/10.1007/BF00302715)。过程与对象的双重观点启发教师先走箭头再看整体。
2. Raymond Duval（2006），A Cognitive Analysis of Problems of Comprehension in a Learning of Mathematics，Educational Studies in Mathematics 61，103–131。[DOI](https://doi.org/10.1007/s10649-006-0400-z)。把能在式内运算与能否跨表示解释分开观察。
3. Raymond Duval（2017），Understanding the Mathematical Way of Thinking – The Registers of Semiotic Representations，Springer。[DOI](https://doi.org/10.1007/978-3-319-56910-9)。本册让学生说明表转图时哪些信息需要重建。
4. Shlomo Vinner 与 Tommy Dreyfus（1989），Images and Definitions for the Concept of Function，Journal for Research in Mathematics Education 20(4)。[DOI](https://doi.org/10.2307/749441)。用离散点和跳跃检验学生是否以熟悉的曲线形象代替定义。
5. Jill H. Larkin 与 Herbert A. Simon（1987），Why a Diagram is (Sometimes) Worth Ten Thousand Words，Cognitive Science 11，65–100。[DOI](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x)。区分信息等价与推理代价。比较找同高点和查一个精确值时各要读几处，不预设图总占优。
6. F. William Lawvere 与 Stephen H. Schanuel（2009），Conceptual Mathematics，第 2 版，Cambridge University Press。[DOI](https://doi.org/10.1017/CBO9780511804199)。只借用对象、箭头和可接续性的阅读视角，不把范畴术语列为学生先修。

“先问目标能否促成主动换法”是待测假设。比较不同题上的第一笔、无帮助时的理由与提示后的修正，记录熟悉度和书写空间，不能由一次正确推断稳定迁移。
