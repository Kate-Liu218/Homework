# 系统设计规范（System Design）

> **负责人**：刘宸宇（设计汇总）｜**执行方**：陈昊宇（`algorithm/`）、杨宇江（`system/`）  
> 本文档已与当前仓库实现代码（`requirements.txt`、`algorithm/src/*.py`、`system/app/*.py`）保持一致。未经组长确认，不得私自更改核心流程或接口。

---

## 1. 任务定义

- **输入**：一段单人视频（`.mp4` / `.avi`）。
- **输出**：画面中是否发生跌倒、首次跌倒时刻（秒）、每个时间窗口的跌倒概率曲线、叠加人体骨架后的可视化视频。
- **应用定位**：居家养老、养老院与病房的跌倒辅助监测工具（医工结合），**不宣称医疗诊断功能**。

---

## 2. 处理管线（5 步）

1. **关键点提取（`algorithm/src/extract.py`）**：使用 MediaPipe Tasks 的 **Pose Landmarker Full**（权重安装至 `<venv>/share/pose_landmarker_full.task` 并做 SHA-256 校验），逐帧检测 33 个人体关键点 `(x, y, z, visibility)`；检测失败帧填充 `NaN`。对仓库 `raw/` 下的 URFD 双画面 Camera 0 原片自动裁切右半幅 RGB 画面提取，并把叠加坐标映射回原片。
2. **预处理（`algorithm/src/features.py`）**：
   - 对每个关键点独立进行**短缺失线性插值**（`MAX_GAP = 5` 帧）；连续缺失超过 5 帧保留 `NaN`。
   - 姿态几何坐标以**髋部中点为原点**、以**躯干长度为尺度**归一化；高度与下降速度采用视频内中位躯干长度作为固定尺度以保留真实平移与导数。
3. **特征提取（`algorithm/src/features.py`）**：使用**滑动窗口（`WINDOW_SIZE = 30` 帧，`WINDOW_STRIDE = 5` 帧）**切片；若窗口内任一信号有限样本少于 `MIN_VALID_SAMPLES = 15` 帧，该窗口行保留 `NaN`（与帧号严格对齐，不参与报警）。
4. **分类预测（`algorithm/src/predict.py`）**：
   - **基线模型**：基于规则阈值（躯干最大倾角 + 髋部最大下降速度）的判定逻辑。
   - **主模型**：随机森林（Random Forest）二分类器；`algorithm/models/model.pkl` 同时保存 `model`、`threshold`（验证集选为 `0.65`）及 `feature_names`，推理时强制校验特征名、特征维数与类别顺序。
5. **系统交互（`system/app/app.py`）**：Streamlit 网页端上传视频（H.264 MP4 直播，AVI 等自动转码静音 WebM 预览），展示 OpenCV 骨架叠加视频、跌倒红色报警提示、首次跌倒时刻与交互式概率曲线。

---

## 3. 统一技术栈（对齐 `requirements.txt`）

| 类别 | 锁定选型 | 说明 |
| --- | --- | --- |
| 编程语言 | Python 3.10 | 全组统一版本（已在 Windows x64 Python 3.10.22 验证） |
| 关键点检测 | `mediapipe==1.4.0` | MediaPipe Tasks Pose Landmarker Full，CPU 即可运行 |
| 视频读写与绘制 | `opencv-contrib-python==4.11.0.86` | 提供 `cv2`，读帧、转码与骨骼叠加绘制（替代 `opencv-python` 避免冲突） |
| 数值与表格 | `numpy==1.26.4`、`pandas==2.3.3` | 关键点数组与窗口特征矩阵 |
| 模型与持久化 | `scikit-learn==1.7.2`、`joblib==1.6.0` | 随机森林训练、评估、导出与加载 `model.pkl` |
| 科研出图 | `matplotlib==3.10.9` | 趋势图、混淆矩阵、特征重要性 |
| 前端界面 | `streamlit==1.65.0` | 纯 Python 交互界面（使用 `horizontal=True`、`width="stretch"` 等新 API） |

---

## 4. 特征设计（6 项逐帧信号 × 4 统计量 = 24 维特征）

以下与 `algorithm/src/features.py` 的 `SIGNAL_NAMES` / `FEATURE_NAMES` 完全一致：

| 信号名 | 计算方式 | 物理含义 |
| --- | --- | --- |
| `torso_tilt_deg` | 归一化后肩部中点到髋部中点连线与竖直方向的夹角（度） | 跌倒时身体由竖直转为近似水平 |
| `hip_height` | `(1 - hip_y) / median_torso_len` | 跌倒后髋部重心高度明显降低 |
| `hip_down_speed` | `diff(hip_y) * (fps / median_torso_len)` | 区分“快速跌倒”与“缓慢坐下/蹲下” |
| `head_height` | `(1 - nose_y) / median_torso_len`（鼻部关键点 index 0） | 跌倒后头部显著降低 |
| `head_down_speed` | `diff(nose_y) * (fps / median_torso_len)` | 头部快速下坠是跌倒的典型强特征 |
| `body_aspect_ratio` | 可见关键点（`visibility >= 0.5`）外接框 `宽 / 高` | 站立时高 > 宽；倒地后通常宽 > 高 |

每项信号在 30 帧滑动窗口内计算 `mean`、`std`、`min`、`max` 四个统计量，共 **24 维 float32 特征**。

---

## 5. 数据划分与当前实测基线

- **数据集**：UR Fall Detection Dataset（URFD，70 段 Camera 0 视频：30 段跌倒 + 40 段日常活动，共 11,936 帧，Pose Landmarker Full 未检出 2,326 帧 / **19.49%**）。
- **窗口标签**：若滑动窗口与标注的跌倒区间 `[fall_start, fall_end]`（闭区间）有重叠，则标为 `1`（跌倒），否则标为 `0`（正常）。
- **防止数据泄露（强约束）**：严格**按视频 ID 分层划分**：`train` 49 段（1,129/1,364 有效窗口）、`val` 11 段（345/369 有效窗口）、`test` 10 段（219/301 有效窗口），经核验三集零重叠。
- **验证集选定阈值**：规则基线为躯干最大倾角 ≥ 80° 且髋部最大下降速度 ≥ 2.5（躯干长度/秒）；随机森林为概率 ≥ **0.65**。
- **测试集实测对比（同一批 219 个有效窗口）**：

| 模型 | Accuracy | Precision | Recall | F1-Score | 混淆矩阵（TN / FP / FN / TP） |
| --- | ---: | ---: | ---: | ---: | --- |
| 规则阈值（基线） | 0.8904 | 0.7500 | 0.4412 | 0.5556 | 180 / 5 / 19 / 15 |
| **随机森林（主模型）** | **0.9589** | **1.0000** | **0.7353** | **0.8475** | **185 / 0 / 9 / 25** |

- **外部与边界验证（B5 + L3）**：URFD 测试集视频级 4/4 跌倒报警 + 6/6 日常不报警；外部 MIT 示例 `demo_fall_01.mp4` 正确报警（2.00s / 95.8%）、`demo_normal_01.mp4` 正确排除（56.8%）；困难外部场景存在波比跳误报（83.0% / 70.5%）与雪地远景俯拍漏报（14.9%），详见 [system/tests/test_report.md](../../system/tests/test_report.md)。
