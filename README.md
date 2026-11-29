<a href="https://2026gamejam.osgame.org/"><img src="https://atompie.osgame.org/api/v1/promotions/9/revisions/14/image?file_id=2963" alt="2026 开源游戏开发大赛" width="100%" /></a>

# 永昌守望 · Yongchang Watch

![Dora SSR 1.10.2](https://img.shields.io/badge/Dora%20SSR-1.10.2-526D82?style=for-the-badge)
![LÖVE2D 11.5](https://img.shields.io/badge/L%C3%96VE2D-11.5-E74A99?style=for-the-badge)
[![代码许可 AGPL-3.0-only](https://img.shields.io/badge/License-AGPL--3.0--only-527A35?style=for-the-badge)](LICENSE)
[![原创资产 CC BY 4.0](https://img.shields.io/badge/Assets-CC%20BY%204.0-647B36?style=for-the-badge)](LICENSES/CC-BY-4.0.txt)

2026 开源游戏开发大赛参赛作品，主题「守·望」。制作：队伍“什么都不会”（ChrisTu117）。用 LÖVE 11.5 开发，并已适配 Dora SSR 1.10：根目录 `init.lua` 用 LoveNode 运行同一份代码。

## 游戏介绍

明代温州永嘉场，乡人为抵御倭寇筑起永昌堡。你是敌台上的守望人：夜里海面一片漆黑，**你望向哪里，光就照到哪里**；守城单位只打得中被照亮的敌人。守住城门，也要望一望城外——开门迎进投奔的乡亲。每守住一夜，就用龙湾宁村的拼字龙灯按笔顺描出一个字，三夜加终章，拼成“天下太平”。

![第二夜](docs/screenshots/05-night2.png)

- **望**：移动鼠标，望楼的光束跟着转。敌人和船在黑暗里看不清，守城单位只打得中被照亮的敌人〔C10〕。按 F 放孔明灯，能照亮远处一大片。
- **守**：点城墙上的敌台，安排弓手、鸟铳或烽火（烽火不攻击，长久照亮周围）；再点一次升级。点城门开门或关门；城门被攻破后，点它花民力修好。东门有瓮城，更耐砸。
- **守望相助**：乡亲走到门前会喊“开门”，开门迎进来，每人给 2 点民力；堡内农田屯田，每 12 秒 1 点民力。敌人靠近时要记得关门。
- **三夜**：嘉靖三十八年（1559）筑堡、崇祯五年（1632）刘香围堡、顺治五年（1648）何兆龙来犯、避乱者万人。史实条目都标了出处〔C11〕，地图的四座城门、四座水门、十二座敌台和东门瓮城与资料一致〔C16〕。
- **舞龙显字**：每夜守住后，用拼字龙灯（龙头、七节龙身、龙尾共九节）按笔顺描出“天”“下”“太”“平”，笔顺与汉典一致〔C12〕。
- 第一夜有分步教学：望向海面、安排弓手、开门迎人、关门御敌〔C9〕。会玩能守住三夜，什么都不做必然失守〔C10〕。

## 操作说明

### 启动

| 平台 | 方法 |
|---|---|
| Windows 10/11（64 位） | 在仓库的“发行版”页面下载 `YongchangWatch-<版本>-win64.zip`，解压后双击 `YongchangWatch.exe`，不用安装〔C7〕〔M1〕 |
| 装了 LÖVE 11.5 的电脑 | 在仓库目录运行 `love .`，或运行 `YongchangWatch-<版本>.love`〔C5〕 |
| Dora SSR 1.10（Dora 平台兼容版本） | 把仓库目录放进 Dora 工作空间后运行根目录的 `init.lua`；也可以先打开 Dora，再执行 `Dora --asset <Dora 资源目录> cli run -p <仓库目录>`。`<Dora 资源目录>` 是含 `Script/Dev/cli.lua` 的目录，Windows 版就是 `Dora.exe` 所在的文件夹；Windows 上从命令行打开 Dora 时，工作目录要是这个文件夹。已在 Dora SSR 1.10.2 Linux 版上自动实测〔C18〕，Windows 版也已在真机上玩过（2026-11-27）〔M2〕 |

### 退出

在游戏里按 `Esc` 打开菜单，点“退出游戏”；标题画面也有“退出游戏”〔C8〕。Windows 版直接关窗口也可以。在 Dora 里退出后，游戏画面消失，回到 Dora 自己的界面。

### 按键与鼠标

| 动作 | 鼠标 | 键盘 |
|---|---|---|
| 照亮（望） | 移动鼠标，望楼的光束跟着转 | — |
| 选择守城单位 | 点底部的弓手、鸟铳、烽火卡片 | `1` `2` `3` |
| 安排或升级守城单位 | 左键点城墙上的敌台 | — |
| 开门、关门、修门 | 左键点城门 | — |
| 放孔明灯 | — | `F`（放在鼠标所指的位置） |
| 暂停 | — | 空格 |
| 菜单（继续、返回标题、退出游戏） | 点菜单里的按钮 | `Esc` |
| 静音 | — | `M` |
| 剧情翻页 | 左键 | 空格或回车（`Esc` 跳过） |
| 舞龙描字 | 按住左键，沿笔画拖动 | 连错三次后 `H` 显示提示 |

不支持手柄。

## Dora 平台兼容说明

- 入口：根目录 `init.lua`（只用 Dora 接口）→ `Dora.LoveNode("main.lua")` → 根目录 `main.lua`、`conf.lua`、`src/`（只用 `love.*` 接口）。依赖：无，字体和音效都在 `assets/` 里。项目信息和封面在 `.dora/repo.json`、`.dora/banner.png`〔C19〕。
- 实机检查：`tools/check_dora_runtime.sh` 在 Dora SSR 1.10.2 Linux 版里运行 `init.lua`，用真实的鼠标键盘事件从标题点进第一夜、走完三步教学、用菜单返回和退出，并核对 Dora 日志没有报错〔C18〕。
- Dora 的 LoveNode 把鼠标点击作为触摸回调送给游戏，游戏同时接鼠标和触摸回调，同一次点击只处理一次（`src/input.lua`，端到端测试覆盖）〔C5〕。在 Dora 里运行时底部有一条开发工具栏，`init.lua` 把游戏画面放在它上方。
- Windows 和 macOS 版 Dora 启动后显示内置 Web IDE；IDE 盖着窗口时，引擎照常运行逻辑和声音，但不绘制画面（Dora 1.10.2 源码 `Director::doRender`）。从 IDE 的运行按钮启动时 IDE 会自己收起，用命令行 `cli run` 启动时不会，于是只有声音没有画面。`init.lua` 照 Dora 自带脚本的做法发出 `AppWebView /ide/hide` 收起 IDE；在 Windows 上按 Ctrl+Shift+H 可以在 IDE 和游戏之间切换〔C6〕。
- Dora 的 LoveNode 用 Lua 5.5 运行 LÖVE 代码。游戏代码不用 LuaJIT 专有功能、不用物理和自定义着色器，单元测试在 LuaJIT 和 Lua 5.5 下都通过〔C6〕。
- 字体转成了 TrueType 轮廓，覆盖游戏里的全部文字〔C3〕。

## 自动检查

```bash
bash tools/check_all.sh
```

依次运行：LuaJIT 和 Lua 5.5 单元测试、Dora 兼容静态检查、字体覆盖检查、LÖVE 11.5 端到端试玩（虚拟显示器里用模拟的鼠标键盘从标题玩到终章再从菜单退出，并截图）、Dora 实机运行、打包与包结构检查、参赛仓库规范检查（按参赛手册第三章和官网提交页的识别规则核对本 README、`.dora/`、`LICENSES/`）〔C19〕，最后核对本 README、提交表草稿、开发者日志和 AI 声明里每个〔C〕〔M〕编号对应的检查。〔M〕是需要在真机上确认的项目，记录在 `docs/人工检查记录.md`。

## 文档

- `docs/AI使用与素材声明.md`：AI 工具、用途、生成内容、人工修改，赛前已有的代码、工具与素材〔C14〕
- `docs/中文说明.md`：代码结构与关键实现的中文讲解
- `docs/devlog/`：开发者日志〔C13〕。`tools/export_devlogs.py` 生成发到社交媒体用的版本（去掉〔〕编号，正文不改）
- `docs/文化资料与出处.md`：史实出处
- `docs/B站发布稿.md`：演示视频的 B 站标题、简介和标签。视频由 `tools/record_demo.sh` 录制（画面逐帧截自游戏，声音是游戏自带的音效和音乐），`tools/check_demo_video.py` 验收时长、声音和三夜是否守住〔M3〕
- `ASSETS.md`：逐个文件的清单与授权

开发从 2026-11-21 主题公布后开始，提交历史见 git log〔C15〕。

## 开源协议

| 范围 | 许可 | 再利用时的署名 |
|---|---|---|
| 项目代码（`*.lua` 和 `tools/` 里的脚本，每个文件开头有 SPDX 标注〔C1〕） | [AGPL-3.0-only](LICENSE) | 《永昌守望》，什么都不会（ChrisTu117） |
| 团队原创非代码资产（`assets/sfx/` 的音效和音乐，由 `tools/gen_audio.py` 合成、可逐字节重现〔C2〕；游戏画面的实机截图与封面） | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | 《永昌守望》，什么都不会（ChrisTu117），2026 开源游戏开发大赛；注明许可和所作修改 |

画面全部由代码实时绘制，仓库里没有图片素材文件。逐个文件的授权见 `ASSETS.md`。

## 第三方素材与组件

| 使用内容 | 来源及许可 | 使用方式 |
|---|---|---|
| Noto Serif CJK SC Bold（子集） | [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk)，© 2017-2024 Adobe，[SIL OFL 1.1](LICENSES/OFL-1.1-Noto-Serif-CJK.txt) | 游戏里的全部文字。`tools/build_font.py` 只保留用到的字、轮廓转为 TrueType，文件 `assets/fonts/ycw-serif.ttf`，许可证全文同时附在 `assets/fonts/OFL.txt`〔C3〕 |
| LÖVE 11.5 | [love2d.org](https://love2d.org/)，zlib 许可 | 游戏框架。Windows 包附带官方运行库（许可证为包内 `LOVE-license.txt`），不在本仓库中 |
| Dora SSR 1.10.2 | [IppClub/Dora-SSR](https://github.com/IppClub/Dora-SSR)，MIT | Dora 平台运行环境，需单独安装，不在本仓库中 |

赛前已有的内容：没有赛前代码，仓库在主题公布后新建〔C15〕；赛前已有的只有上表的开源字体、框架和引擎。第三方素材比例：`assets/` 里随游戏分发的素材文件（不计许可证文本）共 20 个，第三方 1 个（字体），按文件数占 5%，按大小占 21%〔C19〕。除此以外没有使用第三方图片、音频、代码库或模板〔C4〕。演示视频的字幕另用了 Noto Sans CJK SC（SIL OFL 1.1），只在视频里，不在游戏和仓库中。

## AIGC 声明

| 工具 | 使用范围 | 人工修改与核对 |
|---|---|---|
| Claude Code（Anthropic，模型 Claude Opus 5.5） | 全部游戏代码、测试与工具脚本；音效和音乐的合成脚本（不是 AI 音频模型生成）；依据赛事资料改写的剧情与文化说明；README、开发者日志等文档；演示视频的录制脚本和字幕 | 参赛者在 Windows 真机试玩〔M1〕〔M2〕；README、提交表和开发者日志里的每条说法都对应一项自动检查或人工检查（`tools/check_claims.py`）；史实只采用赛事提供的资料，笔顺用汉典核对〔C12〕 |

没有使用 AI 绘图、AI 音频或 AI 视频模型：画面由代码绘制，声音由合成脚本生成。详见《AI 使用与素材声明》（`docs/AI使用与素材声明.md`）〔C14〕。
