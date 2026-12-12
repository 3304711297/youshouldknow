---
applies_to:
  - Windows 10
  - Windows 11
  - NVIDIA 显卡（RTX 30/40/50 及主流桌面/笔记本 GPU）
risk: medium
verified_on: 2026-12-12
tweak_module: []
---

# NVIDIA 进阶优化（五）：Profile Inspector 深度调校与陷阱辨析

> **分类**：显卡优化 · NVIDIA
>
> **适用场景**：系统未安装 NVIDIA App、新版驱动不再内置旧版控制面板、或需要通过 [NVIDIA Profile Inspector（官方 Releases）](https://github.com/Orbmu2k/nvidiaProfileInspector/releases) 直接调校底层 DRS（Driver Settings）配置库时，理清 ReBAR 之外的高频设置项、多值联动规则与常见认知误区。
>
> **系列定位**：ReBAR 专项见[第（一）篇](./NVIDIA进阶优化-ReBAR强制开启.md)，常规界面路径见[控制面板清单](./NVIDIA进阶优化-控制面板设置.md)与 [DLSS 预设模型](./NVIDIA进阶优化-DLSS超分预设模型.md)；本文聚焦 NPI `3.x`（`3.0.2.1` 稳定版 / `3.0.2.3+`）下容易配错或产生冲突的底层参数。

---

## 一、显示器隐藏配置与 G-SYNC / 低延迟联动

### 1.1 `0x<厂商EDID小端>:<型号>` 隐藏显示器档与 `0x106D5CFF`

在控制面板中为非 G-SYNC 官方认证的 FreeSync / Adaptive-Sync 显示器勾选 **「为所选显示器型号启用设置」** 时，驱动除了改写全局 VRR 开关，还会新建一条以显示器硬件 ID 命名的隐藏配置文件（例如 HKC `HKC2405` 对应 `0x6321:0x2405`）：

| 设置项 | Hex ID | 作用与典型值 | 注意事项 |
| --- | --- | --- | --- |
| `Do Not Display This Profile In The Control Panel` | `0x106D5CFF` | `0` 显示 / **`1` 隐藏（控制面板自动写入）** | 防止显示器内部档位出现在 3D 程序管理列表中 |
| `GSYNC - Application Mode` | `0x1194F158` | `0` Off / **`1` Fullscreen only** / `2` Fullscreen and Windowed | 控制该显示器的每屏 G-SYNC 启用状态 |

> ⚠️ **NPI 为什么不能直接像控制面板那样点一下就对显示器生效（Issue #467）？**
> 驱动仅在显示器重连或显示驱动重启时才重新读取该隐藏显示器档。NVIDIA 控制面板修改后会调用内部接口通知刷新，而单纯用 NPI 改写 DRS 不会立刻重新初始化显示器；无控制面板/App 时需热插拔显示器，或借由调用 `NvAPI_RestartDisplayDriver` 的工具（如 [green-scripts](https://github.com/aufkrawall/green-scripts)）触发重载。

### 1.2 全局 G-SYNC 与低延迟模式的「双写」真相

| 设置项 | Hex ID | 关键枚举值 | 机制与常见误区 |
| --- | --- | --- | --- |
| `GSYNC - Global Mode` | `0x1094F1F7` | `0` Off / **`1` Fullscreen only** / `2` Fullscreen and Windowed | `1` 是驱动默认；Win11 下原生/FSO Flip 模型无边框通常亦可生效，选 `2` 易使桌面软件误触发 VRR |
| `GSYNC - Application Mode` | `0x1194F158` | 同上（全局与显示器档共用 ID） | 与 `0x1094F1F7` 保持一致 |
| `GSYNC - Application State` | `0x10A879CF` | **`0` Allow** / `1` Force Off / `2` Disallow / `3` ULMB / `4` Fixed Refresh | `0` 表示遵从 `VRR_MODE` 策略；单个老游戏闪屏可在此项改 `2` 或 `4` |
| `Prefered Refreshrate` | `0x0064B541` | `0` App / **`1` Highest available** | 开启 G-SYNC 时控制面板会自动设为 `1`，**仅限制独占全屏 3D 应用的刷新率选择，不改变桌面空载频率** |
| `Ultra Low Latency - CPL State` | `0x0005F543` | `0` Off / **`1` On** / `2` Ultra | 控制面板状态记录项（与实际开关配套） |
| `Ultra Low Latency - Enabled` | `0x10835000` | **`0` Off** / `1` On（驱动 `430.00+`） | **仅 `Ultra` 档会置 `1`** |
| `Maximum Pre-Rendered Frames` | `0x007BA09E` | `0` App / **`1`–`8`** | 限制 DX9 / DX11 的 CPU 预渲染帧队列 |

- **控制面板「开」vs「超高」在 DRS 里的实际对应关系（[NPI Issue #318](https://github.com/Orbmu2k/nvidiaProfileInspector/issues/318)）**：
  - **低延迟模式 = 开（`On`）**：`0x0005F543 = 1` + `0x10835000 = 0` + `0x007BA09E = 1`。仅将 DX9 / DX11 渲染队列压至 1 帧，没有 Ultra 按帧即时提交带来的微卡顿副作用。
  - **低延迟模式 = 超高（`Ultra`）**：`0x0005F543 = 2` + `0x10835000 = 1` + `0x007BA09E = 1`。
- **与 Reflex / V-Sync 的优先关系**：DX12 / Vulkan 游戏内部自行管理队列，低延迟模式基本只影响 DX9 / DX11；任何游戏一旦启用 **NVIDIA Reflex**，都会直接接管并覆盖驱动级低延迟设置，且在 `G-SYNC + V-Sync + Reflex` 下会自动把帧率压在显示器刷新率以下（详见 [Blur Busters 实测与配方](https://nvprofileinspector.com/g-sync-low-latency/)）。

---

## 二、电源管理与 CUDA Force P2：锁频、功耗与稳定性取舍

| 设置项 | Hex ID | 枚举值 | 默认值与实测效果 |
| --- | --- | --- | --- |
| `Power Management - Mode` | `0x1057EB71` | `0` Adaptive / `1` Prefer maximum performance / `5` Optimal performance | **默认是 `5`（`Optimal performance`，对应控制面板「正常」）** |
| `CUDA - Force P2 State` | `0x50166C5E` | `0` Off / `1` On | **默认是 `1`（`On`）** |

- **全局设 `0x1057EB71 = 1` 的明确后果**：只要在全局 `Base Profile` 设为 `1`，即使桌面完全闲置（`nvidia-smi -q -d PERFORMANCE` 明确显示 `Idle : Active`），GPU 依然会长期停留在 `P0` 满频档（RTX 4070 Laptop 实测桌面空闲核心 `2175 MHz`、显存 `8001 MHz`、功耗约 `16.2 W`）。在游戏满载下，它与 `5`（正常）同样会升至 `P0`，公开对比（[NPI Power Management](https://nvprofileinspector.com/power-management/)）未测出平均帧提升；只有**确认需要零空载降频、并明确接受待机多耗电与轻度发热**，或针对极少数轻载掉频游戏做单程序覆盖时，才使用 `1`。
- **`CUDA - Force P2 State`（`0x50166C5E`）机制**：默认开启（`1`）会在 CUDA 计算或部分编码器/计算负载运行时，把显存频率强行降一档至 `P2` 状态（通常低 ~500 MHz）以保计算精度与稳定余量；设为 `0`（`Off`）可防止后台录屏、串流或算子顺带拖低显存频率，但在本地 AI 推理或显存有较高超频时可能损失稳定性。BabelTechReviews 在 RTX 3080 上测试 15 款游戏的结论是：关掉后平均帧并无明显差距（[NPI 说明](https://nvprofileinspector.com/power-management/)）。

---

## 三、Vulkan/OpenGL 呈现、纹理过滤与抗锯齿伽马校正

### 3.1 `Vulkan/OpenGL Present Method`（`0x20D690F8`）与首选 GPU

| 设置项 | Hex ID | 枚举值 | 关键辨析 |
| --- | --- | --- | --- |
| `Vulkan/OpenGL Present Method` | `0x20D690F8` | `0` Prefer native / `1` Prefer layered on DXGI Swapchain / **`2` Auto（SDK 默认）** | **注意：`0` 不是默认，`2` 才是默认** |
| `OpenGL - Implicit GPU Affinity`（驱动内名 `Preferred OpenGL GPU`） | `0x20D0F3E6` | **`"autoselect"`（默认字符串）** 或控制面板生成的硬件标识串（`STRING` 类型） | NPI 3.x 另有 `0x20E19453`；[NVWMI 文档](https://documentation.help/nvWmi-win10/profileSettings.html)注明该串由控制面板内部写入、不建议手改 |

- **不要把全局 `0x20D690F8` 强锁为 `0`（`Prefer native`）**：全局 `0` 会禁用在 DXGI 交换链上分层呈现的能力，影响 Vulkan / OpenGL 程序在 Win11 下借助 **DXGI 翻转模型**获得更好的窗口/无边框多任务、VRR 协同与 Win11 窗口化游戏优化/Auto HDR 体验（详见 [NVProfileInspector 控制面板对照](https://nvprofileinspector.com/nvidia-control-panel/) 与 [G-SYNC 指南](https://nvprofileinspector.com/g-sync-low-latency/)）。全局保持 **`2`（`Auto`）** 交由驱动调度，仅针对特定程序再单独设 `1` 或 `0`。
- **`0x20D0F3E6` 设备串何时需改回 `"autoselect"`**：笔记本在 BIOS 长期锁定纯独显直连（`dGPU Only`）时，固定指向独显串与 `"autoselect"` 等价；但若日后切回混合输出（Hybrid/Optimus）或更换显卡拓扑，保留写死的设备串会让轻度 OpenGL 桌面应用持续唤醒独显，此时应恢复 `"autoselect"`。

### 3.2 纹理过滤四项与反向命名陷阱

| 设置项 | Hex ID | 枚举值 | 默认值与联动说明 |
| --- | --- | --- | --- |
| `Texture Filtering - Quality` | `0x00CE2691` | `0xFFFFFFF6` High quality / **`0` Quality（默认）** / `0x0A` Performance / `0x14` High performance | 现代显卡设为 Performance/High performance 几乎无帧数收益，反易引出闪烁与纹理断层 |
| `Texture Filtering - Trilinear Optimization` | `0x002ECAF2` | **`0` On（默认，High quality 时忽略）** / `1` Off | **宏名陷阱**：头文件宏名为反向 `PS_TEXFILTER_DISABLE_TRILIN_SLOPE`，`0` 代表驱动默认允许斜率优化；`0x00CE2691` 设 `High quality` 时此项自动失效 |
| `Anisotropic Filter - Sample Optimization` | `0x00E73211` | **`0` Off（默认）** / `1` On | 设 `High performance` 时常被旧习惯顺手打开，建议保持 `0`（`Off`） |

### 3.3 纠偏：`Antialiasing - Gamma Correction`（`0x107D639D`）到底管什么

| 值 | 头文件宏名 | 说明 |
| --- | --- | --- |
| `0x00000000` | `AA_MODE_GAMMACORRECTION_OFF` | 关闭伽马校正混合 |
| **`0x00000002`** | `AA_MODE_GAMMACORRECTION_ON_ALWAYS` | **Fermi 及以后架构默认开启** |

- **误区澄清**：这项开关**不会修改显示器 Gamma、Windows 色彩配置（ICC）、HDR 曲线，也不会覆盖现代 DX11/DX12 游戏自带的后处理调色**。按 [NVIDIA 官方参考](https://www.nvidia.com/content/Control-Panel-Help/vLatest/en-us/mergedProjects/nv3d/Manage_3D_Settings_%28Reference%29.htm) 与 [iTechGuides 技术解析](https://www.itechguides.com/nvidia-anti-aliasing-gamma-correction-what-it-does-and-whether-to-enable-it/)，它控制的是**支持路径下几何锯齿（主要面向 OpenGL 与传统硬件 MSAA）在边缘 Resolve 阶段是否先转入线性空间混合覆盖率**。绝大多数采用延迟渲染 + TAA / DLAA / DLSS 的现代 3D 游戏完全忽略此项。
- **什么时候确实该关 `0`**：当你游玩 **OpenGL 游戏且启用了复杂自定义着色器**——典型案例是 **《我的世界》（Minecraft Java 版）开启光影后出现纹理边界紊乱或边缘亮暗错位**——将该程序档案（或全局，对现代 DX11/DX12 游戏通常无影响）的 `0x107D639D` 设为 `0`（`Off`）即可稳定规避。

---

## 四、着色器缓存大小与清理边界要点

- **`0x00AC8497`（`Shader Cache - Cache Size`）**：以 MB 为单位存储，`0` 为 Off、**`0x00004000`（`16GB`）为现代驱动头文件默认上限**、`0x00019000` 为 `100GB`、`0xFFFFFFFF` 为 `Unlimited`（另有 `0x208F3F2E` 负责独立控制 OpenGL 缓存 `Enabled`）。
- **必须知道的清理边界（避坑关键）**：
  - **常规驱动安装包覆盖升级 / 勾选官方清洁安装，默认不会清空 `%LOCALAPPDATA%\NVIDIA\DXCache` 与 `%LOCALAPPDATA%Low\NVIDIA\DXCache`**，Windows 系统「磁盘清理」也只清理微软的 `D3DSCache`（见 [XDA 实测](https://www.xda-developers.com/nvidia-had-quietly-taken-40gb-of-my-c-drive-for-a-feature-that-i-was-barely-using-at-all/) 与 [NVIDIA KB #5735](https://nvidia.custhelp.com/app/answers/detail/a_id/5735/~/deleting-nvidia-shader-cache-files)）；
  - 只有**使用 DDU 并清理着色器缓存，或手动删除上述两个 `DXCache` 目录内容**，历史累积才会归零；
  - 若你的系统盘（`C:`）容量偏小（如 150 GB 级别）且平时直接用官方安装器升级驱动，不要无脑选 `Unlimited`，保持 `16GB` 默认值或按盘余量选定额更稳妥；**仅有每次必用 DDU 重装驱动、或主动周期清理 `DXCache` 习惯的用户，才适合放心开 `Unlimited`**。更完整的目录与维护边界见 [着色器缓存与清理边界](./着色器缓存与清理边界.md)。

---

## 五、DLSS 驱动级覆盖家族（`0x10E41E01`–`0x10E41E06`）与工具冲突

| 设置项 | Hex ID | 最低驱动 | 作用与核心边界 |
| --- | --- | --- | --- |
| `DLSS - Enable DLL Override` | `0x10E41E01` | R570+ | 运行时以系统 NGX OTA 模型替换 DLSS-SR（不改动游戏目录原文件） |
| `DLSS-RR - Enable DLL Override` | `0x10E41E02` | R570+ | 运行时替换光线重建（DLSS-RR）模型 |
| `DLSS-FG - Enable DLL Override` | `0x10E41E03` | R570+ | 运行时替换帧生成（DLSS-FG）模型 |
| `DLSS-NR - Enable DLL Override` | `0x10E41E04` | `610.47` | **DLSS 5（3D-Guided Neural Rendering）模型覆写** |
| `DLSS-NR - Enable Streamline Override` | `0x10E41E05` | `610.47` | **DLSS 5 Streamline 插件覆写** |
| `DLSS - Enable Streamline Override` | `0x10E41E06` | `616.56` | 强制用 NGX OTA 替换游戏目录自带 Streamline（`sl.*.dll`） |
| `DLSS - Forced Preset Letter` | `0x10E41DF3` | R570+ | 配合 `0x10E41E01` 强制模型预设（如 `0x00FFFFFF` 推荐、`B`=K、`C`=L、`D`=M） |

使用时务必避开以下 **4 条常见深坑**：

1. **驱动级 OTA 覆写 vs 手动替换游戏目录文件（如 DLSS Swapper）直接冲突**：
   - `0x10E41E01`–`03` 读取的是 `%ProgramData%\NVIDIA\NGX\models\`（参见 [Streamline `ota.cpp`](https://github.com/NVIDIA-RTX/Streamline/blob/main/source/core/sl.ota/ota.cpp)）并在运行期覆盖游戏所载 DLL。即使未装 NVIDIA App，驱动也会在游戏启动时调用 `nvngx_update.exe` 拉取模型（通常首次进游戏触发下载、**重启游戏一次才正式生效**；可用开源工具 [`dlssdl`](https://github.com/aufkrawall/dlssdl) 查询与下载）。
   - 反过来，**如果你打算用 DLSS Swapper 或手动拷入特定版本的 `nvngx_dlss*.dll`，全局 `Base Profile` 必须保持 `0x10E41E01`–`03 = 0`（Off）**，否则驱动会再次用 `NGX\models\` 覆盖掉你手动放进去的文件。
2. **禁止全局打开去碰反作弊联机网游**：NVIDIA 预定义游戏档案本身不带用户的 DLSS 覆写值，所以 `Base Profile` 里开启 `1` 会无差别作用到所有未单独禁止的网游（[NPI 安全指南](https://nvprofileinspector.com/is-it-safe/)）。哪怕你走驱动级覆写路线，也强烈建议**只在单机游戏档案中逐个启用**。
3. **只开 DLL 覆写不设预设，老游戏未必切换 Transformer**：对于显式锁定了旧版预设的游戏，仅开 `0x10E41E01 = 1` 不足以切出 Preset K/M，需配合 `0x10E41DF3` 设为 `Use recommended preset`（`0x00FFFFFF`）或指定字母（[NPI DLSS 教程](https://nividiaprofileinspector.org/nvidia-profile-inspector-dlss-override/)；遇新驱动全局预设失效时可逐游戏设置，参考 [Issue #371](https://github.com/Orbmu2k/nvidiaProfileInspector/issues/371)）。
4. **`0x10E41E06` 不要全局开，`DLSS-NR`（DLSS 5）在 RTX 40 上尚未开放**：
   - 全局开 `0x10E41E06 = 1` 会强制替换游戏目录原本匹配的 `sl.*.dll`，已知会在《红色沙漠》等游戏中触发大量 `kBufferTypeDepth` / `kBufferTypeMotionVectors` 错误甚至无法正常启用插帧（见 [CrimsonDesertDlssFixer](https://github.com/CosmicFungi/CrimsonDesertDlssFixer)）。
   - `DLSS-NR`（DLSS 5 神经渲染）截至驱动 `621.47` 官方仅面向 **RTX 50 系列与 RTX Spark** 开放，RTX 40 系列仍处 Planned 占位阶段（见 [NVIDIA 616.64 公告](https://www.nvidia.com/en-us/geforce/news/nba-2k27-dlss-5-3d-guided-neural-rendering-geforce-game-ready-driver/) 与 [DLSS 5 RTX 40 状态追踪](https://www.dlss5.net/dlss-5-rtx-40-series)）。

---

## 六、备份、核验与回退（无需控制面板 / NVIDIA App）

```powershell
# 导出当前全部与 NVIDIA 默认值不同的自定义覆写（支持无 UI 快速盘点）
.\nvidiaProfileInspector.exe -exportCustomized
```

- 导出的 `CustomProfiles_*.nip` 内记录十进制 `<SettingID>`（如 `294973784` 即 `0x1194F158`、`11306135` 即 `0x00AC8497`），核验完毕可长期留档备份（重装或 DDU 换驱动后可对照/导入），不需要留在工具目录可随时删除；
- 回退任意单项只需在 NPI 中选中该行点击工具栏「**恢复 NVIDIA 默认值**（Reset to default）」并点击右上角 `Apply Changes`。

---

## 事实核查记录

| 声明 | 核查结果 |
| --- | --- |
| 低延迟模式「开」对应 `0x0005F543 = 1` + `0x10835000 = 0` + `0x007BA09E = 1`，「超高」才置 `0x10835000 = 1` | ✅ 属实：`CustomSettingNames.xml` 与 NPI Issue `#318` 实测确认 |
| 全局 `Power Management - Mode = 1` 会在完全闲置下维持 `P0` 高频且公开测试无平均帧增益 | ✅ 属实：实机 `nvidia-smi -q -d PERFORMANCE` 测得 `Idle : Active` 仍居 `P0 / 2175 MHz / 16.22 W`，与 NPI 电源测试汇总结论一致 |
| `CUDA - Force P2 State` 默认 `1` 会降显存频率、关掉无明显游戏平均帧差 | ✅ 属实：`CustomSettingNames.xml` 默认 `1`；BabelTechReviews 15 款游戏实测支持该结论 |
| `Vulkan/OpenGL Present Method` 默认值为 `2`（`Auto`）而非 `0`（`Prefer native`），全局 `0` 会阻断 DXGI 分层与 Auto HDR | ✅ 属实：`NvApiDriverSettings.h` 中 `OGL_CPL_PREFER_DXPRESENT_DEFAULT = OGL_CPL_PREFER_DXPRESENT_AUTO (2)`；NPI 参数对照指出该项影响窗口性能与 G-SYNC |
| `Antialiasing - Gamma Correction` 在 Fermi+ 默认 `2`，仅作用于 OpenGL / 传统 MSAA 线性混合，不会破坏现代 HDR/TAA 游戏色配 | ✅ 属实：`NvApiDriverSettings.h` 标明 `DEFAULT_FERMI = 2`；NVIDIA 官方 3D 设置参考与 iTechGuides 文档均标明其服务于 OpenGL/MSAA 边缘解析 |
| `Shader Cache - Cache Size` 默认 `0x4000`（`16 GB`）；常规安装器覆盖升级与磁盘清理不清除 NVIDIA `DXCache` | ✅ 属实：`NvApiDriverSettings.h`、`NVIDIA KB #5735` 与 XDA 2026-09 实测一致 |
| 全局 `0x10E41E01`–`03` 会通过 `NGX\models` 覆盖手动目录换 DLL；全局 `0x10E41E06` 易引起 Streamline 错配；`DLSS-NR`（DLSS 5）截至 `621.47` 未对 RTX 40 官方开放 | ✅ 属实：Streamline `ota.cpp`、CrimsonDesertDlssFixer、NVIDIA 616.64 公告及 DLSS 5 追踪页均可证 |

**参考来源：**

- [NVIDIA / nvapi — `NvApiDriverSettings.h`（各设置 ID 与默认值头文件真源）](https://github.com/NVIDIA/nvapi/blob/main/NvApiDriverSettings.h)
- [Orbmu2k/nvidiaProfileInspector — CustomSettingNames.xml 与 Releases](https://github.com/Orbmu2k/nvidiaProfileInspector/releases)
- [Orbmu2k/nvidiaProfileInspector Issue #318（低延迟模式单双写差异）](https://github.com/Orbmu2k/nvidiaProfileInspector/issues/318)
- [Orbmu2k/nvidiaProfileInspector Issue #467（显示器隐藏 G-SYNC 档 `0x106D5CFF` 与重载行为）](https://github.com/Orbmu2k/nvidiaProfileInspector/issues/467)
- [Orbmu2k/nvidiaProfileInspector Issue #371（新驱动下 DLSS 预设字母与作用域）](https://github.com/Orbmu2k/nvidiaProfileInspector/issues/371)
- [NVIDIA-RTX/Streamline — `source/core/sl.ota/ota.cpp`（`SL_DLSS_OVERRIDE_ID` 与 `ProgramData\NVIDIA\NGX\models` 机制）](https://github.com/NVIDIA-RTX/Streamline/blob/main/source/core/sl.ota/ota.cpp)
- [NVWMI Reference — `Preferred OpenGL GPU` (`0x20D0F3E6`) 规范](https://documentation.help/nvWmi-win10/profileSettings.html)
- [NVIDIA 官方 — 管理 3D 设置（参考）](https://www.nvidia.com/content/Control-Panel-Help/vLatest/en-us/mergedProjects/nv3d/Manage_3D_Settings_%28Reference%29.htm)
- [NVIDIA 官方 — KB #5735：Deleting NVIDIA Shader Cache files（默认 16 GB 与清理步骤）](https://nvidia.custhelp.com/app/answers/detail/a_id/5735/~/deleting-nvidia-shader-cache-files)
- [NVIDIA 官方 — GeForce 616.64 与 DLSS 5 / Dynamic MFG 说明](https://www.nvidia.com/en-us/geforce/news/nba-2k27-dlss-5-3d-guided-neural-rendering-geforce-game-ready-driver/)
- [NVProfileInspector.com — 控制面板与 NPI 全设置对照（Vulkan/OpenGL 与纹理过滤）](https://nvprofileinspector.com/nvidia-control-panel/)
- [NVProfileInspector.com — Power Management / G-SYNC / Shader Cache / DLSS Override / Safety](https://nvprofileinspector.com/power-management/)
- [NividiaProfileInspector.org — Anti-Aliasing 与 DLSS Override 指南](https://nividiaprofileinspector.org/nvidia-profile-inspector-dlss-override/)
- [iTechGuides — Nvidia Anti Aliasing Gamma Correction: On or Off?](https://www.itechguides.com/nvidia-anti-aliasing-gamma-correction-what-it-does-and-whether-to-enable-it/)
- [XDA Developers — 40GB DXCache 占盘实测与跨驱动不自动清理机制](https://www.xda-developers.com/nvidia-had-quietly-taken-40gb-of-my-c-drive-for-a-feature-that-i-was-barely-using-at-all/)
- [GitHub — CosmicFungi/CrimsonDesertDlssFixer（全局 `0x10E41E06` Streamline 覆写冲突例证）](https://github.com/CosmicFungi/CrimsonDesertDlssFixer)
- [GitHub — aufkrawall/dlssdl（NGX OTA 模型检索工具）](https://github.com/aufkrawall/dlssdl)
- [GitHub — aufkrawall/green-scripts（显示器 G-SYNC 隐藏档位切换与驱动重启脚本）](https://github.com/aufkrawall/green-scripts)
- [heise online — DLSS 5 RTX 40 计划与性能实测](https://www.heise.de/en/news/DLSS-5-Nvidia-is-finally-bringing-neural-rendering-to-RTX-40-cards-11441795.html)
- [DLSS 5 RTX 40 Series 支持状态追踪](https://www.dlss5.net/dlss-5-rtx-40-series)
