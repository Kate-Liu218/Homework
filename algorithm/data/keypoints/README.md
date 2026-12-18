# algorithm/data/keypoints/ · 关键点提取结果

> **负责人**：陈昊宇  
> **目录用途**：存放 `extract.py` 从每个原始视频中提取出的逐帧 MediaPipe 33 关键点 CSV 文件（一个视频对应一个同名 CSV，如 `fall-01-cam0.csv`）。

## 文件格式

- 一个视频对应一个同名 CSV。每行代表一帧，`frame_idx` 从 0 开始，对齐原视频和 `labels.csv`。随后是 `x0, y0, z0, vis0, ..., x32, y32, z32, vis32`。
- 检测不到人体时保留帧号，132 个关键点字段均填 `NaN`。坐标使用输入 MediaPipe 的 RGB 画面作为参考，URFD 输入使用原视频右半边。
- `detection_summary.json` 记录每段视频的 FPS、总帧数、失败帧数和失败率。全量失败率按帧计算，即失败帧数之和除以总帧数。

这些数据产物由 [URFD 官方 Camera 0 视频](https://fenix.ur.edu.pl/~mkepski/ds/uf.html)（Kwolek & Kepski, 2014）提取，沿用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。

## 重新提取

按[算法运行说明](../../src/README.md)安装 Pose Landmarker Full 后，在仓库根目录运行 `python -m algorithm.src.extract`，默认处理 `algorithm/data/raw/` 下的 URFD 视频。要单独试跑官方 URFD 视频，可以用 `python -m algorithm.src.extract --urfd-rgb --output-dir <试跑目录> <视频路径>`。普通 RGB 视频可直接传入路径。
