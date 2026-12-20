"""依据基线配对、一数发放流程和正式发放表，按原件身份决定使用边界。"""

from pathlib import Path

目录 = "01_首次学生发放 02_按需诊断_教师保管 03_基础教学_教师选择 04_教师手册与答案 05_封存复测_禁止提前发放 06_记录空表".split()
配对 = [line.split("|")[:2] for line in Path("../baseline-r1/pairs.txt").read_text().splitlines()[1:]]
复测 = "取最近相关帮助、回补、披露三者最晚日，扣除首尾至少三个完整日；起算不明待核，已见不恢复首次。遮无关题，记全部可见题"
展开 = "先收S0再单发；仅可用近期独立展开原答替代，核原题、日期、过程、帮助与接触，只记一次"
一数 = dict(
    S0="I2后单收，SZ和示范前，不得用A02替代",
    SZ=展开,
    SA="收诊断后按缺口逐面带练，可停在第一面",
    SB="S0与展开均有独立正确过程才逐面试用",
    SD="完成S0与展开环节后另次，收齐第一面才发第二面",
    SC="SD两面都收齐后、任何反馈前单发",
    S1="完成教学后清板撤资料单发，未教完暂缓整张",
)
入口 = dict(A01="清板后首发", A04="收齐A01页后单发", A07="收齐A04页后单发")
选测 = "按需，目标升序收齐后才给对照，改批号不消除接触"
资格 = "首次且原题、答案、泄题近解未见，已教、先修核实、有首笔、全程零帮助，至多E1"


def 上限(role):
    if role in ("入口", "选测", "封存", "独立候选", "分流观察"):
        return "按原限制另核未见、先修与零帮助，非自动独立"
    if role == "离堂观察":
        return "只看当堂执行，不认迁移"
    if role == "对照":
        return "始终只作对照，不计独立"
    if role == "示范":
        return "只作教学，记接触，不计独立"
    return "只留练习或带练过程，不计独立"


def 规则(key):
    """返回目录序号、文件名、发放、收回、曝光、资格和份数。"""
    src = Path(key)
    page = src.stem
    folder = src.parent.name
    name = src.name
    collect = "逐面收齐，核份数再换页"
    risk = "不提示；原题、答案或近解披露则降练习"
    ok = 资格
    if folder == "入口":
        k = 1
        cond = 入口[page]
        if page == "A07":
            ok = "题A07、A08只作对照；仅题A09另核。" + 资格
    elif folder == "选发":
        k = 2
        prior = [a for a, b in 配对 if b == page]
        cond = 选测
        if prior:
            cond = "同批全部目标收齐后按号发对照，先收关联目标" + "、".join(prior)
            ok = 上限("对照")
    elif folder == "另日封存":
        k = 5
        cond = 复测
        risk = "单发，页内外相互提示降级；等待不能恢复首次"
    elif folder == "pdf" and page in 一数:
        k = 3
        cond = 一数[page]
        if page in ("SA", "SB", "SC"):
            ok = 上限("对照" if page == "SC" else "带练")
        if page == "S1":
            ok = 上限("离堂观察")
        if page == "S0":
            risk = "SD在先只练习；先核基线接触"
    else:
        k = 6 if page in ["班级汇总", "个人观察", "空白记录"] else 4
        if key.startswith("FOUNDATION/F1/"):
            name = page[:2] + "_" + Path(name).read_text().splitlines()[0][2:].split("｜")[0] + ".pdf"
        cond = "仅教师备课，收齐相关原答才讲解" if k == 4 else "教师私下登记"
        collect = "课后锁存"
        risk = "禁止发放或投屏"
        ok = "否"
    nums = (
        (1, 10, 30)
        if k not in [4, 6] or page == "个人观察"
        else (0, 0, 0)
        if page == "空白记录"
        else (1, 1, 1)
    )
    return k, name, cond, collect, risk, ok, nums


def 元数据(key):
    k, name, cond, collect, risk, ok, nums = 规则(key)
    return dict(
        文件=目录[k - 1] + "/" + name,
        原件=key,
        对象="教师" if k in (4, 6) else "学生（教师逐面发）",
        必选="必印" if k == 1 else "按需",
        发放条件=cond,
        收回条件=collect,
        曝光限制=risk,
        独立资格=ok,
        **{str(n) + "人份": str(v) for n, v in zip((1, 10, 30), nums)},
    )
