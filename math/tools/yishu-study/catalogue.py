"""从业主已保存的公开 view 响应逐分集列出元数据。默认只读，不联网。"""

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

from study import digest, read, require


def parts(files):
    seen = set()
    for file in files:
        info = read(file)
        require(info.get("code") == 0, "来源不可用，保留原记录")
        data = info["data"]
        require(
            data["owner"]["mid"] == 14229967 and data["owner"]["name"] == "一数",
            "作者不匹配",
        )
        sha = digest(file)
        require(len(data["pages"]) == data["videos"], "分集不全")
        for n, part in enumerate(data["pages"], 1):
            key = f"{data['bvid']}-{part['cid']}"
            require(key not in seen and n == part["page"], "分集重复或缺位")
            seen.add(key)
            yield (
                key,
                data["title"],
                data["owner"]["name"],
                data["owner"]["mid"],
                datetime.fromtimestamp(
                    data["pubdate"], timezone(timedelta(hours=8))
                ).isoformat(),
                data["aid"],
                data["bvid"],
                part["cid"],
                n,
                part["part"],
                part["duration"],
                f"https://www.bilibili.com/video/{data['bvid']}/?p={n}",
                sha,
                "CATALOGUE_ONLY",
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("views", nargs="+", type=Path)
    args = cli.parse_args()
    rows = list(parts(args.views))
    with args.output.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "稳定键",
                "实际标题",
                "作者",
                "UID",
                "投稿时间北京时间",
                "aid",
                "BV号",
                "cid",
                "当前P",
                "分集原题",
                "秒",
                "来源链接",
                "目录SHA256",
                "本轮证据",
            ]
        )
        w.writerows(rows)
    print("登记分集", len(rows))
