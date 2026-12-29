---
title: "GNM（Google）—— 生成式人体参数化模型生态（GNM Head × GNM Prediction）与德勤 Physical AI 落点"
type: research-note
created: 2026-12-21
repo: "https://github.com/google/GNM"
project_page: "https://google.github.io/GNM/"
tech_report: "https://arxiv.org/abs/2607.23687"
license: "Apache-2.0"
tags: [GNM, Google, 3DMM, 参数化人体模型, 数字人, 虚拟化身, OpenXR, 形变模型, 模型卡, 德勤落点]
superseded_by: "2026-12-23 - GNM 更新（Google）- GNM Body (Preview) 已上线（37,105 顶点 × 352 身份维 × 195 DoF）+ 热度翻倍 + 量化口径补齐（FLAME 0.748 vs 0.971 mm）与德勤落点修订.md"
revision_note: "⚠️ 本篇写于 2026-12-21 当天，**漏掉了同日发布的 GNM Body (Preview)**（仓库 README News 第一条）。「GNM 只管头，身体要另找」这一判断已在 [[2026-12-23 - GNM 更新（Google）…]] 中修订为「全身 + 手 + 头 + 表情在同一 rig 里（37,105 顶点单一拓扑 / 352 身份维 / 383 表情维 / 195 DoF / 纯线性可微分）」；FLAME 对照的原始数字（held-out 15,000 scans：GNM 0.748mm vs FLAME 0.971mm）与 FLAME **非商用**许可也记在更新篇里。引用本篇时请优先用更新篇。"
---

# GNM（Google）—— 生成式人体参数化模型生态

> **一句话**：Google 开源的 **3D 参数化人体模型生态**（GNM = **G**enerative **a**Nthropometric **M**odel，读作 *genome*）——已发布 **GNM Head**（头部统计模型，含眼球/牙齿/舌头等**口内与眼内结构**）与 **GNM Prediction**（单目图像/视频 → 3D 头模的推理与拟合栈），目标是把 3DMM 从「只做面部轮廓」推进到「**可直接驱动 XR 数字人**」。
> **⭐ 本篇最值得抄的不是模型，是「模型卡体例」**：GLR/GMR 各有一张完整 Model Card（Intended Use / **Out-of-Scope** / 训练数据来源 / 按性别·年龄·族裔·**肤色 MST 1–10** 的切片误差 / **MIA 成员推断攻击测试** / 限制），并把「**生物识别监控与身份识别**」明文列为不支持用途——这套写法可以直接改成我们交付物的「资产合规卡」。
> **口径**：属 3D / 数字人 / Physical AI 线，**不参与 Agent 框架选型**（Hermes v0.14 仍是德勤唯一框架，2026-06-29 决策不变）。

---

## 1. 事实卡（2026-12-21 GitHub API + 仓库实读）

| 项 | 值 |
|---|---|
| 仓库 | `google/GNM`（官网指向 `github.com/google/gnm`，同一仓） |
| 许可 | **Apache-2.0**（**代码与模型权重均为 Apache-2.0**）✅ 可商用 |
| 包名 / 版本 | `google-gnm` **3.0.0**；`requires-python >= 3.12`（实测 3.12 / 3.13） |
| 热度 | **★4,566 / fork 404 / issue 65** |
| 时间 | 建仓 **2026-03-23**；最后推送 **2026-12-20**（GNM Prediction 于 **2026-12-17** 首发） |
| 体积 | repo **380 MB**（含 assets 与示例素材） |
| CI | shape / prediction × **Linux / macOS / Windows** + lint，共 6 个 workflow；**每周日 cron 跑依赖回归**；`GITHUB_TOKEN` 权限**只读**；concurrency 自动取消过期任务 |
| 技术报告 | arXiv **2607.23687**（GNM Head，2026-07-28 公开，v3）；**GNM Prediction 报告「Coming soon」** |
| 官网 | https://google.github.io/GNM/ |

**根结构**：`gnm/shape/`（模型库）· `gnm/prediction/`（感知栈）· `docs/`（项目网站源码）· `assets/` · `pyproject.toml` · `conftest.py` · `.pylintrc`。

---

## 2. 两个已发布包

### ① GNM Head（`gnm/shape/`）—— 参数化头部统计模型
- **几何**：皮肤 + 双眼（内外）+ 牙齿牙龈 + 舌；**密度网格**，控制项四组可解耦：
  - **Identity 253 维** = 头部 170 + 眼球 3 + 牙齿 80（典型值域 −3…+3）
  - **Expression 383 维** = 左眼 100 + 右眼 100 + 下半脸 150 + 舌 32 + 虹膜 1
  - **Head Pose / Translation**：关节轴角旋转 + 全局平移
