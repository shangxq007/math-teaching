"""合成边界与印件反例。加 --parent 父版工具目录可复现旧导出。"""

import sys
import tempfile
import unittest
from pathlib import Path

import audit
from verify import answer_lines, page_text

ROWS = [
    [0, 1, "左外"],
    [1, 1.5, "首锚"],
    [1.5, 2, "止于末锚"],
    [2, 2.5, "始于末锚"],
    [2.5, 3, "右外"],
]


class Fixes(unittest.TestCase):
    def test_final_anchor(self):
        self.assertEqual(audit.anchor_rows(ROWS, 1, 2), [1, 2, 3])
        self.assertEqual(audit.anchor_rows(ROWS, 2, 2), [3])
        self.assertEqual(audit.anchor_rows(ROWS, 1, 1.999), [1, 2])
        with self.assertRaises(ValueError):
            audit.anchor_rows(ROWS, 2, 1)

    def test_silence(self):
        self.assertEqual(audit.anchor_rows([], 1, 2), [])
        self.assertEqual(audit.anchor_rows([ROWS[0], ROWS[-1]], 1, 2), [])

    def test_earlier_frame(self):
        a = {"编号": "M06", "格": "46"}
        b = {"编号": "M07", "格": "47"}
        p = {
            "课次": "C",
            "邻接依据": "同帧共现",
            "前代表格": "46",
            "后代表格": "47",
            "共同格": "46",
            "共同格秒": "319",
            "父版标记": "同屏",
            "授课相邻性": "未核实",
        }
        idx = {("C", "46"): "319", ("C", "47"): "326"}
        audit.verify_pair(p, a, b, idx)
        for bad in [
            {"授课相邻性": "连续"},
            {"共同格": "47", "共同格秒": "326"},
            {"共同格秒": "320"},
        ]:
            with self.assertRaises(ValueError):
                audit.verify_pair(p | bad, a, b, idx)

    def test_protected_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "假数据"
            source.mkdir()
            alias = Path(tmp) / "引用"
            alias.symlink_to(source, target_is_directory=True)
            for path in [source, source / "派生", alias / "派生", source.parent]:
                with self.assertRaises(ValueError):
                    audit.export_area(source, path)
            self.assertFalse(list(source.iterdir()))
            out = Path(tmp) / "独立"
            audit.export_area(source, out)
            with self.assertRaises(FileExistsError):
                audit.export_area(source, out)

    def test_wrong_association(self):
        rows = [
            "−4+7=3。",
            "(−3)2=9,−32=−(32)=−9。",
            "5−(−2)=7。",
            "6a−3。",
            "2x=10,x=5。",
            "u表示函数,4是输入,9是输出。",
            "4−(−2)=6。",
            "2(a+2)−5即对。化简得2a−1。",
            "除3以外的实数。分母不得为零。",
            "−2不可取,v(−1)=0=0。",
        ]

        def table():
            return "\n".join(f"{i}  {r}  YD-C" for i, r in enumerate(rows, 1))

        answer_lines("TD", 1, table())
        rows[6], rows[7] = rows[7], rows[6]
        with self.assertRaisesRegex(ValueError, "TD 第7题"):
            answer_lines("TD", 1, table())
        with self.assertRaisesRegex(ValueError, "S0"):
            page_text("S0", "学生用 p(−1) = 3(−1)−2")


def reproduce(path):
    # 仅在单独进程中载入冻结版。假素材、登记、时间线及所有写入均在临时目录。
    import importlib

    sys.path.insert(0, str(path.resolve()))
    for name in ("verify", "study", "speech"):
        sys.modules.pop(name, None)
    parent = importlib.import_module("verify")
    if Path(parent.__file__).resolve() != (path / "verify.py").resolve():
        raise RuntimeError("未载入指定父版")
    digest, save, read = parent.digest, parent.save, parent.read

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        d = parent.area(root)
        file = d[4] / "合成占位"
        file.write_text("仅用于摘要")
        sha = digest(file)
        key = "T"
        ref = {
            "BV号": "test",
            "cid": "1",
            "稳定键": "test-1",
            "UID": "1",
            "当前P": "1",
            "分集原题": "合成",
            "秒": "3",
        }
        save(
            d[0] / "T.json",
            {
                "data": {
                    "owner": {"mid": 1},
                    "bvid": "test",
                    "pages": [{"cid": 1, "part": "合成", "duration": 3}],
                }
            },
        )
        ref["目录SHA256"] = digest(d[0] / "T.json")
        save(d[0] / "Tvideoshot.json", {"data": {"index": [1, 2]}})
        source = d[0] / "T.spec.json"
        save(
            source,
            {
                "id": key,
                "course": "合成",
                "video": "test",
                "cid": 1,
                "version": "甲",
                "duration": 3,
                "url": "本机",
                "authority": "测试",
                "assets": {
                    "sheet0": {
                        "video": "test",
                        "cid": 1,
                        "path": str(file),
                        "sha256": sha,
                    }
                },
            },
        )
        visuals = [
            {
                "index": i,
                "sec": i + 1,
                "file": file.name,
                "sha256": sha,
                "text_rows": [j],
            }
            for i, j in enumerate((1, 3))
        ]
        save(
            d[7] / "T.json",
            {
                "identity": ["合成", "test", 1, "甲"],
                "spec": digest(source),
                "rows": ROWS,
                "visuals": visuals,
            },
        )
        window = {
            "课次": key,
            "段号": "合成",
            "首格": "0",
            "末格": "1",
            "起点附近秒": "1",
            "终点附近秒": "2",
        }
        parent.local(({key: ref}, [window], [], []), root)
        note = read(d[9] / "T.json")["notes"][0]
        old = note["rows"]
        expected = note["frames"][-1]["text_rows"]
        new = audit.anchor_rows(ROWS, 1, 2)
        print("合成测试，父版末格关联", expected, "父版导出", old, "修订选择", new)
        if expected != [3] or old != [1, 2] or new != [1, 2, 3]:
            raise RuntimeError("未复现边界差异")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--parent":
        reproduce(Path(sys.argv[2]))
    else:
        unittest.main()
