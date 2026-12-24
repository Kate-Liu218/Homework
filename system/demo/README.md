# system/demo/ · 演示视频与兜底录屏

系统操作与录屏由杨宇江负责，现场两段真人演示素材由刘宸宇提供。

## 现场演示顺序

按[系统运行指南](../README.md)提前装好依赖和模型，启动网页并用内置示例自检。提前在本地播放器打开[备用录屏](演示录屏.mp4)，暂停在 00:13。现场按[第 18 页讲稿](../../doc/presentation/speech-and-qa.md)操作，约 45 秒。

1. **先演示正常动作。** 在网页上传 [demo_normal_01.mp4](demo_normal_01.mp4)，预览后点「开始检测」。播放骨架，确认绿色「未检测到跌倒」、首次时刻为「—」、峰值 57%。
2. **再演示跌倒。** 点「更换视频」，上传 [demo_fall_01.mp4](demo_fall_01.mp4) 并检测。指向红色报警和 2.00 秒的竖线，悬停查看概率。峰值 96%，横虚线为 65% 阈值。页面峰值取整，下表保留一位小数。
3. **若页面卡顿**，全屏播放录屏的 00:13–00:34 片段。录屏使用另一组 URFD 样本，首次报警为 3.17 秒。录屏只用于播放，请勿上传检测。

## 文件与版权约定
1. 网上视频仅用于课堂演示，**不在仓库外二次传播**，并在下表与 PPT 第 18 页注明来源链接。
2. 为防止 Git 仓库体积过大，提交到本目录的视频文件请控制为轻量格式（建议单文件 **< 20 MB**，MP4 H.264 编码）。
3. 录屏时长不超过 1 分钟。完整操作时间点见下方。

## 演示素材登记表

| 文件名 | 类型（跌倒/正常/录屏） | 来源链接（网图/网视频必写） | 备注 |
| --- | --- | --- | --- |
| `walk.mp4` | 步行动画 | 本组系统模块自制，程序生成 | B1 预览样例，3 秒、960 × 540、30 fps，用于预览和真实推理自检，不作真人测试 |
| `walk_pose.npz` | 示例关节坐标 | 来自 `walk.mp4` 的动画关节与相机投影 | 数组 `keypoints` 为 float32，形状 (90, 33, 4)，未使用的点填 NaN。仅用于 B2 演示，不作训练或评估数据 |
| `demo_fall_01.mp4` | 跌倒演示（外部实测） | [punpayut/Fall-Detection](https://github.com/punpayut/Fall-Detection/blob/main/deployment/huggingface_space/fall_example_2.mp4)（MIT 许可） | 1280×720、30 fps、4.07 秒、1.68 MiB（H.264 直接播放）；室内单人行走后倒地，实测 `is_fall=True`，首次报警 **2.00 秒**，峰值 **95.8%**（19/19 窗口有效） |
| `demo_normal_01.mp4` | 正常日常动作（外部实测） | [punpayut/Fall-Detection](https://github.com/punpayut/Fall-Detection/blob/main/deployment/huggingface_space/fall_example_4.mp4)（MIT 许可） | 1280×720、30 fps、3.00 秒、1.63 MiB（H.264 直接播放）；室内单人快跑/步行，实测 `is_fall=False`，峰值 **56.8%**（阈值 65%，13/13 窗口有效） |
| [演示录屏.mp4](演示录屏.mp4) | B6 系统实录 | 杨宇江录制，片中使用 [URFD](https://fenix.ur.edu.pl/mkepski/ds/uf.html) 的 Camera 0 样本 | 52.30 秒，9.84 MB（9.38 MiB），H.264，1920×1080，30 fps，静音 |

## B6 现场备用

提前将 [演示录屏.mp4](演示录屏.mp4) 下载到演示电脑。现场需要切换时，直接用本地播放器全屏播放，无需启动 Streamlit、加载模型或连接网络。右侧为后期添加的步骤提示，鼠标位置用蓝色圆圈标记。仅加速了两次等待模型计算的画面，视频动作保留原速。

| 录屏位置 | 操作与讲解 |
| --- | --- |
| 00:00 | 上传并播放 `fall-01-cam0.mp4`。左半是深度图，模型分析右半的彩色画面。 |
| 00:09 | 点击「开始检测」，调用本地姿态模型和随机森林。 |
| 00:13 | 关闭再开启「骨架叠加」，播放带关节连线的跌倒片段。 |
| 00:24 | 回看首次报警帧并悬停查看曲线。原片 3.17 秒时概率为 76.9%，超过 65% 阈值。3.33 秒达到峰值 91.6%，页面取整显示 92%。 |
| 00:34 | 点击「更换视频」，上传并检测 `adl-01-cam0.mp4`。主动下蹲片段峰值为 36.0%，未报警。 |

片源为 [UR Fall Detection Dataset](https://fenix.ur.edu.pl/mkepski/ds/uf.html) 的[跌倒原片](https://fenix.ur.edu.pl/mkepski/ds/data/fall-01-cam0.mp4)和[日常活动原片](https://fenix.ur.edu.pl/mkepski/ds/data/adl-01-cam0.mp4)。片中添加了骨架、检测结果和中文操作说明，录屏按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可用于非商业课程演示，原片未入库。引用 Bogdan Kwolek、Michal Kepski（2014），*Human fall detection on embedded platform using depth maps and wireless accelerometer*，Computer Methods and Programs in Biomedicine 117(3)，489–501。
