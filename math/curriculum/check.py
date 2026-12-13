"""在任意目录用 Python 3 运行，校验索引和依赖。"""
import csv
import re
from graphlib import TopologicalSorter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(name):
    with (ROOT / 'curriculum' / (name + '.csv')).open(encoding='utf-8') as f:
        return list(csv.reader(f))[1:]


def source(path):
    return (ROOT / path).read_text(encoding='utf-8')


def codes(prefix, size):
    return {f'{prefix}{i:02}' for i in range(1, size + 1)}


deps = rows('CONCEPT_DEPENDENCIES')
graph = {code: pre.split() for code, _, pre in deps}
assert len(graph) == len(deps)
order = tuple(TopologicalSorter(graph).static_order())
assert set(order) == set(graph)
print('先修拓扑序', *order)
families = rows('TRAINING_COVERAGE')
assert len(families) == 25 and {r[0] for r in families} == codes('T', 25)
assert all(set(r[2].split()) <= graph.keys() for r in families)
print('规划容量', sum(int(r[7]) for r in families))
formal = codes('S', 3) | codes('Q', 6) | codes('F', 83)
pilot = codes('PC', 12) | codes('PT', 24)
blocks = rows('CURRENT_CONTENT_INVENTORY')
listed = re.findall(r'[SQF]\d\d', ' '.join(r[5] for r in blocks))
assert len(listed) == len(formal) and set(listed) == formal
assert all(set(r[7].split()) <= graph.keys() for r in blocks)
cross = rows('EXERCISE_CROSSWALK')
assert len(cross) == 128 and {r[0] for r in cross} == formal | pilot
for num, concepts, loc, key, space, body, family, level in cross:
    assert set(concepts.split()) <= graph.keys()
    if num in formal:
        for ref, tag in [(loc, 'ClassExercise'), (key, 'ClassKey')]:
            path, line = ref.split(':')
            assert '\\'+tag+'{'+num+'}' in source(path).splitlines()[int(line)-1]
        assert any(num+' '+key in row[-1] for row in blocks)
    else:
        assert family in codes('T', 25) and level in list('12345')
        problem = r'\Problem{%s}{%s}{%s}' % (num, body, space[:-2])
        assert source(loc.split('#')[0]).count(problem) == 1, num
        assert source(key.split('#')[0]).count(r'\Key{'+num+'}') == 1
base = 'guide/classroom/pilot/composition/'
learn = source(base+'learn.tex')
assert re.findall(r'\\Sub\{例 (\d+)', learn) == list('12345678')
for doc, tag in [(learn+source('training/composition.tex'), 'Problem'),
                 (source('answer/pilot-composition.tex'), 'Key')]:
    ids = re.findall(r'\\'+tag+r'\{(P[CT]\d+)\}', doc)
    assert len(ids) == len(pilot) and set(ids) == pilot
for num, macro, concept, _, _, _, example, exercise, path in rows('FORMULA_REGISTRY'):
    assert concept in graph and exercise in pilot and '例 '+example in learn
    assert '\\'+macro in source(path) and num in source(path)
    assert '\\'+macro in source(base+'reference.tex')
print('库存块', len(blocks), '正式题', len(formal), '试点题', len(pilot), '索引检查通过')
