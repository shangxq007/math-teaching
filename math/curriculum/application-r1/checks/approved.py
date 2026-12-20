"""锁定人工复核过的页面。任何变化先复核版本与内容，不自动重建基准。"""
import csv
from hashlib import sha256
from pathlib import Path

with Path(__file__).with_name("pages.csv").open() as stream:
    approved={(r['印件'],int(r['页'])):r['灰度摘要'] for r in csv.DictReader(stream)}
assert len(approved)==56


def inspect_page(name,number,pixmap):
    assert sha256(pixmap.samples).hexdigest()==approved[name,number], (
        f"审定页面发生变化，复核题面、提示、答案和渲染环境 {name} 第{number}页")