- **多后端**：同一模型提供 **NumPy / JAX / PyTorch / TensorFlow** 四套实现（`gnm_numpy.py` / `gnm_jax.py` / `gnm_pytorch.py` / `gnm_tensorflow.py`），另有 `gnm_xnp.py` 通用实现
- **语义采样器**：`IdentitySampler`（按性别/族裔属性采样身份）、`ExpressionSampler`（按 "happy" / "surprise" 等标签采样表情）
- **UV 采用 UDIM 布局**（tiles **1001–1007**：皮肤 / 左右眼内 / 左右眼外 / 上下齿龈 / 舌），每区域独占 tile 不重叠；legacy 的 per-region 布局**明确警告不能直接贴单张图**（各区域会采到同一批 texel）
- **加载**：`GNM.from_remote(version=V4, variant=HEAD)` 自动从 CDN（HuggingFace / Kaggle / HTTP）下载并缓存到 `~/.cache/gnm/models/`；也支持 `from_custom_file("*.npz")`
- **转化**：内置 PCA ↔ **OpenXR** 表情转换（`gnm/shape/conversion/`）

### ② GNM Prediction（`gnm/prediction/`）—— 单目图像/视频 → 3D 头模
四段流水线：
1. **GLR（GNM Landmarks Regressor）**：ViT 预测 **729 个稠密 2D landmark**（663 面部 + **66 舌**）+ **逐点不确定度**（像素方差）；两档预设：**ViT Edge XXS ≈ 33 MB**（轻量）/ **ViT-L (TIPSv2 预训练) ≈ 1.59 GB**；TFLite fp32，448×448，静态 batch=1
2. **GMR（GNM Mesh Regressor）**：ViT-L **≈1.9 GB**，输出 identity(253) / expression(383) / rotations(4×3) / translation(3)，可选传入相机内参
3. **Fitter**（JAX 优化库）：以 2D landmark 为目标精修，损失含**稠密重投影 + 参数先验 + 解剖约束 + 碰撞惩罚 + 时序平滑**；支持 PnP 初始化、**从无标定图像估计内参**、多图/视频**共享同一 identity**；4 个场景预设：`SINGLE_PERSON_IMAGE` / `SINGLE_PERSON_IMAGES` / `INDEPENDENT_IMAGES` / `SINGLE_PERSON_VIDEO`
4. **OpenXR Mapper**：383 维 PCA 表情 → **68 个标准 OpenXR blendshape**（≈2.7 MB TFLite），可直接驱动 Unity / Unreal / Blender / Android XR 角色；可选时序平滑、眨眼精修、舌发音后处理

**示例脚本**（统一 CLI：`--input/--output/--landmark_preset/--gmr_preset/--max_frames/--fps`）：`run_landmarks_on_image.py` · `run_gmr_on_image.py` · `fit_gnm_to_image.py` · 以及三个 video 版；不传 `--input` 时跑内置**合成样例**（`sample_data_loader`）。

---

## 3. 安装说明（README 原文要点）

```bash
# 1) 环境：Python 3.12+
mamba create -n gnm python=3.12 && mamba activate gnm     # 也可用 venv / uv
# 2) 代码
git clone https://github.com/google/gnm.git && cd gnm
pip install -e ".[all]"        # 全量；也可选 .[shape-all] / .[predict-all] / .[jax|pytorch|mitsuba|dev]
```

**运行时前置**：
- **LLVM ≥ 15**：Mitsuba 走 Dr.Jit `llvm_ad_rgb` CPU 后端（除非用 CUDA GPU 传 `device=RenderDevice.GPU`）
  - Linux：一般自带（headless 容器需 `apt-get install libllvm18`）
  - macOS：`brew install llvm` + `export DRJIT_LIBLLVM_PATH="$(brew --prefix llvm)/lib/libLLVM.dylib"`
  - Windows：`mamba install -n gnm -c conda-forge libllvm-c19`（注意是 **libllvm-c19**，不是 libllvm19），必要时设 `DRJIT_LIBLLVM_PATH`
- **ffmpeg**：视频示例用 `mediapy`，需 `ffmpeg` 在 PATH
- **kagglehub**（可选）：从 `GNMRemoteSource.KAGGLE` 拉权重时才需要

**权重缓存**：shape → `~/.cache/gnm/models/`；prediction → `~/.cache/gnm/prediction/`（可用 `cache_dir` / `GNM_PREDICTION_CACHE_DIR` / `GNM_CACHE_DIR` / `XDG_CACHE_HOME` 覆盖）。来源可选 `HTTP`（默认）/ `HUGGING_FACE` / `KAGGLE`；也可 `from_custom_dir()` 读本地 checkpoint 目录。

**依赖体量**（pyproject）：核心含 `tensorflow`、`opencv-python`、`scipy`、`trimesh`、`rtree`、`jaxtyping`、`typeguard==2.13.3` 等；`predict` 额外含 `ai-edge-litert`（TFLite 推理）、`jax`、`optax`、`mediapy`、`pygltflib`；`mitsuba` 含 `drjit` + `mitsuba`。

---

## 4. 数据、隐私与公平性（**交付必读段**）

