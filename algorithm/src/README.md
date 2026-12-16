# algorithm/src/ · 算法源码目录

> **负责人**：陈昊宇  
> **目录用途**：存放关键点提取、特征工程、模型训练与统一推理接口 4 个核心 Python 模块。

---

## 脚本职责

| 文件 | 对应流程 | 核心职责 | 截止时间 |
| --- | --- | --- | --- |
| `extract.py` | ① 关键点提取 | 批量读取 `algorithm/data/raw/` 视频，调用 MediaPipe Pose 输出 `keypoints/*.csv`，统计失败率 | 12/19 |
| `features.py` | ②③ 预处理与特征 | 缺失帧插值、髋部/躯干归一化、30 帧步长 5 帧滑动窗口、计算 5 类物理统计特征 | 12/20 |
| `train.py` | 模型训练与评估 | 按视频划分训练/验证/测试集，训练规则基线与随机森林，保存 `model.pkl` 并输出图表到 `results/` | 12/21–23 |
| [`predict.py`](predict.py) | ④ 统一推理接口 | 暴露 `extract_keypoints`、`compute_features`、`predict_video` 供 `system/app/app.py` 调用（已建好骨架） | 12/21 |

## 运行方式（在仓库根目录 `homework/` 下执行）
```bash
python -m algorithm.src.extract
python -m algorithm.src.train
```
