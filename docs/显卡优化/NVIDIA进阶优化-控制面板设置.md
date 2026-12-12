---
applies_to:
  - Windows 10
  - Windows 11
  - NVIDIA 显卡
risk: low
tweak_module: []
---

# NVIDIA 进阶优化（三）：控制面板设置清单

> **分类**：显卡优化 · NVIDIA
>
> **适用场景**：NVIDIA 控制面板（经典控制面板，非英伟达 App）的 3D 设置、显示设置（更改分辨率 / 桌面缩放 / G-SYNC）、视频颜色三部分的推荐配置。全部以文字清单呈现，照表逐项设置即可。
>
> 设置项均真实存在；推荐值属社区主流的「画质 / 延迟 / 性能」取向，非唯一正确答案。其中「缩放模式」一项按作者勘误修正为**纵横比**（早期版本截图有误），文中有标注；无经典控制面板或需改驱动隐藏项时，可对照 [Profile Inspector 深度调校](./NVIDIA进阶优化-ProfileInspector深度调校.md)。

---

## 一、3D 设置

### 第 1 步：通过预览调整图像设置

选择 **「使用高级 3D 图像」设置**（否则下面的「管理 3D 设置」不生效）。

### 第 2 步：管理 3D 设置 → 全局设置

| # | 设置项 | 推荐值 | 备注 |
| --- | --- | --- | --- |
| 1 | 图形增强 | 关 | 锐化类滤镜，看个人偏好 |
| 2 | CUDA - GPUs | 全部 | — |
| 3 | CUDA - 系统内存回退政策 | 偏好无系统回退 | 深度学习 / 科学计算显存不足时改为「偏好回退」（速度会降） |
| 4 | DSR - 因数 | Off | — |
| 5 | OpenGL GDI 兼容性 | 默认 | — |
| 6 | OpenGL 渲染 GPU | **本机最强 GPU**（笔记本选独显） | 混合显卡平台上「自动选择」可能把 OpenGL 任务路由到核显，显式指定独显更稳妥 |
| 7 | Vulkan / OpenGL 现行方法 | **自动**（默认，按需选） | **驱动默认实为「自动（`Auto`）」而非「优先本机」**。「优先在 DXGI 交换链上分层」可让 Vulkan/OpenGL 在 Win11 上支持 Auto HDR、VRR 及无黑屏切窗；「优先本机」走原生呈现路径。无特殊兼容需求推荐保持「自动」，单游戏再按需指定分层或原生 |
| 8 | 三重缓冲 | 关闭 | — |
| 9 | 低延时模式 | **开** | 选项实际只有**关 / 开 / 超高**三档。全局选「开」（渲染队列压至 1 帧，无副作用）；「超高」逐帧即时提交、延迟最低但可能损失少量帧数，且 GPU 未跑满时收益甚微甚至略增延迟——仅 GPU 满载的竞技场景值得开。支持 Reflex 的游戏以游戏内 Reflex 开关为准，此项对其不起作用 |
| 10 | 各向异性过滤 | 应用程序控制 | 在游戏内调，建议不低于 8x |
| 11 | 后台应用程序最大帧速率 | 关 | — |
| 12 | 垂直同步 | **关**（前提：G-SYNC 已开启） | 防撕裂交给 G-SYNC，强制开垂直同步反而在帧数顶到刷新率时引入延迟。机制说明：①全局设「关/开」都会覆盖游戏内的垂直同步开关（游戏里开/关不再生效），此为预期行为；②不开 G-SYNC 的普通屏则建议改回「使用 3D 应用程序设置」，把控制权交给游戏；③新电脑或未设置过时此项可能为**空白**，需手动设置 |
| 13 | 多帧采样 AA（MFAA） | 关 | — |
| 14 | 平滑处理 - 模式 / 设置 / 灰度纠正 | 应用程序控制的（灰度纠正默认开） | 现代游戏多用引擎自带 TAA / DLAA，前两项由程序控制即可。「灰度纠正」（Gamma correction，Fermi+ 默认开）**仅作用于 OpenGL 与传统硬件 MSAA 边缘的线性空间混合**，不会修改显示器 Gamma 或现代 HDR 游戏色彩配置；若 **OpenGL 游戏开光影（如《我的世界》Java 版）遇到纹理边界异常**，可在对应程序单独关闭 |
| 15 | 最大帧速率 | 关 | — |
| 16 | 环境光吸收 | 关 | — |
| 17 | 电源管理模式 | 最高性能优先 | 笔记本见下方「重要提示」 |
| 18 | 监视器技术 | G-SYNC | 不支持的屏选「固定刷新率」；对延迟有极致要求的也可选「固定刷新」——G-SYNC 会略增延迟，但显著减少画面撕裂。FreeSync / Adaptive-Sync 屏经 G-SYNC Compatible 机制同样适用（见 2.3 节说明） |
| 19 | 着色器缓存大小 | 驱动程序默认（`16GB`）或 `10GB`/`100GB`/`无限制` | **更正过时认知：现代驱动（R495+）的「驱动程序默认」上限已是 `16 GB`（`0x4000`）**，不再是早年传言的 1~4 GB（128~512MB 更属远古时代）。设为「无限制」时需注意：**常规覆盖升级驱动与 Windows 磁盘清理均不会清空 `DXCache`**（仅 DDU 清理或手动删目录才重置）；小容量 `C:` 盘且不用 DDU 重装者建议保持 `16GB` 默认或适配余量的固定上限，明确定期用 DDU 清缓存的用户才适合开「无限制」 |
| 20 | 三线性优化 / 各向异性采样优化 | 关 | 两项是「降采样精度换帧数」的优化：开启会轻微降低三线性 / 各向异性过滤效果。关闭 = 完整采样精度（画质取向），性能代价极小；追求极限帧数的低端卡可开 |
| 21 | 负 LOD 偏移 | 锁定 | 「允许」= 应用可指定负偏移使纹理更锐利，但可能带来闪烁 / 摩尔纹（DLSS 等时间性放大下更明显）；「锁定」= 禁止负偏移，纹理锐度由 AF 正常提供、画面更稳。少数依赖负偏移锐化的老游戏（Doom 3 时代）可按需改「允许」 |
| 22 | 纹理过滤 - 质量 | 质量 | 一站式控制纹理过滤的采样策略，档位从低到高：高性能 → 性能 → **质量** → 高质量。「质量」是画质与性能的主流平衡点；「高质量」强制全程完全三线性，画质提升属边际、开销更大。注意：此项会覆盖 #20 那两项优化的独立开关效果 |
| 23 | 线程优化 | 自动 | 驱动的多线程渲染优化，主要作用于 OpenGL 程序。手动「开」在个别游戏会引发卡顿 / 兼容问题，「自动」交由驱动按程序判断最稳（Blur Busters G-SYNC 101 同样推荐 Auto） |
| 24 | 虚拟现实预渲染帧数等 VR 项 | 跳过 | 仅对 VR 头显应用生效，不用 VR 无需设置；若使用 VR，理论上预渲染帧数 = 1 延迟最低（与低延时模式同一原理） |
| 25 | 首选刷新率 | 最高可用 | 控制显示器实际运行的刷新率档位。「最高可用」强制桌面与游戏始终以显示器最高刷新率运行，并**覆盖游戏的刷新率偏好**——开启 G-SYNC 后此项通常会自动变为「最高可用」（Blur Busters G-SYNC 101 推荐配置），可防止部分游戏把刷新率切到 60Hz 等低档导致 G-SYNC 响应变差；仅在不使用 G-SYNC、或个别游戏需要自行管理刷新率时才改「应用程序控制」 |

