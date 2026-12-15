# 这里是云南 · 三分钟版

1920 × 1080，30 fps，共 5400 帧。图像和音乐均可在本工程内调整，原推文仅用作风格参照。本工程由素材、时间线和渲染程序组成。使用 macOS 和命令行，文件夹里没有 Premiere 或剪映的工程文件。

## 从哪儿看

- 打开 frames.jpg 查看 148 幅成片中帧。按从左到右、从上到下的顺序排列。index.csv 给出入点、出点、中文全称、实际题字和画面编号。按 30 帧时间码显示，出点属于下一个镜头。
- guide.txt 收录详细制作步骤、逐镜提示词和完整英文原词。prompts.txt 存放 A 至 P 的原词，new-prompts.txt 存放新增 41 组提示词。生成器使用内置 ImageGen。画面经过程序构图、运动和渲染处理，主体多来自静态概念图。生成素材包括美术化的地貌、建筑、民俗、工艺品和动物，未逐一进行实地复核。
- full-names.srt 是可选的中文全称外挂字幕，适合审校或按地名检索。影片本身已压入中英文短标题。可直接静音更换配乐，片中没有旁白。
- 成片与图册单独提供。全片 16 个州市开篇，129 个互不重复的县级行政区镜头，片名镜头 3 个。MP4 的 18 个章节含片头与尾声。播放器支持章节时可跳转。短版保存在同一个云端文件夹，重建本片无需短版工程。

## 在 macOS 上重建

使用 clang++、pkg-config、Cairo、FreeType、带 libx264 的 FFmpeg 与 FFprobe。脚本还需 Python 3，重做配乐需 NumPy、SciPy，运行检查需 NumPy。中文字体使用系统宋体，英文为 DIN Condensed Bold。字体路径在 film.cpp，字体文件未随工程分发。

解压后在 work 目录中依次选择以下命令。输出默认在 work 上一级目录。再次执行会覆盖同名输出，改动前请保存现有版本。

1. 用 `bash build.sh board` 预览排布，输出 board.jpg。
2. 用 `python3 score.py` 重新编曲合成 Yunnan.wav。已附此次母带文件，不改音频时可以跳过这一步。
3. 用 `bash build.sh` 输出高码率版 Yunnan180.mp4。用 `bash compact.sh` 从原始画面分两遍编码，输出 Yunnan-view.mp4。两个脚本都会先运行 cues.py，更新时间码、全称字幕和 chapters.txt。
4. 用 `python3 check.py` 检查高码率版，生成 QA.json、中间图片目录 thumbs 和 frames.jpg。用 `python3 check_view.py` 检查精简版，生成 QA-view.json。章名与片段的约束按这版结构设定，改时长或增删镜头时请同步调整。
5. 导出分镜册需要先运行 check.py。回到 work 的上一级目录，用装有 ReportLab 的 Python 3 执行 `python3 atlas.py`，得到 Yunnan.pdf。分镜册的章节导语是手工写的，改顺序时也要同步更新。时间码和图片从工程读取。

## 如何编辑

- shots.tsv 没有表头。十列依次为起始帧、图片编号、原图弧顶高度占比、中文、英文、动效名、文字深浅（1 深 0 浅）、类别（0 县级 1 州市 2 片名）、行政区全称、所属州市或片名环节。
- plates 中 A 至 D、P 为独幅，E 至 O 与 V01 至 V41 为上下三联。末位 0、1、2 表示上、中、下三格。比如 V412 为 V41.png 下格。未采用的候选格随原始底图保留。换图后用 board 检查题字位置。
- film.cpp 控制字体、运镜、光线、水汽和局部动画，cycles.h 控制骑行和影子。配乐跟随切点，配器、音符、音色和混响均可在 score.py 修改。每拍 15 帧，每个音频采样点的位置根据帧号计算。
- 五个镜头采用线稿显色。QA 中的 ink_to_colour_frames_above_threshold 记录镜头内部色彩变化超过阈值的帧。script_transitions 为 147 个镜头边界。县级覆盖检查比对 divisions.json 和时间线的全称与上级隶属关系。不同软硬件和编解码器版本的结果可能存在差异。

## 来源

- 参考推文 https://x.com/Yj0029/status/2132316768463184161
- 区划地名网 2026 年云南名单 https://www.xzqh.org/show/china/53/2026.html
- 云南省民族宗教事务委员会自治地方资料 https://mzzj.yn.gov.cn/html/2015/dashiji_0626/9530.html
- 景谷和耿马的全称另对照云南司法行政网 https://sft.yn.gov.cn/tzgg/375399.jhtml
- 镇康阿数瑟 https://mzzj.yn.gov.cn/html/2024/mzwh_1017/4056201.html
- 通海银饰 https://www.tonghai.gov.cn/th/zhjs/20241030/562375.html
- 弥渡酸腌菜 https://culture.yunnan.cn/system/2022/11/22/032362120.shtml
- 维西滇金丝猴 https://nync.yn.gov.cn/html/2025/zhoushilianbo-new_1011/1421919.html
- 单音采样来自 Versilian Studios Chamber Orchestra Community Edition，版本 440300901dfe9275fd84e0b7763af1f8443ae62e，CC0 1.0。录音 Sam Gossner、Simon Dalzell，剪辑 Elan Hickler / Soundemote。详见 orchestra/map.json 以及 https://github.com/sgossner/VSCO-2-CE 。