- **只用已授权或合成数据**：GNM Prediction 全部模型与其数据流水线只用 consented / synthetic data，未使用未授权数据。
- **参数不构成身份识别**：官方明确 *These predicted parameters are not uniquely identifying. They are intended for 3D reconstruction, fitting, and animation, **not for identifying individuals***。
- **GLR Model Card 的 Out-of-Scope**（逐字要点）：**不支持多人未裁剪人群检测**；**生物识别监控、身份画像与监控 out of scope**；**不用于临床诊断或医疗评估**。
- **公平性切片**（MPPE 2D，像素；52,283 帧 / 7,282 序列）：GLR-Large 按性别 1.79 vs 1.81；16 组族裔×性别 1.64–2.05；8 组年龄×性别 1.73–2.08；**肤色 MST 1–10：1.74–2.19**；GLR-Small 对应 2.16–2.87。**并做了 MIA（成员推断攻击）测试，记忆化风险低**。
- ⚠️ **官方自陈的模型限制**：训练数据采用 **二元性别 + 4 个宽泛人口群体** 分类，**不能代表性别认同全谱或全球人口多样性**；使用方须自行评估公平性与代表性影响。（→ 任何面向客户/公众的数字人项目，**必须把这条写进交付说明**。）

---

## 5. 本机落地评估（**这台机器当前跑不动全量**）

实测环境：`/root` 磁盘 **95% 已用、仅 3.1 GB 空闲**；内存 3.7 GB（已用 2.8）；**无 GPU**；2 核；`python3 = 3.12.3` ✅；`ffmpeg` ✅；**LLVM 缺失** ❌；**conda/mamba 缺失** ❌（可用 venv/uv 代替）。

结论：
- `pip install -e ".[all]"`（tensorflow + torch + jax + mitsuba）**数 GB**，加上权重 1.59 GB + 1.9 GB、仓库 380 MB → **本机磁盘装不下**；
- 可行路径只有 **GNM Shape（核心）+ GLR-Small（33 MB）**，且须先 `apt install libllvm18`（仅当需要 Mitsuba 渲染时）；模型本体 npz 与 shape 权重体积可接受；
- **建议先扩容磁盘至 ≥30 GB 空闲再动手**；本仓库内容不值得为「试试看」而挤爆盘面。

---

## 6. 德勤落点（Physical AI / 数字人线）

- **B1 参数化人体 = 仿真「人的外观底座」**：identity / expression / pose / translation 四组解耦参数 + UDIM 分区贴图（每区域独占 tile、互不采同一 texel）→ 对 **NemoClaw Physical AI 仿真数据引擎**是现成的**角色外观生成器**（机器人场景之外，人机交互场景必须有可信的人）。
- **B2 评测规模与公平性切片口径**：7,282 段多视角视频 / 149 人 / 52,283 帧，且按性别、年龄、8 类族裔、**MST 肤色 1–10** 全切片报告 → 可直接抄成我们「仿真/生成数据公平性评测」的指标模板（**别只报总体指标**）。
- **B3 模型卡体例 = 我们的资产合规卡模板**：Intended Use / **Out-of-Scope** / 训练数据来源 / 切片指标 / MIA 测试 / 限制 / 许可 → 我们交付任何「数据资产 + 模型」时按这七段写。
- **B4 用途边界话术**：官方把「**生物识别监控与身份识别**」明文列为 out of scope —— 政务/金融客户问「能不能做人脸识别」时，可直接引用这句边界（**参数不构成身份识别**）。
- **B5 参数不构成身份识别**的表述，与我们「证据不等于结论」「模型自述不算证据」的纪律同族。
- **B6 UDIM 不重叠分区**（tiles 1001–1007，可不同分辨率贴图）→ 3D 资产/材质交付管线的直接范式。
- **B7 权重也是 Apache-2.0** → 商务上没有授权障碍（与 Anthropic Rattle 的 Apache-2.0 一致，属可商用绿灯）。
- ⚠️ **不能照搬**：① 训练人口分类为二元性别 + 4 组，**必须显式披露**；② 虽是 Apache-2.0，**生物特征相关合规责任仍在我们**（数据来源、告知同意、留存期限）；③ TensorFlow 依赖较重；④ 本机跑不动；⑤ **GNM Prediction 尚无技术报告**（`Coming soon`），当前只能引用 GNM Head 的报告。
- **口径纪律**：Hermes v0.14 仍是德勤唯一 Agent 框架（2026-06-29 决策）；本篇属 3D/数字人/Physical AI 线，**不参与框架选型**。

---

## 7. 待续

- **GNM Prediction 技术报告**未出 → 等出来后补基准与训练细节。
- `gnm/shape/data/versions/gnm_models_catalog.py`（712 B）与 `gnm_specs.py`（1,117 B）可查模型版本目录，本次未逐行读。
- `docs/head`、`docs/prediction` 为项目网站源码，含可能的可视化 demo 说明。
- 仓库 380 MB / 65 issue 未收 / 模型 v3 与 v4 并存 → 引用需**锁版本（v4.0）**与 commit。
