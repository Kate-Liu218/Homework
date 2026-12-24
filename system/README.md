# PoseGuard 系统运行指南

在本机上传单人视频，查看人体骨架、跌倒报警、首次报警时刻和概率曲线。适用于课程演示，结果需结合原视频核对。

- **首次使用**请依次完成环境检查、依赖安装和模型验证，再启动页面。
- **已经安装**可直接跳到[启动与停止](#启动与停止)。若已按[根目录快速开始](../README.md#快速开始从零运行)装好 Full 模型，沿用同一虚拟环境即可。
- **仅需播放备用视频**可直接打开[演示录屏](demo/演示录屏.mp4)。

## 1. 确认环境

以下命令适用于 **Windows x64、PowerShell、64 位 Python 3.10**。CPU 即可运行。首次安装依赖和下载姿态模型需要联网，准备完成后可在本机离线检测。无需下载训练集或重新训练。

在包含 `requirements.txt`、`algorithm` 和 `system` 的**仓库根目录**打开 PowerShell。下面的命令都从这里运行。

```powershell
Get-Item .\requirements.txt, .\system\app\app.py, .\algorithm\models\model.pkl
$python310 = "python"
& $python310 -c "import sys, struct; print(sys.version.split()[0], struct.calcsize('P') * 8, sys.executable)"
```

应列出三个文件，最后一行开头应为 `3.10.x 64`。如果默认版本不符，请先在 Python 3.10 环境中打开 PowerShell，或把 `$python310` 改为对应 `python.exe` 的完整路径并重新检查。使用 Windows Python 启动器时可用 `py -0p` 查找已登记的解释器。使用 Conda 时可在已激活的 3.10 环境中查看 `python -c "import sys; print(sys.executable)"` 的输出。

## 2. 创建独立环境并安装依赖

在仓库的上一级创建 `.venv-poseguard`。下文直接调用环境内的解释器，不必激活环境或更改 PowerShell 执行策略。若已按根目录说明创建 `.venv`，可跳过创建命令，将后续各处的解释器路径改为 `$py = ".\.venv\Scripts\python.exe"`。

```powershell
& $python310 -m venv ..\.venv-poseguard
$py = "..\.venv-poseguard\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip check
```

最后应显示 `No broken requirements found.`。版本以 [requirements.txt](../requirements.txt) 为准。OpenCV 由 `opencv-contrib-python` 提供，同一环境无需另装 `opencv-python`。

## 3. 准备模型并验证推理

| 模型 | 来源与作用 |
| --- | --- |
| 随机森林 | [algorithm/models/model.pkl](../algorithm/models/model.pkl) 随仓库提供，包含分类器和报警阈值。若缺失，请先取回同版本仓库文件。 |
| MediaPipe Pose Landmarker Full | 用下方命令安装到当前 Python 环境的 `share/pose_landmarker_full.task`，为每帧提取 33 个关键点。换环境后要再次准备。 |

```powershell
$py = "..\.venv-poseguard\Scripts\python.exe"
& $py -m algorithm.src.extract --install-model
& $py -m unittest system.tests.test_b4.DetectionTests.test_real_model_on_walk -v
```

安装器从 Google 下载 Full 文件并校验 SHA-256，已有正确文件时直接复用。看到 `Installed Pose Landmarker Full` 或 `Pose Landmarker Full already verified` 后，确认步行样例测试显示 `Ran 1 test` 和 `OK`，且没有 `skipped`。单独启动网页不能验证模型已装好。

## 启动与停止

每次新开 PowerShell 都从仓库根目录执行。端口已被占用时，把 `$port` 改为 `8502` 等空闲端口。

```powershell
$py = "..\.venv-poseguard\Scripts\python.exe"
$port = 8501
& $py -m streamlit run system/app/app.py --server.address=127.0.0.1 --server.port=$port --server.headless=true --browser.gatherUsageStats=false
```

保持终端运行，在浏览器打开 [http://127.0.0.1:8501](http://127.0.0.1:8501)。如果改用了 8502，打开 [http://127.0.0.1:8502](http://127.0.0.1:8502)。按 `Ctrl+C` 停止服务。

**首次自检**　点击「载入示例视频」→「开始检测」。看到步行动画、骨架、13 个概率窗口和「未检测到跌倒」后，点击「更换视频」上传自己的 MP4 或 AVI。示例也调用真实模型。

**真人演示**　按[现场顺序](demo/README.md#现场演示顺序)先上传 [正常片](demo/demo_normal_01.mp4)，检测后点击「更换视频」，再上传 [跌倒片](demo/demo_fall_01.mp4)。前者不报警，后者应在视频第 2.00 秒首次报警。两段都已随仓库提供，无需下载 URFD 数据集。

## 后续操作

- [上传、结果解读与故障排查](app/README.md) 包含视频要求、首次报警与峰值的区别，以及缺少模型等问题的处理。
- [回归测试与真人视频报告](tests/README.md) 列出测试命令、跳过项和误报漏报记录。
- [现场演示](demo/README.md) 提供真人样例、操作时间点和离线备用录屏。

系统模块由杨宇江维护。[任务与验收清单](../doc/plan/division-and-acceptance.md) · [推理接口契约](../doc/api/predict-interface.md) · [系统进度](../doc/progress/system.md)
