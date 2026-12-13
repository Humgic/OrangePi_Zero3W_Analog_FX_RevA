# 来源索引与获取状态

本表记录 2026-10-07 首轮检索时的资料状态。后续编解码器核对使用的原件及 SHA-256 清单见[历史核对记录](CS4282P_CAPTURE_BLOCKERS.md)和[核心图说明](CS4282P_CORE_CAPTURE_STATUS.md)。本地 `reference/` 目录未纳入版本控制。跨设备查阅时可按来源编号打开下表中的厂商链接。

## 芯片数据手册及官方资料

| ID | 来源 / 版本 | 官方链接 | 计划本地文件 | 状态 |
|---|---|---|---|---|
| S01 | Cirrus Logic CS4282P Datasheet DS1318F1, 2025-08-01 | [PDF](https://statics.cirrus.com/pubs/proDatasheet/CS4282P_DS1318F1.pdf) · [产品/技术资料页](https://master-nq.webp2.cirrus.com/products/cs4282p) | `reference/datasheets/CS4282P_DS1318F1.pdf` | 版本、关键规格已在线核对；PDF 未保存 |
| S02 | Cirrus Logic DC4282P-CODEC User Guide DS1395DB1, 2025-07 | [PDF](https://statics.cirrus.com/pubs/manual/CDB-DC4282P-CODEC_User_Guide.pdf) | `reference/eval_boards/DC4282P-CODEC_User_Guide_DS1395DB1.pdf` | 找到并核对索引；PDF 未保存 |
| S03 | Cirrus Logic DC4282P-CODEC schematic/layout archive, 2025-08 | [ZIP](https://statics.cirrus.com/pubs/software/DC4282P-CODEC_Schematic_Layout.zip) | `reference/eval_boards/DC4282P-CODEC_Schematic_Layout.zip` | 官方索引可见；网页工具不支持 ZIP；未保存或检查原理图 |
| S04 | Cirrus Logic CS430xx Output Buffer/Filter Circuits AN0679R1, 2025-08 | [PDF](https://statics.cirrus.com/pubs/appNote/CS430xx_Output_Buffer_Filter_Circuits.pdf) | `reference/app_notes/AN0679R1_CS430xx_Output_Buffer_Filter_Circuits.pdf` | 已定位；PDF 未保存 |
| S05 | Sound Semiconductor SSI2140 Datasheet Rev 3.1.1, 2023-03 | [PDF](https://www.soundsemiconductor.com/downloads/ssi2140datasheet.pdf) | `reference/datasheets/SSI2140_Rev3.1.1.pdf` | 版本、关键规格已在线核对；PDF 未保存 |
| S06 | Sound Semiconductor EVB2140LP User Guide Rev 1.1, 2022-07 | [PDF](https://www.soundsemiconductor.com/downloads/evb2140lpOLD.pdf) | `reference/eval_boards/EVB2140LP_User_Guide_Rev1.1.pdf` | 官方资料已定位；PDF 未保存 |
| S07 | Microchip MCP4728 Datasheet DS22187E, Rev E, 2010-10 | [PDF](https://ww1.microchip.com/downloads/en/DeviceDoc/22187E.pdf) | `reference/datasheets/MCP4728_DS22187E.pdf` | 版本、关键规格已在线核对；PDF 未保存 |
| S08 | Microchip MCP4728 Evaluation Board User's Guide DS51837A, 2009 | [PDF](https://ww1.microchip.com/downloads/en/DeviceDoc/51837a.pdf) | `reference/eval_boards/MCP4728EV_DS51837A.pdf` | 官方资料已定位；PDF 未保存 |
| S09 | Texas Instruments LM13700 Datasheet SNOSBW2F, Rev F, 2015-11 | [PDF](https://www.ti.com/lit/ds/symlink/lm13700.pdf) | `reference/datasheets/LM13700_SNOSBW2F.pdf` | 版本、关键规格已在线核对；PDF 未保存 |
| S10 | Texas Instruments OPA165x Datasheet SBOS477B, Rev B, 2016-12 | [PDF](https://www.ti.com/lit/ds/symlink/opa1654.pdf) | `reference/datasheets/OPA1654_SBOS477B.pdf` | 版本、关键规格已在线核对；PDF 未保存 |
| S11 | Texas Instruments LM27762 Datasheet SNVSAF7C, Rev C, revised 2025-10 | [PDF](https://www.ti.com/lit/ds/symlink/lm27762.pdf) | `reference/datasheets/LM27762_SNVSAF7C.pdf` | 版本、关键规格已在线核对；PDF 未保存 |
| S12 | Texas Instruments LM27762EVM User Guide SNVU534, 2016-08 | [PDF](https://www.ti.com/lit/ug/snvu534/snvu534.pdf) | `reference/eval_boards/LM27762EVM_SNVU534.pdf` | 官方资料已定位；PDF 未保存 |
| S13 | Texas Instruments TPS7A20 Datasheet SBVS338H, Rev H, revised 2024-07 | [PDF](https://www.ti.com/lit/ds/symlink/tps7a20.pdf) | `reference/datasheets/TPS7A20_SBVS338H.pdf` | 家族数据手册和关键规格已在线核对；PDF 未保存 |

## 历史 Radxa 主机资料与 Allwinner A733 SoC 资料

S14–S17 记录的是前一候选 Radxa Cubie A7S，仅保留作历史来源，不适用于当前 Orange Pi Zero 3W 的板级接口或针脚映射。S18–S19 的 A733 内容仍可作为 SoC 级参考，但不代替 Orange Pi Zero 3W 板级证据；当前主机 header 映射未分配。

| ID | 来源 | 官方链接 | 计划本地文件 | 状态 |
|---|---|---|---|---|
| S14 | Radxa Cubie A7S 官方文档入口及产品介绍 | [文档入口](https://docs.radxa.com/en/cubie/a7s) | `reference/platform/` | 页面称平台支持 I2S；产品介绍可确认 A733、E902 和板载接口概况 |
| S15 | Radxa Cubie A7S Hardware Interfaces | [逐针接口表](https://docs.radxa.com/en/cubie/a7s/hardware-interfaces) | `reference/platform/` | 逐针表已查阅；表中未列 I2S 引脚，与概述不一致 |
| S16 | Radxa Cubie A7S schematic V1.10 | [PDF](https://dl.radxa.com/cubie/a7s/hw/radxa_cubie_a7s_schematic_v1.10.pdf) | `reference/platform/radxa_cubie_a7s_schematic_v1.10.pdf` | 官方下载页列出；本轮打开请求超时，未取到原件或核对引脚 |
| S17 | Radxa A7S 官方下载页 / 产品简表 | [下载页](https://docs.radxa.com/en/cubie/a7s/download) | `reference/platform/` | 页面指向产品简表和 A733 技术资料 |
| S18 | Allwinner A733 官方产品页 | [A733](https://www.allwinnertech.com/index.php?c=product&a=index&id=119) | `reference/platform/` | 产品页列出 A733 SoC 接口族信息；不足以确认 Orange Pi Zero 3W 板级 header 引脚复用 |
| S19 | Allwinner Tina 5.0 AIoT A733 硬件文档库 | [A733 manuals](https://gitlab.com/tina5.0_aiot/product/docs/-/tree/product-aiot-stable/A733/Hardware%E7%A1%AC%E4%BB%B6%E7%B1%BB%E6%96%87%E6%A1%A3/%E8%8A%AF%E7%89%87%E6%89%8B%E5%86%8C) | `reference/platform/` | 官方文档索引含 A733 Datasheet V0.92、User Manual V0.92、PINOUT V0.91；本轮未取回原件 |

## 制板与 SMT 组装

| ID | 来源 | 官方链接 | 本地记录 | 状态 |
|---|---|---|---|---|
| S20 | JLCPCB PCB Manufacturing & Assembly Capabilities | [能力页面](https://jlcpcb.com/capabilities/Capabilities) | 本地 `JLCPCB_RULES_SNAPSHOT.md` | 2026-10-07 查询；页面规则和价格可能变化 |
| S21 | JLCPCB PCB Assembly FAQs | [FAQ](https://jlcpcb.com/help/article/pcb-assembly-faqs) | 本地 `JLCPCB_RULES_SNAPSHOT.md` | 2026-10-07 查询；Extended 费用等以订单页为准 |
| S22 | JLCPCB Parts Library | [目录](https://jlcpcb.com/parts) | 本地 `JLCPCB_RULES_SNAPSHOT.md` | 实时目录动态变化，库存未作最终报价确认 |
| S23 | JLCPCB CS4282P-DNR catalog listing | [零件条目](https://jlcpcb.com/partdetail/CirrusLogic-CS4282PDNR/C44940185) | 本地 `JLCPCB_RULES_SNAPSHOT.md` | 搜索结果显示 Extended；封装字段/库存未确认 |
| S24 | JLCPCB SSI2140 catalog listing | [零件条目](https://jlcpcb.com/partdetail/SoundSemiconductor-SSI2140/C9900160731) | 本地 `JLCPCB_RULES_SNAPSHOT.md` | 搜索结果显示 SSOP-20、Extended；库存未确认 |
| S25 | JLCPCB MCP4728-E/UN catalog listing | [零件条目](https://jlcpcb.com/partdetail/C108207) | 本地 `JLCPCB_RULES_SNAPSHOT.md` | 搜索结果显示 MSOP-10、Extended；库存快照变化，待订单页核实 |

## 台架接线复核（2026-12-13）

| ID | 来源 | 用途 |
|---|---|---|
| S26 | TI [How to Properly Configure Unused Operational Amplifiers](https://www.ti.com/lit/ab/sboa204a/sboa204a.pdf)，SBOA204A，第 2 页 · [OPA1654 产品页](https://www.ti.com/product/OPA1654) | U4B–D 在双电源下的空闲接法。输入、输出范围仍按 S10 第 6.6 节核对 |
| S27 | KiCad 10 [Schematic Editor](https://docs.kicad.org/10.0/en/eeschema/eeschema.html) | `PWR_FLAG` 标明电源由外部接点引入 |

U1 的 41 脚接地和测试夹具的时钟关系分别见 S01 图 2-2 与第 4.4.2 节。R44 采用[实施计划第 4 节](CS4282P_IMPLEMENTATION_PLAN.md)记录的评估板 R274 实装 0 Ω 方案。

## 背景书目

| ID | 书目 / 官方出版信息 |
|---|---|
| B01 | Douglas Self, *Small Signal Audio Design*, 4th ed. — [作者书页](https://www.douglas-self.com/ampins/books/ssad3.htm) · [Routledge](https://www.routledge.com/Small-Signal-Audio-Design/Self/p/book/9781032366258) |
| B02 | Henry W. Ott, *Electromagnetic Compatibility Engineering* — [Wiley](https://onlinelibrary.wiley.com/doi/book/10.1002/9780470508510) |
| B03 | Horowitz & Hill, *The Art of Electronics*, 3rd ed. — [作者/出版社信息](https://artofelectronics.net/) · [Cambridge](https://www.cambridge.org/highereducation/books/the-art-of-electronics/) |
| B04 | Howard Johnson & Martin Graham, *High-Speed Digital Design* — [Pearson](https://www.pearson.com/en-us/subject-catalog/p/Johnson-High-Speed-Digital-Design-A-Handbook-of-Black-Magic/P200000009388/undefined) · [作者专题页](https://highspeeddigitaldesign.com/books/bookHSDD.html) |

本目录只记录合法出版信息，不包含书籍全文。来源事实的适用范围和页码见 [DESIGN_RULES.md](DESIGN_RULES.md)；目录未确认的器件不代表市场上不存在。
