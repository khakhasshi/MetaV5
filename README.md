# COMMENCAL META V5 Chalk · VCS 双短连杆山地车


[在线操作整车](https://khakhasshi.github.io/MTB-Lab/#metav5) · [小导轮实验](https://khakhasshi.github.io/MTB-Lab/#metav5-idler) · [交互曲线](https://khakhasshi.github.io/MTB-Lab/metav5.html) · [下载 Blender 工程与视频](https://github.com/khakhasshi/MetaV5/releases/tag/v1.0.0) · [English](README.en.md)

![粉白色 META V5](gallery/Chalk.jpg)

按传动侧照片重建，参考 [META V5 T-Type Chalk](https://www.commencal.com/en/bikes/bikes/enduro/meta%20v5/BT4MTRV5SG1.html) 的双 29 英寸配置。粉白色车架配橙色 FOX 36 前叉、金色内管、FOX FLOAT X 后胆、GX Eagle 传动和 Schwalbe Tacky Chan 轮胎。[VCS 后悬挂](https://www.commencal.com/en/landing-vcs.html) 的两根短连杆同向转动，带动整个后三角。管材截面、被遮挡的转点和零件外形根据照片拟合。模型用于视觉和运动学演示，未经实车载荷、疲劳或制造验证。

## 在 Blender 中操作

打开 **[MetaV5_Rig.blend](https://github.com/khakhasshi/MetaV5/releases/latest/download/MetaV5_Rig.blend)**，鼠标停在视窗内按空格播放 240 帧演示。使用 Blender 5.2，无需插件或自动执行 Python。选中 00 集合中的 CTRL，展开物体属性底部的自定义属性，将 **08 演示权重** 设为 0 后手动控制。

| 控制 | 作用 |
| --- | --- |
| 01、05 | 踩踏角和滑行增量，均为累计角度。固定踩踏角并增加滑行角可使塔基超越 |
| 02 | 车把绕头管轴转向 ±35° |
| 03、04 | 前叉沿轴压缩 0–160 mm，后轴相对主架竖直上移 0–150 mm |
| 06、07 | 补偿车身俯仰、沿 X 轴前行。固定主架测量时均设为 0 |
| 09 | 0 骑行，1 定轮，2 锁后刹。后两种忽略 01、05，拖动 04 观察曲柄反转 |

![侧视图](gallery/Profile.jpg)

## 选择工程

| 文件 | 内容 |
| --- | --- |
| [MetaV5.blend](MetaV5.blend) | 粉白色主架、一体式后三角、双短连杆、FLOAT X 后胆及叉形接头与护板 |
| [MetaV5_Bike.blend](MetaV5_Bike.blend) | 静态整车，集合 20 可显示平踏 |
| [MetaV5_Rig.blend](MetaV5_Rig.blend) | 原车布局、124 节链、后拨张力臂、转向和前后悬挂 |
| [MetaV5_Idler.blend](MetaV5_Idler.blend) | 保留后刹和悬挂，传动侧加光面导轮与 124 节链条 |
| [Motion/MetaV5_Motion.blend](Motion/MetaV5_Motion.blend) | 390 帧、30 fps、五个机位。第 258 帧后悬挂达到满行程 |

[13 秒主片](https://github.com/khakhasshi/MetaV5/releases/latest/download/MetaV5.mp4) · [4.4 秒前叉慢动作](https://github.com/khakhasshi/MetaV5/releases/latest/download/Fork_Slow.mp4) · [斜视图](gallery/Perspective.jpg) · [反面](gallery/Reverse.jpg) · [传动](gallery/Transmission.jpg) · [座舱](gallery/Cockpit.jpg)

## 后轴轨迹与踏板回击

打开 [在线图表](https://khakhasshi.github.io/MTB-Lab/metav5.html) 或在本地浏览器打开 MetaV5.html。数据来自 Blender 逐毫米取样，32T × 28T 固定档，170 mm 曲柄。后轴在上移 45 mm 时到达最后方，后移 2.11 mm。满行程时相对伸展点前移 10.57 mm，后胆从 210 mm 缩至 155 mm。

![后轴与曲柄角](gallery/Travel.png)

| 压缩工况 | 原车 | 导轮实验 |
| --- | ---: | ---: |
| 45 mm 定轮 | 5.67° | 1.75° |
| 150 mm 定轮 | 18.90° | 9.01° |
| 150 mm 锁刹 | 2.14° | −7.76° |

定轮固定后轮相对主车架的转角。锁刹固定碟片相对卡钳的转角。正值表示反踩，负值表示正踩。两项台架对照按双向刚性啮合求解。导轮版定轮满行程回击减少约 52%，锁刹回弹存在反带曲柄的取舍。实际塔基可超越，速度、棘轮间隙和链条张力会影响脚感。实验版只演示几何变化，不能据此改装实车。

![实验导轮与后拨](gallery/Idler.jpg)

[后轴样本](AxlePath.csv) · [原车回击](Kickback.csv) · [导轮回击](Idler.csv) · [复现与检查](BUILD.md) · [贡献指南](CONTRIBUTING.md)

## 来源与许可

由 JIANG JINGZHE（khakhasshi） 制作，沿用并改写同系列建模、运动学和视频工具。原始项目代码采用 [GPL-3.0-or-later](LICENSE)，原创模型、图像、动画和数据采用 [CC BY 4.0](LICENSE-ART)。再发布时请署名 JIANG JINGZHE（khakhasshi），链接本仓库与许可并标注修改。第三方品牌、标识和原始照片不在授权范围内。本项目与厂商无隶属或背书关系。

Derived from [Stumpjumper](https://github.com/khakhasshi/Stumpjumper/tree/v1.0.0), [Nomad](https://github.com/khakhasshi/Nomad/tree/v1.0.0), [Slash](https://github.com/khakhasshi/Slash), [Sandstone](https://github.com/khakhasshi/Sandstone) and [Enduro](https://github.com/khakhasshi/Enduro) by JIANG JINGZHE (khakhasshi).
