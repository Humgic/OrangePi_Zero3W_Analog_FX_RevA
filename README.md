# Orange Pi Zero 3W · Analog FX Rev A

为数字效果器设计的模拟插入板。Orange Pi 负责延迟、混合和反馈，外部模拟电路负责音色与共振。左右声道各用一块相同的单声道板，每块板有 A、B 两条独立路径。

[查看 A2 原理图 PDF](output/CS4282P_CORE_REVIEW.pdf) · [KiCad 工程](OrangePi_Zero3W_Analog_FX_RevA.kicad_pro) · [电路核对记录](CS4282P_CORE_CAPTURE_STATUS.md) · [待定接口](OPEN_QUESTIONS.md)

![每块板的两条独立信号路径。实线为已绘制的电路，虚线为待接入的效果级。B 路 DAC 发送端独立预留。](docs/insert-paths.svg)

**当前可审阅 CS4282P 核心原理图。** 图中包括两组 ADC 差分驱动、DAC 电流转电压电路、偏置、去耦和控制配置。SSI2140 音色级、B 路耦合网络、稳压器和主机排针尚未接入。封装未分配，PCB 仍为空板，当前版本不能投板。

## 读图

用 KiCad 10 打开根目录的 `.kicad_pro` 文件，保留同级的 `sym-lib-table` 和 `symbols/`。安装 KiCad 标准符号库后，工程会从 `Device` 读取电阻和电容。图上方按 A、B 两行排列，沿左侧回送进入中央 ADC，从中央 DAC 向右侧发送。下方为供电、主机、偏置与预留单元。

| 核对位置 | 沿图追踪 |
| --- | --- |
| ADC A 正端 | 从 `FX_A_RETURN_N` 经 C20、R5 和反相驱动 U2A，再经 R6、R7 到 U1 的 44 脚。C21 从 R6 前取反馈，R8 从 R6 后取反馈。 |
| DAC A 正端 | U1 的 33 脚 OUT1N 经 U3A 和 R22 到 `DAC_A_SEND_P`。C34 跨接原始电流输出，C35 跨接发送端。 |
| B 路 | U3C、U3D 的输出止于 `DAC_B_SEND_P/N`。B 路信号源待定，`FX_B_RETURN_P/N` 已接入 U2C、U2D。 |
| 偏置与参考 | U4A 在 R4 前取反馈。`ADC_BIAS_EXT` 与两组原始 VMID 独立。C15 另一端接 `CODEC_3V3`。 |
| 地址选择 | R35（4.7 kΩ，0x31）和 R36（0 Ω，0x30）当前都标为 DNP。实际装配时每板选一项。两板共用 I²C 总线时地址需不同。 |

## 验证当前原理图

需要 Python 3.9+、KiCad 10 和标准符号库。无需安装第三方 Python 包。在仓库根目录运行以下命令。

```sh
python3 tools/verify_core.py
python3 tools/verify_core.py --export-dir build
python3 -m unittest discover -s tests -v
```

第一条命令从已保存的原理图临时导出 XML、ERC 和 SVG。第二条额外将 PDF、网表、ERC 和核对报告写入 `build/`。第三条运行回归测试。如果 macOS 终端找不到 KiCad，可以先运行 `export KICAD_CLI="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"`，安装在其他位置时按实际路径调整。

**检查通过表示与 Rev A 核心基线一致。** KiCad 10.0.8 仍报告 [21 个错误和 9 个警告](output/CS4282P_CORE_ERC.json)，涉及电源与 MCLK 驱动、预留的 U4B–D，以及目前只接了一个引脚的接口。脚本会核对具体报错对象，新增或消失的报错都需要复核。

| 核对项目 | 当前结果 |
| --- | --- |
| 器件 | 94 个物理器件，110 个符号单元，3 个 DNP 位号 |
| 网络 | 70 个命名网络，253 个已连接引脚，9 个明确不连接引脚，9 个预留引脚 |
| 项目符号 | CS4282P 与 OPA1654 共 63 个引脚，逐一核对库文件和图内缓存 |
| 图面 | 114 个网络标签，未检出文字框相交或导线穿字。检查范围为 KiCad 原生笔画字体和横竖导线。 |

[原始电气规格](output/CS4282P_CORE_CAPTURE_SPEC.json) 和 [已核对的 ERC](output/CS4282P_CORE_ERC.json) 是对照数据。规格内位置坐标保留首次绘图记录，当前坐标以原理图为准。脚本不会用归档 XML 代替本次导出，也不会自动更新对照数据。退出码 0 表示核对通过，1 表示有差异，2 表示检查未能完成。

## 设计依据

- [系统分工与锁定器件](PROJECT_BRIEF.md) · [选型和装配状态](PARTS_STATUS.md)
- [CS4282P 实施计划](CS4282P_IMPLEMENTATION_PLAN.md) · [设计约束](DESIGN_RULES.md) · [厂商资料索引](SOURCES.md)
- [最近一次核对结果](output/CS4282P_CORE_CONNECTIVITY_VERIFICATION.json) · [KiCad XML 网表](output/CS4282P_CORE_CAPTURE.net.xml)

实施计划保留原始文件与校验值，其中指向本地资料目录的路径仅供追溯。跨设备查阅请用上面的仓库链接和厂商资料索引。
