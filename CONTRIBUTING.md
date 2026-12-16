# 协作与提交规范（CONTRIBUTING）

> **负责人**：刘宸宇（组长）  
> 本规范旨在保证 12/16 – 12/25 短周期开发期间三人并行协作不冲突、代码结构清晰可验收。

---

## 1. 仓库权限与分工边界

- **刘宸宇（组长）**：负责根目录文件（`README.md`、`CONTRIBUTING.md`）与 `doc/` 全目录；负责各里程碑（M1–M4）验收及最终汇报。
- **陈昊宇（数据与算法）**：负责 `algorithm/` 及 `requirements.txt` 版本锁定。
- **杨宇江（系统与调试）**：负责 `system/`。

> 如需修改对方目录下的文件，或调整 [接口契约](doc/api/predict-interface.md)，需在群里说明并由**刘宸宇**确认后同步更新 `doc/`。

---

## 2. 提交规范

### 提交前缀
- `docs: ...` —— 更新文档、PPT 规划、进度日志、课程材料（主要 `doc/`）
- `feat(algo): ...` / `fix(algo): ...` —— `algorithm/` 新增功能或修复
- `feat(sys): ...` / `fix(sys): ...` —— `system/` 新增功能或修复
- `chore: ...` —— 依赖、`.gitignore` 等工程配置

### 日常提交流程
1. 每次写代码或改文档前先拉取最新代码：
   ```bash
   git pull --rebase origin main
   ```
2. 查看变更，确认没有误加原始视频或虚拟环境：
   ```bash
   git status
   ```
3. 提交并推送：
   ```bash
   git add <修改的文件>
   git commit -m "feat(algo): implement mediapipe keypoint extraction"
   git push origin main
   ```

---

## 3. 禁止提交到 Git 的内容

- ❌ 原始数据集视频（`algorithm/data/raw/` 下的视频文件）
- ❌ Python 虚拟环境（`.venv/`、`venv/`）、`__pycache__/`
- ❌ IDE 本地配置（`.vscode/`、`.idea/`）
- ❌ 个人账号、密钥、API Token 或未经授权的他人隐私视频
- ⚠️ `system/demo/` 下的演示视频与兜底录屏请保持单文件 **< 20 MB**，避免仓库臃肿。

---

## 4. 每日进度同步规则

- 每天 **22:00 前**，请陈昊宇、杨宇江和刘宸宇分别在 `doc/progress/` 下对应文件（`algorithm.md`、`system.md`、`leader.md`）倒序追加当天完成情况与阻塞项，并在群里告知。
- 每个里程碑（12/17、12/21、12/23、12/25）完成后，由刘宸宇在本地拉取 `main` 分支按 [验收清单](doc/plan/division-and-acceptance.md) 实测勾选。
