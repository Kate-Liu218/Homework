# 组长进度日志（刘宸宇）

> 按时间倒序追加，每天 22:00 前更新。负责范围：根目录、`doc/` 全部文书、里程碑验收（M1–M5）、背景调研、PPT 汇总与汇报。

## 2026-12-19
- **远端拉取与全量验收（已同步至 `b31dd42`，共合并 12 个新提交）**：
  - **陈昊宇 A1–A6 验收通过**：`requirements.txt` 锁定 `streamlit==1.65.0`、`mediapipe==1.4.0`、`opencv-contrib-python==4.11.0.86`、`numpy==1.26.4`（本机 `.venv` 已同步并通过 `pip check`）；Pose Landmarker Full 安装校验通过；`labels.csv` 覆盖 70 段视频（train 49 / val 11 / test 10，**零重叠**）；70 份关键点 CSV 共 11,936 帧（失败 2,326 帧，**19.49%**）；`python -m algorithm.src.train` 一键重跑得到的 `model.pkl` 与远端 **SHA-256 完全一致**（`db701e72...da31e`）。测试集 219 有效窗口：随机森林 Accuracy 0.9589 / Precision 1.0000 / Recall 0.7353 / **F1 0.8475**（阈值 0.65），显著优于规则基线（F1 0.5556）。
  - **杨宇江 B2–B6 验收通过**：`system/tests/` 共 **29 项自动化测试通过**（28 passed，1 skipped 为可选 Lite 模型）；B5 完成 14 段真人视频测试（URFD 4/4 报警 + 6/6 不报警；外部 2 波比跳误报、1 雪地远景漏报）；B6 `system/demo/演示录屏.mp4` 校验可正常播放（52.3s、1080p、9.38 MB）。
  - **里程碑结论**：**M1（4/4）通过、M2（6/6）提前通过、M3（4/5）通过**（仅剩陈昊宇 A7：`algorithm/results/` 图表与对比表，截止 12/23）。
- **组长截至 12/20 全部任务提前完成**：
  - [x] **L2（背景调研 + 图表）**：依据国家统计局《2021–2025 年国民经济和社会发展统计公报》及国家卫健委/中国疾控中心资料补齐 `doc/materials/background-research.md`，移除全部待核对占位，并生成趋势图 `doc/presentation/aging_trend_2021_2025.png`。
  - [x] **L3（外部演示视频实测入库）**：从 MIT 许可仓库 `punpayut/Fall-Detection` 筛选并经真实 `predict_video()` 与视觉抽帧复核，入库 `system/demo/demo_fall_01.mp4`（1.68 MB，报警 2.00s / 峰值 95.8%）与 `system/demo/demo_normal_01.mp4`（1.63 MB，未报警 / 峰值 56.8%），完整登记来源链接于 `system/demo/README.md`。
  - [x] **L4（20 页统一 PPT 模板定稿）**：生成 `doc/presentation/跌倒检测系统_汇报模板_v1.0.pptx`（第 1–5、20 页为组长正式初稿且已嵌入老龄化趋势图；第 6–19 页为陈昊宇、杨宇江标准化指引页并附验收核实数据），同步更新 `slides-outline-leader.md` 与 `doc/presentation/README.md`。
- **下阶段重点（12/21 – 12/25）**：
  - [ ] 12/23 前跟进并验收陈昊宇 **A7**（`algorithm/results/` 混淆矩阵、特征重要性图与指标对比表）。
  - [ ] 12/24 收齐陈昊宇（第 6–13 页）与杨宇江（第 14–19 页）PPT，12/25 汇总定稿。
  - [ ] 12/25 听陈昊宇讲解技术流程，12/26–27 全员两次 5 分钟彩排，12/28 汇报。

## 2026-12-18
- **远端同步与杨宇江 B1 实测验收通过（提交 `e663566`）**：
  - 已在桌面克隆仓库 `C:\Users\54893\Desktop\Homework` 并新建隔离虚拟环境 `.venv`；实测 `test_b1.py` 6/6 `OK` + `/_stcore/health` 返回 `200 ok`。
  - **环境安装备注**：本机默认清华源无法解析 `mediapipe`/`streamlit`，改用官方 PyPI 安装成功。
- **组长任务更新**：L1（提交三人组队名单给助教）已完成。

## 2026-12-16
- 初始化 `homework` 私有仓库骨架与全部模块 `README.md`。
- 完成架构规范、冻结接口契约与 12/25 完工时间轴（`doc/plan/division-and-acceptance.md`）。
