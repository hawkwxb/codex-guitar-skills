# Codex 吉他练习工具包

从自己提供的录音整理吉他谱，或根据已有的谱子生成跟弹练习工程。两个技能可以单独使用。

| 技能 | 输入 | 输出 |
| --- | --- | --- |
| [guitar-tab](skills/guitar-tab/SKILL.md) | 本地音乐录音 | 逐字对拍的 A4 六线谱 PDF、曲谱 JSON、进拍试听 MP3 和离线滚谱网页 |
| [garageband-practice](skills/garageband-practice/SKILL.md) | 曲谱，可附原曲 | 合成吉他、节拍、可选原曲 WAV 分轨，以及 Mac 库乐队工程 |

## 安装

在 Codex 中发送下面这段话。安装前请先查看脚本和技能说明。

> 请检查 https://github.com/hawkwxb/codex-guitar-skills 仓库，把 skills 下的 guitar-tab 和 garageband-practice 安装到我的个人技能目录。遇到同名技能先问我。检查 Python 依赖、FFmpeg 和字体，告诉我验证结果。

也可以通过 Code → Download ZIP 下载并解压。把 skills 内需要的文件夹复制到 ~/.agents/skills/，确保每个技能目录下一层就是 SKILL.md。在新对话中输入技能名调用。

## 用法

上传有权使用的录音，发送

> $guitar-tab 帮我整理成新手弹唱谱，优先开放和弦，保留前奏。请同时保留曲谱 JSON 供下一步使用。

接着发送

> $garageband-practice 使用刚才的曲谱 JSON 和原曲，创建库乐队跟弹工程，默认静音原曲。

也可以直接上传自己的曲谱，调用第二个技能。没有录音时可按谱面速度生成两轨，预留一小节数拍。

## 弱起和节拍

先根据伴奏确定小节第一拍，再对齐人声。谱面用红字标记进唱位置，试听片段用高音提示第一拍。人声提前进入时，库乐队练习轨仍跟随伴奏的小节线。

两个技能共用曲谱 JSON。用 `entries` 记录进唱小节和提前的八分音符格数。用 `bpm_unit` 指明速度单位，6/8 用 `dotted_quarter`，其余支持的拍号用 `quarter`。6/8 每小节两大拍，节拍轨突出第 1 和第 4 格。

## 自动滚谱与练习

用浏览器打开生成的 HTML，点「开始」。可选原唱和独立节拍器，拖动滑块调节节拍器音量或滚谱速度（0.5～1.5 倍）。点击小节跳转，空格键暂停或继续，上下方向键调速。蓝绿色短虚线表示延音，方便与汉字「一」区分。

已有同一套技能生成的 PDF 和 JSON 时，可单独生成网页：

```sh
python3 skills/guitar-tab/scripts/scroll.py score.json score.pdf practice.html
```

附加 `--audio song.mp3` 可将录音嵌入本地网页。分享前请确认音频和谱面授权。脚本按配套 PDF 的版面切分，不适用于任意 PDF。

开发者：Nicholas Huang 开发

## 环境与限制

- 推荐 macOS、Python 3、NumPy、ReportLab、Pillow、FFmpeg（含 ffprobe）和 Poppler（含 pdftoppm）。Python 依赖可在虚拟环境中运行 `python3 -m pip install numpy reportlab pillow` 安装。
- 制谱脚本默认使用 macOS 的 STHeiti Light 字体，其他环境需修改字体路径。库乐队工程需要 Mac、GarageBand 和可操作桌面的 Codex 环境。
- 音高检测只给出候选音。和弦、歌词和节奏需结合录音校对。伴奏为模拟拨弦音频，不是 MIDI 或录音分离。渲染脚本接收结构化曲谱 JSON，具体格式见各技能说明。
- 仓库不含歌曲、个人曲谱或工程文件。请只处理有权使用的素材。
