"""所有临时内容均为合成夹具，没有学生、教师或真实课程数据。"""

import argparse
import tempfile
import unittest
from pathlib import Path

from study import area, bind, digest, process, read, save, subtitles, timing
from verify import consistent, evidence, norm, numbered, outcome, page_text


class Cases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.spec = self.root / "test.json"
        self.p = area(self.root)
        self.path = self.root / "test.srt"
        self.path.write_text(
            "1\n00:00:01,000 --> 00:00:02,000\n合成−2\n\n2\n00:00:03,000 --> 00:00:04,000\n测试"
        )
        asset = {
            "path": str(self.path),
            "sha256": digest(self.path),
            "video": "test",
            "cid": 1,
        }
        self.obj = {
            "id": "T",
            "course": "合成",
            "video": "test",
            "cid": 1,
            "version": "甲",
            "url": "本地",
            "authority": "软件测试",
            "duration": 6,
            "assets": {"sub": asset},
        }
        self.register()

    def register(self):
        save(self.spec, self.obj)
        bind(self.spec, self.p)

    def test_01_version(self):
        self.obj["version"] = "乙"
        with self.assertRaises(ValueError):
            self.register()

    def test_02_cid(self):
        self.obj["assets"]["sub"]["cid"] = 2
        with self.assertRaises(ValueError):
            self.register()

    def test_03_order(self):
        with self.assertRaises(ValueError):
            timing(list(reversed(subtitles(self.path))), 6)
        with self.assertRaises(ValueError):
            timing([[1, 3, "甲"], [2, 4, "乙"]], 6)
        with self.assertRaises(ValueError):
            timing([[1, 7, "甲"]], 6)

    def test_04_missing_or_duplicate(self):
        for seq in [[1, 3], [1, 2, 2], [1, 2]]:
            with self.assertRaises(ValueError):
                numbered([{"段号": f"S0{i}"} for i in seq], "段号", "S", 3)

    def test_05_ocr(self):
        with self.assertRaises(ValueError):
            evidence("OCR_ONLY", "VERIFIED_VISUAL", True)
        with self.assertRaises(ValueError):
            evidence("FORMULA_UNCERTAIN", "VERIFIED_VISUAL", True)

    def wrong(self, expr, limit, other, new):
        ref = {"规范LaTeX": expr, "独立计算与条件": limit}
        change = {"规范LaTeX": other, "独立计算与条件": new}
        with self.assertRaises(ValueError):
            consistent(change, ref)

    def test_06_minus(self):
        self.assertEqual(norm("x − 1"), "x-1")
        self.wrong("−2", "实数", "2", "实数")

    def test_07_fraction(self):
        self.wrong("1/x", "x≠0", "1/x", "")

    def test_08_root(self):
        self.wrong(r"\sqrt{x}", "x≥0", r"\sqrt{x}", "实数")

    def test_09_secondary(self):
        with self.assertRaises(ValueError):
            evidence("SECONDARY_NOTES", "FIRST_PARTY_DOCUMENT", False)

    def test_10_title(self):
        with self.assertRaises(ValueError):
            evidence("CATALOGUE_ONLY", "VERIFIED_VISUAL", True)
        evidence("UNAVAILABLE", "UNAVAILABLE", False, "目录")
        with self.assertRaises(ValueError):
            evidence("UNAVAILABLE", "AUDIO_ONLY", False)

    def test_11_leak(self):
        with self.assertRaises(ValueError):
            page_text("S0", "学生用 p(−1) = −5")
        with self.assertRaises(ValueError):
            page_text("S1", "学生用 3a + 5")

    def test_12_score(self):
        with self.assertRaises(ValueError):
            outcome("实测提高15分")

    def test_13_hash(self):
        self.path.write_text("变化")
        with self.assertRaises(ValueError):
            self.register()

    def test_14_timed_text(self):
        rows = timing(subtitles(self.path), 6)
        self.assertEqual(len(rows), 2)
        vtt = self.path.with_suffix(".vtt")
        vtt.write_text("WEBVTT\n\n00:01.000 --> 00:02.000\n合成−2")
        self.assertEqual(subtitles(vtt), rows[:1])
        bcc = self.path.with_suffix(".json")
        save(bcc, {"body": [{"from": 1, "to": 2, "content": "合成−2"}]})
        self.assertEqual(subtitles(bcc), rows[:1])

    def test_15_notes_and_resume(self):
        note = self.root / "notes.json"
        fixture = [
            {
                "id": "T",
                "identity": ["合成", "test", 1, "甲"],
                "start": 1,
                "end": 3,
                "type": "OTHER",
            }
        ]
        save(note, fixture)
        args = argparse.Namespace(
            root=self.root,
            spec=self.spec,
            model=None,
            start=0.0,
            length=None,
            wav=False,
            frames=[],
            ocr=None,
            notes=note,
        )
        process(args)
        item = self.p[7] / "T.json"
        first = digest(item)
        self.assertEqual(read(item)["annotations"][0]["row_ids"], [0])
        process(args)
        self.assertEqual(first, digest(item))
        fixture[0]["identity"][2] = 9
        save(note, fixture)
        with self.assertRaises(ValueError):
            process(args)


if __name__ == "__main__":
    unittest.main(verbosity=2)