> ⚠️ **笔记本重要提示**：「电源管理模式 = 最高性能优先」若设在**全局**，显卡在桌面空闲时也倾向高频运行，可能增加待机功耗与发热、影响续航。更稳妥的做法是全局保持「正常」，仅在具体游戏的**程序设置**里为该游戏单独指定「最高性能优先」。

## 二、显示设置

### 2.1 更改分辨率

在「输出」分组中按以下设置（笔记本本机屏；外接显示器按显示器规格选择）：

| 设置项 | 推荐值 |
| --- | --- |
| 输出颜色格式 | **RGB** |
| 输出颜色深度 | **最高有效值**（如 8bpc；屏与线材支持 10bpc 且有需求时选 10bpc） |
| 输出动态范围 | **完全** |
| 桌面颜色深度 | **最高有效值** |

> 动态范围「完全」= 0-255 全范围输出；「有限」= 16-235（电视标准）。显示器是全范围设备时选「完全」，否则画面发灰。

### 2.2 调整桌面尺寸和位置

**缩放方案按「游戏纵横比」与「显示器纵横比」是否一致选择：**

| 情况 | 缩放模式 | 执行缩放 | 覆盖选项 |
| --- | --- | --- | --- |
| 游戏纵横比 **=** 显示器纵横比 | **纵横比** | **显示器** | — |
| 游戏纵横比 **≠** 显示器纵横比 | **全屏** | **GPU** | 勾选「覆盖由程序设置的缩放模式」 |

