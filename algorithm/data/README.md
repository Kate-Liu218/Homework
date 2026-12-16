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
fall-01-cam0.mp4,115,160,train
fall-02-cam0.mp4,98,142,val
adl-01-cam0.mp4,-1,-1,test
```

- `fall_start` / `fall_end`：跌倒起止帧编号；**日常非跌倒视频填 `-1,-1`**。
- `split`：建议直接记录按视频划分后的 `train` / `val` / `test`（70% / 15% / 15%），确保不发生数据泄露。
