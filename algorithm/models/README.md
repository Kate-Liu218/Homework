# algorithm/models/ · 模型权重存放区

> **负责人**：陈昊宇  
> **目录用途**：存放训练保存的随机森林模型文件 `model.pkl`（由 `algorithm/src/train.py` 使用 `joblib.dump` 生成，12/21 M2 里程碑前提交）。

## 约定
- 最终模型文件名固定为 `algorithm/models/model.pkl`，供 `algorithm/src/predict.py` 加载推理。
- 随机森林模型体积较小（通常仅数 MB），可直接随仓库提交以便联调与现场演示。
