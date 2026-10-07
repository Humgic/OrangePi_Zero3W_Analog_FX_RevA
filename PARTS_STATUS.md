# 锁定料件状态

本表记录用户给出的器件锁定和本轮官方资料/装配目录检索状态。**锁定器件不替换**；目录未确认不是器件不存在的证据，目录有条目也不代表当前有货。查询日期 2026-10-07。当前主机为 Orange Pi Zero 3W / Allwinner A733；主机针脚映射仍 TBD。

| 器件 | 项目角色/状态 | 数据手册 | 每板数量 | 封装/订货信息 | JLCPCB 目录快照 |
|---|---|---|---|---|---|
| Cirrus Logic CS4282P | 锁定；双 ADC/DAC codec | S01, DS1318F1 | 1 颗假设须确认；当前数量 TBD | 搜索条目为 CS4282P-DNR；封装字段未核实 | 找到 Extended 条目；未确认当前库存、封装字段或装配报价（S23） |
| Sound Semiconductor SSI2140 | 锁定；连续时间谐振/音色单元 | S05, Rev 3.1.1 | 1 颗/板的通道 A 规划需确认；B 通道是否复用/另设仍 TBD | 目录标 SSOP-20；完整 MPN/封装温度等级待核对 | 找到 Extended SSOP-20 条目；库存未确认（S24） |
| Microchip MCP4728 | 锁定；四通道控制 DAC | S07, DS22187E Rev E | TBD | 检索到 MCP4728-E/UN，MSOP-10；采购后缀待 BOM 核实 | 找到 Extended 条目；库存检索快照不稳定（S25） |
| Texas Instruments LM13700 | 锁定；OTA / 可控跨导单元 | S09, SNOSBW2F Rev F | TBD | 具体 N/D 封装和订货后缀 TBD | 本轮公开检索未确认条目；不等于无货 |
| Texas Instruments OPA1654 | 锁定；四路运放 | S10, SBOS477B Rev B | 约 2–3 颗/板（用户估计），精确数量 TBD | SOIC-14/TSSOP-14 家族封装信息；项目准确封装/MPN TBD | 本轮公开检索未确认条目；不等于无货 |
| Texas Instruments LM27762 | 锁定；双极性电源器件 | S11, SNVSAF7C Rev C | TBD | 封装/订货后缀、输出轨 TBD | 本轮公开检索未确认条目；不等于无货 |
| Texas Instruments TPS7A2033 | 锁定；3.3 V LDO | S13, SBVS338H Rev H 家族手册 | TBD | 精确 3.3 V 订货后缀、封装 TBD | 本轮公开检索未确认条目；不等于无货 |

## 采购与装配检查

- 精确 MPN 与 KiCad 封装对应关系仍待工程阶段处理；本文件不访问或修改 KiCad 工程。
- 下单前按同一个 BOM 快照检查品牌/MPN、封装、温度等级、基本/扩展料分类、库存数量、装配限制及费用。
- 目录状态变化时维持器件锁定，由项目负责人决定采购路径；本轮没有进行替代选型。
- 整板两块（L/R）是项目目标；“每板”数量乘二只适用于后续汇总 BOM，不能在本表 TBD 项上预估采购量。

来源和检索限制见 [SOURCES.md](SOURCES.md) 及 [reference/fab_rules/JLCPCB_RULES_SNAPSHOT.md](reference/fab_rules/JLCPCB_RULES_SNAPSHOT.md)。
