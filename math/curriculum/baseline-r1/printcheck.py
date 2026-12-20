"""以复核后的题组、发放条件和坐标为参照，检查最终印件。"""
import re

POINTS = {'B08':{(-1,3),(2,1),(3,2)}, 'B09':{(-1,3),(2,1),(3,2)},
          'C11':{(-2,2),(1,3),(2,-1)}}
CONTROL = set('A07 A08 B06 B07 B09 B11 B16 B17 B18 B19 B20 B21 B25 B26'.split())

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def manifest(rows):
    header,*release=rows
    require(header=='唯一编号 相对文件 对象 题号 发放条件 版本 发放次序 完整题号'.split(),'发放表头')
    entry=['A01 A02 A03','A04 A05 A06','A07 A08 A09']
    modules=sorted([f'B{j:02}' for j in range(1,27)],key=lambda i:(i in CONTROL,i))
    delayed=['C01 C02 C03','C04 C05 C06','C07 C08 C09 C10','C11 C12 C13']
    staff=['完整解析','施测手册','回补路线','个人观察','班级汇总']
    order=entry+modules+delayed+staff
    require(len(release)==len(order),'发放总数')
    for row,expected in zip(release,order):
        require(len(row)==8,'发放列数')
        code,path,who,group,rule,version,sequence,ids=row
        page=expected.split()[0]
        student=page not in staff
        require(code=='CBR1-'+page and version=='CBR1/F1','发放次序或版本 '+page)
        require(who==('学生' if student else '教师'),'发放对象 '+page)
        folder={'A':'入口','B':'选发','C':'另日封存'}.get(page[0],'教师')
        require(path==f'{folder}/{page}.pdf','发放路径 '+page)
        require(group==(expected if student else '') and
                ids==' '.join(f'CBR1/F1/{page}/{i}' for i in group.split()),'发放题组 '+page)
        if page in staff:
            step='禁止发给学生'
            gate='仅教师'
        else:
            if page[0]=='A':
                step=f'入口第{entry.index(expected)+1}面'
                gate='先核接触，按页收齐再发'
            elif page[0]=='B':
                step='第二批对照，批内升序' if page in CONTROL else '第一批目标，批内升序'
                gate='先核接触，按需单发，逐页收齐，先收齐本次全部目标再发对照'
            else:
                step='另日按需单发'
                gate='最后相关回补或披露后至少隔三整日，逐页核接触，收齐再发，遮住其余题'
            gate+='；'+' '.join(i+('仅练习' if i in CONTROL else '待核') for i in group.split())
        require(sequence==step,'发放次序 '+page)
        require(rule==gate,'发放条件不符 '+page+' 应为 '+gate)
    return [r[:5] for r in release]

def plot(page,pgm):
    # 直接读取本次按 110 dpi 渲染的灰度像素。先定位两条长黑轴，再找实心点。
    with pgm.open('rb') as stream:
        require(stream.readline().strip()==b'P5','灰度格式')
        w,h=map(int,stream.readline().split())
        require(stream.readline().strip()==b'255','灰度范围')
        pixels=stream.read()
    require(len(pixels)==w*h,'灰度数据不全')
    def axis(lines,minimum):
        dark=re.compile(rb'[\x00-\x60]{%d,}' % minimum)
        positions=[k for k,line in lines if dark.search(line)]
        require(positions and max(positions)-min(positions)<=3,page+' 图轴模糊或缺失')
        return sum(positions)/len(positions)
    x0=axis(((x,pixels[x::w]) for x in range(w)),180)
    y0=axis(((y,pixels[y*w:(y+1)*w]) for y in range(200,650)),250)
    # 图宽 78 mm，横向跨度九格。抽查无文字处的灰色网格与坐标轴比例。
    unit=78*110/25.4/9
    def ink(x,y):
        return pixels[round(y)*w+round(x)]
    for k in (-2,-1,1,2,3):
        for a,c in ((k,.5),(.5,k)):
            require(min(ink(x0+a*unit+u,y0-c*unit+v)
                        for u in range(-1,2) for v in range(-1,2))<245,page+' 网格不符')
    # 黑色核心须覆盖直径约 8 像素的圆，去掉细网格、轴、刻度数字。
    core=[(u,v) for v in range(-4,5) for u in range(-4,5) if u*u+v*v<=16]
    centres=set()
    for y in range(round(y0-3.8*unit),round(y0+2.3*unit)):
        for x in range(round(x0-3.2*unit),round(x0+4.3*unit)):
            if pixels[y*w+x]<80 and all(pixels[(y+v)*w+x+u]<100 for u,v in core):
                centres.add((x,y))
    points=set()
    while centres:
        blob={centres.pop()}
        border=list(blob)
        while border:
            x,y=border.pop()
            for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if q in centres:
                    centres.remove(q)
                    blob.add(q)
                    border.append(q)
        x,y=(sum(axis)/len(blob) for axis in zip(*blob))
        point=(round((x-x0)/unit),round((y0-y)/unit))
        require(abs(x-x0-point[0]*unit)<2 and abs(y-y0+point[1]*unit)<2
                and point not in points,page+' 图上坐标偏移或重复')
        points.add(point)
    require(points==POINTS[page],f'{page} 图上坐标 {sorted(points)} 与审定坐标 {sorted(POINTS[page])} 不符')
    print(page,'图上坐标通过',sorted(points))

def writing_space(pdf,pgm,group,minima):
    """由印件的题号基线分区，量取题干或附图表末笔以下的连续空白。"""
    import subprocess
    from xml.etree import ElementTree
    words=ElementTree.fromstring(subprocess.check_output(['pdftotext','-bbox',pdf,'-']))
    top=[float(w.get('yMin')) for w in words.iterfind('.//{*}word')
         if w.text in group and 120<float(w.get('yMin'))<780]
    require(len(top)==len(group) and top==sorted(top),'印件题号位置 '+pdf.stem)
    with pgm.open('rb') as f:
        f.readline()
        width,_=map(int,f.readline().split())
        f.readline()
        raster=f.read()
    for i,a,z in zip(group,top,top[1:]+[790]):
        # 按 110 dpi 从下一题上方约 2 mm 向上量到最后一行有墨迹的像素。
        end=int(z*110/72)-9
        last=next(y for y in range(end,int(a*110/72),-1)
                  if min(raster[y*width:(y+1)*width])<235)
        mm=(end-last)*25.4/110
        require(mm>=minima[i],f'{i} 留白不足 {mm:.1f} mm')
        print(i,'数字版连续空白毫米',round(mm,1),'设计下限',minima[i])
