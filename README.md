# Analog FX Rev A · CS4282P 音频接口

[中文项目页与原理图](docs/CS4282P_Review_ZH.pdf) · [English project brief](docs/CS4282P_Review_EN.pdf) · [Engineering review](CS4282P_CORE_CAPTURE_STATUS.md) · [KiCad 工程](OrangePi_Zero3W_Analog_FX_RevA.kicad_pro)

这个项目为 Orange Pi Zero 3W 数字效果器设计模拟插入接口。每块单声道板有 A、B 两条独立路径，左右声道各用一块板。主机计划负责延迟、混合与反馈，模拟级负责音色和共振。

**当前完成了编解码器核心原理图与自动核对。** CS4282P 的两路 DAC 经电流转电压电路送出信号，回送端通过差分驱动器接到两路 ADC。台架方案使用外部供电和同步时钟。效果级、板载电源、主机排针、封装与 PCB 布局待完成，尚无实板性能数据。

![每块板的两条独立信号路径。实线表示已绘制的电路，虚线表示待接入的效果级。B 路 DAC 发送端独立预留。](docs/insert-paths.svg)

## 两个可以复核的设计问题

**如果回送正负端接反，ERC 能发现吗？** 在[测试副本](tests/test_core.py)里对调 TP10 和 TP11，两个端子仍然有电气连接，KiCad 报告零违规。脚本对照设计规格逐个检查网表引脚，准确报出两处差异。原图中 TP10 对应 `FX_A_RETURN_N`，TP11 对应 `FX_A_RETURN_P`。

