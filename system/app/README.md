# system/app/ · Streamlit 前端应用

> **负责人**：杨宇江  
> **目录用途**：存放 Streamlit 主应用 `app.py` 及并行开发替身模块 `mock_predict.py`。

---

## 本地试用与自测

在仓库根目录使用已安装项目依赖的 Python 3.10 环境运行。

```bash
python -m streamlit run system/app/app.py --server.address=127.0.0.1
python -m unittest system.tests.test_b1 -v
```

1. 选择 MP4、AVI 文件，或点击「载入示例视频」。示例是 3 秒的自制步行动画。
2. 播放预览，检查分辨率、时长和帧率。H.264 MP4 直接播放，AVI 等格式用 OpenCV 转成静音 WebM 预览，长边最多 960 像素。转码耗时随视频长度增加，预测仍接收原文件。
3. 点击「运行模拟预测」。当前所有输入均返回固定的 13 个窗口、首次跌倒时刻 1.33 秒和峰值概率 93%。即使示例只有步行动作，也会显示模拟跌倒。这些数值不能用于评价模型。
4. 点击「更换视频」清空预览与预测结果。损坏文件应提示错误并禁用预测。

本阶段已验证 Python 3.10.22、Streamlit 1.65.0、OpenCV 5.1.0。自动化用例验证界面、转码和模拟接口，真实视频联调与失败案例另行记录。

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
- **12/22 联调日（切换为真实算法接口）**：改为以下导入，同步更新模拟模式标识、说明和测试，并核对真实数据的时间轴与帧数。
  ```python
  from algorithm.src.predict import predict_video
  ```
  两者的输入参数和返回字典字段完全一致。
