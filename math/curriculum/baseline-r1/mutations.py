"""在隔离副本上调用生产入口。参数依次为源码、材料、r1 或 f1。"""
import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

def mutate(folder, case):
    if case.startswith('图'):
        delayed = case == '图C11'
        svg = folder/'排版'/('new.svg' if delayed else 'points.svg')
        x,y = (240,200) if delayed else (120,40)
        old = f'cx="{x}" cy="{y}"'
        new = f'cx="{x}" cy="{y+40}"'
        assert svg.read_text().count(old) == 1
        svg.write_text(svg.read_text().replace(old,new))
        pages = ['B08','B09'] if case=='图双页' else [case[1:]]
        for page in pages:
            pdf = folder/('另日封存' if delayed else '选发')/(page+'.pdf')
            old_pdf = pdf.read_bytes()
            subprocess.run(['typst','compile','--creation-timestamp','1700000000',
                            svg.parent/(page+'.typ'),pdf],check=True)
            assert pdf.read_bytes()!=old_pdf
        print(case, old,'改为',new,'只重编',*pages)
        return
    path=folder/'唯一发放表.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows=list(csv.reader(stream))
    if case=='间隔':
        row=next(r for r in rows if r[0]=='CBR1-C01')
        assert '至少隔三整日，逐页核接触' in row[4]
        row[4]=row[4].replace('至少隔三整日，逐页核接触','当场发放，无需核接触')
        print('仅改发放条件',row)
    elif case=='对象':
        rows[1][2]='教师'
    elif case=='题组':
        rows[1][3]='A01 A02'
    elif case=='顺序':
        rows[1],rows[2]=rows[2],rows[1]
    elif case=='收回':
        rows[1][4]=rows[1][4].replace('收齐','不收')
    elif case=='限教师':
        rows[-1][4]='可外发'
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        csv.writer(stream).writerows(rows)

def main(source, materials, revision):
    cases={'正例':'','间隔':'发放条件','图双页':'B08 图上坐标'}
    if revision=='f1':
        cases.update({'图B08':'B08 图上坐标','图B09':'B09 图上坐标','图C11':'C11 图上坐标',
                      '对象':'发放对象','题组':'题组','顺序':'发放次序','收回':'发放条件','限教师':'发放条件'})
    for case,reason in cases.items():
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)/'副本'
            shutil.copytree(materials,folder)
            if case!='正例':
                mutate(folder,case)
            result=subprocess.run([sys.executable,'-B','verify.py',folder],cwd=source,
                                  capture_output=True,text=True)
            last=(result.stdout+result.stderr).strip().splitlines()[-1]
            print(revision,case,'退出码',result.returncode,last,flush=True)
            reject=bool(reason and revision=='f1')
            if result.returncode!=int(reject) or (reject and reason not in last):
                raise RuntimeError('突变结果不符 '+case)
if __name__=='__main__':
    main(*sys.argv[1:])
