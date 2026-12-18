# algorithm/models/ · 模型权重存放区

> **负责人**：陈昊宇  
> **目录用途**：存放训练保存的随机森林模型文件 `model.pkl`（由 `algorithm/src/train.py` 使用 `joblib.dump` 生成，12/21 M2 里程碑前提交）。

## 约定
- 最终模型文件名固定为 `algorithm/models/model.pkl`，供 `algorithm/src/predict.py` 加载推理。
- 随机森林模型体积较小（通常仅数 MB），可直接随仓库提交以便联调与现场演示。

## 重新训练和加载

在仓库根目录运行 `python -m algorithm.src.train`。脚本读取 A2 的视频划分、A3 的关键点和 FPS，并复用 A4 的窗口特征。训练集用于拟合随机森林。规则阈值和随机森林概率阈值按验证集 F1 选择，F1 相同时优先召回率。测试集指标使用同一批有效窗口。

`joblib.load("algorithm/models/model.pkl")` 返回四个字段。

- `model` 保存训练好的随机森林。调用 `model.predict_proba(X)[:, 1]` 得到类别 `1`（跌倒）的概率。
- `threshold` 保存验证集选定的跌倒概率阈值。
- `feature_names` 按模型要求的顺序记录 A4 的 24 列特征。
- `rule_thresholds` 保存最大躯干倾角 `tilt_deg` 和最大髋部下降速度 `down_speed` 的阈值。规则同时检查两个阈值，下降速度的单位是躯干长度每秒。
