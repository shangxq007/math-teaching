"""离线登记与处理。输入文件只读，用子目录隔开课程和版本。"""

import argparse
import datetime
import json
import math
import os
import re
import subprocess
import time
from pathlib import Path

from speech import digest, recognize

AREAS = [
    "source_register",
    "original_materials",
    "subtitles",
    "audio",
    "keyframes",
    "ocr",
    "transcripts",
    "aligned_timeline",
    "verified_mathematics",
    "teaching_analysis",
    "question_features",
    "processing_logs",
    "validation",
]
VERSION = "1.1"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def save(path, obj):
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1))
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def timing(rows, end):
    prev = 0
    require(rows, "没有有效字幕或转写")
    for a, b, s in rows:
        require(prev <= a < b <= end and s.strip(), "空行、交叠、倒序或越界")
        prev = b
    return rows


def subtitles(path):
    if path.suffix.lower() == ".json":
        return [
            [float(r["from"]), float(r["to"]), r["content"]] for r in read(path)["body"]
        ]

    def seconds(t):
        parts = t.replace(",", ".").split(":")
        require(
            len(parts) in (2, 3) and all(0 <= float(v) < 60 for v in parts[-2:]),
            "时间格式",
        )
        return sum(float(n) * 60**i for i, n in enumerate(reversed(parts)))

    rows = []
    for block in re.split(r"\n[ \t]*\n", path.read_text(encoding="utf-8-sig").strip()):
        lines = block.splitlines()
        if lines[0].startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        i = 0 if "-->" in lines[0] else 1
        require(i < len(lines) and "-->" in lines[i], "缺字幕时间")
        a, b = lines[i].split("-->")
        rows.append(
            [seconds(a.strip()), seconds(b.split()[0]), " ".join(lines[i + 1 :])]
        )
    return rows


def area(root):
    paths = [root / f"{i:02}_{n}" for i, n in enumerate(AREAS)]
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)
    return paths


def probe(p):
    return float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(p),
            ]
        )
    )


def bind(spec, paths, *, persist=True):
    meta = read(spec)
    key = meta["id"]
    require(re.fullmatch(r"[A-Za-z0-9_-]+", key), "本地编号")
    for field in ("course", "video", "cid", "version", "url", "authority", "assets"):
        require(meta.get(field), "缺 " + field)
    identity = [meta[f] for f in ("course", "video", "cid", "version")]
    duration = meta.get("duration", 0)
    require(
        (set(meta["assets"]) == {"pdf"} and duration == 0) or 0 < duration < math.inf,
        "总秒数",
    )
    target = paths[0] / (key + ".registry.json")
    if target.exists():
        old = read(target)
        require(identity == old["identity"], "同名异版或分集冲突")
        for role, obj in old["assets"].items():
            require(
                role in meta["assets"]
                and meta["assets"][role]["sha256"] == obj["sha256"],
                "同名登记不能移除或替换既有文件，请给新版本独立编号",
            )
    for name, obj in meta["assets"].items():
        require(obj["video"] == meta["video"] and obj["cid"] == meta["cid"], "素材串集")
        file = (spec.parent / obj["path"]).resolve(strict=True)
        require(digest(file) == obj["sha256"], "文件摘要变化")
        obj["path"] = str(file)
        if name == "view":
            d = read(file)["data"]
            require(
                d["bvid"] == meta["video"]
                and any(
                    p["cid"] == meta["cid"] and abs(p["duration"] - duration) < 2
                    for p in d["pages"]
                ),
                "与投稿目录冲突",
            )
        if name == "media":
            length = meta.get("clip_seconds", duration)
            require(
                0 < length and 0 <= meta.get("offset", 0) <= duration - length + 0.1,
                "剪辑范围",
            )
            require(abs(probe(file) - length) < 2, "媒体长度不符")
        if name == "shots":
            require(
                all(
                    "/" + str(meta["cid"]) + "_" in url
                    for url in read(file)["data"]["image"]
                ),
                "预览串集",
            )
    meta.update(identity=identity, spec_sha=digest(spec), pipeline=VERSION)
    if persist:
        save(target, meta)
    return meta


def ocr(image, lang):
    """用本机 libtesseract 识别单帧，未经核准。"""
    import ctypes as c
    from ctypes.util import find_library

    lib = c.CDLL(find_library("tesseract") or "libtesseract.so")
    ptr, num, txt = c.c_void_p, c.c_int, c.c_char_p

    def call(name, result, args, *values):
        f = getattr(lib, "Tess" + name)
        f.argtypes, f.restype = args, result
        return f(*values)

    api = call("BaseAPICreate", ptr, [])
    try:
        require(
            call("BaseAPIInit3", num, [ptr, txt, txt], api, None, lang.encode()) == 0,
            "缺 OCR 语言包",
        )
        img = image.convert("L")
        data = img.tobytes()
        call(
            "BaseAPISetImage",
            None,
            [ptr, txt, num, num, num, num],
            api,
            data,
            *img.size,
            1,
            img.width,
        )
        result = call("BaseAPIGetUTF8Text", ptr, [ptr], api)
        require(result, "识别失败")
        text = c.string_at(result).decode()
        call("DeleteText", None, [ptr], result)
        return text
    finally:
        call("BaseAPIDelete", None, [ptr], api)


