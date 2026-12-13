# Orange Pi Zero 3W · Analog FX Rev A

为数字效果器设计的模拟插入板。Orange Pi 负责延迟、混合和反馈，外部模拟电路负责音色与共振。左右声道各用一块相同的单声道板，每块板有 A、B 两条独立路径。

[查看 A2 原理图 PDF](output/CS4282P_CORE_REVIEW.pdf) · [KiCad 工程](OrangePi_Zero3W_Analog_FX_RevA.kicad_pro) · [电路核对记录](CS4282P_CORE_CAPTURE_STATUS.md) · [待定接口](OPEN_QUESTIONS.md)

![每块板的两条独立信号路径。实线为已绘制的电路，虚线为待接入的效果级。B 路 DAC 发送端独立预留。](docs/insert-paths.svg)

**CS4282P 核心按外部供电的台架方案绘制，KiCad 10.0.8 复查结果为 [0 个错误、0 个警告、0 个排除项](output/CS4282P_CORE_ERC.json)。** 图中包括两组 ADC 差分驱动、DAC 电流转电压电路、偏置、去耦和控制配置。SSI2140 音色级、B 路耦合网络、稳压器和主机排针尚未接入。封装未分配，PCB 仍为空板，当前版本不能投板。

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

第一条命令从已保存的原理图临时导出 XML、ERC 和 SVG。第二条额外将 PDF、网表、ERC 和核对报告写入 `build/`。第三条运行回归测试。如果 macOS 终端找不到 KiCad，可以先运行 `export KICAD_CLI="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"`，安装在其他位置时按实际路径调整。

验证脚本要求 KiCad 的错误、警告和排除项全部为零，并核对项目原有的四项忽略设置。新增忽略规则、降低检查范围或改动工程配置都会导致核对失败。详见[修复对照与限制](CS4282P_CORE_CAPTURE_STATUS.md)。

| 核对项目 | 当前结果 |
| --- | --- |
| 位号 | 121 个板上位号，含 21 个不进 BOM 的测试点。142 个图内单元含 5 个供电标记。C6、R35、R36 为 DNP |
| 网络 | 74 个命名网络，290 个已连接引脚，9 个明确不连接引脚，均在 U1 |
| 项目符号 | CS4282P 与 OPA1654 共 63 个引脚，逐一核对库文件和图内缓存 |
| 图面 | 131 个网络标签，581 个文字框，423 段横竖导线。未检出文字框相交或导线穿字 |

[原始电气规格](output/CS4282P_CORE_CAPTURE_SPEC.json)保留首次绘图记录。[核对脚本](tools/verify_core.py)中的 `bench_spec()` 逐项列出本次允许的接线和器件变化。每次都重新导出网表和 ERC，归档报告仅供查阅。退出码 0 表示核对通过，1 表示有差异，2 表示检查未能完成。

## 设计依据

- [系统分工与锁定器件](PROJECT_BRIEF.md) · [选型和装配状态](PARTS_STATUS.md)
- [CS4282P 实施计划](CS4282P_IMPLEMENTATION_PLAN.md) · [设计约束](DESIGN_RULES.md) · [厂商资料索引](SOURCES.md)
- [最近一次核对结果](output/CS4282P_CORE_CONNECTIVITY_VERIFICATION.json) · [KiCad XML 网表](output/CS4282P_CORE_CAPTURE.net.xml)

实施计划保留原始文件与校验值，其中指向本地资料目录的路径仅供追溯。跨设备查阅请用上面的仓库链接和厂商资料索引。
