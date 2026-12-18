# 数据与算法进度日志（陈昊宇）

> 按时间倒序追加，每天 22:00 前更新。负责范围：`algorithm/` 与 `requirements.txt`。

## 2026-12-18
- 完成 A2，`algorithm/data/labels.csv` 覆盖 70 段视频，按视频分层为训练 49 段、验证 11 段、测试 10 段。
- 核对 30 段跌倒视频的官方标注与本地帧数，复核 3 份同步表并抽查 5 段视频的边界画面。已记录帧索引约定和 Camera 0 视频的 RGB 裁切位置。
- 完成 A3。在全量运行前试跑 `fall-01-cam0.mp4`（41/160 帧未检测）和 `adl-01-cam0.mp4`（27/150 帧未检测），核验帧数、CSV 列与 `NaN` 格式。
- `algorithm/src/extract.py` 已提取全部 70 段 Camera 0 视频。共 11,936 帧，2,316 帧未检测到人体（19.40%）。70 份 CSV 的帧号均连续，且与 `labels.csv` 和原视频对齐。逐视频统计见 `algorithm/data/keypoints/detection_summary.json`。
- 完成 A4。先用 `fall-01-cam0.mp4` 和 `adl-01-cam0.mp4` 试跑，验证短缺失插值、长缺失保留帧号及 24 列特征输出。跌倒样本有 12 个窗口与 A2 区间重叠，日常样本为 0。
- 全量核验 70 段视频、11,936 帧和 2,034 个窗口。1,699 个窗口的特征有效，335 个样本不足的窗口保留 `NaN` 行。所有窗口与 A2 帧号对齐，每段视频均有可用窗口。

## 2026-12-16
- 仓库与接口占位文件（`algorithm/src/predict.py`）已就绪。
- 待办索引（A1–A9）：
  - [x] A1（12/17）：在 Windows x64 创建 `.venv-a1`（Python 3.10.22），安装并锁定 `requirements.txt` 的直接依赖。已下载 [URFD 官方 Camera 0 视频](https://fenix.ur.edu.pl/~mkepski/ds/uf.html)至 `algorithm/data/raw/`（30 段跌倒、40 段日常活动），全部可完整解码，由 Git 忽略。`pip check`、MediaPipe Pose 试跑及 B1 的 6 项测试通过。
  - [x] A2（12/18）：整理 `algorithm/data/labels.csv`，详见 2026-12-18 记录。
  - [x] A3（12/19）：完成逐帧关键点提取和失败率统计，详见 2026-12-18 记录。
  - [x] A4（12/20）：完成缺失帧处理和窗口特征提取，详见 2026-12-18 记录。
  - [ ] A5–A6（12/21）：实现 `train.py` 与 `predict.py`（交付 `model.pkl` 与 `predict_video()`）。
  - [ ] A7（12/23）：生成评估图表至 `algorithm/results/`。
  - [ ] A8–A9（12/24–25）：完成第 6–13 页 PPT，给组长讲解技术流程与实验结果。
