#import "page.typ": *
#sheet("符号 · 01","教师讲解","从配对读到输入的移动",[
#sub[先让学生查三个值，再给图]
只给 $G_f={(1,2),(2,5),(3,4),(4,7)}$。对应学习页 02 的 $p$。$2=1+1=sqrt(4)$，三次均查第二对，输出均为 5。问是否可以连线。没有其他配对，不能自行补值。
#sub[让同一个旧输入出现在新规则中]
设 $F(x)=f(x+1)$。旧点 $(u,v)$ 满足 $v=f(u)$，新横坐标必须满足 $x+1=u$，即 $x=u-1$。因此每个点向左一格，纵坐标不变。
$ G_F={(0,2),(1,5),(2,4),(3,7)}. $
#align(center)[
#grid(columns:(1fr,1fr),gutter:6mm,[
*完整表*
#v(3mm)
#table(columns:5,stroke:0.55pt,align:center,
[$x$],[0],[1],[2],[3],
[$u=x+1$],[1],[2],[3],[4],
[$F(x)=f(u)$],[2],[5],[4],[7])
],[
*映射图*
$ x quad &u quad &&v \
0 arrow.r &1 arrow.r &&2 \
1 arrow.r &2 arrow.r &&5 \
2 arrow.r &3 arrow.r &&4 \
3 arrow.r &4 arrow.r &&7 $
])]
#let plot(name,delta) = block(width:66mm,height:66mm)[
 #place(dx:9mm,dy:56mm,line(length:48mm))
 #place(dx:13mm,dy:59mm,line(angle:-90deg,length:55mm))
 #place(dx:58mm,dy:54mm)[$x$]
 #place(dx:7mm,dy:0mm)[$y$]
 #place(dx:6mm,dy:57mm)[$O$]
 #place(dx:34mm,dy:0mm)[$#name$]
 #for i in range(1,5) {
   place(dx:13mm+i*9mm,dy:55mm,line(angle:90deg,length:1mm))
   place(dx:12mm+i*9mm,dy:58mm,text(size:10pt,str(i)))
 }
 #for i in range(1,8) {
   place(dx:13mm,dy:56mm-i*6.5mm,line(length:1mm))
   place(dx:8mm,dy:54.5mm-i*6.5mm,text(size:9pt,str(i)))
 }
 #for (i,j) in (2,5,4,7).enumerate() {
   place(dx:12.15mm+(i+delta)*9mm,dy:55.15mm-j*6.5mm,circle(radius:0.85mm,fill:black))
 }
]
#align(center)[#grid(columns:2,gutter:7mm,plot($f$,1),plot($F$,0))]
问从右图怎样回到左图。再换 F16 的连续折线，检查学生能否解释哪些点来自题设。F17–19 再讨论重合、断点和只访问一个值。])
#pagebreak()
#sheet("符号 · 02","教师讲解","什么时候撤掉帮助？",[
#sub[示范一、二　先听学生读式]
基础只发前两页，每张只讲一个示范，随即停笔让学生试诊题。先给 2，再给负数。若只改了平方里的字母，遮住右边，请学生说第二处是同一个数还是另选一个数。方框完成后撤掉。

遇到把输入变化搬到输出端的写法，先让学生自选简单输入。若选 0 得到巧合，追问一次相同能否代表所有输入。再回看 F20，恒等函数确实允许先加或后加，不能一律判错。
#sub[示范三　箭头中间的数]
引入复合后再做简 1。现在研究的是哪一个函数？哪个量可以在规定范围内自由取值？这一层函数实际接收了什么？它对收到的输入做了什么？按错处选问，不要求抄四问。让学生先口述 $3 arrow.r 7 arrow.r 49$，再撤去中间的 7。
#sub[示范四　让学生自己选新的字母]
提高课再发后两页。诊 8 分清固定参数与固定输入。给 $x+1$ 起名后，先确认它能否取到 0。若学生没有检查 $x$ 的范围，保留式子只改成 $x>=0$。再区分给一个函数求值和从很多值反推规则。简 4 中变化的是“对每个”后面的量。
#sub[母题和两张单发纸]
母题甲至丁分次露出。乙若只给一个式子，追问负支；丙若认为两路必有冲突，比较正负 2；丁复用了 PT21 的情境，勿作为陌生题。只问一个值与问整个函数分开计。

单发纸甲乙分时收答，尽可能安排在同构示范之前或另期。先收纸再讨论。若学生已看过教师页或近似解，记录为练习。允许列表找冲突、用代数恢复、直接造函数。完整条件见随附核验。])
