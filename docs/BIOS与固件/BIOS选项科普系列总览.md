---
applies_to:
  - Windows 10
  - Windows 11
risk: low
verified_on: 2026-12-20
tweak_module: []
---

# BIOS 选项科普系列总览

> **分类**：BIOS 与固件 · 系列导航
>
> **来源说明**：本系列文章整理自 B 站 UP 主 [所盼皆欣然](https://space.bilibili.com/589200735) 的 BIOS/UEFI 科普视频合集——涵盖旧版《[主板 BIOS 选项科普](https://space.bilibili.com/589200735/channel/collectiondetail?sid=8222417)》（27 集）与重制版《[电脑 BIOS/UEFI 选项内容全科普](https://space.bilibili.com/589200735/channel/collectiondetail?sid=8897657)》（第一季 21 集，以及第二、三、四季专题）。早期篇目经本地语音转录后按硬件领域知识校对术语，第四季 EP03 起改为原生多模态视听解析并逐条核对画面文字与口播；每篇文章底部均附对应视频出处链接。

## 系列覆盖的合集与季数

| 合集 / 季数 | 篇数 / 状态 | 特点 |
|---|---|---|
| [主板 BIOS 选项科普（旧版）](https://space.bilibili.com/589200735/channel/collectiondetail?sid=8222417) | 27 集 | 覆盖面最全：从 BIOS 入门一路讲到 CPU 倍频、外频、核心电压与防掉压 |
| [电脑 BIOS/UEFI 选项内容全科普（重制版第一季）](https://space.bilibili.com/589200735/channel/collectiondetail?sid=8897657) | 21 集（EP21 收官） | 对旧版部分主题重制更新：补充 UEFI 时代细节（Boot Override、Secure Boot 密钥管理、VMD、NVMe 识别全链路、Above 4G、ReBAR、配置迁移、Flashback 救砖、前面板音频、信息查看与安全小项等） |
| [电脑 BIOS 选项全科普（第二季）](https://space.bilibili.com/589200735) | 已收 EP01–EP07、EP09（EP09 收官） | 聚焦 AMD 锐龙性能释放与 PBO 深度调校（PBO 基础、四面墙、标量与频率偏移、调度机制、Curve Optimizer、Curve Shaper 与 X3D 关核调度；注：EP08 未在仓库单独收录） |
| [电脑 BIOS 选项全科普（第三季）](https://space.bilibili.com/589200735) | EP01–EP10（已收官） | 聚焦 Intel 平台加速、电源管理、默认档位、功耗墙四道闸、CEP/UVP 与微码、AC/DC 负载线、电压与 LLC、AVX 偏移、混合架构与 Ring/Cache |
| [电脑 BIOS 选项全科普（第四季）](https://space.bilibili.com/589200735) | 连载中（已收 EP01–EP04） | 聚焦内存子系统原理与四家主板手册命名对齐（频率/SPD/XMP、Gear/UCLK/FCLK 分频、Command Rate 与 GDM、主时序四件套） |

各合集/季数主题层层承接与深化，本文整理时**以重制版第一至四季为主线、旧版补全未覆盖的主题**，出处均逐篇标注。

## 阅读地图

### 第一步：入门三篇（装机必看）

1. [BIOS 入门：进入、退出与模式切换](./BIOS入门进入退出与模式切换.md)——进 BIOS、EZ/高级模式、保存与放弃更改；
2. [BIOS 恢复默认设置的三种方法](./BIOS恢复默认设置的三种方法.md)——Load Optimized / Load Setup Defaults / Clear CMOS 的层级与坑（含 EP18 Profile 配置文件迁移陷阱）；
3. [启动顺序与 Boot Override](./启动顺序与BootOverride.md)——装系统 U 盘启动的正确姿势。

### 第二步：装系统前后必改项

4. [UEFI、Legacy 与 CSM 兼容支持模块](./UEFI-Legacy-CSM与分区表.md)——启动模式与分区表配对；
5. [Secure Boot 安全启动与密钥管理](./SecureBoot安全启动与密钥管理.md)；
6. [TPM/PTT/fTPM 与清除风险](./TPM-PTT-fTPM与清除风险.md)；
7. [快速启动 Fast Boot](./FastBoot快速启动.md)；
8. [BIOS 信息查看与安全小项](./BIOS信息查看与安全小项.md)——密码/清 CMOS、SPD 验货、ME/PSP 版本判读、Easy Mode（重制版 EP21 收官）。

### 第三步：性能优化项

9. [XMP/EXPO 内存认证档科普](../内存超频/XMP-EXPO内存认证档科普.md)（内存超频分类）；
10. [DDR5 内存训练与 MCR/PD](./DDR5内存训练与MCR-PD.md)；
11. [Above 4G 解码与 Resizable BAR](./Above4G解码与ResizableBAR.md)（已对齐重制版 EP16/EP17）；
12. [风扇调速 PWM/DC 与风扇曲线](./风扇调速PWM-DC与风扇曲线.md)；
13. [显示输出优先级与核显调用](./显示输出优先级与核显调用.md)；
14. [SATA 模式与 Intel VMD](./SATA模式与Intel-VMD.md)；
15. [M.2 通道分配与显卡 PCIe 降速](./M2通道分配与显卡PCIe降速.md)；
16. [NVMe 识别全链路与故障排查](./NVMe识别全链路与故障排查.md)——五层排查法、VMD 与 0x7B 蓝屏无损恢复；
17. [厂商软件自动安装开关](./厂商软件自动安装开关.md)。

### 第四步：AMD 平台 PBO 与通用 CPU 超频进阶（第二季 + 旧版）

18. [CPU 调频与电源管理机制](./CPU调频与电源管理机制.md)——SpeedStep/Speed Shift/CPPC、睿频与 C-States；
19. [PBO 基础与性能释放总闸门](./PBO基础与性能释放总闸门.md)（第二季 EP01）——CPB 自动加速总闸、PBO 四种模式、三面墙前瞻与 X3D 边界；
20. [PPT、TDC、EDC 与温度限制](./PPT-TDC-EDC与温度限制.md)（第二季 EP02）——四面墙物理定义、出厂 1.35x 规律、Motherboard 档本质、9000 系 105W 模式与 HWiNFO 读数定位；
21. [PBO 进阶旋钮：标量、频率偏移与 AGESA](./PBO进阶旋钮标量频率偏移与AGESA.md)（第二季 EP03）——标量 FIT 算法、频率偏移天花板逻辑、AGESA 换代与 Profile 跨版本陷阱；
22. [CPPC 首选核、C-State 与 SMT：调度三兄弟与 Windows 协同](./CPPC首选核-CState与SMT调度机制.md)（第二季 EP04）——调度层定位、首选核三件套联动机制、C-State 待机功耗闸门与 CO 调优前置、SMT 36 款游戏实测辨析；
23. [Curve Optimizer 原理机制与验证工具箱](./CurveOptimizer原理机制与验证工具箱.md)（第二季 EP05）——PSIC 两档本质与控制变量定位、CO V/F 曲线不锁压不锁频机制、首选核认知误区、五大工具箱与七步证据链；
24. [Curve Optimizer 实操分核精调与翻车排查](./CurveOptimizer实操分核精调与翻车排查.md)（第二季 EP06）——全核摸底小步加节奏、分核逐核压榨与金核反常识防坑、低负载瞬态黑屏与三大事件码判读、时钟拉伸跑分铁证与五级回滚阶梯；
25. [Curve Shaper 原理机制与多区间调校](./CurveShaper原理机制与多区间调校.md)（第二季 EP07）——Zen 5 独占 15 点温频网格、待机低载与高频满载分段限速、找不到选项四步排查、五步设置法与冷热双测 SOP；
26. [X3D 架构关核与调度机制](./X3D架构关核与调度机制.md)（第二季 EP09 收官期）——单双 CCD 物理拓扑、堆叠代际翻转、跨核延迟惩罚、BIOS 静态关核 vs 驱动动态停车与全季九环总复习；
27. [AMD PBO 与 Curve Optimizer](./AMD-PBO与CurveOptimizer.md)（旧版综合篇）；
28. [功耗墙、电流墙与 CEP 电流保护](./功耗墙电流墙与CEP电流保护.md)；
29. [CPU 倍频与外频超频基础](./CPU倍频与外频超频基础.md)；
30. [CPU 电压与 LLC 防掉压](./CPU电压与LLC防掉压.md)。

### 第五步：Intel 平台专题（第三季 EP01–EP10 收官）

31. [Intel Turbo Boost 与 TVB 加速机制](./TurboBoost与TVB加速机制.md)（第三季 EP01）——三级火箭加速体系（TB 2.0 / TBM 3.0 / TVB）与频率阶梯；
32. [Intel 电源状态三件套](./Intel电源状态三件套.md)（第三季 EP02）——Speed Shift（HWP）、C-States / C1E 与 EPB/EPP 协同分工；
33. [Intel 默认设置与厂商档位](./Intel默认设置与厂商档位.md)（第三季 EP03）——13/14 代稳定性风波、Intel Default Settings 档位与 MCE 关闭；
34. [Intel 功耗墙四道闸](./Intel功耗墙四道闸.md)（第三季 EP04）——PL1、PL2、Tau 时间窗与 IccMax 最大电流协同记账机制；
35. [CEP、UVP 与微码机制](./CEP-UVP与微码机制.md)（第三季 EP05）——降压守门员与更新后无法降压排查（VBS/HVCI 联动）；
36. [AC 与 DC 负载线原理](./AC与DC负载线原理.md)（第三季 EP06）——SVID 电压请求、功率计算与六步调校法；
37. [Intel 电压模式与防掉压](./Intel电压模式与防掉压.md)（第三季 EP07）——四家主板电压模式命名对齐、Offset 与 LLC 档位方向辨析；
38. [AVX 偏移与 AVX-512 机制](./AVX偏移与AVX-512机制.md)（第三季 EP08）——重负载 AVX Offset 退让机制与消费级平台 AVX-512 熔丝现状；
39. [倍频、超线程与核心启用数](./倍频超线程与核心启用数.md)（第三季 EP09）——LGA1700 / LGA1851 混合架构三层开关在四家主板手册的命名对齐；
40. [Ring／Cache 比率与 Ring Down Bin](./Ring-Cache比率与RingDownBin.md)（第三季 EP10 收官期）——Cache/Ring/Uncore 词根对齐、降档逻辑与缓存电压耦合边界。

### 第六步：内存频率、分频与时序（第四季 EP01–EP04，连载中）

41. [内存频率与分频总览](./内存频率与分频总览.md)（第四季 EP01）——SPD/JEDEC 自动分配、XMP/EXPO 互斥档位、MT/s 与 MHz 辨析；
42. [内存分频：Gear 模式与 FCLK](./内存分频Gear模式与FCLK.md)（第四季 EP02）——Intel Gear 1/2/4 与 AMD MEMCLK/UCLK/FCLK 步调匹配机制；
43. [命令速率与降档模式：Command Rate（CR）与 Gear Down Mode（GDM）](./命令速率CommandRate与GDM机制.md)（第四季 EP03）——命令通道密度 1T/2T 取舍与 AMD 吞奇对偶兜底机制；
44. [内存主时序四件套：tCL、tRCD、tRP 与 tRAS](./内存主时序tCL-tRCD-tRP-tRAS.md)（第四季 EP04）——一次行访问周期的四个节拍、手册对齐与三重兜底。

## 系列理念：超频的三条路线

旧版合集开篇的杂谈篇（《超频值得吗》，BV1g67P6VEA2）给出三条路线，供选择后续阅读深度：

| 路线 | 做法 | 收益与风险 |
|---|---|---|
| 保持默认，只开 XMP | 仅启用内存认证档 | 约 95% 性能，零风险，对应第三步第 9 篇 |
| 自动优化 | PBO + Curve Optimizer 降压 + 调功耗墙 | 风险极低、收益中等，对应第四步第 18、27 篇（调频机制 + PBO/CO），功耗墙另见第 28 篇 |
| 手动超频 | 自定倍频、电压、防掉压 | 收益最高、风险最高，对应第四步第 28~30 篇（功耗墙 + 倍频 + 电压与防掉压） |

杂谈篇的核心观点：厂商睿频已吃掉单核极限约 95% 的空间，但全核重载频率仍留有保守余量；超频是否值得没有标准答案，若调试本身不是乐趣，4 小时反复调参换来全核 100MHz 不如拿去打游戏。

## 与其他分类的边界

- `内存超频/`：XMP/EXPO 认证档科普与手动时序参数作业；
- `CPU与延迟/`：Windows 侧的调度与延迟优化（BIOS 侧 CPU 选项在本分类）；
- 本分类其余既有文章：固件刷写、镜像编辑与 OEM 个案风险说明。

## 出处与核查说明

- 系列出处：[所盼皆欣然的 B 站空间](https://space.bilibili.com/589200735)，旧版与重制版合集链接见上文表格，单集链接均附在各篇底部；
- 整理方式：早期篇目采用本地 Whisper 语音转录 + 术语校对；第四季 EP03 起采用原生多模态视听解析并逐条核对画面文字与口播。AI 语音或低分辨率小字存在失真时，文中标注“待核”或“模糊”的内容建议对照原视频画面核实；
- 本系列为科普整理，不构成对任何主板的操作保证；涉及清 CMOS、TPM、Secure Boot 的操作务必先阅读对应文章的风险章节。
