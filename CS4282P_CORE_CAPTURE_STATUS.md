# Analog FX Rev A · CS4282P interface

[English brief and full drawing](docs/CS4282P_Review_EN.pdf) · [简体中文](README.md) · [KiCad schematic](OrangePi_Zero3W_Analog_FX_RevA.kicad_sch) · [Native ERC](output/CS4282P_CORE_ERC.json) · [Electrical audit](output/CS4282P_CORE_CONNECTIVITY_VERIFICATION.json)

The board is intended to give an Orange Pi Zero 3W effects processor two independent analog inserts per mono channel. The CS4282P and three OPA1654s implement the DAC current-to-voltage stages, differential ADC drivers and a separate ADC bias buffer. The [signal diagram](docs/insert-paths.svg) marks the planned analog effects in dashed lines.

**Schematic stage.** The bench configuration assumes external supplies, synchronous clocks and a test fixture. Host wiring, effects, regulators, footprints and PCB layout are pending. There are no hardware measurements yet.

## Two checks beyond ERC

**Polarity.** A [regression test](tests/test_core.py) exchanges only TP10 and TP11 in a temporary sheet. The connections are still electrically legal. KiCad reports zero violations, but a pin-by-pin comparison flags exactly two differences. The negative return expects TP10.1 and sees TP11.1. The positive return shows the reverse. The version under review has both contacts in their intended positions.

