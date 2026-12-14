# BP → YSM · 蓝色协议角色建模 Skill

把自己的蓝色协议角色交给能看图、编辑文件和运行 Python 的 AI，制作 Minecraft **Yes Steve Model** 方块角色。可以从 Blender 工程开始，也可以直接给 AI 角色截图。

[下载 Skill 压缩包](https://github.com/NinePendoragon/bp-ysm-skill/releases/latest/download/bp-ysm.zip) · [Blender 角色导出器](https://github.com/NinePendoragon/BP-Character-Studio) · [查看工作流程](skills/bp-ysm/SKILL.md) · [角色配置与坐标](skills/bp-ysm/references/model.md) · [反馈问题](https://github.com/NinePendoragon/bp-ysm-skill/issues)

![同一骨架下的两套示例角色，分别展示正面、斜侧和背面](examples/preview.png)

图中是两套手工编写配置的示例。[雾港信使](skills/bp-ysm/assets/starter.json) 用短发、长外套和发卡，[星夜](examples/night.json) 用双马尾、短裙、眼镜和帽子。它们共用一套基准身高。玩家自己的发型、服装、饰品和妆容需要 AI 根据参考图重新设计。

## 最快开始

**手里只有蓝色协议角色存档？** 在 Windows 上用 [BP Character Studio](https://github.com/NinePendoragon/BP-Character-Studio) 读取本地存档和游戏资源，选中角色，导出 `.blend` 文件。接下来把这个文件交给 AI。已有工程或截图的玩家可以跳过这一步。

1. 下载上方的 `bp-ysm.zip`，解压得到 `bp-ysm` 文件夹。使用 Codex 时，把整个文件夹放进 `~/.codex/skills/`，Windows 用户可放进 `%USERPROFILE%\.codex\skills\`。重新打开会话。其他支持 Skill 的工具可按各自方式导入。
2. 准备自己的 `.blend`，或正面、侧面、背面和面部近照。准备 Python 3.10 或更高版本。只有从工程渲染参考图时才需要 Blender。
3. 把下面这段发给 AI，附上角色文件或图片。使用其他本地编程 AI 时，把第一行换成「请打开解压目录中的 bp-ysm/SKILL.md 并按其中流程操作」。

```text
请使用 $bp-ysm 为我制作自己的 YSM 角色。
输入是我提供的角色工程或截图，请在新工作目录中操作并安装所需依赖。
先看正面、侧面和背面，列出角色最有辨识度的几处特征。
保留酒狐基准身高，发型、脸、上衣、背部和饰品按我的原角色简化。
请实际修改方块和像素贴图，生成后打开预览检查并修正。
交付正侧背面图、可旋转预览、Blockbench 工程和 YSM 模型包。
暂时不用动作包。不要上传我的角色文件。
```

只有聊天功能的 AI 可以协助写配置，但需要能读写本地文件、运行命令的环境来完成构建。工具自身不调用付费 AI 接口。使用云端 AI 时，请自行确认该工具对文件与图片的处理方式。

## 先试跑再改自己的模型

使用源码仓库时在仓库根目录运行以下命令。使用发布包时先进入解压出的 `bp-ysm` 目录，省略命令中的 `skills/bp-ysm/` 前缀。建议在虚拟环境中安装依赖。

```sh
python -m pip install -r skills/bp-ysm/requirements.txt
python skills/bp-ysm/scripts/bp.py init work
python skills/bp-ysm/scripts/bp.py build work
```

打开 `work/build/v001/view.html`，拖动旋转、滚轮缩放，点下方按钮看面部、上衣或手部。再次构建会创建 v002 等新版本。要试第二个示例，可把 [night.json](examples/night.json) 另存为新目录中的 avatar.json，再对该目录执行 build。

### 从 Blender 开始

```sh
python skills/bp-ysm/scripts/bp.py refs work --blend "hero.blend" --blender "C:/Program Files/Blender Foundation/Blender 4.4/blender.exe"
```

替换为本机文件路径。Blender 已加入 PATH 时可省略 `--blender`。命令使用后台进程和静置姿势，生成四张透明背景参考图、材质名与候选色，保留原工程。默认网格为 Character，其他单网格可用 `--mesh` 指定。多网格、独立配件或依赖几何节点的工程请核对图片，必要时提供完整截图。

**refs 不会自动填写 avatar.json。** 请让 AI 看 `work/refs/` 中的图片，编辑 `work/avatar.json` 并按需绘制 PNG，再执行 build。直接构建未经编辑的配置会得到示例角色。详细做法见 [SKILL.md](skills/bp-ysm/SKILL.md)。

### 可选的动作预览

本地已有 [魔法酒狐](https://github.com/TartaricAcid/WineFoxModel) 工程时，可传入自己的文件路径。

```sh
python skills/bp-ysm/scripts/bp.py build work --winefox "魔法酒狐.bbmodel"
```

支持该工程的人形待机、走路、跳跃、两段空手攻击和独立抖耳。动态预览页包含采样后的姿势数据。跳跃、裙摆避让和游戏内物理有差异。其他骨架或动作命名可能不兼容。

## 交付文件

| 每个版本中的文件 | 用途 |
|---|---|
| preview.png、view.html | 四视图和离线 WebGL 预览 |
| avatar.bbmodel | 在 Blockbench 中继续编辑，内嵌贴图 |
| avatar.zip | YSM 静态模型包，包含主模型、第一人称手臂、配置及贴图 |
| avatar/textures/skin.png、swatches/ | 总图集与可单独调整的局部贴图 |
| avatar.json | 当次构建的配置快照，迁移时还要带上引用的自定义 PNG |

发布包 `bp-ysm.zip` 是给 AI 用的工具。生成的 `avatar.zip` 才是角色包。动作仅用于预览。

## 验证与限制

```sh
python skills/bp-ysm/scripts/bp.py check work/build/v001
python tests/smoke.py
```

第二条命令需要完整源码仓库。测试包含两个示例、中文路径、版本保留、贴图替换和手部附件。检查脚本核对骨架、UV、贴图、工程与压缩包。当前已做文件校验和浏览器预览，尚未在 Minecraft 中实测。

玩家可下载并在本地使用这套工具制作自己的角色。仓库不含游戏资产、玩家存档、私人工程或酒狐源文件。本项目为玩家制作的非官方工具。

## 致谢

感谢 [TartaricAcid 和酒狐模型项目的创作者们](https://github.com/TartaricAcid/WineFoxModel) 分享模型和动画。我们参考「魔法酒狐」人形的身高、肩角和关节位置来确定角色比例。提供本地酒狐工程后，还可以在自己的角色上预览酒狐的走路、跳跃、空手攻击和抖耳动作。

特别感谢 **完美冻结** 的模型原作、**星屑海螺** 的动画原作，以及 **星海ELIYA** 对魔法酒狐模型和材质的修改、**伊蕾娜教代行教皇** 制作的帽子模型。

酒狐相关的参考数据与改编部分遵循 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh)。详见[署名与改动说明](skills/bp-ysm/references/credits.md)及[酒狐项目的附加条款](https://github.com/TartaricAcid/WineFoxModel#额外条款)。
