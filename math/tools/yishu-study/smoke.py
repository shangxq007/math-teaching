"""合成三秒色条及音调，测试导入、字幕时间、抽图和选段，不作课程证据。"""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from study import probe, read, require

here = Path(__file__).resolve().parent
with TemporaryDirectory() as tmp:
    root = Path(tmp)
    video = root / "test.mkv"
    sub = root / "test.vtt"
    spec = root / "spec.json"
    sub.write_text("WEBVTT\n\n00:01.000 --> 00:02.000\n合成测试\n")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc=size=240x160:rate=5",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=300",
            "-t",
            "3",
            "-threads",
            "1",
            "-c:v",
            "ffv1",
            "-c:a",
            "pcm_s16le",
            video,
        ],
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            here / "register.py",
            spec,
            "--course",
            "测试",
            "--id",
            "T",
            "--video",
            "test",
            "--cid",
            "100",
            "--version",
            "样例",
            "--url",
            "本地",
            "--authority",
            "合成",
            "--media",
            video,
            "--sub",
            sub,
        ],
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            here / "study.py",
            root,
            spec,
            "--frames",
            "0.4",
            "1.2",
            "2.4",
            "--wav",
            "--start",
            "1",
            "--length",
            "1",
        ],
        check=True,
    )
    tl = read(root / "07_aligned_timeline/T.json")
    require(
        [item["text_rows"] for item in tl["visuals"]] == [[], [0], []], "字幕前后错配"
    )
    require(probe(next((root / "03_audio").glob("*.wav"))) == 1, "选段时长")
    print("合成软件测试：三秒影片，三帧，一秒音频，只有中帧匹配字幕，检查通过")
