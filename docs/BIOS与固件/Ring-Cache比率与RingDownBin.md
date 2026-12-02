---
applies_to:
  - Windows 10
  - Windows 11
  - Intel 酷睿平台
risk: medium
status: stable
verified_on: 2026-12-02
tweak_module: []
---

# Ring／Cache 比率与 Ring Down Bin：词根对齐、降档机制与供电边界

> **分类**：BIOS 与固件 · Intel 环形总线与缓存倍频（第三季 EP10 收官期）
>
> **风险等级**：🟠 中（所有比率与降档开关均可清 CMOS 或恢复厂方默认档位回退，但盲目关闭 `Ring Down Bin` 可能导致 CPU 出现过压风险，且部分只读显示项与受核心电压影响的供电条目极易引发误判。）
>
> **一句话**：在 CPU-Z 中，与「核心频率」并列的另一行「缓存频率」在各家 BIOS 手册中围绕 `Cache`、`Ring`、`Uncore` 等词根衍生出多种不同写法——其中 `Ring Ratio` / `CPU Cache Ratio` / `Max Ring Ratio` 控制缓存倍频上限，`Adjusted Ring Frequency` 仅作只读结果展示，而 `Ring Down Bin`（或 `Ring to Core offset (Down Bin)` / `Ring to Core Ratio Offset`）则控制是否允许 CPU 自动调降 Ring 比率；各厂对默认档位、Gear 分档及缓存电压与核心电压的耦合关系写法各异，调校前必须「先对名字、连说明句一起读、勿信非厂方臆测的固定差值与独立账本模型」。

---

## 核心概念：一圈搬运的四个名字与词根拆解

CPU 内部除了运算核心（Core），还存在负责搬运与连接缓存的数据总线域。在硬件监控软件（如 CPU-Z）中，「核心频率」与「缓存频率」表现为两行独立读数，但四大主板厂在 BIOS 手册中却使用了不同的词根来描述它，甚至在同一本手册中两套命名并存：

```text
┌────────────────────────────────────────────────────────────────────────┐
│              BIOS 手册中 Ring / Cache / Uncore 词根分布图               │
├──────────────┬───────────────────────────┬─────────────────────────────┤
│ 词根         │ 出现的厂方与条目名         │ 实际语义与层位说明           │
├──────────────┼───────────────────────────┼─────────────────────────────┤
│ Cache        │ • 华擎：CPU Cache Ratio    │ 直接以「缓存比率」命名，     │
│              │ • 华硕：Min. CPU Cache    │ 用于设定缓存频率上下限或     │
│              │   Ratio / Cache SVID      │ 缓存域请求电压               │
├──────────────┼───────────────────────────┼─────────────────────────────┤
│ Ring         │ • 微星：Ring Ratio        │ 注意跨层混淆：微星/技嘉用于  │
│              │ • 技嘉：Max / Min Ring    │ 比率调节；华硕则将其用于     │
│              │   Ratio                   │ 「降档开关」Ring Down Bin    │
│              │ • 华硕：Ring Down Bin     │                             │
├──────────────┼───────────────────────────┼─────────────────────────────┤
│ Uncore       │ • 技嘉说明句：最高 CPU     │ 多出现在解释说明位置，       │
│              │   Uncore 的倍频           │ 指向非核心域（含 Ring 与     │
│              │ • 华擎 p57：System Agent  │ 系统代理域电压说明）         │
│              │   Voltage Offset 说明句   │                             │
└──────────────┴───────────────────────────┴─────────────────────────────┘
```

> **边界提示**：诸如「环形拓扑史」「mesh 架构演变」或「传送带／车间」等科普比喻均非主板厂方手册原文；实操检索时不可只用单一词根搜索，否则极易漏掉同页或跨页的关联条目。

---

## BIOS 选项与档位：四家手册原文与默认形态

以下严格依据华擎 Z790、微星 Intel 600 / 800 系列、技嘉 Z790 与华硕 ROG STRIX Z790 手册原文整理（**手册未给出的具体倍频数值、电压值及网传兆赫兹差值，本文均不作填补**）：

### 1. 缓存／Ring 比率与只读项

| 厂方与手册 | BIOS 条目名 | 厂方原文说明与代际 / 分档差异 |
| :--- | :--- | :--- |
| **华擎 Z790** (p34) | `CPU Cache Ratio`<br>`Min Cache Ratio` | • **CPU 缓存比率**：CPU 内部总线速比，最大值应与 CPU 比率相同。<br>• **最小缓存比率**：若要使缓存比率与非 K 系列 CPU 的 P-Core 限值一致，可将最小缓存比率限值与 CPU 缓存比率同步（此约束仅见于华擎手册，非通用规则） |
| **微星 Intel 600 系** (p41) | `Ring Ratio`<br>`Adjusted Ring Frequency` | • **Ring Ratio**：设置 ring ratio 选项，有效值范围取决于已安装的 CPU。<br>• **Adjusted Ring Frequency**：**只读**，显示已经调整的 Ring 频率（结果读数，非可调项） |
| **微星 Intel 800 系** (p51) | `Ring Ratio`<br>`Min Ring Ratio`<br>`Adjusted Ring Frequency` | • 相比 600 系手册多出一条 **`Min Ring Ratio`**（设置最小 Ring ratio），体现插槽代际条目差异 |
| **技嘉 Z790** (p9) | `Max Ring Ratio`<br>`Min Ring Ratio` | • 分别用于调整最高 / 最低 CPU Uncore 的倍频，可调整范围会依 CPU 种类自动检测 |
| **华硕 ROG STRIX Z790** (p48 / p53) | **套组一 (p53)**：`Min. CPU Cache Ratio` / `Max. CPU Cache Ratio`<br>**套组二 (p48)**：`High Cache Ratio` / `Low Cache Ratio` | • **一本手册两套写法**：p53 设置常规最低 / 最高 CPU 缓存比率；<br>• p48 挂在 **Cache Gear** 语境下按 Gear 分两档（同页还有 `Threads to Sleep for High Cache Gear`），可调范围标注为 `[Auto] [8] - [200]` |