**执行缩放设备的选择**（另一条独立规则）：

| 情况 | 选择 |
| --- | --- |
| 高刷电竞屏，或显卡为低端卡 | **显示器**（不占 GPU 资源、延迟更低） |
| 其余情况 | **GPU** |

> ✏️ **勘误**：早期流传截图版本中此页「缩放模式」显示为**全屏**，属图上错误——同纵横比场景正确应选 **「纵横比」**（按比例缩放、不拉伸变形）。
>
> 💡 原理：显示器缩放在显示端完成，不消耗 GPU 资源；GPU 缩放适用于显示器无法自行缩放 / 需要覆盖程序缩放设置的场合（如非同比例拉伸全屏）。

### 2.3 设置 G-SYNC

1. 勾选 **「启用 G-SYNC」**；
2. 「G-SYNC 能够且将会启用的方式」按需选择：
   - **全屏模式**——仅全屏独占游戏生效（推荐，窗口化程序交给系统）；
   - **窗口和全屏模式**——无边界窗口 / 窗口化游戏也生效；**玩窗口化 / 无边框游戏必须勾此项，否则 G-SYNC 对它们完全不生效**；
3. 点击「应用」。

> 屏不支持 G-SYNC / G-SYNC 兼容模式则跳过此页；对延迟有极致要求的也可不开 G-SYNC 用固定刷新——G-SYNC 会略增延迟，但显著减少画面撕裂。
>
> 📌 **FreeSync / Adaptive-Sync 显示器同样适用**：NVIDIA 卡驱动 FreeSync 屏的机制就是「G-SYNC Compatible」（兼容 VESA Adaptive-Sync 标准）。使用流程：显示器 OSD 内先开启 FreeSync → 本页勾选启用（非 NVIDIA 验证名单机型需勾选「为所选显示器型号启用设置」，偶发闪屏属正常）→ 在 NVIDIA 控制面板「设置 G-SYNC」页勾选「G-SYNC 指示器」后于游戏中验证（NVIDIA App 亦可用 Alt+R 统计覆盖层）。建议使用 DisplayPort 连接。

#### 防撕裂什么情况下不生效（重点）

G-SYNC 消除画面撕裂的前提是**帧数始终处于 G-SYNC 范围内（低于显示器最大刷新率）**。一旦帧数超过最大刷新率，G-SYNC 即失效——画面重新撕裂（垂直同步关时），或退回普通垂直同步引入缓冲延迟（垂直同步开时）。