**DAC 反馈极点是 220 Hz 还是 221 kHz？** [CS4282P 手册第 48 页](https://statics.cirrus.com/pubs/proDatasheet/CS4282P_DS1318F1.pdf#page=48)的正文和表 5-3 相差三个数量级。[核对脚本](tools/verify_core.py)读取 U3A–D 四组反馈网络，确认电阻和电容跨接相同节点。以 R21 和 C32 为例，`1 / (2π × 300 Ω × 2.4 nF) ≈ 221.05 kHz`，与表格吻合。这个数值只描述理想并联阻容的极点，完整通道带宽仍需测量。

## 核对结果

KiCad 10.0.8 与 Python 复核通过。[完整 ERC](output/CS4282P_CORE_ERC.json) · [逐项核对结果](output/CS4282P_CORE_CONNECTIVITY_VERIFICATION.json) · [A2 原理图](output/CS4282P_CORE_REVIEW.pdf)

| 项目 | 本次结果 |
| --- | --- |
| 电气规则 | 0 错误，0 警告，0 排除项。沿用工程原有的 [4 项忽略规则](CS4282P_CORE_CAPTURE_STATUS.md#resolution-of-the-30-earlier-findings) |
| 连线与符号 | 74 个命名网络，290 个已连接引脚。对照引脚表检查两种自建符号及图内缓存，共 63 个引脚 |
| 图面 | 581 个文字框、423 段横竖导线，未检出文字框相交或导线穿字 |
| 回归测试 | 18 项通过，包括接点错位、闲置运放反馈短接、参考接地跳线旁路和过期导出文件检查 |

## 读图

用 KiCad 10 打开根目录的 `.kicad_pro` 文件，保留同级的 `sym-lib-table` 和 `symbols/`。安装 KiCad 标准符号库后，工程会从 `Device`、`Connector` 和 `power` 读取无源器件、接点和供电标记。图上方按 A、B 两行排列，沿左侧回送进入中央 ADC，从中央 DAC 向右侧发送。下方为供电、主机接口、偏置与闲置运放。

| 核对位置 | 沿图追踪 |
| --- | --- |
| ADC A 正端 | 从 `FX_A_RETURN_N` 经 C20、R5 和反相驱动 U2A，再经 R6、R7 到 U1 的 44 脚。C21 从 R6 前取反馈，R8 从 R6 后取反馈。 |
| DAC A 正端 | U1 的 33 脚 OUT1N 经 U3A 和 R22 到 `DAC_A_SEND_P`。C34 跨接原始电流输出，C35 跨接发送端。 |
| B 路 | U3C、U3D 的输出止于 `DAC_B_SEND_P/N`。B 路信号源待定，`FX_B_RETURN_P/N` 已接入 U2C、U2D。 |
| 偏置与参考 | U4A 在 R4 前取反馈。`ADC_BIAS_EXT` 与两组原始 VMID 独立。C15 另一端接 `CODEC_3V3`。 |
| 地址选择 | R35（4.7 kΩ，0x31）和 R36（0 Ω，0x30）当前都标为 DNP。实际装配时每板选一项。两板共用 I²C 总线时地址需不同。 |

## 台架接点

J1–J5 为外部供电入口。TP1–TP21 为板上测试点，封装和实际位置待定。编号只对应本图，不代表 Orange Pi 排针序号。

| 位号 | 按位号顺序对应的信号 | 接入位置 |
| --- | --- | --- |
| J1–J5 | `CODEC_3V3`、`CODEC_IO`、`BUF_VP`、`BUF_VN`、`GND` | 各有一个 `PWR_FLAG`，电压和电流由外部电源提供 |
| TP1–TP3 | MCLK、BCLK、FSYNC | 台架按编解码器从模式接入，三路时钟同源。TP1 直连 U1.8，TP2、TP3 在 R40、R41 的主机侧 |
| TP4、TP5 | AUDIO_TX、AUDIO_RX | 方向以主机为准。TP4 经 R42 到 DIN1，TP5 经 R43 读取 DOUT1 |
| TP6–TP9 | RESET_N、SCL、SDA、GND | 外部控制复位和 I²C，逻辑电平须匹配 `CODEC_IO` |
| TP10、TP11 · TP14、TP15 | A 回送 N、P · B 回送 N、P | 在交流耦合电容前注入差分信号 |
| TP12、TP13 · TP16、TP17 | A 发送 P、N · B 发送 P、N | 在 100 Ω 输出电阻后测量，未接回送 |
| TP18–TP21 | A 回送地、A 发送地、B 回送地、B 发送地 | 均接同一个 `GND` 网络 |

**装配和复用注意事项**

- R44（0 Ω）必须实装。U1 的 41 脚与 C9、C10、C11 的负参考端在 `ADC_FILTN` 汇合，经 R44 接地。
- U4B–D 暂时各接成独立电压跟随器，同相端接地。台架采用正负双电源，需确保 0 V 落在输入共模和输出摆幅范围内。改作效果级时先移除相应的接地与反馈连线。
- 上电前还需确定电源与逻辑电平、时序、地址装配和负载条件。电源标记与测试点本身不产生电源或时钟。详见[实施计划第 4、7、8、9、10 节](CS4282P_IMPLEMENTATION_PLAN.md)。

## 验证当前原理图

需要 Python 3.9+、KiCad 10 和标准符号库。无需安装第三方 Python 包。在仓库根目录运行以下命令。

```sh
python3 tools/verify_core.py
python3 tools/verify_core.py --export-dir build
python3 -m unittest discover -s tests -v
```

第一条命令从当前原理图临时导出 XML 网表、ERC 和 SVG。第二条还会将 PDF、网表、ERC、摘要和核对报告写入 `build/`。第三条在临时副本中测试错误接线，并检查仓库内的报告与原图是否对应。仅有 Python 时可用 `python3 -m unittest discover -s tests -p test_review.py -v` 做离线检查，实时 ERC 仍需 KiCad。

macOS 如未设置命令行路径，可以先运行 `export KICAD_CLI="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"`，安装在其他位置时按实际路径调整。

[原始电气规格](output/CS4282P_CORE_CAPTURE_SPEC.json)保留首次绘图记录。核对脚本中的 `bench_spec()` 逐项列出台架方案增加的接线和器件。实时核对独立读取当前原理图。退出码 0 表示通过，1 表示发现差异，2 表示检查未能完成。

## 设计依据

- [系统分工与指定器件](PROJECT_BRIEF.md) · [选型和装配状态](PARTS_STATUS.md)
- [CS4282P 实施计划](CS4282P_IMPLEMENTATION_PLAN.md) · [设计约束](DESIGN_RULES.md) · [厂商资料索引](SOURCES.md)
- [最近一次核对结果](output/CS4282P_CORE_CONNECTIVITY_VERIFICATION.json) · [KiCad XML 网表](output/CS4282P_CORE_CAPTURE.net.xml)

[10 月的历史记录](docs/history/2026-10-07/README.md)保留了首次绘图的检查结果。当前版本以 [12 月的核心图复核](CS4282P_CORE_CAPTURE_STATUS.md)和 [output 文件说明](output/README.md)为准。
