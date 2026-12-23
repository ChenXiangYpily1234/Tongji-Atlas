# 同济大学嘉定校区

本目录保留用于复现嘉定校区 Blender 模型的最小材料集。

## 已上传内容

- `source/装配.sh`：场景装配入口
- `source/装配.py`、`校园.py`、`几何.py`、`地标.py`、各建筑脚本：模型生成逻辑
- `source/导出模型.py`：导出 Blender 模型
- `source/制作说明.md`：环境、步骤和许可说明
- `reference/jiading.json`：底图数据
- Release 附件 `Tongji-Jiading-Campus.zip`：可直接打开的 Blender 模型

视频剪辑、镜头表、成片封装、渲染分片和临时帧不属于模型复现所需材料，已从仓库中移除。

## 复现边界

当前仓库提供的是模型生成脚本和底图入口。完整重建还需要脚本运行时生成的 `.work` 中间数据、材质贴图、园林网格和题字数据。它们体积较大且部分来自原项目，因此没有混入源码目录。若只需查看或继续编辑模型，请直接下载 Release 中的 `Tongji-Jiading-Campus.zip`。
