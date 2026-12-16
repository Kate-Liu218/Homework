# system/app/ · Streamlit 前端应用

> **负责人**：杨宇江  
> **目录用途**：存放 Streamlit 主应用 `app.py` 及并行开发替身模块 `mock_predict.py`。

---

## 核心页面功能
1. **视频上传区**：支持 `.mp4` / `.avi` 文件上传与原始视频预览。
2. **骨架叠加播放**：读取返回的 `keypoints`（形状 `(N, 33, 4)`），使用 OpenCV 在视频帧上绘制人体骨骼连线并展示。
3. **跌倒报警提示**：当 `is_fall=True` 时，高亮红色报警框并显示 `fall_time`（首次跌倒时刻，秒）。
4. **概率时间曲线**：横轴为 `times`（秒），纵轴为 `probs`（跌倒概率 `0~1`），清晰标出阈值线。

---

## 并行开发切换方法（重要）
- **12/17 – 12/21（陈昊宇未交付真实模型前）**：在 `app.py` 中导入替身接口：
  ```python
  from system.app.mock_predict import predict_video
  ```
- **12/22 联调日（切换为真实算法接口）**：只需改为：
  ```python
  from algorithm.src.predict import predict_video
  ```
  两者的输入参数和返回字典字段完全一致。
