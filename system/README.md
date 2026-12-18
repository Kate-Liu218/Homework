# system/ · 系统界面、联调与演示模块

> **负责人**：杨宇江（成员 B）  
> **目录用途**：负责 Streamlit 可视化交互界面、视频骨架叠加绘制、跌倒红色报警与概率曲线、前后端端到端联调、功能测试记录（含失败案例）及现场兜底录屏。

---

## 子目录结构与说明

| 路径 | 说明 |
| --- | --- |
| [app/README.md](app/README.md) | Streamlit 启动、真实模型安装与联调说明 |
| [app/detection.py](app/detection.py) | 真实推理接口、URFD 画面适配与结果校验 |
| [app/mock_predict.py](app/mock_predict.py) | 固定回归测试数据，仅供自动化测试 |
| [tests/README.md](tests/README.md) | 功能测试与失败案例记录表模板 |
| [demo/README.md](demo/README.md) | 网上演示视频来源登记与兜底录屏说明 |

---

## 任务清单（B1–B8）与里程碑

- **M1（12/17 晚）**：搭建 `system/app/app.py` 界面框架（先调用 `mock_predict.py`），可执行 `streamlit run system/app/app.py` 上传视频。
- **M2（12/21 晚）**：完成 OpenCV 骨架叠加播放、红色跌倒报警提示及跌倒概率随时间变化的曲线。
- **M3（12/23 晚）**：切换接入 `algorithm/src/predict.py` 完成端到端联调；完成 ≥ 6 条测试记录与 ≤ 1 分钟兜底录屏。
- **M4（12/24–25）**：完善运行说明文档，完成第 14–19 页 PPT。

## 启动与日志规范
- 首次运行请先按 [应用说明](app/README.md) 安装依赖和 Full 姿态模型。在仓库根目录启动：
  ```bash
  streamlit run system/app/app.py
  ```
- 接口契约见 [doc/api/predict-interface.md](../doc/api/predict-interface.md)。
- 每天 22:00 前更新 [doc/progress/system.md](../doc/progress/system.md)。
