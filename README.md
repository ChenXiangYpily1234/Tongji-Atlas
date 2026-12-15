# 同济山河志 · 四平路校区三维全景

**简体中文** | [English](README.en.md)

**Tongji Atlas** · 同济大学四平路校区可编辑三维模型

本项目提供同济大学四平路校区的可编辑 Blender 模型，包含四平路正门、图书馆、教学南北楼、西南一楼、大礼堂、三好坞及校园道路和植被。部分建筑细节依据照片和公开资料估算，适合校园场景展示与创作。

> **雕像模型涉及风控，暂不提供。** 校园模型可独立打开，无需雕像文件。

## 解压与打开

[下载 Tongji-Siping-Campus.7z](https://github.com/ChenXiangYpily1234/Tongji-Atlas/releases/download/v1.0.0/Tongji-Siping-Campus.7z)（214.46 MiB）。校园压缩包无需密码，解压后约 1.42 GiB，建议预留至少 2 GiB 可用空间。

1. 使用支持 7z 格式的解压工具打开压缩包。Windows 可使用 [7-Zip](https://www.7-zip.org/)，macOS 可使用 [Keka](https://www.keka.io/zh-cn/)。
2. 选择「解压到」并指定目标文件夹。解压完成后，找到 `同济大学四平路校区.blend`。
3. 启动 [Blender](https://www.blender.org/download/)，选择「文件 → 打开」，选中该 `.blend` 文件。模型已在 Blender 5.2.5 LTS 中验证。首次加载可能需要一些时间。

已安装 7-Zip 命令行工具的用户也可以在压缩包所在目录执行以下命令。

```sh
7zz x Tongji-Siping-Campus.7z
```

如果系统中的命令名为 `7z`，将上面的 `7zz` 换成 `7z` 即可。

## 文件校验

若解压时报错，可将下载文件的 SHA-256 与下列值比对。若不一致，请重新下载。

```text
698ca1b3ddda1f94e045f0d20a1e2bc5dc8272f76c07aa89c4cf550775bfab18  Tongji-Siping-Campus.7z
```

校园道路和建筑轮廓参考 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，建筑外观参考[同济大学「建筑可阅读」图集](https://photo.tongji.edu.cn/zt/jzkyd.htm)。

## 制作手记

我用 GPT6.3Astra 和 Blender 制作了这套校园模型，也参考了 GitHub 上的 Blender Skill。搭出校园的大致轮廓难度不高，花时间的是逐栋核对细节。比如西南一楼，南北两端的门开在哪里、中段的墙面怎么处理，都得对照实景照片。楼层数、背面的窗户和屋顶轮廓，也要换几个角度反复看。

## 如何自己制作雕像

我也做了毛主席雕像。由于涉及风控，暂不提供可直接使用的雕像文件。想自己建模的话，可以试试下面的方法。

1. **准备六视图。** 用 Banana 或 GPT-Image 根据同一组参考照片生成正面、背面、左侧、右侧、俯视和仰视图。保持姿势和比例一致，尤其要检查手臂的角度、衣摆的高度和底座的宽度。
2. **生成初模。** 使用腾讯混元的多视图模型 [tencent/Hunyuan3D-2mv](https://huggingface.co/tencent/Hunyuan3D-2mv)，选择 `hunyuan3d-dit-v2-mv` 目录下的 FP16 权重 `model.fp16.safetensors`。按照官方示例，把正面、左侧和背面图分别传给 `front`、`left` 和 `back`，生成三维网格。其余三张图留作精修参考。
3. **在 Blender 里精修。** 导入网格，切换到正交视图，对照六视图和原始照片检查轮廓。先调整人物与底座的比例，再修整手指、衣褶和背面细节。
