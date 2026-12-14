# 角色配置与坐标

复制或初始化 `assets/starter.json` 后保留顶层字段。工具按 UTF-8 读取。颜色为六位 RGB，不含井号。

| 字段 | 含义 |
|---|---|
| name | 玩家给角色起的显示名，输出文件统一叫 avatar |
| colors | hair、eyes、skin、coat、lining、accent、metal、legs、boots，可增加色名 |
| hair | short、bob、long、twin，主要控制鬓发和后发，刘海由 Hair 管理 |
| outfit | jacket、coat、skirt，控制下摆与裤裙；基础胸前有蝴蝶结 |
| glasses / blush | 布尔值，控制眼镜和腮红 |
| face | eye_scale 为 0.72 到 1.12，mouth_scale 为 0.5 到 1.6，brow_degrees 为 -12 到 12 |
| clear | 清空指定骨骼直属方块，保留关节和子骨骼，随后用 parts 重建 |
| parts | 依次加入方块。首次使用新的骨骼名时要提供 parent，后续沿用 |
| textures | 本地 PNG 别名到相对路径的映射，路径相对 WORK，单张最大 256×256 |
| overrides | 用 @别名替换基础贴图。先从旧版本 swatches 复制到 WORK 中的独立 PNG 再修改 |

## 自定义实例

下面是应合并进完整配置的片段。例子里徽章随胸部，围巾随上身。准备 `paint/badge.png` 与 `paint/coat.png`，或者删除相关字段并把正面颜色换为 metal。

```json
{
  "textures": {"star": "paint/badge.png", "fabric": "paint/coat.png"},
  "overrides": {"front": "@fabric"},
  "parts": [
    {"bone":"UpperBody","center":[0,30.6,0],"size":[6.7,0.7,4.7],"color":"accent"},
    {"bone":"Badge","parent":"UpperBody","center":[-2,27.6,-2.3],"size":[1,1,0.24],"rotate":12,"color":"metal","faces":{"north":"@star"}}
  ]
}
```

建模采用正视图的屏幕坐标。X 正向指画面右边，即角色左侧。Y 向上，Z 负向朝观察者。Blockbench 镜像转换由导出器处理。center 和 size 依次为 X、Y、Z 三个数，尺寸必须为正。rotate 可为绕 Z 的角度或三个轴的角度数组。pivot 为全局坐标，默认绕方块中心旋转。color 可填色名、RGB 或 @贴图名。faces 允许单独设置 north 正面、south 背面、east 负 X、west 正 X、up、down。以 null 隐藏某面。贴图以整张映射到对应面，避免把照片直接铺到模型上。

| 常用骨骼 | 定位与改法 |
|---|---|
| Head、Hair、LeftSideHair、RightSideHair | 脸宽 7，Y 从 31.7 到 38.7，前面 Z 为 -3.5。发顶约 41.5。清空 Hair 后单独检查两侧发束 |
| LeftEar、RightEar | 默认空组，耳根在 X ±4.44、Y 39.39、Z -1.65。用几层短方块做耳缘和内耳，发卡放在 Hair |
| Face、Glasses、LeftEye、RightEye | 嘴在 Face，腮红与肤色在 Head。虹膜高光、眼线和眉形可通过贴图或局部几何调整 |
| UpperBody、UpBody | 胸前 Z 约 -2.12，Y 24.5 到 31。腰带中心 Y 23.52。要去掉蝴蝶结可清空 UpperBody，再用 center [0,27.76,0]、size [6.36,6.56,4.24] 的胸部打底，重做各面贴图 |
| Skirt、FrontSkirt、BackSkirt、LeftLapel、RightLapel | 短裙前后片分开，外套片用左右 Lapel。蹲跳时观察腿部穿透 |
| LeftArm、LeftForeArm、LeftSleeve、LeftHand | 右侧换成 Right。静态张臂角已经烘入基础方块，新增方块使用最终坐标。两臂的子骨骼自动进入第一人称文件 |
| LeftLeg、LeftLowerLeg、LeftFoot | 膝盖 Y 约 11.25，脚底 Y 0.1。默认脚跟和鞋底决定落地高度 |

查看前一版 avatar/models/main.json 的 bones 与 assets/rig.json 获取准确位置。swatches 提供可替换的 cheek、smile、ruby、brow、front、shoulder、neck、sleeve、sleeveM、palm、knuckles、boot、bootM、panel、panelM 等贴片。M 表示镜像用的另一张图，替换单侧不会自动改另一侧。需要两个版本可用自己的像素工具制作。总图集 512×512，每块周围留 1 像素，溢出时先减小重复花纹的分辨率。

输出的每版 avatar.json 是当时配置的副本。重建时在原项目根目录使用该配置，并保留所引用的 PNG。要继续手工编辑可用 Blockbench 打开 avatar.bbmodel。重新构建不会读取手工修改过的工程。
