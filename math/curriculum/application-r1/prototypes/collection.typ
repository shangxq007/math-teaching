#set page(paper: "a4", margin:(x:20mm,y:21mm),
 footer: context [#line(length:100%,stroke:0.5pt)
 #text(size:10pt)[函数应用　/　教师补充例集 #h(1fr) #counter(page).display("1 / 1",both:true)]])
#set text(font: ("Libertinus Serif","Noto Sans CJK SC","New Computer Modern Math"),lang:"zh",size:12pt)
#set par(leading:0.9em,spacing:1.25em)
#for (i, part) in (read("../25_EXTENDED_APPLICATION_EXAMPLES_ZH.md").trim().split("---") + (read("../26_MASTER_PROBLEM_VARIATIONS_ZH.md"),)).enumerate() {
  if i>0 {pagebreak()}
  text(size:10pt,weight:700)[教师研读　 /　#(i+1)]
  for s in part.trim().split("\n") {
    if s.starts-with("# ") {
      block(above:3mm,below:4mm,text(size:19pt,weight:700,s.slice(2)))
      line(length:100%,stroke:1pt)
    } else if s.starts-with("## ") {
      block(above:6mm,below:3mm,text(size:14pt,weight:700,s.slice(3)))
    } else if s.trim()!="" {
      par({for (j,frag) in s.split(regex("3\\^(\\(4−x\\)|x|t)")).enumerate() {if j>0 {let raw=s.matches(regex("3\\^(\\(4−x\\)|x|t)")).at(j - 1).text; if raw=="3^x" {$3^x$} else if raw=="3^t" {$3^t$} else {$3^(4-x)$}}; frag}})
    }
  }
}
