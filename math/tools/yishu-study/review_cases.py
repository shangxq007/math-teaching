"""在独立临时副本运行六种反例，基准版和修订版使用同一组改动。"""

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CASES = {
    "A": ("07_", r"\frac{t}{1-t}-1", r"\frac{t}{1-t}+1", "M11", "末项改正号"),
    "B": ("07_", r"f(2x-1)}=[0,5/2]", r"f(2x-1)}=[0,3/2]", "M25", "上端点错改"),
    "C": ("08_", "M08,M10,跨段", "M08,M10,同屏", "M08", "跨段冒充同屏"),
    "D": ("07_", "M25,D,S22,112,799", "M25,D,S22,112,807", "M25", "错标时间"),
    "E": ("TD", "$4-(-2)=6$", "$4-(-2)=2$", "TD", "第7题答案错改"),
    "F": (
        "S0",
        "求 $p(-1)$，并写出你的想法。",
        "求 $p(-1)$，并写出你的想法。\n  $p(-1)=3(-1)-2$",
        "S0",
        "首答泄露代入行",
    ),
}


def check(tools, course, pdf, code, expected, reason):
    paths = [[sys.executable, tools / "verify.py", course, "--pdf", pdf]]
    if code in ("基线", "A", "B", "C", "D"):
        paths.append([sys.executable, tools / "math_check.py", course])
    for cmd in paths:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        msg = result.stdout.splitlines()[-1]
        print(
            code,
            cmd[1].name,
            "退出码",
            result.returncode,
            "放行" if not result.returncode else msg,
            flush=True,
        )
        if expected:
            if not result.returncode or reason not in msg or "ValueError" not in msg:
                raise RuntimeError("未按预期原因拦截\n" + result.stdout)
        elif result.returncode:
            raise RuntimeError("未复现放行或正常版未通过\n" + result.stdout)


def run(tools, course, parent):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        base = root / "干净"
        staged_tools = base / "tools"
        shutil.copytree(
            tools, staged_tools, ignore=shutil.ignore_patterns("__pycache__")
        )
        shutil.copytree(
            course,
            base / "course",
            ignore=shutil.ignore_patterns("tools", "logs", "git", "pdf", "previews"),
        )
        subprocess.run(
            ["sh", base / "course/print/build.sh", base],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        check(staged_tools, base / "course", base / "pdf", "基线", False, "")
        for code, (field, bad, change, reason, detail) in CASES.items():
            test = shutil.copytree(base, root / code)
            docs = test / "course"
            pdf = test / "pdf"
            rendered = field in ("TD", "S0")
            file = (
                docs / "print/lesson.typ"
                if rendered
                else next(docs.glob(field + "*.csv"))
            )
            content = file.read_text()
            if content.count(bad) != 1:
                raise RuntimeError(f"{code} 缺少唯一变更位置")
            file.write_text(content.replace(bad, change))
            print(code, detail, change.replace("\n", " "), flush=True)
            if rendered:
                output = pdf / (field + ".pdf")
                subprocess.run(
                    [
                        "typst",
                        "compile",
                        "--input",
                        f"sheet={field}",
                        "--creation-timestamp",
                        "1797724800",
                        file,
                        output,
                    ],
                    check=True,
                )
                text = subprocess.check_output(
                    ["pdftotext", "-layout", output, "-"]
                ).decode()
                line = next(
                    l
                    for l in text.splitlines()
                    if ("4−(−2)=2" if field == "TD" else "3(−1)−2")
                    in l.replace(" ", "")
                )
                print(
                    "实印文字层",
                    line.strip(),
                    hashlib.sha256(output.read_bytes()).hexdigest(),
                )
            check(test / "tools", docs, pdf, code, not parent, reason)
    print("父版六项均误放行" if parent else "修订版六项均按预期拦截")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tools", type=Path)
    parser.add_argument("course", type=Path)
    parser.add_argument("--parent", action="store_true", help="仅用于冻结父版")
    args = parser.parse_args()
    run(args.tools, args.course, args.parent)
