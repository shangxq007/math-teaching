#!/usr/bin/env bash
# 参数是仓库外尚不存在的目录。每个入口单独存储日志。
set -euo pipefail
cd "$(dirname "$0")/.."
dest=$(realpath -m "$1")
bash curriculum/build_f1.sh "$dest"
tmp=$(mktemp -d)
git ls-files -z --cached --others --exclude-standard guide common figures formula answer lesson training curriculum | tar cf - --null -T - | tar xf - -C "$tmp"
mkdir -p "$dest"/{学生选印,教师专用}
cd "$tmp/guide"
for name in function-intro function-reading-monotonicity unit-one-exit function-unit-one representation-notes; do
  file=classroom/$name.tex
  folder=学生选印
  if [[ $name == function-unit-one ]]; then file=../lesson/$name.tex; fi
  if [[ $name == unit-one-exit || $name == function-unit-one ]]; then folder=教师专用; fi
  echo "latexmk -xelatex -outdir=classroom $file" > "$dest/logs/$name.cmd"
  latexmk -xelatex -outdir=classroom "$file" > "$dest/logs/$name.txt" 2>&1
  cp classroom/$name.pdf "$dest/$folder"
  cp classroom/$name.log "$dest/logs"
done
