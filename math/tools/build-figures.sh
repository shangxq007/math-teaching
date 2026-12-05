#!/bin/sh
# 重建普通导学案、教案和讲义共用的六幅 TikZ 插图。
# 可传入一个输出目录，便于检查而不覆盖当前插图。
set -eu

tool_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
figure_dir="$tool_dir/../figures"
if [ "$#" -gt 0 ]; then figure_output=$1; else figure_output=$figure_dir; fi
mkdir -p -- "$figure_output"
figure_output=$(CDPATH='' cd -- "$figure_output" && pwd)
scratch_dir=$(mktemp -d)
trap 'rm -rf -- "$scratch_dir"' EXIT
trap 'exit 1' HUP INT TERM

for name in set-conditions ineq-on-axis parabola interval-extreme rational-ineq interval-notation; do
  if ! xelatex -interaction=nonstopmode -halt-on-error -output-directory="$scratch_dir" \
    "$figure_dir/src/$name.tex" >"$scratch_dir/$name.stdout" 2>&1; then
    cat "$scratch_dir/$name.stdout" >&2
    exit 1
  fi
  cp -- "$scratch_dir/$name.pdf" "$figure_output/$name.pdf"
done
