#let sheet(tag, role, title, content) = {
  set page(paper: "a4", margin: (x: 18mm, top: 19mm, bottom: 19mm),
    footer: [#line(length:100%, stroke:0.5pt + luma(115))
    #text(size:9pt,fill:luma(70))[函数 · 课堂试样 #h(1fr) #role　/　#tag]])
  set text(font: ("Libertinus Serif", "Noto Sans CJK SC"), size: 12pt, lang: "zh")
  set par(leading: 0.85em, spacing: 1.15em)
  block(width:100%)[#text(size:10pt,weight:700)[高中数学　/　#role] #h(1fr) #tag
  #v(2mm)
  #text(size:20pt, weight:700)[#title]
  #v(1mm)
  #line(length:100%,stroke:1.3pt)]
  content
}
#let sub(s) = block(above: 6mm, below: 3mm, inset:(left:3mm),stroke:(left:2pt + black))[#text(weight:700,size:13pt)[#s]]
#let area(n) = block(width:100%,height:n,stroke:(bottom:0.4pt + luma(155)))[]
#let solo(tag, content) = sheet(tag, "独立作答", "写出你的判断和理由", [
学习代号 #box(width:36mm,stroke:(bottom:0.5pt))[] #h(1fr) 日期 #box(width:30mm,stroke:(bottom:0.5pt))[]
#v(7mm)
#content
#area(144mm)
])
