# 工具取舍与实际试验

以下是 R1 的实测记录，F1 未重取或重装。只在外部目录只读评估，未安装第三方项目、调用账户或生成远程笔记。修订号与本次耗时见 logs/upstream.log，纯函数实测见 logs/offline.log。大小为浅克隆刚完成的字节，包含 Git 元数据。没有许可文件时不据介绍复制代码。

|公开仓库与修订|文档、代码和许可|本次能证实什么|
|---|---|---|
|https://github.com/qgeng1465/bilibili-video-downloader|连接器未给可用信息，公开仓库 API 返回404，禁交互浅克隆失败。无可核修订，许可、格式、依赖、模型、硬件均未知|1.853秒，未留成功克隆。不能判断项目已删或转私有，未测字幕、分集、Markdown及数学质量|
|https://github.com/Air000000/bilibili-content 16d2aef488234eebd39d21df29108ad76befe100|README 未指定许可，未见独立许可。Python 3.10+，requests、dotenv、openai-whisper，支持 BV/链接、WAV、文字与元数据 JSON。fetch_subtitle.py 载入环境、要求账户信息。transcribe_whisper.py 默认 CUDA，可指定 CPU，模型需另备|克隆2.104秒，132761字节。只用语法树取两个纯函数，隔离顶层环境加载。C 链接解析正确，971.889秒格式化为16:11，丢亚秒。耗时约0.006秒。未跑联网、整轨、数学转写，未测显存|
|https://github.com/ling101w/lecture-notes 560fb5e23505686e3c7afca89bad1517a4ffa3d6|README 末称 MIT，未见独立 LICENSE。视频链接/本地音画及课件，yt-dlp、WhisperX、可选说话人、OpenCV、Marker/Surya，转写有 CPU int8 与 CUDA float16 分支。远程讲义路径需 API，导出 Markdown、时间线 JSON、SRT 等|克隆3.403秒，206184字节。只离线运行 modules/align.py，合成3个事件约0.009秒；2秒语句竟配到67秒第一张图。后两项章节切换正常。未做整机安装、模型、OCR 或数学准确率测量|

两项纯函数测试均为 CPU，无模型、无媒体输出。测到的时间不能外推为课程处理时间。既有本地工具胜在能独立保留原图、原文与审定式，处理时间、失败分支及版本见 17。真实 C 课发生“平方减一”转成无意义词、f 与负号相混、下标或括号不显等问题。英语 OCR 试读 C 的7格，未能独立恢复可靠整式。没有逐字真值集，不报识别率。遇到数学关键处，转写只索引，不直接改写进教材。
