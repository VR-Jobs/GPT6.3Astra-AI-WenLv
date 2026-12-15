# 从地名到可重建工程

你负责填写所有字段。先在新目录建 brief.json 和 assets/。以下为最小的虚构结构演示，不得把示例地点或来源带入作品。两个语言槽始终先中文、后英文，字符串内不放制表符和换行。

```json
{
  "place": ["示例港", "Example Port"],
  "level": "city",
  "seconds": 10,
  "scope": "selection",
  "basis": "虚构小样。实际项目填区划口径、统计日期、清单出处及核对日期",
  "units": [
    {"id":"port-east","name":["东港区","East Harbour"],"source":"虚构示例，换成区划来源"}
  ],
  "hero": {
    "asset":"loop.mp4",
    "opening_exit":["沿码头边缘切到船舷","Match cut from the quay to the gunwale"],
    "visual":["清晨垂直俯拍，赤色码头向深青海面拱起，一艘白船从弧线左侧进入","Dawn overhead view of a russet quay curving into deep teal water, a single white boat entering from the left"],
    "action":["锁定机位，小船匀速沿外沿向右航行，尾迹缓慢展开","Hold the camera still as the boat moves right along the outer edge and its wake spreads"],
    "source":"演示素材，换成实际来源"
  },
  "body":[{
    "unit":"port-east",
    "title":["东港 · 船坞","EAST HARBOUR · DRY DOCK"],
    "asset":"dock.png",
    "chapter":true,
    "crest":0.46,
    "dark":false,
    "fx":"glint",
    "visual":["85 毫米侧逆光近摄，覆着细盐晶的弯曲船舷，低处露出两排铆钉，背景是深蓝阴影","85 mm backlit close-up of a curved gunwale dusted with salt, two low rows of rivets against navy shade"],
    "action":["沿船舷轻推，缝隙高光从左向右掠过，铆钉不移动","Ease in along the gunwale, catching a glint from left to right while the rivets stay fixed"],
    "source":"换成当地意象证据和画面来源或生成记录编号"
  }],
  "reveal":{
    "asset":"evening.png",
    "fx":"light",
    "visual":["暮色长焦，向上弯曲的堤岸边缘亮起暖灯，上半画面暗蓝而安静","Telephoto dusk view of amber lamps tracing a bowed sea wall under a quiet blue sky"],
    "action":["微微拉远，暖光从堤岸边缘透出","Pull back gently as warm light spills over the wall"],
    "source":"换成真实来源与许可记录"
  }
}
```

## 数据约定

- level 取 city、province 或 country。scope 取 complete 或 selection。完整的 units 来自独立名录，精选填入实际目标集合并声明范围。ID 用父级加单位代码，直辖、自治及同名地区不可合并。每个 body 镜头绑定一个 unit，多镜可共用同一单位。章节总览标 chapter=true，绑定上级自己的 ID。首尾和“这里是”不计入地区覆盖。
- seconds 默认 180。普通时长填不小于 10 的整数。参考版填字符串 "ref" 并提供 36 个正文镜头。20 加 36 镜得到精确 600 帧。其他整数时长按章首 45 帧、普通 30 帧保底，每次加 15 帧，余帧归最后一个正文镜头。查看实际时长，过长就补动作和细节。若装不下先核实清单和镜头分配，保留全域任务的独立镜头，说明分卷依据。
- hero 和 reveal 都要单独写。hero 自动共用片头片尾素材。hero.action 只描述持续的机位与运动，片头切出指令单独填 hero.opening_exit，省略则按首个正文标题生成。尾镜自动顺接首帧。reveal 只落“这里是 / THIS IS”。每份素材用不同文件名，使用 ASCII 字母、数字、短横线、下划线及小写 .png、.mp4、.mov 扩展名。避免同一素材改名复用。
- PNG 用无字、不透明的 16:9 单图，crest 为实测弧顶距上边缘的高度比例，默认 0.468，可接受 0.25–0.65。优先使构图接近目标，偏离过多会裁切。dark=true 选黑字。fx 默认 none，可按实景选 mist、light、water、drops、steam、glint、gulls、snow、sparks、flower 之一。不要给纪实镜头添加虚构物种。PNG 只支持预置推拉与局部效果，action 是摄影或生成指令，脚本不理解自然语言。
- 视频先剪好入点和画幅，按 30 fps 取前段，居中裁切，不用 crest 重定位。hero 必须连续覆盖尾镜加首镜，前段在片尾，后段在片头。素材声轨默认静音。需要同期声时先完成混音。
- 片长按 [start,end) 计帧。视频偏短时重新选片或调整剪点，不重复尾帧。按需要在生成或剪辑工具中逐镜落实 action，并把拍摄、生成、裁切、重做原因记在 generation-log.json。

## 命令与依赖

工作目录为工程目录。把 SKILL 指向实际技能根目录，安装在默认位置时执行以下命令。

```bash
SKILL="${CODEX_HOME:-$HOME/.codex}/skills/manifest-wenlvbaokuan"
python3 -B "$SKILL/scripts/film.py" plan
python3 -c 'import numpy'
pkg-config --modversion cairo cairo-ft freetype2
ffmpeg -version
ffprobe -version
c++ --version
python3 -B "$SKILL/scripts/film.py" render
```

plan 仅需 Python 3.10+，会重写 timeline.json、shots.tsv、frames.txt、coverage.csv、zh.srt、en.srt 和两份 prompts-*.md。修改源数据后重跑。render 会重新 plan，需要本地 C++17、Cairo、FreeType、pkg-config 和带 libx264 的 FFmpeg。默认 macOS 宋体第 4 号字面和 DIN Condensed Bold，其他环境设置 ZH_FONT、EN_FONT 绝对路径及 FONT_INDEX。检查罕用字、重音与连字符，缺字就换字体。若需不同画幅或复杂文字塑形，在工程内复制脚本改编或使用专业剪辑工具。

无外部音乐时使用 NumPy 生成可重现的立体声配乐草稿。正式配乐可混成 assets/music.wav，至少覆盖全片，在 brief.json 顶层写 music_credit 记录出处和许可。导入前检查音量、峰值和收尾。

## 交付前

在渲染前写好 making-zh.md、making-en.md、credits.md、generation-log.json。前两项逐步说明本次操作、使用的工具和参数、失败修正及重建命令。只把可交付的原素材放入 originals/。脚本收录该目录下常用音视频与图像、所有用到的 assets、四份说明与日志、当前渲染脚本和导出清单。另有工程专用文件时核对 ZIP 清单并补入。不得夹带凭据、私有签名链接、系统字体或无再分发权的文件。

render 输出 film.mp4、board.jpg、probe.json 和 project.zip，MP4 单独交付。检查时间线、实际媒体、ZIP 完整性，在空目录解压并运行 python3 -B scripts/film.py render。对比帧数、首尾、音频和总览。同一环境可比对 SHA-256。系统字体和编解码版本差异可能改变文件哈希。失败后检查退出码，旧片和旧 ZIP 不算本次产物。
