---
applies_to:
  - Windows 10
  - Windows 11
risk: low
tweak_module: []
---

# BIOS 与固件

这是 BIOS、UEFI、固件镜像和主板恢复相关的高风险知识分类。

> ⚠️ 本目录不提供一键刷写脚本、修改后的 BIOS 镜像或工具压缩包。固件操作可能导致无法启动、变砖、BitLocker 恢复或需要售后/编程器维修。

## 文章

### BIOS 选项科普系列（整理自 B 站 UP 主「所盼皆欣然」合集，逐篇附视频出处）

- [BIOS 选项科普系列总览](./BIOS选项科普系列总览.md) — 合集导读、阅读地图与超频三条路线
- [BIOS 入门：进入、退出与模式切换](./BIOS入门进入退出与模式切换.md)
- [BIOS 恢复默认设置的三种方法](./BIOS恢复默认设置的三种方法.md)
- [启动顺序与 Boot Override](./启动顺序与BootOverride.md)
- [UEFI、Legacy 与 CSM 兼容支持模块](./UEFI-Legacy-CSM与分区表.md)
- [Secure Boot 安全启动与密钥管理](./SecureBoot安全启动与密钥管理.md)
- [TPM/PTT/fTPM 与清除风险](./TPM-PTT-fTPM与清除风险.md)
- [快速启动 Fast Boot](./FastBoot快速启动.md)
- [Above 4G 解码与 Resizable BAR](./Above4G解码与ResizableBAR.md)
- [风扇调速 PWM/DC 与风扇曲线](./风扇调速PWM-DC与风扇曲线.md)
- [显示输出优先级与核显调用](./显示输出优先级与核显调用.md)
- [SATA 模式与 Intel VMD](./SATA模式与Intel-VMD.md)
- [M.2 通道分配与显卡 PCIe 降速](./M2通道分配与显卡PCIe降速.md)
- [NVMe 识别全链路与故障排查](./NVMe识别全链路与故障排查.md)
- [厂商软件自动安装开关](./厂商软件自动安装开关.md)
- [BIOS 信息查看与安全小项](./BIOS信息查看与安全小项.md) — 密码/清 CMOS、SPD 验货、ME/PSP 版本判读、Easy Mode（重制版 EP21 收官）
- [DDR5 内存训练与 MCR/PD](./DDR5内存训练与MCR-PD.md)
- [CPU 调频与电源管理机制](./CPU调频与电源管理机制.md)
- [PBO 基础与性能释放总闸门](./PBO基础与性能释放总闸门.md) — CPB 自动加速总闸、PBO 四种模式、三面墙前瞻与 X3D 边界（第二季 EP01）
- [PPT、TDC、EDC 与温度限制](./PPT-TDC-EDC与温度限制.md) — 四面墙物理定义、出厂 1.35x 规律、Motherboard 档本质、9000 系 105W 模式与 HWiNFO 读数定位（第二季 EP02）
- [PBO 进阶旋钮标量与频率偏移](./PBO进阶旋钮标量频率偏移与AGESA.md) — 标量 FIT 算法、频率偏移天花板逻辑、AGESA 换代与 Profile 跨版本陷阱（第二季 EP03）
- [CPPC 首选核、C-State 与 SMT：调度三兄弟与 Windows 协同](./CPPC首选核-CState与SMT调度机制.md) — 调度层定位、首选核三件套联动机制、C-State 待机功耗闸门与 CO 调优前置、SMT 36 款游戏实测辨析（第二季 EP04）
- [Curve Optimizer 原理机制与验证工具箱](./CurveOptimizer原理机制与验证工具箱.md) — PSIC 两档本质与控制变量定位、CO V/F 曲线不锁压不锁频机制、首选核认知误区、五大工具箱与七步证据链（第二季 EP05）
- [Curve Optimizer 实操分核精调与翻车排查](./CurveOptimizer实操分核精调与翻车排查.md) — 全核摸底小步加节奏、分核逐核压榨与金核反常识防坑、低负载瞬态黑屏与三大事件码判读、时钟拉伸跑分铁证与五级回滚阶梯（第二季 EP06）
- [Curve Shaper 原理机制与多区间调校](./CurveShaper原理机制与多区间调校.md) — Zen 5 独占 15 点温频网格、待机低载与高频满载分段限速、找不到选项四步排查、五步设置法与冷热双测 SOP（第二季 EP07）
- [X3D 架构关核与调度机制](./X3D架构关核与调度机制.md) — 单双 CCD 物理拓扑、堆叠代际翻转、跨核延迟惩罚、BIOS 静态关核 vs 驱动动态停车与全季九环总复习（第二季 EP09 收官期）
- [Intel Turbo Boost 与 TVB 加速机制](./TurboBoost与TVB加速机制.md) — 三级火箭加速体系（TB 2.0 / TBM 3.0 / TVB）与频率阶梯（第三季 EP01）
- [Intel 电源状态三件套](./Intel电源状态三件套.md) — Speed Shift（HWP）、C-States / C1E 与 EPB/EPP 协同分工（第三季 EP02）
- [Intel 默认设置与厂商档位](./Intel默认设置与厂商档位.md) — 13/14 代稳定性风波、Intel Default Settings 档位与 MCE 关闭（第三季 EP03）
- [Intel 功耗墙四道闸](./Intel功耗墙四道闸.md) — PL1、PL2、Tau 时间窗与 IccMax 最大电流协同记账机制（第三季 EP04）
- [CEP、UVP 与微码机制](./CEP-UVP与微码机制.md) — 降压守门员与更新后无法降压排查（VBS/HVCI 联动）（第三季 EP05）
- [AC 与 DC 负载线原理](./AC与DC负载线原理.md) — SVID 电压请求、功率计算与六步调校法（第三季 EP06）
- [Intel 电压模式与防掉压](./Intel电压模式与防掉压.md) — 四家主板电压模式命名对齐、Offset 与 LLC 档位方向辨析（第三季 EP07）
- [AVX 偏移与 AVX-512 机制](./AVX偏移与AVX-512机制.md) — 重负载 AVX Offset 退让机制与消费级平台 AVX-512 熔丝现状（第三季 EP08）
- [倍频、超线程与核心启用数](./倍频超线程与核心启用数.md) — LGA1700 / LGA1851 混合架构三层开关在四家主板手册的命名对齐（第三季 EP09）
- [Ring／Cache 比率与 Ring Down Bin](./Ring-Cache比率与RingDownBin.md) — Cache/Ring/Uncore 词根对齐、降档逻辑与缓存电压耦合边界（第三季 EP10）
- [内存频率与分频总览](./内存频率与分频总览.md) — SPD/JEDEC 自动分配、XMP/EXPO 互斥档位、MT/s 与 MHz 辨析（第四季 EP01）
- [内存分频：Gear 模式与 FCLK](./内存分频Gear模式与FCLK.md) — Intel Gear 1/2/4 与 AMD MEMCLK/UCLK/FCLK 步调匹配机制（第四季 EP02）
- [命令速率与降档模式：Command Rate（CR）与 Gear Down Mode（GDM）](./命令速率CommandRate与GDM机制.md) — 命令通道密度 1T/2T 取舍与 AMD 吞奇对偶兜底机制（第四季 EP03）
- [内存主时序四件套：tCL、tRCD、tRP 与 tRAS](./内存主时序tCL-tRCD-tRP-tRAS.md) — 一次行访问周期的四个节拍、手册对齐与三重兜底（第四季 EP04）
- [AMD PBO 与 Curve Optimizer](./AMD-PBO与CurveOptimizer.md)
- [功耗墙、电流墙与 CEP 电流保护](./功耗墙电流墙与CEP电流保护.md)
- [CPU 倍频与外频超频基础](./CPU倍频与外频超频基础.md)
- [CPU 电压与 LLC 防掉压](./CPU电压与LLC防掉压.md)

### 工具与个案

- [BIOS 与 UEFI 固件刷写及开机 Logo 修改指南](./BIOS与UEFI固件刷写及开机Logo修改指南.md)
- [UEFI Editor 项目说明](./UEFI-Editor项目说明.md)
- [同方模具笔记本解锁 BIOS 全功能菜单（AMITSE 与 AMIBCP 路线）](./同方模具笔记本解锁BIOS全功能菜单-AMITSE与AMIBCP路线.md) — 菜单被「屏蔽」的机制、社区解锁链条与本机实测观察
- [机械革命笔记本 BIOS 选项与超频降压风险说明](./机械革命笔记本BIOS选项与超频降压风险说明.md)

## 建议阅读顺序

1. 先确认机型、主板、BIOS 版本和恢复路径；
2. 阅读刷写风险、备份和失败处理；
3. 再了解 UEFI Editor 的能力与限制；
4. 不要因为工具能打开或保存镜像，就认为修改后的固件可以安全刷入。

## 与其他分类的边界

- `验机相关/`：装机、激活、OOBE 和硬件验收；
- `内存超频/`、`显卡优化/`：硬件调校和驱动设置；
- 本目录：直接涉及 BIOS/UEFI 固件、镜像编辑、固件变量或恢复流程的内容。
