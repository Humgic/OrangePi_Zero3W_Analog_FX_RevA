# Orange Pi Zero 3W Analog FX Rev A — 项目简报

## 目标与本阶段边界

本项目面向 Orange Pi Zero 3W / Allwinner A733 主机平台制作一块可表征、可迭代的模拟音色 PCB。[CS4282P 编解码器核心原理图](output/CS4282P_CORE_REVIEW.pdf)已按[外部台架方案](README.md#台架接点)绘制。测试夹具提供电源、同步时钟、复位及音频和控制接口。效果级、调制控制和板载供电模块仍待设计。当前没有实板测量结果。器件电气细节、封装和供电条件须以当前厂商一手资料为准；没有来源支持的数值保留为 TBD。

## 系统分工

- 制作两块相同的单声道 PCB，分别用于左、右声道。
- 每块 PCB 含两条互相独立的单声道模拟插入通道；它们不是一对立体声通道。
- 通道 A：CS4282P DAC A → SSI2140 连续时间非线性/谐振音色单元 → CS4282P ADC A。该单元提供类似 Haunted Delay Character 的动态和共振行为，不承担常规数字延迟功能。
- 通道 B 计划由数字音频总线经耦合连续时间音色/谐振网络回到 CS4282P ADC B。具体音源接口尚未确定，DAC B 发送端暂时预留。
- 常规 delay、mix、feedback、routing、limiting、Ghost/Space 等数字处理由主机侧承担；Orange Pi Zero 3W / Allwinner A733 上的具体软件核心和接口能力仍待确认。模拟部分提供有意设计的音色、迟滞和动态行为。
- 控制器归属（包括是否使用 A733 E902）及 Orange Pi Zero 3W 板级总线暴露尚未确认；DAC 更新接口、滤波/平滑和调制范围仍 TBD。

## 指定器件

CS4282P、SSI2140、MCP4728、LM13700、OPA1654（核心图已用 3 颗，整板数量待定）、LM27762、TPS7A2033。不可因库存、价格或封装便利而替换。准确订货后缀、每板数量及供电轨尚须核实。

## 已知设计方向

- Orange Pi Zero 3W 可用时钟源及编解码器主从关系仍 TBD；先确认主机同步时钟接口，再评估是否需要独立音频振荡器。
- 控制量包括 SSI2140 频率、共振/Q、状态/偏置和耦合网络 COUPLE；实际电压、电流和量程需由后级电路决定。
- 采用四层板、连续地参考面、便于表征的测试点和可选配置位置。确切层叠与下单参数待制造商规则和测量需求确认。
- 计划由 JLCPCB SMT 组装；装配库存和费用以生成 BOM/报价时的实时目录为准，不触发换料。

## 核心待决项

1. Orange Pi Zero 3W / Allwinner A733 的音频、时钟和控制接口尚未建档；主机网络保持抽象，需先核实板级资料与 A733 pinmux，当前不分配任何 header 针脚。
2. 尚无系统电源预算、所需模拟电源轨和负载电流，因此不能确定 LM27762 输出、TPS7A2033 输入条件或热/压差裕量。
3. CS4282P 的 ADC 驱动和 DAC I/V 已画入核心图。连接效果级前仍需确认负载、幅度、共模范围、SSI2140/LM13700 控制映射和 MCP4728 输出缩放。

详细的官方来源和检索状态见 [SOURCES.md](SOURCES.md)；可复用的厂商约束见 [DESIGN_RULES.md](DESIGN_RULES.md)；所有问题和锁定料件跟踪见 [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) 与 [PARTS_STATUS.md](PARTS_STATUS.md)。
