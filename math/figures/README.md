# 封面与图片素材

- `src/`：六幅课用矢量插图的 TikZ 源码，涵盖集合条件、抛物线、区间标记、区间最值及两类不等式。
- 本目录下散放的 PDF/PNG 由源文件生成，用于各册 `\graphicspath{{../figures/}}`。
- 低多边形山峦封面（蓝／绿／青三套配色）由 `../tools/make_cover.py` 生成，不手改。
- 从仓库根目录运行 `sh math/tools/build-figures.sh` 可重建这六幅 PDF，无需访问旧图谱目录。

`.gitignore` 保留 `figures/**/*.pdf`，其余构建产物不入库。
