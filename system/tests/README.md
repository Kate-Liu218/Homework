# 系统自检与功能测试

先按[系统运行指南](../README.md)准备环境和两个模型。在仓库根目录运行以下 PowerShell 命令，测试会自行加载界面，无需先启动 Streamlit 服务。

## 检查真实模型

```powershell
$py = "..\.venv-poseguard\Scripts\python.exe"
& $py -m unittest system.tests.test_b4.DetectionTests.test_real_model_on_walk -v
```

必须看到 `test_real_model_on_walk` 运行且结果为 `OK`，不能有 `skipped`。该用例实际读取 [walk.mp4](../demo/walk.mp4)，检查 90 帧、33 个关键点、13 个时间窗口、模型阈值和未报警判定。它主要验证推理链路，不能用来估算真人跌倒的识别率。

## 运行完整回归

```powershell
$py = "..\.venv-poseguard\Scripts\python.exe"
& $py -m unittest discover -s system/tests -p "test_*.py" -v
```

当前共有 29 项测试，覆盖上传与解码、骨架叠加、报警与概率图、真实接口和失败后的状态清理。部分界面测试使用固定数据，以便稳定复现指定的报警场景。

| 结果 | 如何判断 |
| --- | --- |
| `Ran 29 tests` 和 `OK` | 29 项均已运行并通过。 |
| `OK (skipped=1)` | 检查带 `skipped` 的行。只跳过依赖旧版 Lite 模型的 `test_blank_frame` 时，正常页面功能不受影响。 |
| `test_real_model_on_walk` 被跳过 | Full 姿态模型缺失。运行 `& $py -m algorithm.src.extract --install-model`，再做真实模型检查。 |
| `FAIL` 或 `ERROR` | 查看失败用例名和异常末行，按[排查指南](../app/README.md#常见问题)处理后重测。 |

要单独覆盖旧版 Lite 预览测试，可联网执行 `& $py -m system.app.pose_preview`，随后重跑完整回归。日常使用只需 Full 姿态模型和随机森林。

## 浏览器手动验收

按[启动命令](../README.md#启动与停止)打开页面。先用仓库内的[两段真人视频](../demo/README.md#现场演示顺序)验收。以下是当前模型在 65% 阈值下的预期结果。

| 操作 | 预期现象 |
| --- | --- |
| 载入示例视频，点击「开始检测」 | 出现骨架、13 个窗口和绿色「未检测到跌倒」。 |
| 切换骨架开关、播放并下载 | 原画与叠加画面可切换，下载的静音 WebM 可播放。 |
| 更换视频，上传 [demo_normal_01.mp4](../demo/demo_normal_01.mp4) 并检测 | 绘制 90/90 帧骨架，13 个窗口。峰值 56.8%（页面 57%），无报警、无红色竖线，首次时刻为「—」。 |
| 更换视频，上传 [demo_fall_01.mp4](../demo/demo_fall_01.mp4) 并检测 | 绘制 122/122 帧骨架，19 个窗口。首次报警 2.00 秒，峰值 95.8%（页面 96%）。 |
| 点击「更换视频」 | 回到「等待上传视频」，上次的报警、曲线和骨架清空。 |
| 上传不足 30 帧的可解码视频并检测 | 提示视频过短，无旧报警或新判定。 |

2026-12-24 在 Edge 实测两段 MP4，原片和骨架视频均能播放，报警、首次时刻、曲线点数和峰值符合上表。两段演示片单独验收，不计入以下 B5 样本。

## B5 测试记录

- [测试报告与失败案例](test_report.md) 覆盖 10 段 URFD 测试视频和 4 段外部真人视频，包含参考标签、首次报警时刻、峰值、姿态覆盖和误报漏报分析。
- [逐段结果 CSV](b5_results.csv) 包含原始数值、峰值窗口动作特征和送测文件 SHA-256。峰值概率采用 0–1 标度，无报警时首次报警秒数留空。

B5 的 14 段测试原片和对应截图仅保存在本地。复测 URFD 时，请保留[双画面原片和原文件名](../app/README.md#urfd-双画面视频)。
