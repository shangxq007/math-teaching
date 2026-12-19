"""登记用户已获授权的材料，不复制源文件。"""

import argparse
from pathlib import Path

from study import digest, probe, read, require, save


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    for k in ("id", "course", "video", "version", "url", "authority"):
        p.add_argument("--" + k, required=True)
    p.add_argument("--cid", required=True, type=int)
    p.add_argument("--duration", type=float)
    p.add_argument("--offset", type=float, default=0.0)
    p.add_argument("--track", help="已核实的官方字幕出处")
    for k in ("pdf", "media", "sub", "view"):
        p.add_argument("--" + k, type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "请使用新的登记文件名")
    obj = vars(a).copy()
    del obj["output"]
    assets = {}
    for k in ("view", "pdf", "media", "sub"):
        path = obj.pop(k)
        if path:
            assets[k] = {
                "video": a.video,
                "cid": a.cid,
                "path": str(path.resolve()),
                "sha256": digest(path),
            }
    require(set(assets) - {"view"}, "至少一种材料")
    if a.view:
        data = read(a.view)["data"]
        require(
            data["bvid"] == a.video and any(x["cid"] == a.cid for x in data["pages"]),
            "投稿与分集不匹配",
        )
    if a.media:
        seconds = probe(a.media)
        if a.duration is None:
            require(not a.offset, "剪辑须提供原课总秒数")
            obj["duration"] = seconds
        elif a.offset or abs(seconds - a.duration) > 2:
            obj["clip_seconds"] = min(seconds, a.duration - a.offset)
    elif not a.duration:
        require(not a.sub, "字幕须提供原课总秒数")
        obj.pop("duration")
    obj["official_track_reference"] = obj.pop("track")
    save(a.output, dict(obj, assets=assets))


if __name__ == "__main__":
    main()
