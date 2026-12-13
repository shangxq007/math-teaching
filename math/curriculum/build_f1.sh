#!/usr/bin/env bash
# 从 math 或其他目录运行，参数为仓库外的新目录。
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out=$(realpath -m "$1")
[[ ! -e $out && $out != "$root"/* ]] || { echo 请指定仓库外尚不存在的目录; exit 1; }
mkdir -p "$out"/{logs,formal,master}
work=$(mktemp -d)
cd "$root"
git ls-files -z --cached --others --exclude-standard guide common figures formula answer lesson training curriculum | tar cf - --null -T - | tar xf - -C "$work"
build(){
 local dir=$1 name=$2 file=$3 dest=$4
 shift 4
 (cd "$work/$dir"
  printf '%s ' latexmk -xelatex "$@" > "$out/logs/$name.cmd"
  latexmk -xelatex "$@" > "$out/logs/$name.txt" 2>&1
  cp "$file.log" "$out/logs/$name.log"
  cp "$file.pdf" "$out/$dest/$name.pdf")
}
if [[ $* != *" pilot" ]]; then
 build guide guide classroom/classroom formal -jobname=classroom -outdir=classroom classroom/main.tex
 build formula formula main formal -g main
 build answer answer classroom formal classroom.tex
fi
if [[ $* != *" formal" ]]; then
 p=classroom/pilot/composition
 for file in "$work/guide/$p"/PILOT_*.tex; do
   name=$(basename "$file" .tex)
   build guide "$name" "$p/$name" master -outdir="$p" "$p/$name.tex"
 done
fi
echo "独立构建目录 $work"
