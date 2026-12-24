# PoseGuard 页面操作与故障排查

首次运行先完成[环境配置、依赖安装和模型准备](../README.md)，以后直接按[启动命令](../README.md#启动与停止)打开本机页面。所有 PowerShell 命令都在仓库根目录执行。

## 从上传到查看结果

1. **选视频。** 点击「选择视频」或拖入 MP4、AVI 文件，单个文件不超过 200 MB。也可点击「载入示例视频」使用仓库内的 3 秒步行动画。建议固定机位、单人全身入镜，至少 30 帧。
2. **检查预览。** 播放视频，核对文件名、分辨率、时长和帧率。H.264 MP4 可直接播放，AVI 等格式会生成静音 WebM 预览。等右侧出现「视频已就绪」后再点击「开始检测」。
3. **查看结果。** 红色「跌倒报警」表示至少一个有效窗口达到模型阈值，绿色「未检测到跌倒」表示没有窗口触发报警。无法评分时页面给出错误提示，保留原视频供检查。
4. **核对骨架。** 检测成功后默认开启「骨架叠加」。播放视频或关闭开关对照原画，绿色和黄色分别标记人物左侧和右侧。点击「下载骨架视频」保存静音 WebM，长边最多 960 像素，帧率沿用原片。
5. **重试或换片。** 「重新检测」会重新推理。「更换视频」清空预览、骨架和检测结果。需要保留骨架视频时先下载。上传内容在本机处理，处理结束后删除临时文件。

## 如何读报警和曲线

横轴为视频内的秒数，纵轴为模型输出的跌倒概率。一个窗口包含 30 帧，相邻窗口相差 5 帧。鼠标悬停可查看窗口中心时刻和概率。

- **红色横虚线**是随机森林模型文件中的阈值，当前为 65%。姿态不足的窗口以 0 占位，不参与报警。整段无法评分时不会给出正常判定。
- **红色竖虚线**是第一个触发报警的窗口中心。无报警时不显示竖线，首次跌倒时刻显示「—」。这不是视频处理耗时。
- **峰值**是整段视频中最高的窗口概率，页面按整数百分比显示。以[现场跌倒片](../demo/demo_fall_01.mp4)为例，2.00 秒时概率为 76.1%，首次达到阈值。2.50 秒时达到峰值 95.8%，页面显示 96%。[备用录屏](../demo/README.md#b6-现场备用)采用另一段 URFD 视频，首次报警在 3.17 秒。

上传视频与内置示例均通过 [detection.py](detection.py) 调用 `algorithm.src.predict.predict_video(video_path)`。报警依据 `is_fall` 和 `fall_time`，曲线使用 `times` 和 `probs`，骨架按返回的 `(N, 33, 4)` 关键点逐帧绘制。可见度低于 0.5、坐标无效或超出画面的关节不连线，缺失帧保留原画。`mock_predict.py` 只提供测试数据，推理失败不会切换到模拟结果。

## URFD 双画面视频

普通视频使用原文件推理。对于 640×240 的 URFD Camera 0 原片，请保留 `fall-01-cam0.mp4` 或 `adl-01-cam0.mp4` 这样的文件名。网页在临时目录用 FFV1 无损提取右侧 320×240 彩色画面，保留帧率和帧序号，绘制时把坐标映射回原片。文件名或分辨率不匹配时会按普通视频处理，结果可能改变。

## 常见问题

| 现象 | 处理办法 |
| --- | --- |
| 找不到 `requirements.txt`、`system` 或 `algorithm` | 回到仓库根目录，确认三个路径都存在。不要在 `system/app` 中启动。 |
| 提示找不到 Python、Streamlit 或 `cv2` | 按[运行指南](../README.md)确认 64 位 Python 3.10 和 `$py` 路径。用同一个解释器安装依赖、运行 `pip check` 并启动页面。 |
| 端口被占用或网页打不开 | 保持启动终端开启，核对浏览器地址与终端输出。若端口冲突，修改 `$port` 后重新执行启动命令。 |
| 网页能打开，但报模型缺失或校验失败 | 确认仓库中的 `algorithm/models/model.pkl` 存在。在启动页面的同一环境重跑下方安装与自检命令。Lite 不能代替 Full。 |
| 无法读取视频或生成预览 | 检查文件是否完整、帧率和时长是否有效，必要时重新导出为 H.264 MP4。仅改扩展名不会转码。 |
| 视频过短或没有可用姿态窗口 | 选用至少 30 帧、光线充足、全身可见的片段。30 帧仅是长度下限，不保证能识别到人体。 |
| 画面与预测不符 | 先对照原画和骨架。多人入镜时每帧最多返回一人，运动、遮挡、远景都可能误判。参见[真实失败案例](../tests/test_report.md)。 |

### 重新检查姿态模型

```powershell
$py = "..\.venv-poseguard\Scripts\python.exe"
& $py -c "from algorithm.src.extract import POSE_MODEL_PATH; print(POSE_MODEL_PATH)"
& $py -m algorithm.src.extract --install-model
& $py -m unittest system.tests.test_b4.DetectionTests.test_real_model_on_walk -v
```

如果演示电脑无法访问模型下载站，可在能联网的电脑上用相同版本的仓库执行安装命令，再将已校验的 `pose_landmarker_full.task` 复制到目标电脑第一条 Python 命令打印的位置，必要时创建 `share` 目录。再次运行安装命令会先检查本地文件，校验通过即可离线使用。依赖包仍需提前装好。

联调素材来自 [UR Fall Detection Dataset](https://fenix.ur.edu.pl/mkepski/ds/uf.html)，按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 用于课程验证，原片未纳入仓库。参考文献为 Bogdan Kwolek 和 Michal Kepski（2014），*Human fall detection on embedded platform using depth maps and wireless accelerometer*，Computer Methods and Programs in Biomedicine 117(3)，489–501。
