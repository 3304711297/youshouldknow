---
applies_to:
  - Windows 11
  - NVIDIA RTX 显卡
  - 支持 Resizable BAR 的主板
risk: medium
tweak_module: []
---

# NVIDIA 进阶优化（一）：用 Profile Inspector 强制开启 ReBAR

> **分类**：显卡优化 · NVIDIA
>
> **适用场景**：RTX 30 系（桌面/笔记本）及更新显卡，想为未进 NVIDIA 白名单的游戏强制开启 Resizable BAR（可调整大小 BAR），或为出现负优化的白名单游戏手动关闭它。
>
> **需要工具**：[NVIDIA Profile Inspector 官方 Releases](https://github.com/Orbmu2k/nvidiaProfileInspector/releases)（推荐 `3.0.2.1` 稳定版或 `3.0.2.3+` 预发布版；旧版 `2.4.x` 教程中的分组名与 `rBAR - Size Limit` 数据类型在新驱动上均已过时）。
>
> 本文已对照 `CustomSettingNames.xml` 源码、NVIDIA 官方文档与社区实测核实；针对 **`616.56+` 驱动新增的 `0x000BFA21`（`rBAR - Enable v2`）**、**NPI `3.x` 分组迁移**以及**笔记本 NVIDIA App / 控制面板缺项排查**做了完整更新，文末附核查记录。

---

## 一、ReBAR 是什么、驱动白名单与版本差异

**Resizable BAR** 是一项 PCIe 特性：传统模式下 CPU 一次只能映射访问显卡显存中 `256 MB` 的窗口，开启后 CPU 可直接访问**全部显存**，减少分段搬运开销。NVIDIA 官方说明在实测中部分游戏能获数个百分点至最高 **12%** 的提升，但也存在性能反而下降的游戏——因此驱动**默认按游戏 Profile 白/黑名单控制**：

- 以社区对公开驱动 **`621.14`** 安装包的解析为例：NVIDIA 预设仅在 **58 个**游戏配置档中开启 ReBAR，同时在 **16 个**配置档中显式关闭，其余未收录游戏处于未启用状态；
- 大多数白名单配置档仅开启开关并保持默认 **`1 GB`** 的映射上限，仅少数游戏搭配了特定尺寸或选项（例如《荒野大镖客 2》使用 `1 GB` 且设 `rBAR - Options = 1`、《死亡循环》设为 `1.5 GB`、《暗黑破坏神 4》设为 `200 MB`）。

**调校原则与显存约束**（先看再动手）：

- **强烈建议按游戏 Profile 逐个测试**（改一个测一个）：官方指南明确不建议直接修改全局 `_GLOBAL_DRIVER_PROFILE (Base Profile)`，因为全局强制开启会把 ReBAR 推向原本未获批的游戏（虽会被驱动黑名单中显式写了 `Disabled` 的游戏挡住，但其余未测试游戏仍可能负提升或微卡顿）；
- **显存与 CPU 考量**：官方 `CustomSettingNames.xml` 注释指出绝大多数白名单默认 `Size Limit` 为 `1GB`，仅个别游戏「**可能**（MAY）受益于更大的 Size Bar」。对 8GB 显存卡不建议盲目拉到 `4GB`–`16GB`，以 **`1GB`** 起步（或实测对比 **`1.5GB`**）更稳妥。

---

## 二、第一步：BIOS 与硬件前提

驱动侧的切换**只在硬件与固件已就绪时生效**（RTX 30 系及更新架构原生支持；RTX 20 系不在支持清单内）。核心前提是 **UEFI 引导 + 关闭 CSM + 开启 Above 4G 与 Re-Size BAR**，各主板常见路径：

| 主板 | 路径 |
| --- | --- |
| 华硕 | `Advanced` → `PCI Subsystem Settings` → `Re-Size BAR Support` = `Enabled`；同时 `Boot` → `CSM` = `Disabled` |
| 微星 | `Settings` → `高级` → `PCIe` → `PCIe 子系统设置` → `Above 4G memory` 与 `Re-Size BAR Support` = `允许` |
| 技嘉 | `设置` → `Re-Size BAR Support` = `启用` |
| 华擎 | `Advanced` → `PCI Subsystem` → `Above 4G Decoding` = `Enabled`，`Re-Size BAR Support` = `Auto/Enabled` |

> ⚠️ **纠正流传误区：开启 ReBAR 不需要关闭安全启动（Secure Boot）。**
> 真正要求是 **UEFI 引导 + 关闭 CSM**。以华硕为例，Secure Boot 菜单把 `OS Type` 设为 `Windows UEFI mode`（即正常开启安全启动）即可；部分旧教程误把「切换到 Windows UEFI 模式」写成了「关闭安全启动」。硬件链路与 256MB 假激活排查见 [Above 4G 解码与 Resizable BAR 全链路验证](../BIOS与固件/Above4G解码与ResizableBAR.md)。

---

## 三、第二步：两种调整方式（NVIDIA App vs Profile Inspector 3.x）

### 方式 A：NVIDIA App `11.0.9+` 原生开关（仅开/关）

自 **NVIDIA App `11.0.9`** 起，官方在图形设置内新增了逐应用 ReBAR 开关：

- **路径**：NVIDIA App → **图形（Graphics）→ 程序设置（Program Settings）** → 选中游戏 → **驱动程序设置（Driver Settings）→ `Resizable BAR`**；
- **与 Profile Inspector 的关系**：两者读写同一个驱动 DRS 配置库中的 **`0x000BFA21`**，后改的会覆盖先改的；App 仅提供开关、**没有 `rBAR - Size Limit` 档位调节**，也不提供全局配置入口；
- **笔记本端已知界面缺失现象**：部分笔记本即使硬件与驱动已启用 ReBAR，NVIDIA App 程序设置中也可能完全看不到该开关，同时控制面板「系统信息」里也**整行缺失** `Resizable BAR` 字段（不是显示 `否 / No`）。社区日志追踪显示其根因为 `NvCplApi` 查询 `NVCPLAPI_SETTING_IS_RESIZABLE_BAR` 返回 `result:5` 导致 UI 隐藏该行——遇到此情况请直接用下面方式 B 与第四节 `nvidia-smi` 命令操作验证，不要误以为硬件不支持。

### 方式 B：NVIDIA Profile Inspector `3.0.2.1+` / `3.0.2.3+`（完整控制）

自 **`3.0.1.11`（2026 年 4 月）** 重构设置分组后，旧版 `2.4.x` 的 **`5 - Common`** 已被拆分为 `05` / `06` / `07` 三组，**所有 ReBAR 设置项现均位于 `07 - System, Memory and Compute`**（旧名 `rBAR - Feature` 也已更名为 `rBAR - Enable`），也可在顶部搜索框直接输入 `ReBAR` 或 `Resizable Bar` 定位。

#### ReBAR 全 7 项参数对照（`616.56+` 与旧版驱动差异）

| 设置项（`3.x` 名称） | Hex ID | 作用与枚举值 | 建议操作 |
| --- | --- | --- | --- |
| **`rBAR - Enable v2`**（`3.0.2.1` 中未命名，显示驱动名或 `0x000BFA21`） | `0x000BFA21` | **驱动 `616.56+` 新增主力开关**：`0x00000000` Disabled（关闭所有 rBAR 设置）、`0x00000001` Auto（使用驱动推荐）、`0x00000002` Enabled（启用全套 rBAR 设置） | **`616.56+` 驱动必选**：强开设为 **`0x00000002`（Enabled）**；强关设为 `0x00000000` |
| **`rBAR - Enable`**（`2.4.x` 旧名 `rBAR - Feature`） | `0x000F00BA` | 传统开关：`Disabled` / `Enabled`（`0x00000001`） | **`616.56` 以下驱动**必选 `Enabled`；`616.56+` 上可单独改 `0x000BFA21`，亦可同步设为 `Enabled` |
| **`rBAR - Size Limit`** | `0x000F00FF` | 64 位 `QWORD` 字节数，限定单次映射窗口上限。`3.0.2.1` 含 10 档：`200MB`、`300MB`、**`1GB`（`0x0000000040000000`，默认）**、**`1.5GB`（`0x0000000060000000`）**、`2GB`、`4GB`、`8GB`、`10GB`、`12GB`、`16GB`；新版 `3.0.2.3+` XML 新增 `24GB`/`32GB` | 默认保持 **`1GB`** 起步（高显存或实测有效时再试 `1.5GB` 等）；**必须从下拉菜单选择** |
| `rBAR - Options` | `0x000F00BB` | 主选项位域，XML 中无枚举列表 | **留空保持默认**（仅对个别游戏参照已知配置或对比测试 `0x00000001`） |
| `rBAR - Intel CPU Exclusion` | `0x00E942FC` | Intel CPU 排除掩码，XML 中无枚举列表 | **留空保持默认** |
| `rBAR - Flags (0x000F00BE)` | `0x000F00BE` | 辅助驱动 Flags，XML 中无枚举列表 | **留空保持默认** |
| `rBAR - Flags (0x000F00BF)` | `0x000F00BF` | 次级驱动 Flags（**`STRING` 文本类型**），XML 中无枚举列表 | **留空保持默认**（网传将其填为 `1GB`/`2GB` 属误传） |

#### 操作步骤与高频报错排障

1. 右键**以管理员身份运行** `nvidiaProfileInspector.exe`（若遇 `DRS_SetSettings failed: NVAPI_INVALID_USER_PRIVILEGE`，即为缺少管理员权限）；
2. 顶部 `Profiles` 下拉框选择目标游戏配置档（不建议直接选 `_GLOBAL_DRIVER_PROFILE (Base Profile)`）；
3. 若使用 **`3.0.2.1` 稳定版**在默认列表找不到 `0x000BFA21`：这是因为未录名的驱动级项仅在已有值时显示，请点击搜索框右侧的源筛选按钮勾选 **`Driver API`**（或直接换用 **`3.0.2.3+`**，已内置命名 `rBAR - Enable v2` 与中文含义明确的三态下拉）；
4. 修改开关（`616.56+` 改 `0x000BFA21` = `0x00000002` / `Enabled`，`616.56` 前改 `rBAR - Enable` = `Enabled`）与 `rBAR - Size Limit`（建议 `1GB`）；
5. **`R610+` 修改 `Size Limit` 报错处理（Issue #487）**：NVIDIA 自 `R610` 分支驱动起变更了 `rBAR - Size Limit` 的底层数据类型；若点击下拉只显示 `0`，或点击 Apply 时提示 `NVAPI_DATATYPE_MISMATCH` / `NVAPI_NOT_SUPPORTED`，请先升级 NPI 至 **`3.0.2.1+`**，选中 `rBAR - Size Limit` 点击工具栏「**恢复 NVIDIA 默认值**（Reset to default）」，再重新从下拉框选择尺寸；切勿直接手填老帖复制的十六进制值；
6. 点击右上角 **`Apply Changes`**，重启游戏使其重新加载配置档。

---

## 四、验证与回退（不依赖控制面板 UI）

自 **2026 年 5 月**起，NVIDIA 新版 Game Ready / Studio 驱动包已不再默认打包旧版控制面板（需从 Microsoft Store 单独下载），叠加前述笔记本 `IS_RESIZABLE_BAR` 返回 `result:5` 的隐藏缺陷，验证是否生效**推荐以驱动底层实测输出为准**：

1. **命令行直查底层 `BAR1` 窗口大小（最权威）**：
   ```powershell
   nvidia-smi -q -d MEMORY
   ```
   重点看输出末尾的 `BAR1 Memory Usage`：如果 `Total` 接近你的显卡物理显存容量（例如 8GB 显卡显示 **`8192 MiB`**），即说明 PCIe Resizable BAR 大窗口已真正打通；若仅显示 **`256 MiB`**，则底层未激活大窗口（需回查 BIOS / 驱动版本）。
2. **GPU-Z / 设备管理器辅助核对**：GPU-Z 主界面右下角 `Resizable BAR` 为 `Enabled`，且 `Advanced` 页签选 `PCIe Resizable BAR`（或设备管理器显卡属性「资源」里的 `Memory Range`）可见完整显存级别的大段区间而非 256 MB。
3. **验证 NPI 规则是否真写进 DRS 数据库**：在 NPI 目录运行以下命令导出当前全部用户自定义覆写：
   ```powershell
   .\nvidiaProfileInspector.exe -exportCustomized
   ```
   用编辑器打开生成的 `CustomProfiles_*.nip`，核对目标 `<Profile>` 中是否已存在 `SettingID` `784929`（`0x000BFA21`，值 `2`）、`983226`（`0x000F00BA`，值 `1`）及 `983295`（`0x000F00FF`，`Qword` 字节数，如 `1GB` 为 `1073741824`、`1.5GB` 为 `1610612736`）。核对完毕可将 `.nip` 另存作备份，或删除临时导出文件保持目录整洁。
4. **游戏实测与回退策略**：
   - 仅对比单个游戏的平均帧与 **1% Low** 帧；
   - 撤销「自己强开」的设置：将改动过的 ReBAR 行还原为 NVIDIA 默认值（Toolbar Reset），点 `Apply Changes`；
   - 强制「禁用」NVIDIA 白名单自带的 ReBAR：在对应游戏配置档中把 `0x000BFA21` 设为 `0x00000000`（`Disabled`；旧驱动把 `rBAR - Enable` 设为 `Disabled`），点 `Apply Changes`；
   - **升级或覆盖安装驱动后 DRS 库可能重置**，重装驱动后可用此前导出的 `.nip` 复查或重新应用。

---

## 事实核查记录

| 声明 | 核查结果 |
| --- | --- |
| ReBAR 原理：解锁 `256 MB` 窗口限制让 CPU 访问全显存；官方测得部分游戏最高提升 12%、部分游戏反而降帧，故驱动按白/黑名单控制 | ✅ 属实：NVIDIA RTX 30 ReBAR 官方公告明确记载 `up to 12%` 与 `decrease in performance` 分化；社区提取 `621.14` 公开驱动包确认 58 个配置档启用、16 个明确禁用 |
| NPI `3.x`（`3.0.1.11+`）把原 `5 - Common` 拆分为 `05`/`06`/`07`，`rBAR - Feature` 更名为 `rBAR - Enable` 并全部移入 `07 - System, Memory and Compute` | ✅ 属实：`CustomSettingNames.xml` 源码及 NPI `3.0.1.11` 变更说明可证 |
| 驱动 `616.56+` 新增 `0x000BFA21`（`rBAR - Enable v2`），`2` = `Enabled`、`1` = `Auto`、`0` = `Disabled` | ✅ 属实：`CustomSettingNames.xml` 定义及 NPI PR `#501` 在 3DMark PCIe 测试中实测验证 |
| 旧攻略通配配方 `rBAR - Options = 0x00000001` 与 `0x000F00BF = Size Limit` | ❌ 纠正：XML 对 `Options` / `Intel CPU Exclusion` / `Flags` 均无枚举列表；`621.14` 驱动中仅个别特例（如《荒野大镖客 2》）设 `Options = 1`，其余默认留空；`0x000F00BF` 为 `STRING` 类型次级 Flags，非显存上限 |
| `R610+` 驱动修改 `rBAR - Size Limit` 可能报数据类型不匹配或只显示 0 | ✅ 属实：NPI Issue `#487` 开发者明确确认 `R610` 变更了该项数据类型，需先 Reset 为默认再从下拉框重选 |
| NVIDIA App `11.0.9+` 原生逐游戏开关写入同一 DRS 配置；笔记本上控制面板与 App 可能同时缺失 ReBAR 项 | ✅ 属实：NVIDIA App 11.0.9 更新说明确认逐应用入口；Guru3D 笔记本用户排查与实机对比证实 `IS_RESIZABLE_BAR` 返回 `result:5` 时 UI 隐藏该项，而 `nvidia-smi -q -d MEMORY` 可测得 `BAR1` 全显存容量已启用 |
| 「必须关闭安全启动」 | ❌ 纠正：ReBAR 要求 `UEFI` 引导 + `CSM` 关闭，与安全启动不冲突 |

**参考来源：**

- [NVIDIA 官方 — GeForce RTX 30 Series Resizable BAR Support（白名单与性能分化说明）](https://www.nvidia.com/en-us/geforce/news/geforce-rtx-30-series-resizable-bar-support/)
- [NVIDIA 官方 — NVIDIA App 11.0.9 Updates & Release Highlights（逐游戏 Resizable BAR 控制）](https://www.nvidia.com/en-us/software/nvidia-app/release-highlights/)
- [NVIDIA 官方 — nvidia-smi 文档（BAR1 Memory Usage 定义）](https://docs.nvidia.com/deploy/nvidia-smi/)
- [Orbmu2k/nvidiaProfileInspector — 官方 Releases 下载](https://github.com/Orbmu2k/nvidiaProfileInspector/releases)
- [Orbmu2k/nvidiaProfileInspector — CustomSettingNames.xml 参数与枚举源码](https://github.com/Orbmu2k/nvidiaProfileInspector/blob/master/nvidiaProfileInspector/CustomSettingNames.xml)
- [Orbmu2k/nvidiaProfileInspector PR #501 — 616.56+ 新开关 0x000BFA21 实测验证](https://github.com/Orbmu2k/nvidiaProfileInspector/pull/501)
- [Orbmu2k/nvidiaProfileInspector Issue #487 — R610+ rBAR Size Limit 数据类型变更](https://github.com/Orbmu2k/nvidiaProfileInspector/issues/487)
- [NVIDIA Profile Inspector ReBAR 指南（621.14 驱动 58 开 / 16 关 Profile 统计）](https://nvprofileinspector.com/rebar/)
- [NVIDIA Profile Inspector 3.0.2.1 vs 新版设置文件 ReBAR 参数对照](https://nividiaprofileinspector.org/nvidia-profile-inspector-rebar/)
- [Guru3D 论坛 — 笔记本 NVIDIA App 缺失 ReBAR 开关日志排查（IS_RESIZABLE_BAR returns 5）](https://forums.guru3d.com/threads/nvidia-app-per-game-rebar-toggle-missing-on-laptops-is_resizable_bar-returns-5.461793/)
