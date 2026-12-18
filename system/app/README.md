# system/app/ · Streamlit 前端应用

> **负责人**：杨宇江  
> **目录用途**：存放 Streamlit 主应用 `app.py` 及并行开发替身模块 `mock_predict.py`。

---

## 本地试用与自测

在仓库根目录使用已安装项目依赖的 Python 3.10 环境运行。

```bash
python -m streamlit run system/app/app.py --server.address=127.0.0.1
python -m unittest system.tests.test_b1 system.tests.test_b2 -v
```

1. 选择 MP4、AVI 文件，或点击「载入示例视频」。示例是 3 秒的自制步行动画。
2. 播放预览，检查分辨率、时长和帧率。H.264 MP4 直接播放，AVI 等格式用 OpenCV 转成静音 WebM 预览，长边最多 960 像素。转码耗时随视频长度增加，预测仍接收原文件。
3. 点击「运行模拟预测」。当前所有输入均返回固定的 13 个窗口、首次跌倒时刻 1.33 秒和峰值概率 93%。即使示例只有步行动作，也会显示模拟跌倒。这些数值不能用于评价模型。
4. 点击「更换视频」清空预览与预测结果。损坏文件应提示错误并禁用预测。

本阶段已验证 Python 3.10.22、Streamlit 1.65.0、OpenCV 5.1.0。自动化用例验证界面、转码和模拟接口，真实视频联调与失败案例另行记录。

## B2 骨架叠加

**直接演示**　点击「载入示例视频」，默认显示骨架。播放时观察肩、肘、腕、髋、膝、踝和脚尖。绿色表示人物左侧，黄色表示右侧。关闭「骨架叠加」可对照原画，再次打开可复用当前视频已生成的结果。示例坐标与步行动画同源，离线可用。

**自行上传**　在团队预测接口交付前，上传的视频可以通过本机 MediaPipe 单人姿态模型预览骨架。若尚未安装模型，请先激活项目虚拟环境，在仓库根目录运行一次以下命令。

```bash
python -m system.app.pose_preview
```

该命令从 Google 下载 [Pose Landmarker Lite](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task)，校验 SHA-256 后写入当前虚拟环境的 `share/pose_landmarker_lite.task`。已验证 MediaPipe 1.4.0。模型文件不随仓库分发，网页本身不会下载模型或发送视频。未安装时仍可使用内置示例和 B1 功能。

上传后打开「骨架叠加」，等进度条结束再播放。下方显示有可见骨架的帧数，不能据此评价识别准确率。仅显示可见度至少 0.5 且坐标有效的点，不跨过缺失关节连线。未识别到人体时保留原画，全部帧均无骨架时不提供空结果下载。点击「下载骨架视频」可保存静音 WebM，长边最多 960 像素，按原视频标称帧率编码。更换视频后清空缓存。

**联调说明**　`skeleton.render_overlay(path, preview, keypoints)` 接收原始画面归一化坐标，形状为 `(N, 33, 4)`，每点依次为 x、y、z、可见度。按帧序号匹配，忽略多余坐标，缺少坐标的尾帧保留原画。B4 联调时应传入真实预测结果的 `keypoints`，并将骨架缓存与本次结果绑定。当前内置示例使用模拟接口的坐标，外部视频走本地姿态预览，右侧的跌倒判定一律为模拟值。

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
