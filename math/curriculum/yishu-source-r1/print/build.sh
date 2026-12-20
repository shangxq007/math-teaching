#!/bin/sh
set -eu
out=${1:?请指定库外输出目录}
mkdir -p "$out/pdf" "$out/previews"
for sheet in S0 SZ SA SB S1 SD SC TA TB TK TD; do
  echo "印件 $sheet"
  typst compile --input "sheet=$sheet" --creation-timestamp 1797724800 "$(dirname "$0")/lesson.typ" "$out/pdf/$sheet.pdf"
  pdfinfo "$out/pdf/$sheet.pdf" | grep -E 'Pages|Page size'
  pdftoppm -scale-to 1310 -gray -png "$out/pdf/$sheet.pdf" "$out/previews/$sheet"
done
