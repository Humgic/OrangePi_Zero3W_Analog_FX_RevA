# CS4282P core schematic review

The original capture dates to 2026-10-07. The 2026-12-13 drawing review preserves that circuit on one A2 sheet. [Open the PDF](output/CS4282P_CORE_REVIEW.pdf) or [run the checks](README.md#验证当前原理图). The sheet still has **21 ERC errors and 9 warnings**. Board layout and assembly remain pending.

## A2 drawing review

- Both return stages now connect directly to U1C and both I/V stages to U1D. Each polarity has a visible feedback path. The drawing uses 114 labels, down from 253.
- The OPA1654 units show the inverting and noninverting inputs on a triangle. The CS4282P units separate supply, bus and analog pin groups. Pin numbers, names, types, unit assignments and component UUIDs are unchanged.
- KiCad 10.0.8 exported the saved sheet before and after the redraw. All 70 scoped net names, their 253 connected endpoints and the 18 unused pins agree. The three DNP positions remain C6, R35 and R36.
- The SVG check found zero text-to-text and text-to-wire collisions across 526 distinct text boxes and 373 orthogonal wires. It measures native stroke-font outlines with a 0.19 mm margin, excludes the drawing frame and does not test every symbol outline. The PDF was also reviewed visually.

## Captured scope

Captured the implementation plan’s sections 3–9 through KiCad MCP: codec power/reference decoupling, independent ADC_BIAS_EXT, both complete differential ADC driver/filter networks, both DAC I/V/filter networks, software-mode configuration/reset/I2C, and named abstract clock/audio/host ports. There are **94 physical components**, **110 placed symbol units**, **43 resistors**, **47 capacitors**, and **70 connected named nets**.

The PCB, project settings and implementation plan retain their original hashes. Footprint fields are empty throughout the schematic and both project-local custom libraries. Host header assignments, both analog effect stages, MCP4728, LM27762 and TPS7A2033 remain outside this capture. Sections 10–11 measurement/loopback/isolation implementation remains deferred. Analog filter/buffer output resistors specified in the core circuitry are retained.

## Allocation and population

| Reference / units | Captured role |
|---|---|
| U1, units A–E | CS4282P: power/references, control/ASP, ADC pins, DAC pins, NC pins |
| U2A / U2B / U2C / U2D | ADC A P / A N / B P / B N drivers |
| U3A / U3B / U3C / U3D | DAC A IV_P / IV_N / B IV_P / IV_N |
| U4A | Independent ADC bias follower; feedback before the 100-ohm resistor |
| U4B–D | RESERVED/TBD for later Lane A/B integration; all nine amplifier pins remain unconnected |
| U2E / U3E / U4E | Shared package supply pins on abstract BUF_VP / BUF_VN |
| C6 | Optional CODEC_IO 1u capacitor, native DNP; 100n baseline fitted |
| R35 / R36 | CONFIG5 4.7k/0x31 and 0-ohm/0x30 options; both native DNP pending selection. Fit exactly one before operation |

OPA1654 is the electrical device. OPA1654AIDR is recorded as the intended MPN, with no footprint inferred. DAC_B_SEND_P/N remain reserved conditioned interfaces.

## Custom-symbol provenance

- [CS4282P local symbol](symbols/CS4282P.kicad_sym) and [one-to-one pin mapping](symbols/CS4282P_pin_mapping.json): production pins 1–48 plus manufacturer identifier PAD. PAD-to-footprint-pad mapping remains deferred.
- [OPA1654 local symbol](symbols/OPA1654.kicad_sym) and [one-to-one pin mapping](symbols/OPA1654_pin_mapping.json): 14 pins across four amplifier units and a power unit. The schematic shows polarity marks. The full pin names remain in the library and schematic cache.

S10 SBOS477B p.4’s package diagram identifies pin 10 as +IN C. Its pin-functions table mistakenly labels that row +IN D while describing channel C; pin 12 is +IN D. Capture follows the package diagram and retains this source discrepancy in provenance. No amplifier units were swapped.

## Connectivity and source checks

`sch_get_symbols` reports 110 symbol units. Both the MCP connectivity graph and native KiCad XML netlist match all 70 planned nets and 253 connected pin endpoints exactly. The native audit also verifies all 18 unused pins, all 63 custom-library pin names/functions/types/unit mappings in both library files and embedded schematic cache, all 20 custom-symbol unit instances, every component value/library identity, empty footprints, nine no-connect markers and the three DNP references.

Critical checks pass: LDO_D_FILT pin 6 directly shares CORE_1V2 with VDD_D pin 7; DAC_FILTP’s capacitor returns to CODEC_3V3/VDD_A2; ADC_FILTN pin 41 directly shares GND; ADC_BIAS_EXT stays independent of both raw VMID references; the ADC 300-ohm feedback senses after 10 ohms while 680p feedback senses before it; both ADC 15n differential capacitors and final 1-ohm legs are present; DAC feedback is 300 ohms in parallel with 2.4n, and 100p connects only across each raw DAC pair.

The narrowed capture leaves MCLK directly on HOST_MCLK as an abstract source interface. Source-selection/isolation, the alternative ground strap and test access are deferred. Four documented ASP series positions carry the 33-ohm starting value. Upstream supply measurement and ADC_FILTN characterization links are deferred.

The earlier primary-source review and 14-file SHA-256 manifest check remain recorded in [CS4282P_CAPTURE_BLOCKERS.md](CS4282P_CAPTURE_BLOCKERS.md). No new electrical values, rail voltages, footprints or effect-interface conversion were selected. Effective-capacitance requirements and source citations are retained in component properties; exact capacitor MPN/derating verification remains a later implementation check.

## ERC baseline — 21 errors, 9 warnings

KiCad 10.0.8 with `--severity-all` reproduces the original 10.0.6 findings by severity, rule and affected object UUID. No ERC exclusions, power flags or severity changes were added.

| Severity | ERC type | Count |
|---|---|---:|
| Error | pin_not_driven | 7 |
| Error | power_pin_not_driven | 5 |
| Error | pin_not_connected | 9 |
| Warning | isolated_pin_label | 9 |

The undriven MCLK and abstract-rail errors remain for later source integration. The nine unconnected pins and six undriven inputs of U4B–D remain explicitly reserved under the user’s instructions. Isolated-label warnings correspond to four return ports and five abstract host clock/data ports.

The table groups all findings by affected pin or interface.

| ID | Severity | Type | Reported item |
|---|---|---|---|
| E1 | error | pin_not_driven | Symbol U1 Pin 8 [MCLK, Input, Line] |
| E2 | error | power_pin_not_driven | Symbol U1 Pin 2 [VDD_A1, Power input, Line] |
| E3 | error | power_pin_not_driven | Symbol U1 Pin 11 [VDD_IO, Power input, Line] |
| E4 | error | power_pin_not_driven | Symbol U1 Pin 3 [GND_A, Power input, Line] |
| E5 | error | power_pin_not_driven | Symbol U2 Pin 4 [V+, Power input, Line] |
| E6 | error | power_pin_not_driven | Symbol U2 Pin 11 [V–, Power input, Line] |
| E7 | error | pin_not_connected | Symbol U4 Pin 5 [+IN_B, Input, Line] |
| E8 | error | pin_not_driven | Symbol U4 Pin 5 [+IN_B, Input, Line] |
| E9 | error | pin_not_connected | Symbol U4 Pin 6 [–IN_B, Input, Line] |
| E10 | error | pin_not_driven | Symbol U4 Pin 6 [–IN_B, Input, Line] |
| E11 | error | pin_not_connected | Symbol U4 Pin 7 [OUT_B, Output, Line] |
| E12 | error | pin_not_connected | Symbol U4 Pin 10 [+IN_C, Input, Line] |
| E13 | error | pin_not_driven | Symbol U4 Pin 10 [+IN_C, Input, Line] |
| E14 | error | pin_not_connected | Symbol U4 Pin 9 [–IN_C, Input, Line] |
| E15 | error | pin_not_driven | Symbol U4 Pin 9 [–IN_C, Input, Line] |
| E16 | error | pin_not_connected | Symbol U4 Pin 8 [OUT_C, Output, Line] |
| E17 | error | pin_not_connected | Symbol U4 Pin 12 [+IN_D, Input, Line] |
| E18 | error | pin_not_driven | Symbol U4 Pin 12 [+IN_D, Input, Line] |
| E19 | error | pin_not_connected | Symbol U4 Pin 13 [–IN_D, Input, Line] |
| E20 | error | pin_not_driven | Symbol U4 Pin 13 [–IN_D, Input, Line] |
| E21 | error | pin_not_connected | Symbol U4 Pin 14 [OUT_D, Output, Line] |
| W1 | warning | isolated_pin_label | Global Label 'FX_A_RETURN_N' |
| W2 | warning | isolated_pin_label | Global Label 'FX_A_RETURN_P' |
| W3 | warning | isolated_pin_label | Global Label 'HOST_MCLK' |
| W4 | warning | isolated_pin_label | Global Label 'HOST_BCLK' |
| W5 | warning | isolated_pin_label | Global Label 'HOST_FSYNC' |
| W6 | warning | isolated_pin_label | Global Label 'HOST_AUDIO_TX' |
| W7 | warning | isolated_pin_label | Global Label 'HOST_AUDIO_RX' |
| W8 | warning | isolated_pin_label | Global Label 'FX_B_RETURN_N' |
| W9 | warning | isolated_pin_label | Global Label 'FX_B_RETURN_P' |

The existing project settings disable these four ERC checks; they were left unchanged and are disclosed here. The counts above cover enabled checks at all reported severities:

- `single_global_label`: Global label only appears once in the schematic.
- `four_way_junction`: Four connection points are joined together.
- `simulation_model_issue`: SPICE model issue.
- `footprint_filter`: Assigned footprint doesn't match footprint filters.

## Remaining review holds and tool limitations

- Select CODEC_IO and the BUF_VP/BUF_VN voltages/sources; verify headroom and power budget. These remain named abstract rails.
- Resolve host synchronous-clock source, host IO compatibility and actual effect return/send levels/formats. All host-facing clock, data and control connections remain named abstract nets; Orange Pi Zero 3W header pins are unassigned.
- Select exactly one CONFIG5 address population and validate I2C pull-ups against total bus loading.
- Integrate or define termination for U4B–D in the later Lane A/B pass.
- Footprints, capacitor MPN/effective values, package/paddle verification, measurements, loopback and PCB work remain deferred.

No unresolved electrical ambiguity was introduced to complete this schematic-core pass. ERC remains non-clean because the deferred interfaces and reserved units are intentionally incomplete.

## Reproducing the review

Run `python3 tools/verify_core.py --export-dir build` from the repository root. Compare the new review files with the tracked baseline before accepting intentional circuit changes. For multi-unit components the XML can show a single unit’s Role or Source as the package field. The verifier reads those properties from every placed unit in the schematic.

## Review artifacts

- [Native schematic](OrangePi_Zero3W_Analog_FX_RevA.kicad_sch)
- [PDF review](output/CS4282P_CORE_REVIEW.pdf)
- [All ERC findings](output/CS4282P_CORE_ERC.json)
- [Connectivity / value / pin-mapping audit](output/CS4282P_CORE_CONNECTIVITY_VERIFICATION.json)
- [Capture specification](output/CS4282P_CORE_CAPTURE_SPEC.json) — electrical reference. Placement coordinates belong to the first capture.

## Historical MCP reports from the A0 sheet

These are records of the 2026-10-07 capture. The original visual review flagged 14 warnings. The A2 review above uses a separate native SVG check. The original MCP review has not been rerun.

- [Original MCP symbol inventory](output/CS4282P_CORE_MCP_SYMBOLS.txt)
- [Original MCP connectivity graph](output/CS4282P_CORE_MCP_CONNECTIVITY.txt)
- [Visual QA findings](output/CS4282P_CORE_VISUAL_QA.json)
- [MCP validation loop](output/CS4282P_CORE_PROJECT_VALIDATION.json)

## Protected files

| File | SHA-256 |
|---|---|
| OrangePi_Zero3W_Analog_FX_RevA.kicad_pcb | 9732c37867cd081621490a6345db7caeb4599f087175afcdd57d0df064127de4 |
| CS4282P_IMPLEMENTATION_PLAN.md | cf5aaaf36ebdaed94e3a257e69ea2840f4e663c362129ddf98b8d1ac7ca219b6 |
| OrangePi_Zero3W_Analog_FX_RevA.kicad_pro | 8aed086327c0edf3c7a455603357d9a6b048822cae255d5ad4fdf7543696708e |
