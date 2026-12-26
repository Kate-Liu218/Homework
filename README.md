# 基于人体姿态估计的跌倒检测系统（homework）

> 《人工智能导论》期末课程项目仓库（三人小组）。**目标完工：2026-12-25｜现场汇报：2026-12-28**  
> 本仓库参考 `Zhixin-AI-Companion` 的**分模块隔离 + `doc/` 单一事实来源**架构设计：所有文书、规范、接口契约与进度日志统一沉淀在 `doc/` 下（纯 Markdown 为主），便于团队成员与 AI 助手直接读取全部上下文。

---

## 成员分工与目录归属（核心约定）

| 角色 | 姓名 | 负责目录 | 核心职责 | 入口说明 |
| --- | --- | --- | --- | --- |
| **组长（统筹 / 验收 / 汇报）** | 刘宸宇 | 根目录 + `doc/` | 项目统筹、阶段验收、背景调研、PPT 汇总、5 分钟现场汇报 | [doc/README.md](doc/README.md) |
| **成员 A（数据与算法）** | 陈昊宇 | `algorithm/` | 数据下载与清洗、MediaPipe 关键点提取、特征工程、模型训练评估与推理接口 | [algorithm/README.md](algorithm/README.md) |
| **成员 B（系统与调试）** | 杨宇江 | `system/` | Streamlit 界面、骨架叠加与报警、前后端联调、功能测试与演示录屏 | [system/README.md](system/README.md) |

---

## 系统处理流程

```text
 输入视频 (.mp4 / .avi)
     │
     ▼
 ① 关键点提取  algorithm/src/extract.py   MediaPipe Pose Landmarker Full，逐帧输出 33 个关键点 (x, y, z, visibility)
     │
     ▼
 ② 预处理      algorithm/src/features.py  短缺失线性插值 (MAX_GAP=5) → 髋部中心/躯干长度归一化
     │
     ▼
 ③ 特征提取    algorithm/src/features.py  滑动窗口 (30 帧，步长 5 帧) → 6 项信号 × 4 统计量 = 24 维特征
     │
     ▼
 ④ 分类        algorithm/src/predict.py   规则阈值 (基线) / 随机森林 (主模型，阈值 0.65) → 每窗口跌倒概率
     │
     ▼
 ⑤ 结果输出    system/app/app.py          骨架叠加视频 + 红色跌倒报警 + 概率曲线 + 跌倒时刻
```

---

## 当前版本与核心实测指标

- **数据集**：UR Fall Detection Dataset（URFD，70 段 Camera 0 视频，11,936 帧，按视频 ID 分层划分 `train 49 / val 11 / test 10`，**零跨集泄露**）。
- **关键点检测**：MediaPipe Pose Landmarker Full，未检出帧 2,326 帧（失败率 **19.49%**）。
- **测试集指标（219 个有效滑动窗口，同一批窗口公平对比）**：

| 模型 | 验证集阈值 | Accuracy | Precision | Recall | F1-Score |
| --- | --- | ---: | ---: | ---: | ---: |
| 规则阈值（基线） | 躯干倾角 ≥ 80° & 髋部下降 ≥ 2.5 | 0.8904 | 0.7500 | 0.4412 | 0.5556 |
| **随机森林（主模型）** | 概率 ≥ **0.65** | **0.9589** | **1.0000** | **0.7353** | **0.8475** |

- **系统与演示素材**：
  - 自动化回归测试（B1–B4）：共 29 项，默认环境 **28 项通过、1 项可选 Lite 预览测试跳过**（补装可选 Lite 后 29 项全通过）。
  - 外部演示跌倒样本：[system/demo/demo_fall_01.mp4](system/demo/demo_fall_01.mp4)（MIT 许可，实测 2.00 秒报警 / 峰值 95.8%）。
  - 外部演示正常样本：[system/demo/demo_normal_01.mp4](system/demo/demo_normal_01.mp4)（MIT 许可，实测未报警 / 峰值 56.8%）。
  - 现场兜底录屏：[system/demo/演示录屏.mp4](system/demo/演示录屏.mp4)（52.3 秒，1080p，9.38 MiB / 9.84 MB）。
  - 最终汇报材料：[20 页终版 PPT（v2.0）](doc/presentation/跌倒检测系统_最终汇报_v2.0.pptx) ｜ [PDF 备份](doc/presentation/跌倒检测系统_最终汇报_v2.0.pdf)

---

## 核心约束（全组共同遵守）

1. **目录隔离**：原则上只修改自己负责目录下的文件；跨模块调用仅通过冻结接口完成。
2. **接口冻结**：`algorithm/src/predict.py` 对 `system/app/app.py` 暴露的函数签名与返回格式定义于 [doc/api/predict-interface.md](doc/api/predict-interface.md)，修改前须经组长确认。
3. **防数据泄露**：训练与测试严格**按视频划分**（49 / 11 / 10），同一视频的滑动窗口不得跨集。
4. **大文件不入库**：`algorithm/data/raw/` 下的原始数据集视频已被 `.gitignore` 忽略；演示视频放 `system/demo/` 且保持轻量化。
5. **文书全部留档**：所有需求、方案、分工、验收、进度日志全部留在 `doc/`，确保 AI 助手随时可读取完整项目状态。

---

## 规范与文书入口索引

- **文档总目录**：[doc/README.md](doc/README.md)
- **系统架构与特征设计**：[doc/architecture/system-design.md](doc/architecture/system-design.md)
- **模块间冻结接口契约**：[doc/api/predict-interface.md](doc/api/predict-interface.md)
- **分工、验收清单与时间轴**：[doc/plan/division-and-acceptance.md](doc/plan/division-and-acceptance.md)
- **每日进度日志**：[组长刘宸宇](doc/progress/leader.md) ｜ [算法陈昊宇](doc/progress/algorithm.md) ｜ [系统杨宇江](doc/progress/system.md)
- **背景调研与课程要求**：[background-research.md](doc/materials/background-research.md) ｜ [course-requirements.md](doc/materials/course-requirements.md) ｜ [Word 版分工清单](doc/materials/跌倒检测项目_分工与验收清单.docx)
- **PPT 汇报与答辩材料**：[doc/presentation/README.md](doc/presentation/README.md) ｜ [5 分钟演讲稿与 10 题答辩手册](doc/presentation/speech-and-qa.md)
- **开发与提交规范**：[CONTRIBUTING.md](CONTRIBUTING.md)

---

## 快速开始（从零运行）

> 统一使用 **Python 3.10**，所有命令均在仓库根目录 `homework/` 下执行。

```powershell
# 1. 创建并激活虚拟环境（Windows PowerShell）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. 安装锁定依赖（若默认国内镜像站缺失 mediapipe/streamlit，加 -i https://pypi.org/simple）
pip install -r requirements.txt

# 3. 安装并校验 MediaPipe Pose Landmarker Full 姿态模型（必跑）
python -m algorithm.src.extract --install-model

# 4. 启动 Streamlit 交互界面
streamlit run system/app/app.py
```

> 更多页面操作与故障排查见 [system/README.md](system/README.md)。

### 常用复现与测试命令

```powershell
# 运行 B1–B4 系统回归测试（共 29 项，默认 28 项通过、1 项可选 Lite 预览测试跳过）
python -m unittest discover -s system/tests -p "test_*.py" -v

# 一键复现随机森林训练与测试集评估（基于已提取的 70 份关键点 CSV）
python -m algorithm.src.train
python -m algorithm.src.evaluate
```

- 本系统定位为“跌倒检测辅助工具”，不宣称医疗诊断功能。
