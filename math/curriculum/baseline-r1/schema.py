"""仅用于起点诊断。跨项目汇总使用含页号的完整编号。"""
LEGACY = ('匿名代号 日期 题号 技能 原始首答 首笔 正误 秒数 首次帮助 最高帮助 帮助位置 '
          '原题接触 答案接触 泄题近解 首次 已教 先修核实 观察事实 疑因 确认状态 追问及核验 '
          '回补路线 复测题 复测结果 证据 分维记录 订正 间隔整日').split()
STEPS = '识别与解释 代入 算术执行 代数变形 定义域与边界'.split()
FIELDS = LEGACY + '完整编号 同日序 批次 相关回补日 相关披露日 整题资格'.split() + STEPS

def qualified(groups, item, version='F1'):
    page = next(g[0] for g in groups if item in g)
    return f'CBR1/{version}/{page}/{item}'