**Frequency units.** The prose on [page 48 of DS1318F1](https://statics.cirrus.com/pubs/proDatasheet/CS4282P_DS1318F1.pdf#page=48) gives 220 Hz. Table 5-3 gives 221 kHz. The verifier checks that both feedback components span the inverting input and output of each amplifier before computing `1 / (2πRC)` from the XML values.

| Amplifier | Resistor | Capacitor | Nominal feedback pole |
|---|---|---|---|
| U3A | R21 · 300 Ω | C32 · 2.4 nF | 221.05 kHz |
| U3B | R23 · 300 Ω | C33 · 2.4 nF | 221.05 kHz |
| U3C | R25 · 300 Ω | C36 · 2.4 nF | 221.05 kHz |
| U3D | R27 · 300 Ω | C37 · 2.4 nF | 221.05 kHz |

The table agrees with the ideal parallel RC calculation. The complete response also depends on the active device, load and output network.

## Resolution of the 30 earlier findings

**KiCad 10.0.8 on 2026-12-13 reported 0 errors, 0 warnings and 0 exclusions.** The [preliminary ERC report](docs/history/2026-10-07/CS4282P_CORE_PRELIMINARY_ERC.json) covers the same core before the bench contacts and idle terminations were drawn.

| Original finding | Count | Change on the sheet |
|---|---:|---|
| `pin_not_connected` on U4B–D | 9 errors | Each output feeds its own inverting input. The three noninverting inputs connect to GND. |
| `pin_not_driven` on U4B–D | 6 errors | The three unloaded followers now have a defined reference and closed feedback paths. |
| `power_pin_not_driven` | 5 errors | J1–J5 each have a `PWR_FLAG` on the supply entry. They cover CODEC_3V3, CODEC_IO, BUF_VP, BUF_VN and GND. |
| `pin_not_driven` on U1.8 | 1 error | TP1 is the external MCLK input. The fixture must actively drive it. |
| `isolated_pin_label` on host nets | 5 warnings | TP1–TP5 provide MCLK, BCLK, FSYNC, host audio TX and host audio RX. |
| `isolated_pin_label` on returns | 4 warnings | TP10/11 and TP14/15 land on the A and B differential inputs ahead of the coupling capacitors. |

All five supply flags describe power entering through passive contacts. TP1 is also passive. ERC cannot verify the presence or timing of an external source. The project settings file is unchanged, including its four existing ignored rules (`single_global_label`, `four_way_junction`, `simulation_model_issue` and `footprint_filter`). Only U1 pins 13, 24–27, 30, 31, 35 and 36 carry no-connect markers.

## Electrical decisions and limits

- **ADC reference.** U1.41 retains the output type from the [CS4282P pin map](symbols/CS4282P_pin_mapping.json). The new external ground flag makes a direct output-to-power-output connection conflict in ERC. The [implementation plan](CS4282P_IMPLEMENTATION_PLAN.md) §4 permits a fitted 0 Ω link, following S01 Fig. 2-2 and the S03-S R274 example. **Fit R44 for operation.** C9, C10 and C11 all return to U1.41 on the codec side of R44. C9 pin 1 faces ADC_FILTP. Keep this loop short at layout.
- **Unused amplifiers.** B uses pins 6–7, C uses 9–8 and D uses 13–14 as independent feedback pairs. Pins 5, 10 and 12 connect to GND. This assumes split supplies with 0 V inside the OPA1654 input common-mode and output swing ranges. Recheck if the rails change. Remove both the local feedback and the ground connection before assigning a section to an effect. See [S10 and S26](SOURCES.md).
- **Host interface.** The bench setup uses the MCLK-reference, codec-secondary option in plan §9. The fixture provides synchronous MCLK, BCLK and FSYNC from one source. TP2–TP5 are on the host side of R40–R43 (33 Ω). TP6–TP9 carry reset, I²C and ground. Match CODEC_IO, check bus loading and validate sequencing before use. Source selection, BCLK-only strapping and the Orange Pi header remain open. Do not tie two codec DOUT pins together in ordinary I²S mode.
- **Analog interface.** TP12/13 and TP16/17 are after the 100 Ω output resistors. TP18–TP21 provide ground near the four pairs on the drawing. Plan pad placement on the signal routes, with short returns. DAC B remains available for measurement. Neither lane has a loopback or a connected effect stage.
- **Population.** C6 is optional. R35 (4.7 kΩ, 0x31) and R36 (0 Ω, 0x30) are mutually exclusive. The shared schematic marks all three DNP. Fit exactly one address option per board and use distinct addresses on a shared bus. J1–J5 are in the BOM. TP1–TP21 are on-board pads excluded from the BOM and placement list.

## Circuit review

The [XML netlist](output/CS4282P_CORE_CAPTURE.net.xml) has 121 board references including 21 test points, 74 named nets, 290 connected pins and 9 no-connect pins. The schematic has 142 symbol units including five power flags. The original 110 units retain their identifiers. Resolving the fitted link to ground and comparing only the original 253 connected pins reproduces the original 70 nets and pin types.

| Unit | Checked path |
|---|---|
| U1A–E | Pins 6 and 7 share CORE_1V2. C15 returns to VDD_A2. The pin 41 return runs through R44. |
| U2A–D | ADC A and B drivers. The 300 Ω feedback senses after 10 Ω, the 680 pF path before it. Both 15 nF differential capacitors and the final 1 Ω legs remain on each lane. |
| U3A–D | DAC A and B I/V stages. Feedback is 300 Ω in parallel with 2.4 nF. Each 100 pF capacitor bridges a raw DAC pair. |
| U4A | The independent ADC bias buffer senses before R4. ADC_BIAS_EXT remains separate from both raw VMID references. |
| U2E, U3E, U4E | Shared rails supplied through J3 and J4. Final voltages, regulator headroom and current budget remain open. |

The verifier checks 63 pins across the [CS4282P](symbols/CS4282P.kicad_sym) and [OPA1654](symbols/OPA1654.kicad_sym) libraries and the sheet cache. U1 uses pins 1–48 plus PAD. Paddle mapping awaits package review. The [OPA1654 mapping](symbols/OPA1654_pin_mapping.json) follows the S10 package diagram on p. 4 for pin 10 (+IN C). The pin-functions table labels it +IN D but describes channel C. Pin 12 is +IN D. OPA1654AIDR remains the intended MPN.

The original source review and 14-file manifest check are recorded in [the initial design review](docs/history/2026-10-07/CS4282P_CAPTURE_BLOCKERS.md). Remaining work includes the host mapping, power budget, exact capacitors and derating, control and effect stages, internal measurement points, signal ranges and board-level testing.

## Reproducing the review

Install KiCad 10 with its standard symbols and Python 3.9 or later. Put `kicad-cli` on PATH or set `KICAD_CLI` to its executable. No external Python packages are needed. Run the following from the repository root.

```sh
python3 tools/verify_core.py --export-dir build
python3 -m unittest discover -s tests -v
```

All 18 tests ran on the review system. With Python alone, `python3 -m unittest discover -s tests -p test_review.py -v` checks the saved artifacts, local links, library table, pin maps and feedback calculations. Only a native run can verify a newly edited sheet. The [verifier](tools/verify_core.py) applies the explicit changes in `bench_spec()` to the [original capture specification](output/CS4282P_CORE_CAPTURE_SPEC.json). Coordinates in that file document the initial placement. The verifier reads each placed unit’s fields directly because the XML can show a single unit’s role for an entire package.

The live netlist must match the expected pins on every scoped net, including the isolated U4 feedback pairs, the R44 return and each test contact. The live ERC must include all severities and contain zero findings. Saved XML and ERC files never define the pass condition.

The SVG check measured 581 distinct stroke-text boxes and 423 orthogonal wire segments and found zero text-to-text or text-to-wire overlaps. It uses a 0.19 mm margin and excludes the drawing frame. It does not check every symbol outline. The PDF was also inspected visually.

## Historical reports and baseline

The [October archive](docs/history/2026-10-07/README.md) contains the initial source checks, MCP capture logs and preliminary ERC. The first A0 review reported 14 drawing warnings. The current A2 review uses a separate SVG check.

The December documentation pass replaced local links, added headings and updated the scope notes in the plan. The technical text of sections 3–11 is unchanged. The [earlier plan](https://github.com/Humgic/OrangePi_Zero3W_Analog_FX_RevA/blob/471b60a53e4de0d9433ff7939551668182b3391b/CS4282P_IMPLEMENTATION_PLAN.md) had SHA-256 `cf5aaaf36ebdaed94e3a257e69ea2840f4e663c362129ddf98b8d1ac7ca219b6`. The verifier pins the revised document below. The KiCad project settings, schematic, symbol libraries and empty PCB remain unchanged in this review.

## Protected files

| File | SHA-256 |
|---|---|
| OrangePi_Zero3W_Analog_FX_RevA.kicad_pcb | 9732c37867cd081621490a6345db7caeb4599f087175afcdd57d0df064127de4 |
| CS4282P_IMPLEMENTATION_PLAN.md | e0134f8d5273d8cd1cff6a934763893ef013e8f0f1553c232ffa8f912d58104f |
| OrangePi_Zero3W_Analog_FX_RevA.kicad_pro | 8aed086327c0edf3c7a455603357d9a6b048822cae255d5ad4fdf7543696708e |
