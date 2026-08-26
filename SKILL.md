---
name: wechat-sticker-pack
description: 创作微信表情包全套素材并投稿就绪。Use when 用户要创作/生成微信表情包、表情专辑、动图表情、GIF表情，或需要微信表情开放平台投稿素材（表情GIF、详情页横幅、专辑封面、聊天页图标）。覆盖流程：角色设计 → 静态表情图 → 图生视频动画 → GIF转换压缩 → 横幅/封面/图标制作 → 打包交付。
---

# 微信表情包创作

## 前置环境

```bash
sudo apt-get install -y -qq ffmpeg gifsicle python3-numpy python3-scipy
export PATH="<media-generate skill>/bin:$PATH"
export QWENWORK_ROUTER_API_KEY="$QW_SESSION_KEY"
export QWENWORK_ROUTER_BASE_URL="$QW_API_BASE_URL"
```

生成媒体用 `media-generate` 技能的 `qwenwork-router` CLI。本 skill 的脚本在 `scripts/` 下。

## 输入确认（开始前问用户）

1. 角色设定：无想法则默认 Q版可爱风（大头小身、粗描边、扁平色）
2. 表情主题：日常打招呼 / 情绪表达 / 情侣甜蜜 / 混合（默认6张）
3. 动图形式：短视频转GIF（推荐）

## 流程

### 1. 角色与表情设计

固定一套角色描述词贯穿所有图，保证形象一致。示例（Q版情侣）：

> A boy with short messy black hair, round face, big expressive eyes, wearing a light blue hoodie; and a girl with long brown hair with a pink hair clip, round face, big eyes, wearing a pink dress. Chibi big-head-small-body kawaii sticker style, bold black outline, flat colors, pure white background.

每张图替换情绪描述（开心/生气/委屈/无语/大哭/害羞等），其余措辞保持不变。

### 2. 生成静态表情图

```
qwenwork-router run qwenwork/open-image-2/generation \
  --prompt "<角色描述 + 情绪描述>" --size 1024x1024 --quality high --json
```

- 并行生成多张，注意 `--max-wait 300`
- 命名：`01_happy.png`、`02_angry.png`…（序号_情绪英文）
- 从 JSON 输出的 `images[0]` 下载（URL 2小时过期，立即下载）

### 3. 图生视频动画

```
qwenwork-router run qwenwork/seedance-2.0/image-to-video \
  --image <静态图> --prompt "<动作描述，与情绪对应>" \
  --resolution 480p --aspect-ratio 1:1 --duration 4 --generate-audio false --max-wait 1200 --json
```

**重要：并发限制为3**。同时最多提交3个视频任务，超出的会被 rejected（错误码1002），等前批完成后再提交下一批。被拒的直接重试即可。

### 4. 转 GIF（用脚本）

```bash
python3 scripts/mp4_to_gif.py input.mp4 output.gif
# 默认 240x240 8fps 目标<1MB；超限自动 gifsicle 压缩、降6fps
```

### 5. 配套素材（微信表情开放平台投稿规格）

| 素材 | 规格 | 要点 |
|------|------|------|
| 详情页横幅 | 750×400 JPG/PNG，<500KB | 无文字、彩色背景、画面丰富有故事性、无透明/白色背景、元素不变形（按比例居中裁切） |
| 专辑封面 | 240×240 PNG | 无文字、与横幅不同构图 |
| 聊天页图标 | 50×50 PNG，<100KB，透明背景 | 仅角色头部正面特写、无白色描边、无边框、主体充满画面 |

**横幅**：生成 `--size 2048x1152`，再按 750:400 比例居中裁切缩放，存 JPG `quality=90` 控制在500KB内。

**聊天页图标**：生成时 prompt 指定 `solid pure green background (#00FF00)`，然后抠图：

```bash
python3 scripts/make_icon.py icon_raw.png 聊天页图标_50x50.png
# 边缘泛洪填充抠背景（保护角色内部颜色），去色边防锯齿，裁切留白，输出50x50
```

横幅/封面/图标三者构图必须不同（平台要求专辑图标唯一）。

### 6. 交付

- GIF 和 PNG 用 `show()` 逐张展示（GIF 直接展示即为动图预览）
- 打包：`zip <名称>.zip <所有素材>` 后展示压缩包
- 中文文件名示例：`横幅_详情页_750x400.jpg`、`封面_240x240.png`、`聊天页图标_50x50.png`

## 常见坑

- ffmpeg palettegen 输出单帧 PNG 必须加 `-update 1`（脚本已处理，用两遍法规避）
- 视频 URL 2小时过期，任务完成立即下载
- `qwenwork-router status <api-path> <task-id>` 可查询超时任务（run 超时不会取消任务）
- GIF 压缩阶梯：gifsicle lossy=200 → 降6fps → 缩200x200，逐级尝试直到达标
