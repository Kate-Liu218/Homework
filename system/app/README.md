# PoseGuard · 视频跌倒检测

负责人为杨宇江。页面使用陈昊宇提供的 `algorithm.src.predict.predict_video(video_path)`，自制示例与上传视频走相同的推理流程。`mock_predict.py` 仅提供回归测试数据。

## 在本机运行

在仓库根目录激活 Python 3.10 虚拟环境。首次使用时安装项目依赖和 MediaPipe Pose Landmarker Full。

```bash
python -m pip install -r requirements.txt
python -m algorithm.src.extract --install-model
python -m streamlit run system/app/app.py --server.address=127.0.0.1
```

第二条命令联网下载姿态模型，校验 SHA-256 后写入当前环境的 `share/pose_landmarker_full.task`。随机森林文件 `algorithm/models/model.pkl` 随仓库提供。配置完成后可在本机离线检测，网页不会自动下载模型。缺少模型或推理失败时保留原视频并提示错误，不展示上次结果。

## 操作与结果

1. 上传 MP4 或 AVI，或点击「载入示例视频」体验自制步行动画。尽量保持单人全身入镜，至少提供 30 帧。H.264 MP4 直接播放，AVI 等格式会转成静音 WebM 供浏览器预览。
2. 点击「开始检测」。模型按 30 帧窗口、5 帧步长分析视频。首次跌倒时刻为第一个触发报警的窗口中心时间，单位为秒。界面直接采用 `is_fall` 和 `fall_time`，无报警时显示短横线。
3. 概率图的红色横虚线标出模型文件中的阈值，竖虚线标出首次报警时刻。悬停可查看窗口时间和概率。姿态不足的窗口由接口以 0 占位，不参与报警。整段无法评分时提示错误。
4. 切换「骨架叠加」可对照原画。骨架直接使用本次返回的 `(N, 33, 4)` 数组，按原帧号绘制。绿色和黄色分别代表人物左、右侧。不可见、超出画面或可见度低于 0.5 的点不连线，缺失帧保留原画。可下载等帧率的静音 WebM，长边最多 960 像素。
5. 点击「重新检测」重新推理，或「更换视频」清空当前视频、骨架和结果。临时文件在处理完成后删除。

## URFD 双画面视频

普通上传直接把原文件交给算法。对于保留原文件名（如 `fall-01-cam0.mp4`、`adl-01-cam0.mp4`）的 640×240 URFD 视频，算法自带的裁切逻辑只对指定原始数据目录生效。网页在临时目录用 FFV1 无损保留右侧 320×240 彩色画面，按原帧率调用相同接口。绘制前将横坐标映射回右半画面，并按原始宽度换算深度。**改名后会按普通视频处理**。

## 回归验证

```bash
python -m unittest discover -s system/tests -p "test_*.py" -v
```

`test_b4.py` 包含实际模型对步行动画的推理、返回值校验、双画面裁切与坐标回映、短视频和推理失败清理。缺少 Full 模型时真实推理测试会跳过。旧版 B2 的独立 Lite 预览测试仅在本机另有 Lite 模型时运行。自动化检查与少量联调样本不能用于估算模型准确率。

联调素材来自 [UR Fall Detection Dataset](https://fenix.ur.edu.pl/mkepski/ds/uf.html)，按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 用于课程验证，原片未纳入仓库。参考文献为 Bogdan Kwolek 和 Michal Kepski（2014），*Human fall detection on embedded platform using depth maps and wireless accelerometer*，Computer Methods and Programs in Biomedicine 117(3)，489–501。