### 2. Ring Down Bin（自动降档机制）

同一功能在三家手册中有三种不同命名，且需**严格按厂方原文的正反逻辑理解**：

* **华硕 ROG STRIX Z790 (p53)**：`Ring Down Bin`
  * **厂方默认档**：说明书直接写明 `This option is defaulted to [Enabled]. Uses OC mailbox command 0x19.`（注：此为厂方设定的默认状态，非建议必开）。
  * **`[Auto]`**：Set to default.
  * **`[Enabled]`**：CPU 将会对 Ring 比率进行降档（down bin），这意味着你请求的最大 Ring 比率上限**可能不会被遵守**。
  * **`[Disabled]`**：CPU 不会对 Ring 比率降档，所请求的 Ring 比率上限将被遵守。
  * **厂方风险警告**：`Please use caution when disabling this feature as it may result in overvoltaging of the CPU.`（禁用此功能请务必谨慎，可能导致 CPU 过压）。
* **技嘉 Z790**：`Ring to Core offset (Down Bin)`
  * 说明句采用反向逻辑提问：「是否**关闭**自动调降 CPU Ring ratio 的功能」（阅读时切勿擅自改写为「是否启用」）；设为 `Auto` 时由 BIOS 自动设置此功能。
* **华擎 Z790 (p35)**：`Ring to Core Ratio Offset`（环形总线至内核比率偏移）
  * **配置选项**：`[Enabled]`（启用）、`[Disabled]`（禁用）；若设为 `Auto`，由 BIOS 自动设置。
  * **厂方说明**：禁用「环形总线至内核比率偏移」后，环形总线和内核可以在相同频率下运行。

### 3. 缓存电压与核心电压的关系（四家各印各的）

不能简单将 Ring 电压视为「完全独立于核心之外的另一条账本」，四家手册对供电与电压的描述存在显著差异：

* **华硕 Z790 (p55 & p48)**：
  * p55 `Cache SVID Voltage` 原文写明：「配置由 Ring Domain 请求的缓存电压，**结果可能受实际 VRM 核心电压（Actual VRM Core Voltage）影响**」；其下 `Cache Voltage Override` 并非并列项，而是**仅在 `Cache SVID Voltage` 设为 `[Manual Mode]` 时才出现**的门控子项。
  * p48 另按 Cache Gear 分档提供 `High Cache Voltage` 与 `Low Cache Voltage`（`[Auto] [0.000] - [1.800]`，输入 `0` 代表默认 VID）。
* **华擎 Z790 (p51 & p66)**：
  * p51 直接将两者合并为 `CPU CORE/Cache Voltage`（CPU 内核 / 缓存电压）与 `CPU CORE/Cache Load-Line Calibration`（共用防掉压）；但 p66 又另立 `Ring Voltage Mode` / `Ring Voltage Offset`。
* **技嘉 Z790 (p25)**：电压检测行列出 `CPU Vcore`、`CPU VCCIN AUX`、`CPU VCCSA`、`VDD2`，未见单独的缓存电压监测项。
* **Ring PLL 电压命名差异**：华硕 p55 叫 `Ring PLL Voltage`，华擎 p54 叫 `Ring PLL Voltage Offset`，微星 600 系 p56 叫 `Ring PLL SFR Voltage`，微星 800 系 p73 叫 `Ring PLL Trim Voltage Offset`——搜索时按单一名称查找极易遗漏。

---

## 实操与验收建议

1. **按名字表对齐**：先对照上表在自己主板的对应页面找到实际条目名；若名称对不上，连同说明句一起阅读，确认其属于比率、只读显示还是降档开关。
2. **确认默认形态**：在动手调整前，先看清当前选项处于 `Auto` 还是 `Enabled`，理解该选项是正向开启还是反向关闭（如技嘉的「是否关闭自动调降」）。
3. **修改与回滚**：若调整比率或关闭 `Ring Down Bin` 后出现电压异常升高、温度飙升或稳定性问题，优先将对应选项改回 `Auto` / 厂方默认状态，必要时可通过清除 CMOS 回退。

---

## 常见误区与避坑

* **误区 1：把 `Adjusted Ring Frequency` 当成可调选项**。微星手册明确标注其为「只读」结果读数，真正能设定的是上方的 `Ring Ratio`。
* **误区 2：迷信社区流传的「固定 MHz 差值」**。在四家厂方手册原文中均未规定具体的「Core 与 Ring 固定差多少兆赫兹」，切勿将网传经验数值当成官方铁律。
* **误区 3：认为「Ring 电压与核心电压完全无关」**。华硕手册已明确指出 `Cache SVID Voltage` 的结果可能受 `Actual VRM Core Voltage` 影响，华擎更是直接存在 `CPU CORE/Cache Voltage` 共用条目，调压时必须统筹考虑核心供电域的联动。

---

## 参考来源

* **B 站原片**：UP 主「所盼皆欣然」[《S03EP10 / Ring／Cache 比率与 Ring Down Bin【电脑 BIOS 选项内容全科普】》](https://www.bilibili.com/video/BV1uPnm6BE2X)（BV1uPnm6BE2X）
* **参考文档**：华硕 ROG STRIX Z790、微星 Intel 600 / 800 系列、华擎 Z790、技嘉 Z790 官方 BIOS 指南。