**对策：把帧数上限设在略低于最大刷新率的位置**——建议低于刷新率 2～3 帧：144Hz 显示器设 **141～142**、165Hz 设 **162～163**，以此类推。上限设置位置任选其一：游戏内帧数上限 / NVIDIA 控制面板「最大帧速率」（RTSS 亦可）。这是 Blur Busters（G-SYNC 101 系列）给出的标准做法，确保帧数永远不会冲出 G-SYNC 范围。

> **Reflex 补充**：对于支持 **NVIDIA Reflex** 的游戏，开启 `G-SYNC + V-Sync（优先游戏内）+ Reflex` 后，Reflex 会自动将帧率限制在刷新率以下，**无需**再手动 `-3 FPS`；不支持 Reflex 的游戏再使用上述手动限帧。

#### 刷新率设置方法

1. **Windows 设置** → 系统 → 屏幕 → **高级显示设置** → 「选择刷新率」，把刷新率设为显示器支持的**最大值**（如 144Hz）；
2. 若列表中没有目标刷新率：NVIDIA 控制面板 → **更改分辨率** → 自定义分辨率，手动创建对应刷新率的模式。

#### Windows 11 系统级配套开关辨析（易混淆项）

路径：`设置 → 系统 → 显示 → 图形`（对应注册表 `HKCU\Software\Microsoft\DirectX\UserGpuPreferences\DirectXUserGlobalSettings`）：

| 设置项 | 注册表键 | 推荐值 | 说明 |
| --- | --- | --- | --- |
| **窗口化游戏优化** | `SwapEffectUpgradeEnable` | **开 (`1`)** | 将 DX10/DX11 窗口与无边框游戏从旧 `bitblt` 升级到 Flip 模型，降低延迟并支持 VRR / Auto HDR |
| **硬件加速 GPU 计划 (HAGS)** | `HKLM\...\GraphicsDrivers\HwSchMode` | **开 (`2`)** | 降低 CPU 调度开销；RTX 40 系及以上启用 DLSS 帧生成必开 |
| **系统级「可变刷新率 (VRR)」** | `VRROptimizeEnable` | **默认关 (`0`)** | **不是**开启 G-SYNC Compatible 的前提。它只负责尝试给不原生支持 VRR 的老 DX11 全屏 / 旧 `bitblt` 游戏补触发 VRR；常开可能让同样走 `bitblt` 的桌面程序（Chrome、Steam、Discord、Windows Terminal 等）误触发 VRR 导致闪烁或卡顿。仅在遇到特定老游戏确认 G-SYNC 不生效时临时开启 |

> **游戏模式注册表辨析（Win11）**：实际决定游戏模式是否生效的是下面两项的 **AND**（参考 Windows 11 `BroadcastDVRComponent::EvaluateAppForGameMode` 逻辑）：① `HKLM\Software\Policies\Microsoft\Windows\GameDVR\AllowAutoGameMode`（缺失或 `1` 为允许）② `HKCU\Software\Microsoft\GameBar\AutoGameModeEnabled`（缺失或 `1` 为开启）。而 `HKCU\Software\Microsoft\GameBar\AllowAutoGameMode` 是早期 Windows 10 留下的旧用户键，现代 Windows 11 判定不读它，不必因该键为 `0` 误判为「半开」。

> **MPO 说明**：`OverlayTestMode=5`（禁用多平面叠加）仅作为排障闪烁/黑屏的手段保留；若未遇到此类问题，建议保持 Windows 默认。详见 [Windows 图形管线与帧时间](../GPU与显示/Windows图形管线与帧时间.md)。

## 三、视频：调整视频颜色设置

按**是否外接显示器**分两种情况：

**情况 1：外接了显示器**

- 保持默认的 **「通过视频播放器」设置**，**不要**在控制面板里改此项；
- 颜色调整去显示器自身的 **OSD 菜单**里做。

**情况 2：未外接（笔记本本机屏）**

