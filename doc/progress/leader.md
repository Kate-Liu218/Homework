# 组长进度日志（刘宸宇）

> 按时间倒序追加，每天 22:00 前更新。负责范围：根目录、`doc/` 全部文书、里程碑验收（M1–M5）、背景调研、PPT 汇总与汇报。

## 2026-12-21
- **组长独立任务已全部提前推进至 12/25 终稿合稿前夕**（远端检查无新增提交，HEAD 仍为 `f0e6292`）：
  - [x] **升级根目录 `README.md` 并实测校验**：补齐 `python -m algorithm.src.extract --install-model` 必跑步骤、镜像源提示、实测核心指标表、回归测试与一键训练命令、演示素材链接，移除过期 `mock_predict.py` 提示。
  - [x] **对齐架构文档 `doc/architecture/system-design.md`**：精确同步 `requirements.txt` 锁定版本、`features.py` 6 信号 × 4 统计 = 24 维特征、`MAX_GAP=5` / `MIN_VALID_SAMPLES=15`、`model.pkl` 阈值 `0.65` 校验及实测指标。
  - [x] **完成 5 分钟演讲稿与答辩手册 `doc/presentation/speech-and-qa.md`**：含 20 页逐页演讲稿（控时 4:30–4:50，含第 18 页演示/切换录屏口令）、技术白话速览卡、10 个高频答辩追问（含波比跳误报、雪地远景漏报、0.65 阈值选择等实测题）、彩排与 U 盘拷贝清单。
  - [x] **发布防冲突合稿规范**：更新 `doc/presentation/README.md` 与 `doc/README.md`，约定陈昊宇交 `parts_algo_6_13.pptx`、杨宇江交 `parts_sys_14_19.pptx`，避免二进制 `.pptx` 冲突。
  - [x] **M4 提前勾选 2/5 项**：根目录 `README.md` 从零启动步骤核验 + PPT 第 1 页分工表核验。
- **当前阻塞 / 仅待队友交付项（收齐即可 12/25 终稿收官）**：
  - [ ] **陈昊宇**：A7（`algorithm/results/` 图表与对比表，12/23）、A8（`parts_algo_6_13.pptx`，12/24）、A9（给组长讲解 A7 与核心细节，12/25）。
  - [ ] **杨宇江**：B7（核对 `system/` README 及协助复核根 README，12/24）、B8（`parts_sys_14_19.pptx`，12/24）。
  - [ ] **刘宸宇（待队友交付后执行）**：12/25 合并为 `跌倒检测系统_最终汇报_v2.0.pptx` + PDF 备份并勾选 M3/M4 剩余项；12/26–27 组织两次彩排（M5）；12/28 现场汇报。

## 2026-12-19
- **远端拉取与全量验收（已同步至 `b31dd42`，共合并 12 个新提交）**：
  - **陈昊宇 A1–A6 验收通过**：`requirements.txt` 锁定 `streamlit==1.65.0`、`mediapipe==1.4.0`、`opencv-contrib-python==4.11.0.86`、`numpy==1.26.4`（本机 `.venv` 已同步并通过 `pip check`）；Pose Landmarker Full 安装校验通过；`labels.csv` 覆盖 70 段视频（train 49 / val 11 / test 10，**零重叠**）；70 份关键点 CSV 共 11,936 帧（失败 2,326 帧，**19.49%**）；`python -m algorithm.src.train` 一键重跑得到的 `model.pkl` 与远端 **SHA-256 完全一致**（`db701e72...da31e`）。测试集 219 有效窗口：随机森林 Accuracy 0.9589 / Precision 1.0000 / Recall 0.7353 / **F1 0.8475**（阈值 0.65），显著优于规则基线（F1 0.5556）。
  - **杨宇江 B2–B6 验收通过**：`system/tests/` 共 **29 项自动化测试通过**（28 passed，1 skipped 为可选 Lite 模型）；B5 完成 14 段真人视频测试（URFD 4/4 报警 + 6/6 不报警；外部 2 波比跳误报、1 雪地远景漏报）；B6 `system/demo/演示录屏.mp4` 校验可正常播放（52.3s、1080p、9.38 MB）。
  - **里程碑结论**：**M1（4/4）通过、M2（6/6）提前通过、M3（4/5）通过**（仅剩陈昊宇 A7：`algorithm/results/` 图表与对比表，截止 12/23）。
- **组长截至 12/20 全部任务提前完成**：
  - [x] **L2（背景调研 + 图表）**：依据国家统计局《2021–2025 年国民经济和社会发展统计公报》及国家卫健委/中国疾控中心资料补齐 `doc/materials/background-research.md`，移除全部待核对占位，并生成趋势图 `doc/presentation/aging_trend_2021_2025.png`。
  - [x] **L3（外部演示视频实测入库）**：从 MIT 许可仓库 `punpayut/Fall-Detection` 筛选并经真实 `predict_video()` 与视觉抽帧复核，入库 `system/demo/demo_fall_01.mp4`（1.68 MB，报警 2.00s / 峰值 95.8%）与 `system/demo/demo_normal_01.mp4`（1.63 MB，未报警 / 峰值 56.8%），完整登记来源链接于 `system/demo/README.md`。
  - [x] **L4（20 页统一 PPT 模板定稿）**：生成 `doc/presentation/跌倒检测系统_汇报模板_v1.0.pptx`（第 1–5、20 页为组长正式初稿且已嵌入老龄化趋势图；第 6–19 页为陈昊宇、杨宇江标准化指引页并附验收核实数据），同步更新 `slides-outline-leader.md` 与 `doc/presentation/README.md`。

## 2026-12-18
- **远端同步与杨宇江 B1 实测验收通过（提交 `e663566`）**：
  - 已在桌面克隆仓库 `C:\Users\54893\Desktop\Homework` 并新建隔离虚拟环境 `.venv`；实测 `test_b1.py` 6/6 `OK` + `/_stcore/health` 返回 `200 ok`。
  - **环境安装备注**：本机默认清华源无法解析 `mediapipe`/`streamlit`，改用官方 PyPI 安装成功。
- **组长任务更新**：L1（提交三人组队名单给助教）已完成。

## 2026-12-16
- 初始化 `homework` 私有仓库骨架与全部模块 `README.md`。
- 完成架构规范、冻结接口契约与 12/25 完工时间轴（`doc/plan/division-and-acceptance.md`）。
