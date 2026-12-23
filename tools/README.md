# 排版与布局维护工具

本目录下的四个脚本用于维护站点的排版质量。它们**不是** CI 门禁的一部分
（`audit_layout.py` 需要浏览器），属于按需运行的诊断/修正工具。

## 工具速览

| 脚本 | 用途 | 依赖 | 会改文件？ |
| --- | --- | --- | --- |
| `audit_typography.py` | 源码级中文排版审计（6 类规则） | 无 | 否 |
| `audit_layout.py` | 渲染级布局审计（143 页 × 任意视口） | CDP 浏览器 + websocket-client | 否 |
| `fix_pangu.py` | 批量补 CJK↔拉丁 之间的盘古之白 | 无 | `--write` 才改 |
| `fix_fence_lang.py` | 给缺语言的代码围栏补标签 | 无 | `--write` 才改 |

两个 `fix_*` 脚本**默认 dry-run**，先看输出再决定是否 `--write`。

## 日常用法

```powershell
# 排版审计（改动中文正文后跑一次）
python tools/audit_typography.py docs

# 看某类问题的明细
python tools/audit_typography.py docs --verbose

# 修正盘古之白（先 dry-run 核对）
python tools/fix_pangu.py docs
python tools/fix_pangu.py docs --write

# 补代码围栏语言
python tools/fix_fence_lang.py docs
python tools/fix_fence_lang.py docs --write

# 布局审计（需先起 CDP 浏览器与本地站点）
python -m mkdocs build --strict -d <临时目录>
python -m http.server 8791 -d <临时目录>          # 另开一个终端
python tools/audit_layout.py <urls.txt> out.json 390
```

## 设计背景与坑

**为什么 `fix_pangu.py` 要保护这么多模式**：天真的 `re.sub(r'([\u4e00-\u9fff])([A-Za-z])', ...)`
会破坏版本号、文件扩展名、URL、单位（`5MB`）、路径（`C:\`）。脚本因此先划定
"不可改区间"（行内代码、URL、HTML、链接的 URL 段），再逐字符扫描插入空格；
链接的**锚文本属于可见正文**，需要修正，只有 `](url)` 部分保持不动。

**围栏必须用状态栈解析**：外层 ````markdown 内嵌 ```bash 时，内层的闭合符
会被"遇 ``` 就切换"的朴素写法误判为开启符，导致把后续正文吞进代码块。
`audit_typography.py` 与 `fix_fence_lang.py` 都用 `(字符, 长度)` 栈判定：
只有同字符、长度 >= 栈顶、且信息串为空才算闭合。

**审计器的假阳性教训**：早期版本报了 1681 处"缺空格"，实际 90% 是 markdown
语法噪声（`**粗体**` 标记、`1.` 列表序号）；T8"多余空格"的 758 处也全是
行内代码被剥离后留下的占位空格。**剥离语法时要用哨兵字符占位，不能用空格**
——否则制造出根本不存在的空格问题。报告数字前务必抽样人工核对。

**`overflow-wrap: anywhere` 是刻意的**：表格里的长参数串
（`useplatformclock/useplatformtick/…`）与正文里的注册表路径在窄屏会撑破容器。
`anywhere` 会计入 min-content 计算，因此能让不可断长串折行，避免横向滚动。
代价是折行点可能落在参数中间，属可接受的取舍。

---

## 上游视频监控与视频分析规范（watch_bilibili.py）

`tools/watch_bilibili.py` 是 GitHub Actions `bilibili-watch` 定时看门任务的核心脚本，负责监控配置在 `tools/watch_sources.json` 中的 UP 主合集并在发现新视频时自动创建 `upstream-watch` Issue。

### 视频技术提取与视听校验铁律（AI 处理规范）

后续 AI Agent 在响应与处理此类 Issue 时，必须严格遵守以下执行规范：

1. **直调本机 Magpie `agy-cli` 原生视听链路（2026-12-23 修订，默认 `720P` + 逐档降画质 + 禁擅自改 `vision_analyze`）**：拉取 B 站视频默认请求 **`720P`（`qn=64`，无登录态 HTML5 最高画质）**，禁默认 `360P`（如需 `1080P` 须由用户提供登录态/本地片源；禁止未经授权读取浏览器 Cookie 或执行 `bili login`）。**若文件大小超过端点/模型体积限制（如 `agy 1.6.1` 单请求内联上限 `24 MiB`，建议原始文件 `≤ 18 MiB`；`16 MiB` base64 端点建议 `≤ 12.5 MiB`），必须逐档降低一档画质重新拉取（`720P qn=64` → `480P qn=32` → `360P qn=16`），直到大小合适为止**（并记录实际档位与体积）。`agy-cli` 插件（`0.1.155+`）已原生支持 Gemini 音视频输入；Hermes 的 `video_analyze` 在 `magpie-anthropic` 下报 `video_url is not supported` 属 Hermes 侧漏做协议转换（非插件限制）。处理视频时直接 `POST <magpie>/v1/messages` 传 Anthropic `type: "video"` base64（或 `/v1/chat/completions` 传 `video_url`），**不固定具体 Gemini 模型**，且**勿将 Hermes 主会话强切到 `providers.magpie`（OpenAI）**（Magpie 同步会改回且曾触发原样透传 400 `tool without a valid name`）。**禁止未经用户明确允许自行使用 `vision_analyze`（如 `ffmpeg` 抽 `2x2` 接触表）替代原生 `video` 分析**；若逐档降到最低画质仍超限、遇到非 Gemini 或端点持续失败，必须停下向用户说明原因并征求允许后再切换方案；杜绝调用已停用的 Google AI Studio API 或外部云端脚本；
2. **支持音频输入时跳过字幕提取与 Whisper（2026-12-20）**：当前模型支持原生音频输入（如 `agy-cli` Gemini 均含 `audio`）时，**不要提取 B 站字幕，也不要执行 ffmpeg 提取 WAV + Whisper 转录**。**只有音频与字幕不对应时才需要提取字幕**（例如无声视频却有字幕介绍视频内容）；仅在**用户允许**降级至纯视觉抽帧接触表（`vision_analyze`，无音频）或专有生僻术语存疑时，才按需运行本地 Whisper 校对；
3. **知识库准入严格确认**：未经用户在会话中明确选择与指令确认，严禁擅自向 `docs/` 目录编写或提交文章。

