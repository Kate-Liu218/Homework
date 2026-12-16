# algorithm/data/keypoints/ · 关键点提取结果

> **负责人**：陈昊宇  
> **目录用途**：存放 `extract.py` 从每个原始视频中提取出的逐帧 MediaPipe 33 关键点 CSV 文件（一个视频对应一个同名 CSV，如 `fall-01-cam0.csv`）。

## 建议格式
- 每行代表一帧：`frame_idx`, `x0, y0, z0, vis0, ..., x32, y32, z32, vis32`。
- 未检测到人体的帧保留 `frame_idx`，关键点坐标填 `NaN`，便于在预处理阶段统计**检测失败率**并做插值/剔除。