1. 颜色设置方式选择 **「NVIDIA 设置」**（第二项）；
2. 「颜色」页下有亮度 / 对比度 / 伽马与数字视频饱和度滑块，一般保持默认不动；
3. 进入 **「高级」** 选项卡，把 **动态范围** 改为 **「完全」**。

> 动态范围说明：「有限」输出 16-235 的视频电平（电视标准），「完全」输出 0-255 全范围——笔记本屏是全范围显示设备，选「完全」可避免画面发灰。与 2.1「更改分辨率」页的输出动态范围同理，两处都设为「完全」。

---

## 事实核查记录

| 声明 | 核查结果 |
| --- | --- |
| 上述设置项均存在于 NVIDIA 控制面板 | ✅ 属实：均为控制面板「管理 3D 设置 / 显示 / 视频」中的真实选项（详见官方控制面板帮助） |
| 低延时模式 / 电源管理模式 / G-SYNC / 着色器缓存等推荐值 | 💡 社区主流取向（延迟 / 性能 / 画质权衡），非官方规定；逐项按需取舍 |
| 着色器缓存设为固定较大上限或无限制可防驱逐卡顿；现代驱动默认已为 16 GB | ✅ 2026-12 复核更新：驱动超限确会按 LRU 淘汰旧着色器；但依据 `NvApiDriverSettings.h` 与 NVIDIA KB `#5735`，现代驱动 `Driver Default` 已提升至 `16 GB`（`0x4000`），不再是 1~4 GB，且常规驱动覆盖安装不清理 `DXCache`，无 DDU 习惯的小系统盘应避免选无限制 |
| 缩放模式应为「纵横比」 | ✅ 作者勘误：早期截图版本此处的选择有误；完整规则为——纵横比一致时选纵横比+显示器缩放，不一致时选全屏+GPU 缩放+勾选覆盖（补充后与社区通用指南一致） |
| 显示器缩放延迟低于 GPU 缩放；高刷屏 / 低端卡选显示器 | 💡 社区通用建议：显示器端缩放不占 GPU 资源，逻辑成立 |
| G-SYNC 略增延迟但减少撕裂；极致延迟可选固定刷新 | ✅ 属实：VRR 同步机制以少量延迟换取无撕裂，与 Blur Busters 等权威测试结论一致 |
| 「优先在 DXGI 交换链上分层」与 `Vulkan / OpenGL 现行方法` 默认值 | ✅ 2026-12 复核补充：`NvApiDriverSettings.h` 确认 `OGL_CPL_PREFER_DXPRESENT_DEFAULT` 为 `Auto (2)`（非 `0` 优先本机）；开启 DXGI 交换链分层有利于 Win11 Auto HDR 与无边框切换（详见 NPI 设置对照与窗口化优化） |
| 「灰度纠正（Gamma correction）」仅管 OpenGL / 传统 MSAA 线性混合，不改现代 HDR 游戏调色 | ✅ 属实：NVIDIA 官方 3D 设置参考与 iTechGuides 文档均标明该项面向 OpenGL 边缘色彩与质量 |
| 动态范围「完全」= 0-255 全范围输出，「有限」= 16-235 | ✅ 属实：NVIDIA 输出范围标准定义；笔记本屏为全范围设备，选完全避免发灰 |
| 更改分辨率页：输出颜色格式 RGB、颜色深度最高有效值、动态范围完全 | ✅ 设置项真实存在；RGB + 全范围为 PC 显示器标准输出组合，10bpc 按屏 / 线材支持取舍 |
| G-SYNC 设置页：启用 G-SYNC，可选全屏模式或窗口和全屏模式 | ✅ 属实：控制面板「设置 G-SYNC」页的真实选项 |
| 低延时模式档位为关 / 开 / 超高（无「高」档） | ✅ 属实：现行驱动控制面板选项；「高」为早期资料误记 |
| 「开」= 队列压至 1 帧；「超高」= 即时提交、延迟最低但可能损失帧数，GPU 未满载时收益甚微甚至略增延迟 | ✅ 属实：Guru3D 与 Blur Busters 实测结论一致 |
| 支持 Reflex 的游戏以游戏内 Reflex 为准，控制面板此项冗余 | ✅ 属实：NVIDIA 官方系统延迟优化指南明确 Reflex 更有效 |
| 垂直同步全局设「关/开」会覆盖游戏内开关；新装系统此项可能为空白，需手动设置 | ✅ 属实：控制面板全局垂直同步会强制覆盖游戏请求 |
| G-SYNC 开启前提下垂直同步设「关」：防撕裂由 G-SYNC 负责，避免帧数顶到刷新率时的垂直同步延迟 | ✅ 属实：G-SYNC + V-Sync 关（帧数不超刷新率区间）= 无撕裂低延迟，为电竞社区主流方案 |
| G-SYNC 仅在帧数低于最大刷新率时有效；帧数超出范围即失效（重新撕裂或退回垂直同步延迟） | ✅ 属实：G-SYNC/VRR 工作范围机制，Blur Busters G-SYNC 101 系列与 Guru3D 均有明确记载 |
| 帧数上限设低于刷新率 2～3 帧（144Hz → 141/142） | ✅ 属实：Blur Busters 标准建议（至少 -2 帧，推荐 -3 帧），确保帧数不冲出 VRR 范围 |
| 刷新率设置：Windows 设置 → 系统 → 屏幕 → 高级显示设置 → 选择刷新率；无目标值时用 NVIDIA 控制面板自定义分辨率创建 | ✅ 属实：均为标准功能路径 |
| 窗口化 / 无边框游戏需在 G-SYNC 页勾选「窗口和全屏模式」，否则不启用 G-SYNC | ✅ 属实：控制面板该选项的既定行为 |
| 三线性 / 各向异性采样优化 = 降采样精度换性能；关闭为画质取向 | ✅ 属实：NVIDIA 官方控制面板帮助对两项优化的定义一致 |
| 负 LOD 偏移「锁定」防止应用指定负偏移、避免闪烁 | ✅ 属实：官方帮助原文——允许时应用可指定负偏移增强锐度，锁定则禁止；画质向教程普遍推荐锁定 |
| 纹理过滤质量档位（高性能→性能→质量→高质量）与「质量」为平衡点 | ✅ 属实：官方帮助档位定义；「高质量」强制完全三线性、收益边际 |
| 线程优化「自动」最稳 | ✅ 属实：Blur Busters G-SYNC 101 推荐配置 |
| 首选刷新率「最高可用」：覆盖游戏刷新率偏好，G-SYNC 启用时自动选中 | ✅ 属实：Blur Busters G-SYNC 101 原文——G-SYNC 启用后自动选择最高可用并覆盖游戏内偏好 |
| 笔记本全局「最高性能优先」影响空闲功耗 | ✅ 属实：最高性能模式抑制降频，待机功耗与发热上升，建议按游戏单独设置 |
| 外接显示器时视频颜色交给播放器 + 显示器 OSD | 💡 作者经验建议：外接显示设备（尤其电视）色彩链路以 OSD 校准为准 |
| Windows 11 系统级 `VRROptimizeEnable` 默认 `0` 且非 G-SYNC Compatible 必需；常开可能误触发 `bitblt` 桌面程序 | ✅ 属实：ElevenForum 与 Blur Busters 论坛讨论均明确其默认关闭、仅补充老 DX11 全屏 / 旧 `bitblt` 交换链场景 |
| 游戏模式在 Win11 实际由 `HKLM\...\Policies\Microsoft\Windows\GameDVR\AllowAutoGameMode` 与 `HKCU\...\GameBar\AutoGameModeEnabled` 的 AND 判定 | ✅ 属实：见 Noverse 对 Win11 23H2/25H2 `BroadcastDVRComponent::EvaluateAppForGameMode` 的逆向记录；`HKCU\...\GameBar\AllowAutoGameMode` 为旧 Win10 用户键 |
| 支持 NVIDIA Reflex 的游戏在 `G-SYNC + V-Sync + Reflex` 下自动限帧，无需手动 `-3 FPS` | ✅ 属实：Blur Busters 论坛 2026 年讨论明确 Reflex 自动将帧率压在刷新率以下 |

