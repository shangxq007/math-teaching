"""按核验原因复查原包，另用新版模板生成临时合成记录。"""
import csv
import sys
import tempfile
import subprocess
from pathlib import Path
from schema import FIELDS, qualified
import build as b

def run(data,file,code,reason):
    before=file.read_bytes()
    proc=subprocess.run([sys.executable,'-B','verify.py',data,file],text=True,capture_output=True)
    out=(proc.stdout+proc.stderr).strip()
    if (file.read_bytes()!=before or proc.returncode!=code or 'Traceback' in out or
            any(word not in out for word in reason.split('|'))):
        raise RuntimeError(f'{file.name} 未符合 {reason}，原输出 {out}')
    print(file.stem, '通过',proc.returncode, out.replace('\n',' / '))

def replay(data,pkg):
    reasons=['整题独立执行','同题重复首次','同题已有受助','对照先发',
             'B03/B03 整题独立执行|B17/B17 整题练习','间隔与最近','C01/C01 整题独立执行',
             '整题练习','整题已有帮助','不支持 E2','缺核验','空白或缺首笔',
             '第2行 CBR1/R1/A01/A02 整题独立执行|第3行 CBR1/R1/A01/A02 整题独立执行',
             '自报不足','接触已知或待核','B03/B03 整题练习','对照题仅可','整题未观察',
             '第2行 CBR1/R1/A01/A02 整题独立执行|第3行 CBR1/R1/A01/A02 整题练习','缺核验']
    with (pkg/'EXPECTED.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(reasons)==20
    for row,reason in zip(rows,reasons):
        run(data,pkg/'cases'/(row['用例']+'.csv'),int(row['修订期望退出码']),reason)

def extra(data,folder):
    def make(i='A02',**fields):
        r=dict.fromkeys(FIELDS,'')
        r.update(匿名代号='模拟甲',日期='2026-12-01',题号=i,技能=b.items[i][0],原始首答='模拟作答',
                 首笔='模拟首行',正误='部分',首次帮助='0',最高帮助='0',原题接触='否',答案接触='否',
                 泄题近解='否',首次='是',已教='是',先修核实='是',证据='E1',整题资格='独立执行',
                 完整编号=qualified(b.groups,i),同日序='1',批次='甲一',相关回补日='无',相关披露日='无')
        r.update(fields)
        return r
    def case(title,rows,reason,code=1):
        file=folder/(title+'.csv')
        with file.open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        run(data,file,code,reason)
    target=make('B03')
    control=make('B17',整题资格='练习')
    delayed=make('C01',日期='2026-12-06',相关回补日='2026-12-02',间隔整日='3')
    case('三个完整日',[delayed],'整题独立执行',0)
    case('只有两个完整日',[dict(delayed,相关披露日='2026-12-03')],'间隔与最近')
    case('起算未知',[dict(delayed,相关回补日='待核')],'暂不计独立',0)
    case('当日日期矛盾',[dict(delayed,相关披露日='2026-12-07')],'晚于作答')
    case('相关帮助在后',[make(日期='2026-12-04',最高帮助='2',首次帮助='2',整题资格='练习'),delayed],'间隔与最近')
    case('其他人帮助',[make(匿名代号='模拟乙',日期='2026-12-04',最高帮助='2',首次帮助='2',整题资格='练习'),delayed],'整题独立执行',0)
    case('日期倒序',[delayed,target],'作答日期倒序')
    case('同日已知先发对照',[control,dict(target,同日序='2')],'对照先发')
    case('同日顺序缺失',[control,dict(target,同日序='')],'先后待核',0)
    case('同日后发不明',[target,dict(control,同日序='')],'B03/B03 整题待核',0)
    case('同日先收目标',[target,dict(control,同日序='2')],'B03/B03 整题独立执行',0)
    case('同批其他对照先发',[control,make('B15',同日序='2')],'对照先发')
    case('同日编号倒序',[dict(target,同日序='2'),control],'次序重复或倒序')
    case('同题跨版',[make(完整编号='CBR1/R1/A01/A02'),make(同日序='2')],'重复首次')
    case('项目碰撞',[dict(delayed,完整编号='PILOT/F1/C01/C01')],'项目、版本')
    case('错误页号',[make(完整编号='CBR1/F1/A04/A02')],'项目、版本')
    case('合法重复',[make(),make(首次='否',原题接触='是',相关披露日='2026-12-01',同日序='2',整题资格='练习')],'第3行 CBR1/F1/A01/A02 整题练习',0)
    case('别名空格',[make(),make(匿名代号=' 模拟甲　',同日序='2')],'重复首次')
    case('空代号',[make(匿名代号='　')],'缺稳定匿名代号')
    case('空首笔',[make(首笔='　无 ')],'缺首笔')
    case('空核验',[make(疑因='07',确认状态='确认',追问及核验='　 \t')],'缺核验')
    case('受助分步',[dict(target,整题资格='练习',代入='独立',代数变形='提示后',首次帮助='2',最高帮助='2',分维记录='代入独立')],'整题练习',0)
    case('叙述不升级',[make(整题资格='练习',分维记录='并未独立完成')],'整题练习',0)
    case('零帮助矛盾',[dict(target,代数变形='提示后')],'分步提示')
    for level in ('E2','E3','E4','E5'):
        case('越级'+level,[make(证据=level)],'不支持 '+level)
    case('三十人',[make(匿名代号=f'模拟{n:02}') for n in range(1,31)],'记录结构通过 30 行',0)

if __name__=='__main__':
    data=Path(sys.argv[1])
    if len(sys.argv)>2:
        replay(data,Path(sys.argv[2]))
    with tempfile.TemporaryDirectory() as temp:
        extra(data,Path(temp))
