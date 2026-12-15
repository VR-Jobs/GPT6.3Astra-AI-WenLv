# GPT6.3Astra · AI Travel Films

[简体中文](README.md) · **English**

[Download the Codex skill ZIP](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/manifest-wenlvbaokuan.zip) · [Install and try the skill](#skill) · [Build a prompt online](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#skill)

## This Is Yunnan

**[Watch the film](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en) · [Explore 187 shots](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#shots) · [Learn the process](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#making) · [Get the projects](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#downloads)**

[![The Erhai shoreline in the opening shot](yunnan/180s/stills/001.jpg)](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en)

Follow the curve of a tree-lined shore into a terraced hillside, a rose pastry and the rim of a lake. The three-minute cut opens each of Yunnan’s 16 prefecture-level regions with its own scene, then visits all 129 county-level divisions. The short cut compresses the visual idea into 39 shots.

Choose **Watch film** and then **Explore this shot** to read camera notes, copy prompts or inspect the clean plate. Switch editions in **Shots & prompts**. The site defaults to Chinese and retains the language in shared URLs. Both editions have downloadable English guides. Original PDFs and production notes retain their original language.

<a id="skill"></a>
## Make a film about a new destination

**[Skill ZIP · 24 KB](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/manifest-wenlvbaokuan.zip) · [Open the interactive guide](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#skill) · [Browse the seven source files](skills/manifest-wenlvbaokuan)**

`manifest-wenlvbaokuan` brings the Yunnan film’s match cuts, shifts of scale and continuous loop to another place. For Hangzhou, the arch of a bridge might cut to rows of tea bushes, then to a picker’s fingertips. The skill includes instructions and scripts. Get the separate [film projects](#downloads) to re-edit Yunnan itself.

### Install once

Choose one method. Check for an existing copy before installing.

1. **In Codex** — Choose **Install in Codex** on the [skill page](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#skill). Review the draft in the desktop app and send it. If your browser cannot open the app, paste this into a Codex chat.

   ~~~text
   $skill-installer Install https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/tree/main/skills/manifest-wenlvbaokuan using Git sparse checkout. Stop if already installed.
   ~~~

2. **From the ZIP** — Extract the entire `manifest-wenlvbaokuan` folder into `~/.agents/skills/` or `%USERPROFILE%\.agents\skills\` on Windows. The first level inside the skill folder should contain `SKILL.md`, `agents`, `references` and `scripts`.
3. **From a terminal** — On macOS or Linux with Git, Python 3 and the bundled Codex installer, use sparse checkout to retrieve the skill.

   ~~~bash
   python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" --repo VR-Jobs/GPT6.3Astra-AI-WenLv --path skills/manifest-wenlvbaokuan --method git
   ~~~

Start a new Codex chat and type `$manifest-wenlvbaokuan`. If the skill is missing, check for a nested folder and restart Codex. See the [Codex skills guide](https://developers.openai.com/codex/skills/) and [desktop deep links](https://developers.openai.com/codex/app/commands/#deep-links).

### Try your first prompt

This first exercise works without footage or a rendering toolchain.

~~~text
$manifest-wenlvbaokuan Hangzhou. Plan a 10-second highlights cut. Give me only a Chinese and English storyboard and per-shot prompts. Do not generate images or video.
~~~

| Scope | Paste into Codex |
|---|---|
| City | `$manifest-wenlvbaokuan Hangzhou` |
| Province | `$manifest-wenlvbaokuan Sichuan Province. Cover each prefecture and county-level division. Split into volumes if needed.` |
| Country | `$manifest-wenlvbaokuan Italy. Organize by first-level divisions. Include a city and a scene of daily life in each chapter.` |
| Exact duration | `$manifest-wenlvbaokuan Chongqing. Exactly 20 seconds, 39 shots and 600 frames.` |

The default is a three-minute 1920 × 1080 landscape film at 30 fps with bilingual titles and music. The reference short cut uses 607 frames, about 20.23 seconds. Codex researches the locations, designs shots and assembles cleared assets. Rendering depends on available media, permissions and tools. No paid service is included.

### Run the planner without footage

Use Python 3.10+ from the repository root. [Example Port](examples/brief.json) is fictional. Use a fresh practice directory as repeating this exercise replaces files with matching names.

~~~bash
mkdir -p practice
cp examples/brief.json practice/
(cd practice && python3 -B ../skills/manifest-wenlvbaokuan/scripts/film.py plan)
~~~

Expect **4 shots and 300 frames**. Compare `practice/timeline.json` with `coverage.csv`, `prompts-zh.md`, `prompts-en.md` and the two SRT files. Coverage is measured against the supplied list. Verify the list and each local subject independently.

To render, edit the brief and replace the example sources with genuine credits. Each entry in `units` needs an ID, a Chinese and English name, and a source. Each body shot references a unit and supplies a title, visual description and movement in both languages. Keep the opening action continuous. Put its cut in `hero.opening_exit` so the last frame can flow straight back into the first.

Place cleared media in `practice/assets/`. The example expects `loop.mp4`, `dock.png` and `evening.png`. The loop must cover both end and opening shots, in that order. Use opaque 16:9 PNGs or pre-trimmed videos. Replace `plan` with `render` in the command above. This writes `film.mp4`, `board.jpg`, `probe.json` and a separate `project.zip`.

Rendering needs FFmpeg with libx264, FFprobe, C++17, pkg-config, Cairo, FreeType and suitable Chinese and Latin fonts. Override `ZH_FONT`, `EN_FONT` and `FONT_INDEX` outside the default macOS setup. The synthesized score requires NumPy. To use your own mix, supply `assets/music.wav` and a `music_credit` field. See the [direction notes](skills/manifest-wenlvbaokuan/references/director.md) and [pipeline specification](skills/manifest-wenlvbaokuan/references/pipeline.md) in Chinese.

Skill ZIP SHA-256 · `9230550902e2f92f7ee774e1bb7004a3fcdf4ca822b90bdd8323dc02803d589e`

## Downloads

All cuts are 1080p H.264 at 30 fps with bilingual on-screen titles, 48 kHz stereo music and no narration.

| Film | Runtime | Shots | Use |
|---|---:|---:|---|
| [High bitrate · 158.4 MiB](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-1080p.mp4) | 03:00 | 148 | Screening and frame review |
| [Compact · 97.2 MiB](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-1080p-compact.mp4) | 03:00 | 148 | Smaller transfer, same timeline and chapters |
| [Short · 34.9 MiB](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-20s-1080p.mp4) | 00:20.23 | 39 | Match cuts and loop study |

| Resources | Three minutes | Short cut |
|---|---|---|
| Standalone project | [ZIP](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-180s-source.zip) | [ZIP](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/download/yunnan-v1.0.0/Yunnan-20s-source.zip) |
| English guide and prompts | [TXT](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/guide-180-en.txt) | [TXT](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/guide-20-en.txt) |
| Storyboards | [Overview](yunnan/180s/work/frames.jpg) · [Atlas](yunnan/180s/atlas.pdf) | [Shot notes](yunnan/20s/shots.md) · [Overview](yunnan/20s/project/frames.jpg) |
| Clean plates | [57 PNGs](yunnan/180s/work/plates) | [16 PNGs](yunnan/20s/project/plates) |
| Generation prompts | [Base](yunnan/180s/work/prompts.txt) · [Additional](yunnan/180s/work/new-prompts.txt) | [Base](yunnan/20s/project/prompts.txt) |
| Timeline | [TSV](yunnan/180s/work/shots.tsv) · [Full names SRT](yunnan/180s/work/full-names.srt) | [TSV](yunnan/20s/project/shots.tsv) |
| Score | [WAV](yunnan/180s/work/Yunnan.wav) · [Code](yunnan/180s/work/score.py) | [WAV](yunnan/20s/project/Yunnan.wav) · [Code](yunnan/20s/project/score.py) |
| Review | [High bitrate](yunnan/180s/work/QA.json) · [Compact](yunnan/180s/work/QA-view.json) | [Short](yunnan/20s/project/QA.json) |

[All film releases](https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/releases/tag/yunnan-v1.0.0) · [Film checksums](yunnan/SHA256SUMS.txt)

## Find a region

Chapter links open the original Chinese notes. Search the [English shot browser](https://vr-jobs.github.io/GPT6.3Astra-AI-WenLv/?lang=en#shots) by name or number, or consult the [timecode index](yunnan/180s/work/index.csv).

| Chapter | Start | County shots | Subjects |
|---|---|---:|---|
| [Kunming](yunnan/180s/chapters/01.md) | 00:03 | 14 | Rose pastries and gulls |
| [Zhaotong](yunnan/180s/chapters/02.md) | 00:21 | 11 | Clouds and apples |
| [Qujing](yunnan/180s/chapters/03.md) | 00:35 | 9 | Rice noodles and cranes |
| [Wenshan](yunnan/180s/chapters/04.md) | 00:47 | 8 | Karst peaks and Puzhehei |
| [Honghe](yunnan/180s/chapters/05.md) | 00:57 | 13 | Railway and rice terraces |
| [Yuxi](yunnan/180s/chapters/06.md) | 01:13 | 9 | Fuxian Lake and mangoes |
| [Xishuangbanna](yunnan/180s/chapters/07.md) | 01:25 | 3 | Elephants and rainforest |
| [Pu’er](yunnan/180s/chapters/08.md) | 01:31 | 10 | Tea and Jingmai Mountain |
| [Lincang](yunnan/180s/chapters/09.md) | 01:43 | 8 | Black tea and mountains |
| [Dehong](yunnan/180s/chapters/10.md) | 01:53 | 5 | Peacocks and hornbills |
| [Baoshan](yunnan/180s/chapters/11.md) | 02:01 | 5 | Hot springs and rice fields |
| [Chuxiong](yunnan/180s/chapters/12.md) | 02:09 | 10 | Torch Festival and embroidery |
| [Dali](yunnan/180s/chapters/13.md) | 02:21 | 12 | Three Pagodas and tie-dye |
| [Lijiang](yunnan/180s/chapters/14.md) | 02:35 | 5 | Dayan and Jade Dragon Snow Mountain |
| [Nujiang](yunnan/180s/chapters/15.md) | 02:43 | 4 | Gorge and suspension bridge |
| [Diqing](yunnan/180s/chapters/16.md) | 02:49 | 3 | Barley and Meili Snow Mountain |

### Edit a shot

Find [shot 50, Gejiu tinware](yunnan/180s/work/shots.tsv#L50). Frame 1800 is one minute in. The code `V412` selects the bottom panel of [V41.png](yunnan/180s/work/plates/V41.png). Keep the upper panels intact. Find `V41.png` in the [prompt file](yunnan/180s/work/new-prompts.txt) and read the bottom-third instructions. Columns four and five contain titles. [film.cpp](yunnan/180s/work/film.cpp) controls camera movement and light. Render an overview before the full film.

## Rebuild the original films on macOS

Install Xcode command-line tools, the rendering dependencies above and Python 3. The original films use Songti and DIN Condensed Bold. Work on a copy because these scripts write new outputs.

~~~bash
bash yunnan/180s/work/build.sh board
bash yunnan/180s/work/build.sh
bash yunnan/180s/work/compact.sh
bash yunnan/20s/project/build.sh
~~~

The results are `yunnan/180s/Yunnan180.mp4`, `yunnan/180s/Yunnan-view.mp4` and `yunnan/20s/Yunnan.mp4`. In an extracted project, run `bash build.sh` inside `work` or `project`.

For the original soundtrack use NumPy and SciPy. The atlas needs ReportLab. Existing WAVs can be reused.

~~~bash
python3 yunnan/180s/work/score.py
bash yunnan/180s/work/build.sh
python3 yunnan/180s/work/check.py
(cd yunnan/180s && python3 atlas.py)
~~~

Run `python3 yunnan/180s/work/check_view.py` after rebuilding the compact edition. The original short score lives in `yunnan/20s/project/score.py`.

## Credits and use

ImageGen concept art and procedural effects interpret landscapes and cultural details. Request local review before a public campaign. The [reference post](https://x.com/Yj0029/status/2132316768463184161) informed the pacing and curved compositions. Its footage and audio are excluded.

The original projects share 50 orchestral notes from [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e). CC0 applies to those samples. See the [sample map](yunnan/180s/work/orchestra/map.json), [division list](yunnan/180s/work/divisions.json) and [local sources](yunnan/180s/work/README.md#来源).

## Maintain the site

Pages serves [docs](docs) on main. Run `python3 tools/build_site_data.py`, review [translations](tools/lang), run `python3 tools/build_languages.py` and `python3 tools/check_languages.py`. Keep the 30 fps shot timing aligned with the web players. The Chinese title uses a subset of [Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng) under the [SIL Open Font License](docs/OFL.txt).
