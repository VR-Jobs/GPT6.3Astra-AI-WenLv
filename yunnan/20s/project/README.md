# 这里是云南 · YUNNAN

这是一支 20.23 秒的云南旅游概念短片。洱海岸线、泸沽湖日出、普洱茶山、米线碗沿和元阳梯田依次接续同一条弧线。最后，雪山上的「这里是」接回湖岸上的「云南」。

画面以云南景物为创作主题，采用内置 ImageGen 生成的概念图及程序动画。地貌、建筑、物产和动物均为艺术化表达。成片没有使用现场实拍镜头。参考片仅用于分析造型、节奏、声音层次和切换帧号，工程未附原视频或原音轨。

## 修改和导出

- 先看 frames.jpg。各镜头按从左到右、从上到下排列，每格来自交付 MP4 的对应镜头中段。
- 在 shots.tsv 第四、五列改中英文字幕。文件采用 UTF-8，列之间用制表符分隔。前三列依次为起始帧号、底图编号、弧顶在原图中的高度比例。第一个画面从第 0 帧开始。调整切点时还要检查 score.py 中的配乐分组。
- plates/ 内的 B、C、D 和 P 是独幅图。E 至 O 各有三幅，编号后缀 0、1、2 分别对应上、中、下三格。A 是生成无骑手湖岸 P 时使用的参考底图。prompts.txt 保存了逐幅生成提示词。
- film.cpp 控制摄影机、字幕、飞鸟、水光、花瓣、蒸汽等。cycles.h 控制骑手的路线、踩踏动作和投影。
- Yunnan.wav 为 48 kHz 立体声配乐，视频混音时降低 4.3 dB。score.py 保存了音符、配器、节奏和混响设置，orchestra/ 保存了所用单音采样和文件对照表。
- QA.json 记录了视频参数、实测切点、响度和成片 SHA-256。镜头对照依据为 https://x.com/Yj0029/status/2132316768463184161 。

## 在 macOS 重新制作

使用带有 clang++ 的 macOS、Cairo、FreeType、pkg-config 和带 libx264 的 FFmpeg。字体使用系统宋体 Songti.ttc 和 DIN Condensed Bold.ttf，路径见 film.cpp。工程不附系统字体。仅在改动配乐时需要安装 Python 3、NumPy 和 SciPy。

进入解压后的 project 目录，按需运行命令。

- 预览镜头排布用 `bash build.sh board`，输出到上一级目录的 board.jpg。
- 修改配乐后用 `python3 score.py` 重新生成 Yunnan.wav。
- 完整导出用 `bash build.sh`，输出到上一级目录的 Yunnan.mp4。再次运行会覆盖上次导出，请先保存需要保留的版本。

## 单音采样

管弦乐采样选自 [Versilian Studios Chamber Orchestra Community Edition](https://github.com/sgossner/VSCO-2-CE)，版本 440300901dfe9275fd84e0b7763af1f8443ae62e，项目采用 CC0 1.0。录音由 Sam Gossner 和 Simon Dalzell 完成，采样剪辑由 Elan Hickler / Soundemote 完成。