def frame(asset, at):
    from PIL import Image

    if "shots" in asset:
        idx = read(asset["shots"])["data"]
        require(idx["index"] == sorted(idx["index"]), "预览索引倒序")
        require(at.is_integer() and 0 <= at < len(idx["index"]), "格号错误")
        i = int(at)
        cols = idx["img_x_len"]
        n, sub = divmod(i, cols * idx["img_y_len"])
        r, col = divmod(sub, cols)
        w, h = idx["img_x_size"], idx["img_y_size"]
        with Image.open(asset["sheet" + str(n)]) as src:
            require(src.size == (w * cols, h * idx["img_y_len"]), "拼图规格")
            return idx["index"][i], src.crop(
                (col * w, r * h, (col + 1) * w, (r + 1) * h)
            )
    import io

    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(at),
            "-i",
            str(asset["media"]),
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-c:v",
            "png",
            "-",
        ]
    )
    return at, Image.open(io.BytesIO(data))


def process(args):
    t = time.monotonic()
    paths = area(args.root.resolve())
    meta = bind(args.spec.resolve(), paths)
    key, duration = meta["id"], meta.get("duration", 0)
    asset = {k: Path(v["path"]) for k, v in meta["assets"].items()}
    require(
        args.frames == sorted(set(args.frames)) and all(at >= 0 for at in args.frames),
        "帧序重复或倒序",
    )
    require("media" in asset or not (args.model or args.wav), "未提供媒体")
    require(not args.ocr or args.frames, "OCR 需要指定帧")
    rows, visuals = [], []
    label = "UNAVAILABLE"
    offset = meta.get("offset", 0)
    local_end = meta.get("clip_seconds", duration)
    length = args.length if args.length is not None else local_end - args.start
    require(
        duration == 0 or 0 <= args.start < args.start + length <= local_end + 0.001,
        "时间范围",
    )
    if "pdf" in asset:
        require(1 <= args.page <= args.last, "页码范围")
        subprocess.run(
            [
                "pdftotext",
                "-layout",
                "-f",
                str(args.page),
                "-l",
                str(args.last),
                str(asset["pdf"]),
                str(paths[6] / f"{key}-{args.page}-{args.last}.txt"),
            ],
            check=True,
        )
    if args.wav:
        require(length <= 600, "音频导出每次限十分钟")
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-ss",
                str(args.start),
                "-i",
                str(asset["media"]),
                "-t",
                str(length),
                "-ac",
                "1",
                "-ar",
                "16000",
                str(paths[3] / f"{key}-{args.start}-{length}.wav"),
            ],
            check=True,
        )
    if "sub" in asset and not args.model:
        rows = timing(subtitles(asset["sub"]), duration)
        label = (
            "FIRST_PARTY_SUBTITLE"
            if meta.get("official_track_reference")
            else "待查字幕"
        )
    if args.model:
        cache = paths[6] / "cache"
        cache.mkdir(exist_ok=True)
        start = int(args.start) if args.start.is_integer() else args.start
        raw = recognize(asset["media"], start, length, args.model, args.device, cache)
        rows = timing(
            [[a + offset, b + offset, s] for a, b, s in raw], duration + 0.001
        )
        label = "AUDIO_ONLY"
    for at in args.frames:
        if "shots" not in asset:
            require(at < local_end, "时间超过媒体")
        pos, img = frame(asset, at)
        if "shots" not in asset:
            pos += offset
        require(0 <= pos < duration, "图像越界")
        file = paths[4] / f"{key}-{at:g}.png"
        img.save(file)
        ref = {"sec": pos, "file": file.name, "sha256": digest(file), "index": at}
        if args.ocr:
            result = ocr(img.resize((2 * img.width, 2 * img.height)), args.ocr)
            save(
                paths[5] / (file.stem + ".json"),
                {
                    "raw": result,
                    "evidence": "OCR_ONLY",
                    "uncertainty": "FORMULA_UNCERTAIN",
                    "image": ref,
                },
            )
        visuals.append(ref)
    for item in visuals:
        item["text_rows"] = [
            i for i, (a, b, _) in enumerate(rows) if a <= item["sec"] < b
        ]
    timeline = {
        "id": key,
        "identity": meta["identity"],
        "spec": meta["spec_sha"],
        "text_evidence": label,
        "rows": rows,
        "visuals": visuals,
        "verified": False,
        "annotations": [],
    }
    if args.notes:
        last = 0
        for note in read(args.notes):
            require(
                note["id"] == key and note["identity"] == meta["identity"], "标注串集"
            )
            a, b = note["start"], note["end"]
            require(last <= a < b <= duration, "标注越界或重叠")
            last = b
            require(
                note.get("type") and not note.get("verified"),
                "标注需活动类型且只作候选",
            )
            note["row_ids"] = [i for i, (x, y, _) in enumerate(rows) if x < b and a < y]
            note["frames"] = [v["file"] for v in visuals if a <= v["sec"] < b]
            require(note["frames"] or note["row_ids"], "没有证据")
            timeline["annotations"].append(note)
    out = paths[7] / f"{key}.json"
    if out.exists() and read(out) != timeline:
        out.rename(paths[7] / f"{key}-{digest(out)[:16]}.json")
    save(out, timeline)
    record = {
        "at": datetime.datetime.now().astimezone().isoformat(),
        "id": key,
        "sha256": digest(out),
        "seconds": round(time.monotonic() - t, 3),
        "pipeline": VERSION,
        "lines": len(rows),
        "frames": len(visuals),
    }
    with (paths[11] / "runs.jsonl").open("a") as f:
        print(json.dumps(record), file=f)
    print(record)


if __name__ == "__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("spec", type=Path)
    cli.add_argument("--model", type=Path)
    cli.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    cli.add_argument("--start", type=float, default=0.0)
    cli.add_argument("--length", type=float)
    cli.add_argument("--page", type=int, default=1)
    cli.add_argument("--last", type=int, default=1)
    cli.add_argument("--frames", type=float, nargs="+", default=[])
    cli.add_argument("--ocr", help="本地语言包代号，如 eng")
    cli.add_argument("--wav", action="store_true")
    cli.add_argument("--notes", type=Path)
    process(cli.parse_args())
