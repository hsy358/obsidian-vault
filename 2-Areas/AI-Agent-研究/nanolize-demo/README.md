---
title: nanolize Nano Code2Video 最小可跑 demo（Blender 4.5 LTS + Cycles CPU + numpy/scipy 程序化音频）
date: 2026-12-26
type: demo-code
subject: github.com/NVlabs/nanolize 的 nano-code2video skill 规范落地示例（本机无 GPU 实跑通过）
tags: [demo, code2video, Blender, Cycles, numpy, scipy, ffmpeg, nanolize, NVlabs]
related_notes:
  - ../2026-12-26 - NVlabs nanolize + Nano Code2Video - 多智能体代码转视频编排与德勤 Agent 平台借鉴点.md
---

# nanolize Code2Video 最小 demo（2026-12-26）

> 目的：证明「**代码 → 视频**」这条链路在**无 GPU、无 Slurm、无模型账号**的普通机器上成立。
> 严格遵循 `nano-code2video/skill/references/blender.md` + `references/audio.md` 的规范。
> 实测：**Cycles CPU / 2 核 / 3 GB 内存**，640×360 @24fps 6 帧 + 音频 → h264 mp4，**5 分 03 秒**。

## 文件

| 文件 | 作用 |
|---|---|
| `scene.py` | Blender 场景：木桌 / 背景墙 / 玻璃弹珠 / 红书 / 陶瓷杯 / 铅笔；暖 key + 冷 fill；相机 31mm + DOF 锁弹珠；弹珠 ease-out 滚动并同步自转 |
| `audio.py` | numpy/scipy 程序化音频：房间底噪 + 玻璃滚木（带通 1200–3600 Hz）+ 撞书瞬态；`put()` 严格落在 `[0, N_SAMPLES)`；`assert` 校验 finite / 非静音 / 长度 |
| `render.sh` | `set -euo pipefail` → `blender -b --python-exit-code 1 -P scene.py -a` → ffmpeg 混流 |

## 规范落点（对照 skill 要求）

1. **规格硬编码**：`W, H, FPS, DUR = 640, 360, 24, 0.25` → `N_FRAMES = int(round(DUR * FPS))`；音频侧 `N_SAMPLES = int(round(DUR * SR))`。**不用 `-shortest` 之类裁流参数**。
2. **无外层臃肿**：没有 `argparse` / `sys.argv` / 环境开关 / `README` / `.gitignore` / `requirements.txt` / 锁文件；不 vendoring 任何库。
3. **零残留**：临时帧目录 `build/` 在渲染后 `rm -rf`。
4. **密集但安全**：模块级执行 + 扁平函数；`mat()` / `place()` 两个共用工厂；省略 docstring 与注释性横幅。
5. **防御底线只留两类**：音频边界与 A/V 精确对齐（`put()` + `assert`）；`--python-exit-code 1` 让 Blender 的 Python 错误在 `set -euo pipefail` 下立刻失败。
6. **视觉打磨底线**：暖 key（`#ffdbA8` 系）+ 冷 fill 拉开层次；AgX view transform；DOF 浅景深。

## 🩸 最大的坑：Blender 默认启动场景的立方体

**症状**：渲染出来是一整片**均匀浅桃色**（左暖右冷渐变），**无物体、无地平线**。

**根因**：`bpy.ops.mesh.primitive_*` **不会清空启动场景** —— Blender 自带一个
**2×2×2 的立方体在原点**，正好挡在相机（y=−1.45）正前方 0.45 m，默认灰白材质被 key/fill 一照，
就是那片「浅桃色」。

**修法（场景脚本第一行）**：
```python
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
```

**排查路径（三步，值得复用）**：
1. **极简场景验证渲染管线** —— 排除 Cycles / 驱动 / 环境问题；
2. **`bpy.context.view_layer.update()` 之后再做投影诊断** —— headless 下 `matrix_world` 是**陈旧的**，
   不刷新会打印出「所有物体都在 (0,0,0)、相机朝 (0,0,−1)」这类**假象**，极易误判；
3. **正交俯视图 + 打印 `dimensions`** —— 一眼看出那个 `dims=(2,2,2)` 的外来物。

## 复现

```bash
# 需：Blender 4.5 LTS（本机手动装，apt 只有 4.0.2）、ffmpeg、numpy+scipy
bash render.sh        # → out/final.mp4
```

> 注：本机 `github.com:443` 不通，拉上游仓库走 `codeload.github.com` 的 tarball。
