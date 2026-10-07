# CS4282P codec capture: stopped before implementation

Review date: 2026-10-07, Asia/Shanghai.

> Historical stop report for an earlier capture attempt. It is superseded by [CS4282P_CORE_CAPTURE_STATUS.md](CS4282P_CORE_CAPTURE_STATUS.md), which records the later completed codec-core capture. Its former A7S host references are historical and do not describe the current Orange Pi Zero 3W / Allwinner A733 host; host header mapping remains TBD.

Capture stopped under the user's instruction to report ambiguous or unsupported required symbols, footprints, values, or connections. No codec circuitry was placed. The existing schematic has no placed symbols. The `.kicad_sch`, `.kicad_pro`, and `.kicad_pcb` files were not edited.

The requested scope was the codec block in [CS4282P_IMPLEMENTATION_PLAN.md](/Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/CS4282P_IMPLEMENTATION_PLAN.md), sections 3-11. Lane A, Lane B, MCP4728, LM27762, TPS7A2033, and A7S connector mapping were not implemented.

## Findings requiring resolution

| Item | Evidence | Detail missing for capture |
|---|---|---|
| Codec symbol | KiCad MCP `lib_search_symbols(query="CS4282P")` returned no matches. The project contains no custom symbol library. S01 Tables 1-1/1-2 provide the production pin definitions; S03-S p.9 identifies the EVB exposed pad as 49. | A verified KiCad library symbol and library ID, or an explicit plan for creating and validating one from those sources, including the exposed-pad mapping. No substitute or custom symbol was created. |
| OPA1654 symbol | KiCad MCP `lib_search_symbols(query="OPA1654")` returned no matches. A control search in Device found resistor symbols, and MCP reported 223 symbol libraries. S10 p.4 supplies the quad pinout. | A verified OPA1654 symbol and library ID, or an explicit plan for creating and validating one from S10. The EVB's OPA1656 symbol cannot be copied as the locked device. |
| OPA1654 footprint | S10 p.4 describes both D/SOIC-14 and PW/TSSOP-14 packages. [PARTS_STATUS.md](/Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/PARTS_STATUS.md:11) leaves the project package/MPN TBD. Plan section 7 selects neither. | The package and corresponding KiCad footprint. Choosing either package would resolve an outstanding project decision. |
| Codec and other footprints | Plan section 11 specifies the production QFN mechanical dimensions but explicitly defers the land pattern, paste, and via treatment. MCP finds both `Package_DFN_QFN:QFN-48-1EP_6x6mm_P0.4mm_EP4.3x4.3mm` and its `_ThermalVias` variant. Passive, link, and test-pad footprint assignments are also unspecified. | An approved footprint mapping, or explicit permission to leave these fields unresolved at schematic capture. Nominal package dimensions do not select a finished land pattern. Neither QFN candidate was assigned. |
| Spare amplifier connections | Plan section 7 counts nine active amplifier sections and three quad packages if dedicated to this block, leaving three sections. It defers their sharing/allocation. | Treatment of the remaining sections within the captured packages. No unused-input termination or additional circuit was invented. |
| Measurement and isolation provisions | Sections 8-10 request RESET isolation, MCLK source selection, downstream effect-route links, and an initially open buffered DAC-to-ADC loopback. Their exact implementation is not provided. | Symbol/component type, value where applicable, exact net endpoints and channel pairing, and population state for each provision. The explicit 0-ohm upstream supply link does not specify these other links. |

The missing installed symbols are an asset-availability finding; the primary sources do provide pinouts. The package, footprint, spare-section, and measurement-provision omissions are separate plan gaps. No electrical choices were made to close them.

## Source checks

The local source files are present. All 14 files in [the source manifest](/Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/CS4282P_SOURCE_MANIFEST_2026-10-07.json), including the archive, matched their recorded SHA-256 hashes. Relevant primary-source sections were read, and circuit/package drawings were visually inspected.

| Source | Material checked |
|---|---|
| S01, CS4282P DS1318F1 | Production pins and unused pins, pp.4-6; typical circuits, pp.7-8; supplies, loading and references, pp.9-10/14/21; software mode, clocking and address selection; input/output circuits, pp.46-49; package and ordering, pp.99-100. Fig.2-2 and the production package drawing were rendered and inspected. |
| S02, DC4282P-CODEC DS1395DB1 | EVB clock selection, p.8, and input/output circuits, pp.22-24. |
| S03 archive documents | Header/archive identity; BOM populated/unpopulated reference parts and U6; schematic input driver, final ADC network, codec references and DAC I/V circuit, pp.4/8/9/12; PCB layer/reference material; layout guide capacitance minima, pp.3-4, and routing/ground requirements, pp.9-13. |
| S04, AN0679R1 | Output topology alternatives and the asymmetric Fig.9 capacitor labels, pp.8-10. |
| A-IN, AN0556R1 | Single-ended conversion alternatives, pp.12-13; neither was selected. |
| A-HGC, AN0596R2 | HGC scope, preamp requirements and domain information, pp.2/9/11. |
| E-BASE, DS1352R4 | Evaluation-system supply arrangements and sequencing instruction, p.5. |
| P-BUL | Both product bulletin pages; production S01 remains controlling. |
| S10, OPA1654 SBOS477B | Quad pinout/package alternatives, p.4; supply/headroom and performance, pp.5/7; capacitive loading, p.20; decoupling/layout, p.24. |

The source comparisons support retaining the plan's independent external ADC bias, complete two-capacitor ADC filter, separate feedback takeoff nodes, 300-ohm/2.4-nF DAC feedback, and DAC_FILTP capacitor return to VDD_A2. The EVB instead uses OPA1656, a preproduction codec suffix, 820-ohm/200-ohm ADC resistors and 1.2-kohm/620-pF DAC feedback. Those differences were not imported.

## TBD interfaces and ERC status

The named power, return/send, host audio, and control interfaces in the plan remain unresolved as specified. No regulator, effect adaptation, oscillator, host pin assignment, or rail voltage was selected. Because capture stopped before placement, these ports have not yet been added to the schematic.

**ERC was not run:** there is no captured codec block to check. ERC warning/error counts are therefore **not available**, and no claim of a clean ERC result is made. MCP's project-onboarding warning was `EMPTY` / "project is currently empty or newly created"; this is not an ERC violation. No warning was suppressed and no ERC rule or design setting was changed.

Capture can resume once the library/footprint policy and the unspecified internal connections and measurement provisions above are explicitly resolved. The system interfaces can continue to remain named TBD ports.
