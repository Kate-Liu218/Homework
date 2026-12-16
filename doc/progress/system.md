# 系统与调试进度日志（杨宇江）

> 按时间倒序追加，每天 22:00 前更新。负责范围：`system/`。

## 2026-12-16
- 仓库与替身接口（`system/app/mock_predict.py`）已就绪，Day 1 起即可独立开发 Streamlit 界面。
- 待办索引（B1–B8）：
  - [ ] B1（12/17）：搭建 `system/app/app.py` 界面框架（先接 `mock_predict.py`）。
  - [ ] B2（12/19）：实现骨架叠加播放。
  - [ ] B3（12/21）：实现红色跌倒报警与概率曲线。
  - [ ] B4（12/22）：切换为 `algorithm.src.predict.predict_video`，完成端到端联调。
  - [ ] B5–B6（12/23）：填写 `system/tests/README.md` 测试记录表（≥ 6 条含失败案例），录制兜底演示视频至 `system/demo/`。
  - [ ] B7–B8（12/24）：完善文档与运行说明，完成第 14–19 页 PPT。
