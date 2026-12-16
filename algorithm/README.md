# algorithm/ · 数据与算法模块

> **负责人**：陈昊宇（成员 A）  
> **目录用途**：负责数据集清洗与标注、MediaPipe 关键点提取、物理特征工程、规则基线与随机森林模型训练、实验评估出图，以及向 `system/` 提供统一推理接口。

---

## 子目录结构与说明

| 路径 | 说明 |
| --- | --- |
| [data/README.md](data/README.md) | URFD 数据集指引与 `labels.csv` 标签规范 |
| [data/raw/README.md](data/raw/README.md) | 原始视频存放区（不入库） |
| [data/keypoints/README.md](data/keypoints/README.md) | 提取出的逐视频关键点 CSV 存放区 |
| [src/README.md](src/README.md) | 4 个核心脚本（`extract.py` / `features.py` / `train.py` / `predict.py`）说明 |
| [models/README.md](models/README.md) | 训练产出 `model.pkl` 存放区 |
| [results/README.md](results/README.md) | 评估指标表、混淆矩阵、特征重要性图、方法对比表 |

---

## 任务清单（A1–A9）与里程碑

- **M1（12/17 晚）**：配好 Python 3.10 环境、锁定根目录 `requirements.txt`；下载 URFD 至 `algorithm/data/raw/`。
- **M2（12/21 晚）**：完成 `labels.csv`、`extract.py`（统计失败率）、`features.py`、`train.py`（按视频划分防泄露，产出 `models/model.pkl`）及 `predict.py` 交付。
- **M3（12/23 晚）**：配合杨宇江完成联调；在 `algorithm/results/` 输出完整评估图表（指标表、混淆矩阵、特征重要性、规则基线 vs 随机森林对比）。
- **M4（12/24–25）**：完成第 6–13 页 PPT，并给组长刘宸宇讲解 30 分钟技术流程与实验结果。

## 必须遵守的契约
- 对外接口签名与返回字典严格遵循 [doc/api/predict-interface.md](../doc/api/predict-interface.md)。
- 特征与数据集划分规范见 [doc/architecture/system-design.md](../doc/architecture/system-design.md)。
- 每天 22:00 前更新 [doc/progress/algorithm.md](../doc/progress/algorithm.md)。
