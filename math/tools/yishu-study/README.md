# 一数材料离线研究工具

Python 3.11 及以上。命令从本目录运行。不会访问账户、拉取模型或上传课程。把数据放到仓库外，只登记来历和使用许可清楚的材料。正式教学资料保持原样。这里的命令沿用 POSIX shell。

## 环境

本机已验证 /home/user/AI/toolchains/media-ai/.venv/bin/python。用它作为下文的 python 即可。登记、目录、字幕只用标准库。抽音、读时长和视频帧须有 FFmpeg、ffprobe，PDF 文字层用 pdftotext。可按需在外部环境安装，下面的可选依赖不包括模型。

```sh
python3 -m venv "$HOME/.venvs/yishu-local"
. "$HOME/.venvs/yishu-local/bin/activate"
python -m pip install -r requirements.txt
```

选帧需要 Pillow，OCR 调用本机 libtesseract 5 及已有语言包。转写使用本地 faster-whisper 目录（含 model.bin 等），默认 CPU 三线程 int8。GPU 只有在 CTranslate2 运行库确实匹配时才用 --device cuda。复算需 SymPy。排印另用 Typst、Noto Sans CJK SC 和 Poppler。无需数据库。

## 增量登记

从 02 的稳定键确认 BV 号、cid、标题和版本。若有公开 view JSON，先用 `python catalogue.py 新目录.csv A.json C.json` 列分集。多次导出用不同文件名。以下假定已经取得与 C 同版的合法文件；只传手中有的那几个选项。换课时连同来源链接一起改。自有非平台材料可给独立课程名、来源编号和正整数本地分件号，切勿冒充平台 cid。

```sh
D="$HOME/Documents/YISHU_RESEARCH_DATA"
mkdir -p "$D/00_source_register"
S="$D/00_source_register/C_add1.spec.json"
python register.py "$S" --id C_add1 --course YC --video BV1o841117AL \
  --cid 1213739055 --version 1690545624 \
  --url https://www.bilibili.com/video/BV1o841117AL/ \
  --authority '按实际许可填写' --duration 1473 \
  --media /已授权/原片.mp4 --sub /已授权/同版.srt --pdf /已授权/讲义.pdf
python study.py "$D" "$S" --page 1 --last 2 --frames 60 247 261
```

- 仅 PDF 可不提供总秒数。只读指定页，默认第一页。扫描版无文字层时，先用 pdftoppm 将选页在库外转图，再用 study.ocr 读图，保留来源页、原文与手校。文字提取可能丢失排版。
- 仅字幕须给总秒数，支持 UTF-8 的 SRT、简单 WebVTT 和含 body/from/to/content 的 JSON。时间为原课秒，重叠、逆序、空白需人工核。只有出处核实后才传 --track 官方出处。它是供登记的声明，不自动证明身份。未核字幕不能升格。
- 可加 --view 指向对应投稿原始公开响应。如果只给一段媒体，登记原课 --duration 与该片段在原课的 --offset；字幕仍用原课轴。媒体命令 --start 和 --frames 都用文件内秒数。可用 `python study.py "$D" "$S" --start 60 --length 30 --wav` 导出单声道 16 kHz 片段，每次最多600秒。已登记公开拼图的本轮特例中 --frames 参数为零起格号，配同 cid 的 shots 和 sheet0 等资产，不能当秒。
- 需要转写时运行 `python study.py "$D" "$S" --model "$MODEL" --start 0 --length 180 --frames 30 90 --ocr eng`。若已有合适字幕不传模型；同次指定模型会用转写取代字幕进行对齐。每180秒原子写缓存，同一媒体、模型权重、引擎版本、设备和窗口重跑可续。权重不变而分词器变化时另开数据目录。OCR 未装则省略 --ocr。OCR 原文始终不自动认定为公式。
- 登记文件不覆盖。续跑直接复用同一 S。新版本、替换文件或要保留独立来源的字幕使用新 ID。输入文件原地散列，不复制。平台元数据只能核 ID 和时长，伪造的标签或同长串课仍须对读至少两个画面与语句。
- 用 --notes 指向 UTF-8 JSON 数组可合并人工选择的活动，按原课秒左闭右开、不重叠。例为**格式示意**，identity 顺序为课程、视频、分集、版本，需与登记一致。附加字段原样保留，先标待核。

```json
[{"id":"C_add1","identity":["YC","BV1o841117AL",1213739055,"1690545624"],"start":240,"end":269,"type":"WORKED_EXAMPLE","formula":"待核","evidence":"FORMULA_UNCERTAIN"}]
```

## 复核

核对 07_aligned_timeline 下的行号、图、原文与标注。缺图留空，不把未来第一帧向前填。用 06–08 表的列名记录研究解释、独立复算与题变，单独保存。格式检查不能代替阅读。verify.py 是本轮冻结规模的审阅检查，不用于拒收将来增加的新课程。命令里的 C 是含 02 等表的目录，审阅包中就是包根目录。

```sh
# 本机先设置 C 和 D，OUT 为独立输出目录。解包复核时将 C 改为解包后的包根目录。
C=/home/user/Documents/yishu-source-r1-f1/math/curriculum/yishu-source-r1
D=/home/user/Documents/YISHU_RESEARCH_DATA
OUT=$(mktemp -d)
python -m unittest -v test_study test_f1
python smoke.py
python math_check.py "$C"
sh "$C/print/build.sh" "$OUT"
python verify.py "$C" --pdf "$OUT/pdf"
python review_cases.py . "$C"
# 以下两条只在有本机授权资料时运行
python verify.py "$C" --data "$D"
python verify.py "$C" --data "$D" --output "$OUT/修订派生"
```

smoke.py 只处理三秒合成色条和音调。test_f1.py 检查末锚、空档、共同格、输出隔离和印件。六项变异另见 24。转写语句左闭右开，06 的首末画面均为观测点，末格同秒开头的语句要计入。study.py --notes 的一般时间片段仍然左闭右开。verify.py --data 只读冻结登记和 07、09 原记录。仅显式指定 --output 才在全新独立目录导出 08–10 和 12。不要把这些本机记录装进分享包。

印件需 Typst 0.15.1、Noto Sans CJK SC、Libertinus Serif 和 Poppler 26.12.0。校验器用 pdftotext -layout 核实际题号与行文，用 pdftoppm 重绘长边 1310 像素的单页灰度 PGM。21 中的文字摘要取归一化后 UTF-8 文本，灰度摘要取含文件头的 PGM 字节。换软件版本或字体可能触发人工复查。核准新版本要先逐图核字形和版式、独算并对题号，再由审阅者更新相应参照与 audit.py 的批次摘要。常规构建不修改参照。02、06–08、19–21 中任何未经审定的变更均会拦下。

分享只取原创材料和非敏感摘要。外部数据目录、完整字幕、识别结果、预览拼图和个人记录均不发。
