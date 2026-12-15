# GPT6.3Astra-AI文旅

**简体中文 · [English README](README.en.md)**

[下载 Codex 技能 ZIP](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/manifest-wenlvbaokuan.zip) · [三种安装方法与调用示例](#skill) · [在展厅试写指令](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/#skill)

## 这里是云南 · YUNNAN

**[中文展厅](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/) · [English](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en)**　·　[187 镜与提示词](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/#shots)　·　[制作流程](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/#making)　·　[下载完整工程](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/#downloads)

默认显示中文。点选「EN」可切换到英文，分享链接时会保留语言。下载区提供两版影片各自的中英文教程与提示词 TXT，原始工程和 PDF 保持发行时的内容。

点击「播放全片」观看三分钟版。播放时点「查看当前分镜」，即可阅读运镜说明、复制提示词或打开无字原图。在分镜区切换到 20 秒版，即可观看短片并查看对应的 39 镜。

[![洱海岸线，三分钟版开场](yunnan/180s/stills/001.jpg)](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-1080p.mp4)

**[下载三分钟高清成片](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-1080p.mp4)　·　[下载 20 秒短版](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-20s-1080p.mp4)　·　[浏览 18 页分镜册](yunnan/180s/atlas.pdf)　·　[全部发行附件](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/tag/yunnan-v1.0.0)**

从洱海岸边的水杉到元阳梯田，从鲜花饼的酥皮到抚仙湖的水面，画面下方的弧线串起全片。三分钟版为云南 16 个州市各安排一个开篇镜头，随后让 129 个县级行政区各自出镜。短版用 39 个镜头展示这套构图和剪辑方法。

| [元阳 · 哈尼梯田](yunnan/180s/chapters/05.md) | [大理 · 白族扎染](yunnan/180s/chapters/13.md) | [德钦 · 梅里雪山](yunnan/180s/chapters/16.md) |
|:---:|:---:|:---:|
| ![元阳梯田](yunnan/180s/stills/061.jpg) | ![大理扎染](yunnan/180s/stills/120.jpg) | ![梅里雪山](yunnan/180s/stills/146.jpg) |

<a id="skill"></a>
## 用 Codex 制作你的家乡宣传片

**[下载技能 ZIP · 24 KB](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/manifest-wenlvbaokuan.zip) · [在展厅安装并试写指令](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/#skill) · [查看 7 个源文件](skills/manifest-wenlvbaokuan)**

`manifest-wenlvbaokuan` 把云南片的弧线匹配、远近景交替和首尾循环用到新的目的地。比如拍杭州时，可以让西湖的桥拱接上茶园的轮廓，再切到采茶人的指尖。技能包只含制作说明与程序。要重新剪辑云南原片，请下载下方的影片工程。

### 安装，三种方式选一种

1. **用 Codex 安装**。在[展厅技能区](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/#skill)点「在 Codex 中安装」，检查桌面端预填的内容后发送。若浏览器没有打开应用，把下面这一行贴到 Codex 对话里。

   ~~~text
   $skill-installer 请用 Git 稀疏检出安装 https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/tree/main/skills/manifest-wenlvbaokuan ，如果已有同名技能就停止。
   ~~~

2. **用 ZIP 安装**。解压后将整个 `manifest-wenlvbaokuan` 文件夹放到 `~/.agents/skills/`。在 Windows 上可用 `%USERPROFILE%\.agents\skills\`。请确认 `SKILL.md` 在技能目录的第一层，旁边有 `agents`、`references`、`scripts`。不要只复制一个 Markdown 文件。
3. **用终端安装**。如果本机有 Git、Python 3 和 Codex 的内置安装脚本，可在 macOS 或 Linux 执行一条命令，只检出技能需要的目录。

   ~~~bash
   python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" --repo VR-Jobs/GPT6.3Astra-AI-WenLv --path skills/manifest-wenlvbaokuan --method git
   ~~~

已有同名技能时先核对版本，别把两份装到不同目录。安装后新建对话，输入 `$manifest-wenlvbaokuan`。若找不到，检查解压时是否多套了一层目录，再重启 Codex。也可查看 [Codex 技能文档](https://developers.openai.com/codex/skills/)。

### 第一次调用

只想看效果时，先复制这一行。它会生成文字方案，无需渲染环境。

~~~text
$manifest-wenlvbaokuan 杭州，先做 10 秒精选版，只要中英文分镜和逐镜提示词，不生成图片或视频。
~~~

| 目标 | 发给 Codex 的指令 |
|---|---|
| 城市，按区县选题 | `$manifest-wenlvbaokuan 杭州` |
| 省份，逐地核对 | `$manifest-wenlvbaokuan 四川省，覆盖每个市州与区县，时间不够就分卷。` |
| 国家，按一级行政区分章 | `$manifest-wenlvbaokuan 意大利，每章加入代表城市和一种当地生活场景。` |
| 精确时长 | `$manifest-wenlvbaokuan 重庆，严格 20 秒、39 镜、600 帧。` |

默认制作 180 秒、1920 × 1080、30 fps 的横屏片。参考短版为 607 帧，约 20.23 秒。Codex 负责查证地点、准备分镜和合规素材、运行脚本。实际成片取决于素材、授权、可用媒体工具与本机环境。安装技能不会自动开通外部服务。

### 不用视频素材，跑一次排片

从仓库根目录用 Python 3.10+ 运行下列命令。[示例港](examples/brief.json)为虚构练习，使用独立的练习目录，重复运行会重写其中的同名文件。

~~~bash
mkdir -p practice
cp examples/brief.json practice/
(cd practice && python3 -B ../skills/manifest-wenlvbaokuan/scripts/film.py plan)
~~~

预期得到 4 镜、300 帧。先读 `practice/timeline.json`，再对照 `coverage.csv`、`prompts-zh.md`、`prompts-en.md` 和两份 SRT。练习只验证镜头与输入清单的对应关系，地区清单和选题仍需单独查证。

准备好授权素材后，按[导演手册](skills/manifest-wenlvbaokuan/references/director.md)和[工程规范](skills/manifest-wenlvbaokuan/references/pipeline.md)填写真实来源，在工程目录放入 `assets/`，把命令末尾的 `plan` 改为 `render`。渲染需要支持 libx264 的 FFmpeg、FFprobe、C++17、pkg-config、Cairo、FreeType 和中英文字体。使用内置配乐还需要 NumPy。非 macOS 环境可设置 `ZH_FONT`、`EN_FONT` 和 `FONT_INDEX`。输出含 `film.mp4`、`board.jpg`、`probe.json` 和独立的 `project.zip`。

技能 ZIP 的 SHA-256 为 `9230550902e2f92f7ee774e1bb7004a3fcdf4ca822b90bdd8323dc02803d589e`。

## 观看与下载

三份视频均为 1920 × 1080、30 帧/秒的 H.264 MP4，带中英文画面标题和 48 kHz 立体声配乐，无旁白。无需登录 GitHub，点击下方链接即可下载。

第一次学习制作流程，可以先看[短版 39 镜图解](yunnan/20s/shots.md)，再读[三分钟版逐镜制作笔记](yunnan/180s/work/guide.txt)。想动手改一镜，可以跟着下文的「个旧 · 锡器」示例操作。

| 成片 | 时长 | 镜头 | 用途 |
|---|---:|---:|---|
| [三分钟高码率版 · 158.4 MiB](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-1080p.mp4) | 03:00 | 148 | 放映、审片和截帧 |
| [三分钟精简文件版 · 97.2 MiB](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-1080p-compact.mp4) | 03:00 | 148 | 保留全部画面、音轨和章节，便于传输 |
| [20 秒短版 · 34.9 MiB](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-20s-1080p.mp4) | 00:20.23 | 39 | 快速看完构图、节奏和首尾衔接 |

**整套下载**　[三分钟独立工程 ZIP](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-source.zip) · [短版独立工程 ZIP](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-20s-source.zip) · [中文全称外挂字幕](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-full-names.srt) · [附件校验值](yunnan/SHA256SUMS.txt)

原始工程包可以单独解压使用。仓库主分支保留了两套解包后的源码和素材，成片 MP4 与原始 ZIP 作为发行附件保存。克隆仓库会带上展厅的两份 1080p 播放版，发行版原片和 ZIP 仍须单独下载。

## 按州市找到家乡

点击下表的州市名称，可查看每个镜头的成片截图、出入点、原图、生成提示词和后期动作。按县名查找时，打开[逐地时间码表](yunnan/180s/work/index.csv)，搜索行政区全称。片头从 00:00 开始，尾声从 02:55 开始。

| 州市分镜 | 起点 | 县级镜头数 | 片中风物选摘 |
|---|---:|---:|---|
| [昆明市](yunnan/180s/chapters/01.md) | 00:03 | 14 | 鲜花饼、红嘴鸥、红土地 |
| [昭通市](yunnan/180s/chapters/02.md) | 00:21 | 11 | 乌蒙云海、苹果、金沙江 |
| [曲靖市](yunnan/180s/chapters/03.md) | 00:35 | 9 | 蒸饵丝、南城门、黑颈鹤 |
| [文山壮族苗族自治州](yunnan/180s/chapters/04.md) | 00:47 | 8 | 喀斯特峰林、三七、普者黑 |
| [红河哈尼族彝族自治州](yunnan/180s/chapters/05.md) | 00:57 | 13 | 红河湾、滇越铁路、哈尼梯田 |
| [玉溪市](yunnan/180s/chapters/06.md) | 01:13 | 9 | 抚仙湖岸、抚仙湖底、芒果 |
| [西双版纳傣族自治州](yunnan/180s/chapters/07.md) | 01:25 | 3 | 亚洲象、星光夜市、热带雨林 |
| [普洱市](yunnan/180s/chapters/08.md) | 01:31 | 10 | 茶山、熟茶、景迈山 |
| [临沧市](yunnan/180s/chapters/09.md) | 01:43 | 8 | 茶叶、滇红、大雪山 |
| [德宏傣族景颇族自治州](yunnan/180s/chapters/10.md) | 01:53 | 5 | 孔雀、勐焕大金塔、犀鸟 |
| [保山市](yunnan/180s/chapters/11.md) | 02:01 | 5 | 高黎贡山、热海、稻田 |
| [楚雄彝族自治州](yunnan/180s/chapters/12.md) | 02:09 | 10 | 火把节、彝绣、恐龙化石 |
| [大理白族自治州](yunnan/180s/chapters/13.md) | 02:21 | 12 | 崇圣寺三塔、白族扎染、无量山冬樱 |
| [丽江市](yunnan/180s/chapters/14.md) | 02:35 | 5 | 灯火、大研古城、玉龙雪山 |
| [怒江傈僳族自治州](yunnan/180s/chapters/15.md) | 02:43 | 4 | 大峡谷、峡谷吊桥、丙中洛 |
| [迪庆藏族自治州](yunnan/180s/chapters/16.md) | 02:49 | 3 | 青稞、滇金丝猴、梅里雪山 |

县级镜头覆盖 17 个市辖区、18 个县级市、65 个县和 29 个自治县。每个县级镜头占 1 秒或 1.5 秒。精确时间码使用“时、分、秒、帧”，例如第 63 镜澄江的入点 `00:01:14:15` 对应第 74.5 秒。逐帧剪辑时，出点归下一镜。

## 分镜、提示词和素材

| 资料 | 三分钟版 | 20 秒短版 |
|---|---|---|
| 分镜 | [148 镜总览](yunnan/180s/work/frames.jpg) · [分镜册 PDF](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-atlas.pdf) | [39 镜图解](yunnan/20s/shots.md) · [总览图](yunnan/20s/project/frames.jpg) |
| 制作教程 | [从分配时长到逐镜运动](yunnan/180s/work/guide.txt) · [下载 TXT](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-prompts.txt) | [29 页图文教程](yunnan/20s/making-of.pdf) · [可编辑 DOCX](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-20s-making-of.docx) · [中文逐镜提示词](yunnan/20s/guide.txt) |
| 图像生成原词 | [基础 16 组](yunnan/180s/work/prompts.txt) · [新增 41 组](yunnan/180s/work/new-prompts.txt) | [基础 16 组](yunnan/20s/project/prompts.txt) |
| PNG 原图 | [57 张原图](yunnan/180s/work/plates) | [16 张原图](yunnan/20s/project/plates) |
| 时间线与字幕 | [剪辑表](yunnan/180s/work/shots.tsv) · [全称 SRT](yunnan/180s/work/full-names.srt) · [章节表](yunnan/180s/work/chapters.txt) | [剪辑表与中英标题](yunnan/20s/project/shots.tsv) |
| 音乐 | [配乐 WAV](yunnan/180s/work/Yunnan.wav) · [编曲](yunnan/180s/work/score.py) · [单音采样](yunnan/180s/work/orchestra) | [配乐 WAV](yunnan/20s/project/Yunnan.wav) · [编曲](yunnan/20s/project/score.py) · [单音采样](yunnan/20s/project/orchestra) |
| 验证记录 | [高码率](yunnan/180s/work/QA.json) · [精简版](yunnan/180s/work/QA-view.json) | [短版](yunnan/20s/project/QA.json) |

### 示例 · 找到并修改一个镜头

以[红河州第 50 镜「个旧 · 锡器」](yunnan/180s/chapters/05.md)为例。

1. 在[时间线第 50 行](yunnan/180s/work/shots.tsv#L50)找到起始帧 `1800` 和画面编号 `V412`，即全片第 60 秒。
2. 打开 [V41.png](yunnan/180s/work/plates/V41.png)。末位 `2` 表示下格，`0` 和 `1` 分别表示上格和中格。更换锡壶画面时保留宁洱和鹤庆两格，避免影响其他镜头。
3. 在[新增提示词](yunnan/180s/work/new-prompts.txt)中搜索 `V41.png`。这一组的通用构图指令决定留白和弧线，`BOTTOM third` 描述锡壶。需要精确还原已交付画面时，直接沿用原 PNG。
4. 调整题字时，修改 `shots.tsv` 第四、五列。运镜和光效由 [film.cpp](yunnan/180s/work/film.cpp) 控制。先输出分镜总览检查题字和主体位置，再导出整片。

## 在 macOS 重新渲染

工程使用 C++、Python 与 FFmpeg。准备好 Xcode 命令行工具、pkg-config、Cairo、FreeType、支持 libx264 的 FFmpeg、FFprobe 和 Python 3。系统字体使用宋体与 DIN Condensed Bold，路径见各版 `film.cpp`。仓库未附系统字体。

以下命令从仓库根目录运行。建议在工作副本中操作，脚本会重新生成同名时间码、检查报告或视频文件。

~~~bash
# 三分钟版，先预览分镜，再输出高码率 MP4
bash yunnan/180s/work/build.sh board
bash yunnan/180s/work/build.sh

# 三分钟版，两遍编码输出较小的 MP4
bash yunnan/180s/work/compact.sh

# 20 秒短版
bash yunnan/20s/project/build.sh
~~~

高码率版和精简版分别写入 `yunnan/180s/Yunnan180.mp4`、`yunnan/180s/Yunnan-view.mp4`。短版写入 `yunnan/20s/Yunnan.mp4`。若下载的是独立 ZIP，解压后从 `work` 或 `project` 目录执行 `bash build.sh`。

<details>
<summary>重做配乐、核对成片和更新分镜册</summary>

已有 WAV 可以直接用于渲染。改编配乐时需要 NumPy 和 SciPy，生成分镜册另需 ReportLab。在仓库根目录执行以下命令，先生成配乐，再生成使用该配乐的影片。

~~~bash
python3 yunnan/180s/work/score.py
bash yunnan/180s/work/build.sh
python3 yunnan/180s/work/check.py
(cd yunnan/180s && python3 atlas.py)
~~~

三分钟版的检查脚本会从 MP4 重新解码画面，并核对时长、章节、切点和行政区名单。精简版导出后用 `python3 yunnan/180s/work/check_view.py` 单独检查。短版改编配乐时运行 `python3 yunnan/20s/project/score.py` 后再渲染。

[三分钟工程说明](yunnan/180s/work/README.md) · [短版工程说明](yunnan/20s/project/README.md)

</details>

## 素材来源与使用说明

- 本片使用内置 ImageGen 生成的概念画面和程序动画。建筑、地貌、物产与民俗细节经过艺术化处理，正式对外宣传前建议由当地人员复核。
- [参考推文](https://x.com/Yj0029/status/2132316768463184161)用于研究弧形构图、切换方式和声音节奏。工程未收录该视频或原声。
- 两套工程共用同一组 50 个管弦乐单音采样，来自 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)。[采样文件对照表](yunnan/180s/work/orchestra/map.json)保留原始路径。CC0 许可适用于这组采样。
- [区划核对表](yunnan/180s/work/divisions.json)记录片中地名和隶属关系。地方特色选题资料见[工程说明的来源部分](yunnan/180s/work/README.md#来源)。


## 维护 GitHub Pages

展厅使用 `main` 分支下的 [docs](docs) 目录，包含本地字体、剧照和支持快进的网页视频。修改分镜、底图提示词或教程后，在仓库根目录执行 `python3 tools/build_site_data.py`，再核对 [双语文稿](tools/lang)，运行 `python3 tools/build_languages.py` 和 `python3 tools/check_languages.py`，检查生成的剧照、脚本和四份 TXT，再提交更新。更新影片时请保持 30 fps 和原时间线，以便按镜号定位。片名字体为 [Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng) 的六字子集，附 [SIL 开放字体许可](docs/OFL.txt)。
