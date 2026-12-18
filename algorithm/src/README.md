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
| [`predict.py`](predict.py) | ④ 统一推理接口 | 暴露 `extract_keypoints`、`compute_features`、`predict_video` 供 `system/app/app.py` 接入 | 12/21 |

## A4 特征输出

- `predict.compute_features(keypoints, fps)` 调用 `features.py`，返回每个 30 帧窗口的 24 列 `float32` 特征。窗口步长为 5 帧，末尾不足 30 帧的部分不成窗。`features.window_frame_bounds(N)` 返回从 0 开始、包含两端的帧号，可直接与 A2 的 `fall_start` 和 `fall_end` 对齐。
- 列顺序见 `features.FEATURE_NAMES`。六个信号依次为躯干倾角、髋部高度、髋部下降速度、鼻尖高度、鼻尖下降速度和身体宽高比。每个信号按均值、总体标准差、最小值、最大值排列。
- 每个关键点只插值前后都有观测且连续缺失不超过 5 帧的缺口。窗口内每个信号至少需要 15 个有效样本，否则该窗口整行保留 `NaN`。训练时可用 `np.isfinite(X).all(axis=1)` 标记可用行，并对窗口帧号和标签应用同一掩码。
- 躯干倾角和宽高比使用以髋部为原点、逐帧按躯干长度缩放的图像坐标。宽高比使用 `visibility >= 0.5` 的关键点。高度以图像底部为原点，下降速度朝下为正，两者都按整段视频的有效躯干长度中位数缩放。速度只使用相邻帧，并按 FPS 换算为每秒变化量。

## A6 视频推理

在仓库根目录直接调用冻结接口，传入本地 MP4 或 AVI 路径。

```python
from algorithm.src.predict import predict_video

result = predict_video("algorithm/data/raw/fall-01-cam0.mp4")
print(result["is_fall"], result["fall_time"])
```

- `times` 按原视频帧率给出窗口中心时刻。`fall_time` 取第一处达到模型阈值的有效窗口中心。
- 部分窗口缺少有效特征时，`probs` 对应位置以 `0.0` 占位，只有有效窗口参与报警。视频短于 30 帧时返回空曲线。有完整窗口但完全无法评分时抛出 `ValueError`。
- 对仓库 `algorithm/data/raw/` 中的 URFD 原片，模型取右半边 RGB 画面提取特征。`predict_video()` 返回的 `keypoints` 已映射到原始全画面坐标，帧号可用于骨架叠加。其他视频按整帧 RGB 输入。

## 运行方式（在仓库根目录 `homework/` 下执行）

使用 Python 3.10，依赖锁定为 Streamlit 1.65.0 和 MediaPipe Tasks 1.4.0。激活项目虚拟环境后先安装依赖，再安装一次 [Google Pose Landmarker Full](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker#models)。安装命令校验 SHA-256，并将 `.task` 文件写入当前虚拟环境的 `share/`。读取视频和推理时使用本地模型文件。

```bash
python -m pip install -r requirements.txt
python -m algorithm.src.extract --install-model
```

准备好本地 URFD 原始视频后，可重新提取关键点和训练模型。
```bash
python -m algorithm.src.extract
python -m algorithm.src.train
```