**参考来源：**

- [NVIDIA Control Panel 官方帮助文档](https://www.nvidia.com/content/Control-Panel-Help/v0/en-UK/index.html)
- [NVIDIA 官方 — 管理 3D 设置（参考）中文版（纹理过滤各选项官方定义）](https://www.nvidia.com/content/control-panel-help/vlatest/zh-cn/mergedprojects/nv3dchs/Manage_3D_Settings_(reference).htm)
- [NVIDIA 官方 — 系统延迟优化指南（Reflex 与低延时模式）](https://www.nvidia.com/en-us/geforce/guides/gfecnt/202010/system-latency-optimization-guide/)
- [Blur Busters — G-SYNC 101：输入延迟测试与推荐设置](https://blurbusters.com/gsync/gsync101-input-lag-tests-and-settings/)
- [Blur Busters 论坛 — 帧数上限设低于刷新率 3 帧的原因](https://forums.blurbusters.com/viewtopic.php?t=7288)
- [Blur Busters 论坛 — Low Latency Mode 实测讨论](https://forums.blurbusters.com/viewtopic.php?t=7317)
- [Blur Busters 论坛 — Windows 10/11 Variable Refresh Rate 开关讨论](https://forums.blurbusters.com/viewtopic.php?t=11937)
- [Blur Busters 论坛 — G-SYNC / V-Sync / Reflex 较新建议讨论](https://forums.blurbusters.com/viewtopic.php?t=15267)
- [Microsoft Support — Optimizations for windowed games in Windows 11](https://support.microsoft.com/en-us/windows/hardware/display-graphics/optimizations-for-windowed-games-in-windows-11)
- [ElevenForum — Enable or Disable Variable Refresh Rate for Games in Windows 11](https://www.elevenforum.com/t/enable-or-disable-variable-refresh-rate-for-games-in-windows-11.12052/)
- [Noverse — Windows 11 Game Mode 逆向文档](https://noverse.dev/docs/win-config/system/game-mode/)
- [NVIDIA 官方 — G-SYNC Compatible 与 VESA VRR 设置说明](https://www.nvidia.com/content/Control-Panel-Help/vLatest/en-us/mergedProjects/nvdsp/To_use_variable_refresh_rates.htm)
- [Guru3D — Ultra Low Latency Mode 各档位原理与利弊](https://forums.guru3d.com/threads/new-ultra-low-latency-mode-from-nvidia-in-new-drivers-pros-and-cons.428179/)
- [NVIDIA 官方 — G-SYNC 技术页](https://www.nvidia.com/en-us/geforce/products/g-sync-monitors/)
- [NVIDIA 官方 — KB #5735：Deleting NVIDIA Shader Cache files（默认 16 GB）](https://nvidia.custhelp.com/app/answers/detail/a_id/5735/~/deleting-nvidia-shader-cache-files)
- [NVIDIA / nvapi — `NvApiDriverSettings.h`（驱动默认枚举真源）](https://github.com/NVIDIA/nvapi/blob/main/NvApiDriverSettings.h)
- [NVProfileInspector.com — 控制面板与 NPI 全设置对照](https://nvprofileinspector.com/nvidia-control-panel/)
- [iTechGuides — Nvidia Anti Aliasing Gamma Correction: On or Off?](https://www.itechguides.com/nvidia-anti-aliasing-gamma-correction-what-it-does-and-whether-to-enable-it/)
- 本系列第（一）篇：ReBAR 强制开启 · 第（二）篇：App 设置与超频 · 第（五）篇：Profile Inspector 深度调校（见本目录）
