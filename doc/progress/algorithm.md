# 数据与算法进度日志（陈昊宇）

> 按时间倒序追加，每天 22:00 前更新。负责范围：`algorithm/` 与 `requirements.txt`。

## 2026-12-16
- 仓库与接口占位文件（`algorithm/src/predict.py`）已就绪。
- 待办索引（A1–A9）：
  - [x] A1（12/17）：在 Windows x64 创建 `.venv-a1`（Python 3.10.22），安装并锁定 `requirements.txt` 的直接依赖。已下载 [URFD 官方 Camera 0 视频](https://fenix.ur.edu.pl/~mkepski/ds/uf.html)至 `algorithm/data/raw/`（30 段跌倒、40 段日常活动），全部可完整解码，由 Git 忽略。`pip check`、MediaPipe Pose 试跑及 B1 的 6 项测试通过。
  - [ ] A2（12/18）：整理 `algorithm/data/labels.csv`。
  - [ ] A3（12/19）：实现 `algorithm/src/extract.py`，提取关键点 CSV 并统计检测失败率。
  - [ ] A4（12/20）：实现 `algorithm/src/features.py`。
  - [ ] A5–A6（12/21）：实现 `train.py` 与 `predict.py`（交付 `model.pkl` 与 `predict_video()`）。
  - [ ] A7（12/23）：生成评估图表至 `algorithm/results/`。
  - [ ] A8–A9（12/24–25）：完成第 6–13 页 PPT，给组长讲解技术流程与实验结果。
