# algorithm/data/ · 数据集与标签

> **负责人**：陈昊宇  
> **目录用途**：存放原始视频（本地）、提取后的关键点 CSV 以及跌倒时间段标注文件 `labels.csv`。

---

## 1. 数据集下载指引（UR Fall Detection Dataset）
- 检索关键词：`UR Fall Detection Dataset (URFD)`（含 30 段跌倒视频 + 40 段日常活动视频，或 Kaggle 上的镜像）。
- 引用规范：在 PPT 与报告中须注明数据集名称及原论文作者（Kwolek & Kepski, 2014）。

## 2. `labels.csv` 格式规范（由陈昊宇于 12/18 前整理）
放在本目录下：`algorithm/data/labels.csv`，表头与示例如下：

```csv
video,fall_start,fall_end,split
fall-01-cam0.mp4,82,111,test
fall-05-cam0.mp4,78,107,val
adl-01-cam0.mp4,-1,-1,test
```

- `fall_start` / `fall_end` 采用从 0 开始的 MP4 帧索引，区间包含两端。以 URFD 官方帧标签 `0`（跌倒过渡段）的第一帧和最后一帧作为区间，从官方帧号减 1。标签 `1` 表示已倒地。官方过渡段固定为 30 帧，起点可能早于画面中明显的下坠。日常活动视频填 `-1,-1`。
- `split` 按视频分层，固定种子 `42`。训练集 49 段（21 跌倒、28 日常），验证集 11 段（5 跌倒、6 日常），测试集 10 段（4 跌倒、6 日常）。同一视频的所有滑动窗口继承相同划分。
- 官方 Camera 0 的 MP4 为 640×240、30 FPS，左半是深度图，右半是 RGB。对 URFD 做姿态提取时使用右半画面，保留原帧序号。
- 标注改编自 [URFD 官方 Camera 0 帧级标签](https://fenix.ur.edu.pl/~mkepski/ds/uf.html)（Kwolek & Kepski, 2014），沿用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。
