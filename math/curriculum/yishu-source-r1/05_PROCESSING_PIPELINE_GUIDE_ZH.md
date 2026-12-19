# 怎么复用这批资料

本机代码在 /home/user/Documents/yishu-source-r1-f1/math/tools/yishu-study，审阅包中是 tools/。安装、命令示例、参数含义和依赖锁定见该目录 README.md 与 requirements.txt。先用 02 定位课次，确认版本；命令只读授权文件，冻结研究数据只读，位于 /home/user/Documents/YISHU_RESEARCH_DATA。个人工作机可在其他位置新建同结构目录。

1. 保存原始来历。00_source_register 放目录与登记，01_original_materials 可放自行获准的原件，也可只记录原位置。02_subtitles 放授权轨。完整性以文件 SHA-256 为准。已有的本机文件直接引用。登记时核对两处不相邻的音画，避免同长串集。
2. 跑 catalogue.py 生成只含元数据的表，新增文件用 register.py。已存的 .spec.json 可直接交给 study.py。先试一小段。03_audio 只留必要音轨，04_keyframes 存按秒抽的帧或公开预览和裁格，05_ocr、06_transcripts 保存未核原文、指定页文字和分块缓存。
3. 在 07_aligned_timeline 查行、格和空档。标注用原课相对秒或 PDF 页码，先按所见活动分段，不从标题推演。语音分块边界可能切断一句；公式需回看前后原图。有冲突先分栏，红笔、删线、反例不能当最终结论。视听均核实才提高证据标签。
4. 本批 08_verified_mathematics、09_teaching_analysis、10_question_features 可由 verify.py 结合 06–08 和 19–20 表另行导出。新批次另表人工审核；本轮校验器刻意锁住当前编号和规模。11_processing_logs 保存本次运行时间和指纹，12_validation 留验收输出。外部目录顶层 LOCAL_SOURCE_INVENTORY.csv 是单独的本机文件索引，不打入包。
5. 不带 --data 可验表和印件。要回到本机复查，使用下列命令。默认只读。若需另存派生记录，加 --output 并指定与原数据隔离的全新目录。

```sh
W=/home/user/Documents/yishu-source-r1-f1
D=/home/user/Documents/YISHU_RESEARCH_DATA
C="$W/math/curriculum/yishu-source-r1"
P=/home/user/AI/toolchains/media-ai/.venv/bin/python
cd "$W/math/tools/yishu-study"
"$P" verify.py "$C" --data "$D"
"$P" math_check.py "$C"
```

**重跑 C 的短窗。** 在新的库外工作目录输出以保持冻结记录。模型使用已有本地缓存，重新处理前先看磁盘和其他负载。

```sh
MODEL="$HOME/.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots/536b0662742c02347bc0e980a01041f333bce120"
"$P" study.py "$(mktemp -d)/复查C" "$D/00_source_register/C.spec.json" \
  --start 240 --length 30 --model "$MODEL" --frames 35 36 37 38 39
```

与冻结记录比对时，以同一格号和原音频时间为准；截短音频后识别分句可能变动。重建整批时从 19_VISUAL_ANCHORS.csv 读取每课格号，C、D、A1、A21 传模型，其余只取格。相同设置复用缓存，无需重复取片。

F1 修订派生在 /home/user/Documents/YISHU_SOURCE_R1_F1_LOCAL/derived。只保存在本机。09 中行号仍指向冻结 07 的原时间线，12 中 anchors.csv 与 endpoints.csv 分别对应 19 与 20。复算命令见工具 README。另存时输出路径不能已存在，不能与原数据目录嵌套。原 09 仍保留旧行集，供复现与对照。
