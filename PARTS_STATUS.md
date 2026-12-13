# 锁定料件状态

本表区分核心图中的器件数量、拟用料号和 2026-10-07 的装配目录快照。器件暂按指定型号保留。库存、封装和报价在确定装配方案时重新核实。

| 器件 | 项目角色/状态 | 数据手册 | 每板数量 | 封装/订货信息 | JLCPCB 目录快照 |
|---|---|---|---|---|---|
| Cirrus Logic CS4282P | 锁定；双 ADC/DAC codec | S01, DS1318F1 | 核心图 U1 共 1 颗 | 搜索条目为 CS4282P-DNR；封装字段未核实 | 找到 Extended 条目；未确认当前库存、封装字段或装配报价（S23） |
| Sound Semiconductor SSI2140 | 锁定；连续时间谐振/音色单元 | S05, Rev 3.1.1 | 1 颗/板的通道 A 规划需确认；B 通道是否复用/另设仍 TBD | 目录标 SSOP-20；完整 MPN/封装温度等级待核对 | 找到 Extended SSOP-20 条目；库存未确认（S24） |
| Microchip MCP4728 | 锁定；四通道控制 DAC | S07, DS22187E Rev E | TBD | 检索到 MCP4728-E/UN，MSOP-10；采购后缀待 BOM 核实 | 找到 Extended 条目；库存检索快照不稳定（S25） |
| Texas Instruments LM13700 | 锁定；OTA / 可控跨导单元 | S09, SNOSBW2F Rev F | TBD | 具体 N/D 封装和订货后缀 TBD | 目录条目待确认 |
| Texas Instruments OPA1654 | 锁定；四路运放 | S10, SBOS477B Rev B | 核心图 U2–U4 共 3 颗，整板数量待定 | 意向料号 OPA1654AIDR，封装与采购待确认 | 目录条目待确认 |
| Texas Instruments LM27762 | 锁定；双极性电源器件 | S11, SNVSAF7C Rev C | TBD | 封装/订货后缀、输出轨 TBD | 目录条目待确认 |
| Texas Instruments TPS7A2033 | 锁定；3.3 V LDO | S13, SBVS338H Rev H 家族手册 | TBD | 精确 3.3 V 订货后缀、封装 TBD | 目录条目待确认 |

## 采购与装配检查

- 核心图的 C6、R35 和 R36 标为 DNP。R35 与 R36 是互斥地址选项，实际装配前须选一项。准确 MPN 与 KiCad 封装对应关系仍待确认。
- R44 为 `ADC_FILTN` 到 GND 的 0 Ω 实装跳线，不能留空。J1–J5 是外部电源接点，具体形式待定。TP1–TP21 预留在板上，已从 BOM 和贴片坐标文件中排除。
- 下单前按同一个 BOM 快照检查品牌/MPN、封装、温度等级、基本/扩展料分类、库存数量、装配限制及费用。
- 目录状态变化时维持器件锁定，由项目负责人决定采购路径。
- 整板两块（L/R）是项目目标；“每板”数量乘二只适用于后续汇总 BOM，不能在本表 TBD 项上预估采购量。

目录出处与检索限制见[来源索引 S20–S25](SOURCES.md)。
