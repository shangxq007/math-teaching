"""本地中文转写。只接收已有模型目录。所有输出仍待复核。"""

import hashlib
import json
import subprocess
from pathlib import Path


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def recognize(media, start, length, model_dir, device, cache):
    from faster_whisper import WhisperModel, __version__

    model_dir = Path(model_dir).resolve(strict=True)
    info = {
        "source": digest(media),
        "weights": digest(model_dir / "model.bin"),
        "version": __version__,
        "device": device,
        "pipeline": "r1.1",
    }
    model = None
    pos = start
    while pos < start + length:
        seconds = min(180, start + length - pos)
        spec = dict(info, start=pos, length=seconds)
        key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
        target = cache / (key + ".json")
        if target.exists():
            obj = json.loads(target.read_text())
            if obj["spec"] != spec:
                raise ValueError("缓存来源不一致")
        else:
            if model is None:
                model = WhisperModel(
                    str(model_dir),
                    device=device,
                    cpu_threads=3,
                    compute_type="float16" if device == "cuda" else "int8",
                    local_files_only=True,
                )
            import numpy as np

            audio = subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-threads",
                    "2",
                    "-ss",
                    str(pos),
                    "-i",
                    str(media),
                    "-t",
                    str(seconds),
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    "-f",
                    "f32le",
                    "-",
                ]
            )
            segments, _ = model.transcribe(
                np.frombuffer(audio, dtype="<f4").copy(),
                language="zh",
                beam_size=3,
                condition_on_previous_text=False,
            )
            rows = [
                [round(pos + s.start, 3), round(pos + min(s.end, seconds), 3), s.text]
                for s in segments
                if s.text.strip() and s.start < min(s.end, seconds)
            ]
            obj = {"spec": spec, "rows": rows}
            tmp = target.with_suffix(".part")
            tmp.write_text(json.dumps(obj, ensure_ascii=False))
            tmp.replace(target)
        print("片段", pos, seconds, len(obj["rows"]), flush=True)
        yield from obj["rows"]
        pos += seconds
