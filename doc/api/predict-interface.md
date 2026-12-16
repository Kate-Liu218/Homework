# 冻结接口契约（`algorithm` ↔ `system`）

> **实现方**：陈昊宇（`algorithm/src/predict.py`）  
> **调用方**：杨宇江（`system/app/app.py`）  
> **变更规则**：接口签名与返回字段已冻结；任何改动须先经组长刘宸宇确认并同步更新本文档。

---

## 1. 导入路径

所有 Python 模块统一从**仓库根目录 `homework/`** 导入：

```python
from algorithm.src.predict import extract_keypoints, compute_features, predict_video
```

在陈昊宇完成真实模型前，杨宇江先使用替身模块实现并行开发：

```python
from system.app.mock_predict import predict_video
```

---

## 2. 函数契约明细

### 2.1 `extract_keypoints(video_path: str) -> tuple[np.ndarray, float]`
- **输入**：`video_path`（视频文件路径字符串）。
- **输出**：二元组 `(keypoints, fps)`：
  - `keypoints`：`np.ndarray`，`dtype=float32`，形状为 `(N, 33, 4)`，其中 `N` 为总帧数，`33` 为 MediaPipe Pose 关键点数，最后一维依次为 `(x, y, z, visibility)`。**未检测到人体的帧全部填 `np.nan`**。
  - `fps`：`float`，视频帧率（若视频元数据异常可兜底返回 `30.0`）。

### 2.2 `compute_features(keypoints: np.ndarray, fps: float) -> np.ndarray`
- **输入**：`keypoints`（形状 `(N, 33, 4)`）、`fps`（帧率）。
- **输出**：`features`：`np.ndarray`，`dtype=float32`，形状为 `(W, F)`，其中 `W` 为滑动窗口数（默认窗口 30 帧、步长 5 帧），`F` 为特征维度。

### 2.3 `predict_video(video_path: str) -> dict`
- **输入**：`video_path`（视频文件路径字符串）。
- **输出**：字典 `dict`，必须包含以下 5 个键：

| 键名 | 类型 | 说明 |
| --- | --- | --- |
| `"times"` | `list[float]` | 每个滑动窗口对应的时间点（单位：秒，长度 `W`） |
| `"probs"` | `list[float]` | 每个滑动窗口的跌倒概率，范围 `[0.0, 1.0]`（长度 `W`） |
| `"is_fall"` | `bool` | 整段视频是否判定发生跌倒 |
| `"fall_time"` | `float \| None` | 首次检测到跌倒的时刻（单位：秒）；未跌倒时为 `None` |
| `"keypoints"` | `np.ndarray` | 形状 `(N, 33, 4)`，供前端 `app.py` 绘制视频骨架叠加层使用 |

### 返回值示例

```python
{
    "times": [0.5, 0.67, 0.83, 1.0],
    "probs": [0.05, 0.12, 0.88, 0.91],
    "is_fall": True,
    "fall_time": 0.83,
    "keypoints": np.ndarray(...)  # shape (N, 33, 4)
}
```
