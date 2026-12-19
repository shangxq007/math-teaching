# 构建、现场与复核

## 边界

- 实际主仓 /home/user/Documents/math-teaching，origin 为 https://github.com/shangxq007/math-teaching.git。已执行 git fetch origin，origin/main 与预期 027e37b3ae8e0734440733084d5b8df77f5e11c9 相符。冻结树 d33e4fb2a8f660d42e170b1c5248e7ea76eb8b91。新工作树 /home/user/Documents/yishu-source-r1，分支 task/yishu-source-r1。候选哈希与独立回放在审阅包 git/，避免把提交自身的哈希写进提交。
- 创建前分支与11个工作树见 logs/branches、logs/worktrees。除 /home/user/AGENTS.md 外未发现覆盖本轮路径的更深 AGENTS.md。遵守默认网关 192.168.100.1，不配置本地代理。根及数学 README 规定正式 PDF 与中间文件不入库，样张独立构建。只新增 math/tools/yishu-study 与 math/curriculum/yishu-source-r1。
- 只读检查 PILOT 0d4d5dcd1ad6096d5f84ee03fb07933c2f750bf6 的发放、首次帮助和证据规则，APPLICATION-AUDIT 694b944b0bbe8ffff1fcd4671dc041ff9336bfee 的审计与补充。未见 S1–S4 独立分支。依合并在该候选内的 19（S1 反推线索，未见独立原始要求）、24–26（S2）、27–30（S3）、31–37（S4）对照。保留原稿及其未见独测资格。未写入它们的工作树。
- 冻结主线上核对 guide/classroom/functions.tex、lesson/chapters/03.tex、handout/chapters/03.tex、answer/classroom.tex 与 chapters/03.tex、formula/chapters/01.tex 与 pilot-composition.tex、bank/chapters/03.tex、exam 的 main 与 blueprint、curriculum 的分节、习题映射、07、08 和表示设计，以及 hv-guide 与 hv-bank 第1章。先修与课堂位置见11。E0示范、E1指定操作、E2有选项、E3无提示首法、E4自查后决定是否换法、E5另日陌生迁移，只记证据性质。帮助按0无、1重读澄清、2指方向、3示范记，必须同时查是否见过同题或近似解。此次无 E5 数据。

## 机器与成本

2026-12-20 北京时间05:51开始现场检查，06:13完成一轮全流程复验，打包时刻另见 Git 与包外回执。实际为 Dell Precision 7760、openSUSE Tumbleweed 20261216、Xeon W-11855M 6核12线程。内存30 GiB，开始可用18 GiB，交换已用约10 GiB。/home 容量922 GiB，开始可用499 GiB。桌面、浏览器、编辑器及其他任务运行中，未中断。RTX A4000 Laptop 8192 MiB，初测占51 MiB，空闲约8141 MiB，驱动620.85.02，驱动支持 CUDA 13.5。未见 nvcc。媒体环境 PyTorch 2.13.0+cu130 能识别 GPU，实有 CUDA 13 运行库。CTranslate2 4.8.2 试大模型缺 libcublas.so.12，7.50秒后终止，未改驱动。

系统 Python 3.13.18，复用 media-ai 的 Python 3.11.16、faster-whisper 1.2.1。缓存含 base、small、medium、large-v3 等，实用 small 版本目录见05。每个进程3线程，降低调度优先级，最多两个转写进程并行，180秒一块，CPU int8。C 首跑251.73秒，D 首跑167.32秒，A1 首跑65.28秒，A21 首段有缓存但进程早停，重跑利用缓存再用11.55秒，首段无完整计时，不将续跑记为全程。成功记录中最大单进程常驻约866584 KiB。时段有重合，不能把各数相加当作墙钟时间。共处理 1472.237574+740+300+240 秒，容器边界有毫秒级差异，测试重复片段不计。音轨合计17581365字节，图约12.8 MB，封装前整个外部目录约34 MB。未下载新权重、付费或上传原片。未实测电耗和所有网络流量。

FFmpeg、ffprobe 8.1.3，Poppler 26.12.0，Pillow 12.3.0，NumPy 2.4.6。已有 EasyOCR 1.7.2，常用模型目录未见就绪权重，未见 Tesseract 命令，实用 libtesseract 5.5.5 和现有 eng.traineddata。Typst 0.15.1、Noto Sans CJK SC，九份十二页，灰度逐页检查见16。

## 复核分工

1. 首个真实 C 样本为前360秒，167条转写、7帧、7次 OCR。237–269秒候选窗连接第38格与语句，核算 $2\times100+1=201$ 后才扩展。全课和第二轮按窗口处理。抽帧是预览图格，未声称取得连续原片。另用 C 240秒起的12秒音频试选段、教材 PDF 73–84页试文字层，两次提取一致。无真实字幕。合成夹具仅用于测试 SRT、WebVTT、JSON、三秒影片、抽帧、音频与时间匹配。
2. 自动检查见 logs/完整校验.txt。test_study.py 依次拒绝异版、串集、时间错序重叠越界、缺段重复、未核 OCR、负号丢失、分母或根式条件遗漏、二手冒充、目录推断、独答泄题、虚报提分。另测摘要变动、三种字幕、恢复及错绑标注。烟雾测试独立。verify.py 校验实际目录、课次、窗口与格号、文件哈希、行号、跨表引用及 PDF 页型角色。只检本轮选定观察窗缺号，不把未采样的空档称作缺失授课。
3. math_check.py 用 SymPy 1.14.0 另建表达式，核正逆运算、条件、两版答案、诊断及降阶重点题，另对 M16、36、18 逐字规范回归。字符归一仅处理兼容字形、空白和减号，绝不从 OCR 自动推断符号。防泄题、结果措辞和丢条件测试针对已知模式，不能识别所有同义表达。
4. 人工逐式核负号、括号、分式、指数与下标、根号范围、绝对值、连等变形、恒等量词、定义域、大小方向、开闭端点、坐标和反例。对数底数没有进入已核例项。二次根式须同时验非负；互补根式的可行集仅两点；参数题须查常数项；图端不清不作完整判断。原题版面、语义、同屏先后、是否给出提示、师生分发和预览留白仍靠人工判断。无逐字听校、实印、学生记录或效果证据。
