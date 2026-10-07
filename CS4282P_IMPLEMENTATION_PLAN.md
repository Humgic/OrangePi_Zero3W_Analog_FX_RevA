**CS4282P block — schematic implementation plan**

Review date: 2026-10-07, Asia/Shanghai. Scope: one codec block per mono PCB, including its references, local power connections, ADC drivers, DAC I/V filters, control and audio interfaces, and measurement provisions. This plan was later captured for the codec core; see CS4282P_CORE_CAPTURE_STATUS.md. This migration changes host naming only; the captured codec-local electrical content is preserved.

**1. Proposed implementation and boundaries**

Use one CS4282P, with channel 1 assigned to insert A and channel 2 assigned to insert B. A and B remain independent mono paths. Provide two ADC driver networks and two matching DAC I/V networks. Connect DAC1's conditioned output toward insert A; expose DAC2's conditioned output as a reserved interface until the source feeding insert B is resolved. Do not silently equate the two codec channels with the system's L/R boards. These assignments follow [PROJECT_BRIEF.md][BRIEF], “System division”; reserving DAC2 is a project proposal.

The proposed baseline is software control over I2C, ADC mid-impedance mode with an independently generated and buffered ADC bias, and the datasheet's approximately 2 Vrms differential DAC output circuit. The prior A7S-primary assumption does not transfer automatically. Codec ASP clock master/slave mode remains TBD until Orange Pi Zero 3W / Allwinner A733 clock availability and interface are verified; keep named host ports abstract and assign no header pins. Hardware resistor values below are **proposed starting populations adopted from the cited circuits**, not claims that the system signal levels, power source, or OPA1654 performance have already been validated.

| Boundary | Concrete provision | Decision still required |
|---|---|---|
| Analog returns | `FX_A_RETURN_P/N`, `FX_B_RETURN_P/N` enter the differential ADC drivers described below | Actual effect output format, maximum signal, DC offset and source impedance; single-ended adaptation if required |
| Analog sends | `DAC_A_SEND_P/N`, `DAC_B_SEND_P/N` leave the I/V reconstruction filters | Differential-to-single-ended conversion, target effect drive level, load and DC coupling |
| Power | `CODEC_3V3`, `CODEC_IO`, `BUF_VP`, `BUF_VN`, common `GND` | Regulator/input current and headroom budget; buffer rail values |
| Digital audio | Named MCLK/BCLK/FSYNC/DIN1/DOUT1 ports, with optional second data-line access | Orange Pi Zero 3W header pins, voltage, format, rates, number of data lanes and two-board bus topology |
| Control | I2C SCL/SDA and active-low RESET ports; configurable device address | Orange Pi Zero 3W controller ownership (including whether A733 E902 is used), voltage compatibility and bus capacitance |

These unresolved system interfaces are already identified in [PROJECT_BRIEF.md][BRIEF] and [DESIGN_RULES.md][RULES]. They do not prevent specifying the codec-local connections below.

**2. Sources and how to use the citations**

Page numbers mean printed PDF pages; for the scanned C0 schematic and PCB PDFs, use the PDF page number. Source IDs S01–S04 and S10 retain the meanings in the project's source index. Additional IDs below are local to this plan.

| ID | Primary document reviewed | Use in this plan |
|---|---|---|
| [S01][S01] | CS4282P datasheet, DS1318F1, August 2025, 101 PDF pages | Controlling production pinout, specifications, register behavior and typical circuits |
| [S02][S02] | DC4282P-CODEC user guide, DS1395DB1, July 2025, 28 pages | Evaluation-board routing and input/output circuit examples |
| [S03][S03] | DC4282P-CODEC Schematic/Layout archive, listed August 2025 | Archive containing the five documents below and Gerbers |
| [S03-G][S03G] | CS4282P Schematic Layout Guidelines, July 2025; revision history dated 7 July 2025, 15 pages | Capacitor derating and placement/routing requirements |
| [S03-S][S03S] | DC4282P-CODEC-SCH-REV-C0.pdf, 20 pages | Actual connectivity, optional populations and evaluation implementation |
| [S03-B][S03B] | DC4282P-CODEC-BOM-REV-C0.pdf, 3 pages, dated 15 January 2025 | Populated versus unpopulated parts; example dielectric and ordering details |
| [S03-L][S03L] | DC4282P-CODEC-PCB-REV-C0.pdf, 14 pages | Placement and layer/reference comparison; not a four-layer layout template |
| [S03-H][S03H] | DC4282P-CODEC Schematic & Layout Header File.pdf, 3 pages | Archive identity and contents |
| [S04][S04] | CS430xx Output Buffer/Filter Circuits, AN0679R1, August 2025, 12 pages | Output topology tradeoffs; CS4302P examples need cross-checking against CS4282P S01 |
| [A-IN][AIN] | CS530x Input Buffer/Filter Circuits, AN0556R1, July 2025, 18 pages | Input alternatives explicitly referenced by S01 §5.1, p.46 |
| [A-HGC][HGC] | CS530x and CS4282P Hybrid Gain Control, AN0596R2, March 2026, 29 pages | Establishes HGC scope; no HGC-controlled preamp is specified for this block |
| [E-BASE][EBASE] | CDB-PROAUDIO user guide, DS1352R4, May 2026, 27 pages | Separates evaluation-system supply/clock arrangements from codec requirements |
| [P-BUL][PBUL] | CS4282P product bulletin, 2024, 2 pages | Background only; production datasheet governs electrical decisions |
| [S10][S10] | TI OPA1652/OPA1654 datasheet, SBOS477B, December 2016 | Checks for the project's locked OPA1654 buffers |

The English primary-source set was checked against the [Cirrus CS4282P technical-document index][INDEX]. Translated copies of DS1318F1 are duplicates of that document revision. No separate CS4282P errata document was listed there in this review; that is not a guarantee that no errata exist. The local PDFs are present despite the older “not downloaded” statements in SOURCES.md and the reference READMEs. Extracted archive documents and a [SHA-256 manifest][MANIFEST] are retained under `reference/`, which is ignored by this repository's existing `.gitignore`.

**3. Codec supply and decoupling connections**

Use distinct net names for references and internal LDO outputs, even where their nominal voltages resemble another rail. Pin numbers in this and subsequent tables come from [S01, Table 1-1, pp.4–5][S01].

| Node / pins | Schematic connection and proposed population | Electrical basis |
|---|---|---|
| `CODEC_3V3`: VDD_A1 pin 2, VDD_A2 pin 38 | Tie both to the same 3.3 V supply. A removable upstream 0 Ω measurement link is a project provision; retain a common downstream rail | 3.13–3.47 V operating range; the two supplies must share one source. [S01, Table 3-2 and note 1, p.9; §4.1, p.21][S01] |
| Local A1 decoupling | 4.7 µF in parallel with 10 nF from pin 2 to GND | [S01, Figs.2-1/2-2, pp.7–8][S01]; evaluation C31/C32, [S03-S, p.9][S03S] |
| Local A2 decoupling | A separate 4.7 µF plus 10 nF pair at pin 38 to GND | [S01, Figs.2-1/2-2, pp.7–8][S01]; evaluation C29/C30, [S03-S, p.9][S03S] |
| `CODEC_IO`: VDD_IO pin 11 | Match the verified host logic domain: nominal 1.8 V or 3.3 V. Fit 100 nF locally; reserve a parallel 1 µF position as a project option | Operating range 1.71–3.63 V; 100 nF in the typical circuit. [S01, Table 3-2, p.9; Fig.2-2, p.8][S01]. C245/C229 show 1 µF plus 100 nF on the EVB, [S03-S, p.9][S03S] |
| `LDO_A_FILT`: pin 4 | 1 µF to GND, close to the pin; no external load | At least 0.8 µF effective at 1.8 V bias. [S01, Fig.2-2, p.8][S01]; [S03-G, §1.4/Table 2, p.3][S03G] |
| `CORE_1V2`: LDO_D_FILT pin 6 and VDD_D pin 7 | Connect pin 6 directly to pin 7 and fit 1 µF to GND. This is an internal-LDO output net, not an externally driven 1.2 V rail | 1.14–1.26 V range; mandatory LDO_D_FILT–VDD_D connection. Capacitor effective minimum 0.8 µF at 1.2 V. [S01, Table 3-2/note 2, p.9; §4.1, p.21][S01]; [S03-G, §1.5/Table 3, p.3][S03G] |
| GND_A pins 3, 37; GND_D pin 12; exposed paddle | All connect to the common ground plane beneath the codec. The EVB calls the paddle pin 49; verify that mapping when the footprint is later created | [S01, Table 1-1/note 1, p.5; §4.1, p.21][S01]; [S03-S, U6, p.9][S03S] |

The chip imposes no relative power-sequencing order, but all supply ramps must meet 0.01–10 ms. This does not permit driving an unpowered I/O: digital pins must remain within −0.3 V to VDD_IO + 0.3 V, and the analog input limits are −0.3 V to VDD_A + 0.3 V. These are absolute maxima, not operating targets. Coordinate external buffers and host pins so they cannot overdrive an unpowered codec. [S01, Tables 3-2/3-3, p.9; §4.1, p.21][S01]

For ordinary VDD_IO-domain digital inputs, require a host high level of at least 0.7 × VDD_IO and a low level no higher than 0.3 × VDD_IO. Confirm these margins in addition to the absolute input-voltage limits when choosing CODEC_IO or a level translator. [S01, Table 3-11, p.13][S01]

For the power budget, the cited 48 kHz, 3.3 V test case with two ADCs and two DACs enabled draws **55.7 mA typical from VDD_A and 1.0 mA typical from VDD_IO in mid-impedance mode**. High-impedance mode raises the VDD_A figure to 70.9 mA. These are typical codec-only values, not regulator sizing maxima; add buffers, tolerances, startup charging and other board loads before approving TPS7A2033 or LM27762 conditions. [S01, Table 3-10, p.13][S01]

**4. References and bias generation**

| Node / pins | Exact baseline connection | Effective-capacitance / loading requirement |
|---|---|---|
| `ADC_FILTP`, pin 42 | `CODEC_3V3 → 1 Ω → ADC_FILTP`. Fit 220 µF electrolytic, 4.7 µF and 470 nF in parallel **between ADC_FILTP and ADC_FILTN**; positive electrolytic terminal toward FILTP | 4.7 µF must retain at least 2.2 µF at 3.3 V; 470 nF must retain at least 220 nF at 3.3 V. Retain the 220 µF baseline: reducing it worsens low-frequency ADC THD. [S01, Fig.2-2, p.8 and Table 1-1, p.5][S01]; [S03-G, §1.9/Table 7, p.4][S03G] |
| `ADC_FILTN`, pin 41 | Direct short to GND, optionally through a fitted 0 Ω link for controlled characterization | Datasheet grounds this node; EVB R274 is 0 Ω. Do not populate an extra series resistance by misreading the layout guide. [S01, Fig.2-2, p.8][S01]; [S03-S, R274/R275/C34/C56/C58, p.9][S03S] |
| `ADC_VMID_RAW`, pin 47 | 2.2 µF plus 220 nF to the local GND_A return. Decouple even though it does not drive the baseline ADC buffers | Nominal 1.65 V; total pin loading including capacitor leakage below 10 µA. Effective minima: 1.0 µF and 0.1 µF respectively at 1.65 V. [S01, Table 3-12, p.14][S01]; [S03-G, §1.8/Table 6, p.4][S03G] |
| `DAC_FILTN`, pin 40 | 22 µF to GND | At least 6.8 µF effective at the guide's 3.3 V derating condition. Typical node voltage 2.0 V above GND. [S03-G, §1.7/Table 5, p.4][S03G]; [S01, Fig.2-2, p.8; Table 3-12, p.14][S01] |
| `DAC_FILTP`, pin 39 | 22 µF **to VDD_A2**, not to GND; use a nonpolar MLCC | Same effective minimum as above. Typical voltage is 2.0 V **below VDD_A**, so about 1.3 V to GND with VDD_A = 3.3 V. [S01, Table 1-1, p.5; Fig.2-2, p.8; Table 3-12, p.14][S01]; [S03-G, §1.7, p.4][S03G] |
| `DAC_VMID_RAW`, pin 32 | 10 µF to local GND_A. Feed only the high-impedance noninverting inputs of the baseline I/V amplifiers | Nominal 1.65 V; total loading including leakage below 10 µA; at least 5 µF effective at 1.65 V. [S01, Table 3-12/note 2, p.14][S01]; [S03-G, §1.6/Table 4, p.3][S03G] |

For the baseline `IN12_HIZ = 0`, generate **`ADC_BIAS_EXT` independently of ADC_VMID_RAW**:

- Connect two 10 kΩ resistors in series from CODEC_3V3 to GND. Bypass their midpoint with 220 nF plus 2.2 µF.
- Feed the midpoint to one OPA1654 voltage follower. Take its feedback before a 100 Ω output isolation resistor; after that resistor, fit 4.7 µF to GND and name the node `ADC_BIAS_EXT`.
- Feed `ADC_BIAS_EXT` to the four noninverting inputs of the two differential ADC drivers. Keep this node separate from ADC_VMID_RAW and DAC_VMID_RAW.

This is the topology and component set in **[S01, Fig.2-2, p.8][S01]**. The requirement for an external reference in mid-impedance mode appears in **[S01, Table 3-12/note 5, p.14; §4.5.5, p.32; §5.1, p.46][S01]**. Merely buffering ADC_VMID_RAW does not implement that independent-reference drawing. Use matched 0.1% divider resistors as a project choice, and check the bias versus supply tolerance and temperature before release.

If a later variant selects `IN12_HIZ = 1`, S01 permits using ADC_VMID_RAW as the driver reference; keep the 10 µA leakage-plus-load limit. A buffer of a raw VMID reference uses a follower, 100 Ω isolation and 4.7 µF, and its amplifier must meet the reference-buffer noise/current conditions in Table 3-12. An optional DAC reference buffer is needed only if the summed load would exceed that limit. Do not connect LED indicators, resistor dividers or effect-bias loads to either raw VMID output. [S01, Table 3-12/notes 2, 4, 5, p.14; §4.5.5, p.32][S01]

Choose actual capacitor MPNs using DC-bias, tolerance, temperature and leakage data; nominal labels alone do not satisfy the effective minima. Check the pulse rating of the 1 Ω ADC reference feed against charging the reference bulk capacitor. These are implementation checks derived from the cited reference circuit and derating limits, not additional codec-specified component values.

**5. ADC driver and anti-alias network — instantiate once for A and once for B**

Use the complete topology in **S01 Fig.2-2**, including both differential capacitors and the final pin resistors. Define `SUM_P/N` as amplifier inverting nodes, `DRV_P/N` as amplifier outputs, and `FILT_P/N` as the nodes after the 10 Ω resistors. The pin assignments are A: IN1P = 44, IN1N = 43; B: IN2P = 46, IN2N = 45. [S01, Table 1-1, p.5; Fig.2-2, p.8][S01]

Model the selected mid-impedance ADC load as approximately **3 kΩ differential** under the datasheet conditions. The high-impedance alternative is approximately **100 kΩ differential**. These are typical values, not resistors to place externally; include the selected load when checking filter gain and amplifier drive. [S01, Table 3-4, p.10][S01]

| Connection, per ADC channel | Starting value / implementation | Citation |
|---|---|---|
| `RETURN_N → C_IN_P → R_IN_P → SUM_P` | 68 µF series coupling capacitor, then 1.2 kΩ; SUM_P is the inverting input of the amplifier driving INnP | [S01, Fig.2-2, p.8; Fig.5-1, p.46][S01] |
| `RETURN_P → C_IN_N → R_IN_N → SUM_N` | Same 68 µF and 1.2 kΩ; this cross-assignment compensates the two inverting driver legs | Same figures |
| Both noninverting amplifier inputs | `ADC_BIAS_EXT` | [S01, Fig.2-2, p.8; §4.5.5, p.32][S01] |
| `DRV_P/N → FILT_P/N` | 10 Ω series resistor in each leg | [S01, Fig.2-2, p.8][S01] |
| `FILT_P/N → SUM_P/N` | 300 Ω feedback resistor, sensed **after** the 10 Ω resistor | [S01, Fig.2-2, p.8; Fig.5-1, p.46][S01] |
| `DRV_P/N → SUM_P/N` | 680 pF C0G feedback capacitor, sensed **before** the 10 Ω resistor | Same figures; stable dielectric recommendation in [S01, §5.1.1, p.47][S01] |
| `FILT_P ↔ FILT_N` | 15 nF C0G differential capacitor | [S01, Fig.2-2, p.8][S01] |
| `FILT_P/N → INnP/N` | 1 Ω in each leg, immediately next to the codec | [S01, Fig.2-2, p.8][S01]; [S03-G, §3.7, p.12][S03G] |
| `INnP ↔ INnN` | A second 15 nF C0G capacitor immediately next to the codec pins | Same sources; [S03-S, C61/C62 and R87–R90, p.8][S03S] |

The baseline signal gain magnitude is approximately 300/1200 = 0.25 per leg. Thus the reference network maps approximately **8 Vrms differential at RETURN_P/N to 2 Vrms differential at the ADC**, under the source circuit's conditions. The input coupling pole is approximately 1/(2π·1200·68 µF) = **1.95 Hz**. This 8 Vrms figure is an adopted characterization range, not an assertion about the SSI2140 or channel B output. Set the final input-resistor ratio from the actual maximum effect return, including resonant peaks. [S01, Table 3-4, p.10; §5.1, p.46][S01]; [S02, §6.1, p.22][S02]

At 3.3 V, 2 Vrms differential corresponds, for balanced drive, to about 1 Vrms on each pin, or 1.65 V ± 1.414 V. This is a calculation from the nominal full-scale and bias values, not a guaranteed clipping margin. Full-scale tracks VDD_A. Both ADC paths must be enabled or disabled together; use per-channel mute when only one path is being measured. [S01, Table 3-4/note 1, p.10; Table 3-12, p.14; §4.5.1, p.26][S01]

The 640 kHz response stated in S01 §5.1 describes the Fig.5-1 network with one 15 nF differential capacitor. Fig.2-2 additionally includes 1 Ω per pin and another 15 nF. **Do not claim that the fully populated Fig.2-2 circuit has exactly the quoted Fig.5-1 response.** Simulate the complete chosen topology with OPA1654, ADC loading and tolerances, then measure it. Preserve the feedback takeoff points; changing both R and C feedback to the same node changes the filter. [S01, Figs.2-2 and 5-1, pp.8,46][S01]

For a single-ended effect return, choose a documented conversion before finalizing gain. The preferred full-differential option is an upstream unity inverter followed by the two driver legs, as in **[A-IN, §2.4/Fig.10, p.13][AIN]**; its reference values accept 4 Vrms single-ended and require suitable inverter rail headroom. The two-amplifier parallel alternative accepts 1 Vrms and requires a buffered reference, **[A-IN, §2.3/Fig.9, p.12][AIN]**. Neither is silently assumed here because the effect return amplitude and load capability are unknown. Do not ground an active ADC's unused negative input: a single-ended ADC configuration requires a buffered VMID connection. Fully disabled input channels may float, subject to the paired-enable rule. [S01, §5.1.2, p.47; §4.5.1, p.26][S01]

**6. DAC I/V and reconstruction network — instantiate once per DAC**

Use S01 Fig.5-2 / Fig.2-2, with the following explicit connectivity. A: OUT1P = 34, OUT1N = 33; B: OUT2P = 29, OUT2N = 28. [S01, Table 1-1, p.5; Figs.2-2/5-2, pp.8,47][S01]

| Connection, per DAC channel | Starting value / implementation | Citation |
|---|---|---|
| OUTnN | Direct, short connection to the inverting input of the amplifier producing `IV_P` | [S01, Fig.5-2, p.47][S01] |
| OUTnP | Direct, short connection to the inverting input of the amplifier producing `IV_N` | Same figure |
| Noninverting inputs | `DAC_VMID_RAW`, subject to the summed leakage/bias budget; optional buffered DAC VMID if needed | [S01, Table 3-12, p.14; §5.2, pp.47–48][S01] |
| Each amplifier output to its inverting input | **300 Ω in parallel with 2.4 nF C0G**, on both legs | [S01, Fig.5-2, p.47; Tables 5-2/5-3, p.48][S01] |
| OUTnP ↔ OUTnN | 100 pF C0G directly across the two current-output/summing nodes; the crossing with VMID in the drawing is **not a junction** | [S01, Fig.2-2, p.8; Fig.5-2, p.47][S01]; [S03-S, C103/C104, pp.12–13][S03S] |
| `IV_P/N → DAC_x_SEND_P/N` | 100 Ω series resistor on each output | [S01, Fig.5-2, p.47][S01] |
| `DAC_x_SEND_P ↔ DAC_x_SEND_N` | 1 nF C0G, after the 100 Ω resistors | Same figure |

At the documented nominal differential full-scale current of 6.67 mArms, 300 Ω gives approximately **2.0 Vrms differential**. The feedback pole is **221 kHz**, and the differential output RC pole is **795.8 kHz**. These are nominal circuit calculations, not a guaranteed final transfer function with the attached effect load. The latter sees a 200 Ω differential series resistance, so its loading must be included. [S01, Table 3-5, p.10; §5.2 and Tables 5-2/5-3, pp.47–48][S01]

The conditioned outputs retain their VMID common mode. If the effect input is ground-referenced, reserve an explicit differential receiver / level-shift stage and its gain-setting positions at the block boundary. Do not simply discard one leg, ground a raw DAC output, or assume the conditioned output is AC-coupled. A three-amplifier I/V-plus-difference-stage topology is illustrated in **[S04, §3.2/Fig.10, p.9][S04]**. Its final gain and load must be set from the effect interface. Lower-amplifier-count options have documented noise/distortion tradeoffs and are not the baseline. [S04, Table 3 and §§3.1–3.4, pp.8–10][S04]

If DAC2 is not used, disable OUT2_DAC_EN and leave its raw OUT2P/N pins floating in an unpopulated variant; do not leave a disabled channel's pins attached to an unpowered amplifier without evaluating that condition. If only one leg of an **active** DAC is used, the other leg requires a buffered DAC_VMID termination; this is different from disabling the entire channel. [S01, §4.6.1, p.32; §5.2.2, p.49][S01]

**7. OPA1654 allocation, rails and performance check**

The differential baseline uses four ADC amplifier sections, four DAC I/V sections and one external ADC-bias buffer: **nine OPA1654 sections, requiring three quad packages if dedicated to this block**. This is a topology count. A DAC reference buffer, two single-ended input inverters and two output difference amplifiers would raise it to fourteen sections. With no DAC reference buffer, fully adapting both sends and returns still requires thirteen. Share spare sections only after accounting for the rest of the board; the project's “about 2–3 OPA1654s per board” is an estimate, not a completed allocation. [BRIEF, “Locked devices”][BRIEF]; circuit counts from [S01, Figs.2-2/5-2][S01], [A-IN, Fig.10][AIN], [S04, Fig.10][S04]

Reserve `BUF_VP` and `BUF_VN` supply ports. For initial external bench characterization, **±5 V is a proposed trial supply**, not a commitment that LM27762 can provide regulated ±5 V from a 5 V input. Final board rails remain TBD under the project power-budget dependency. OPA1654 requires 4.5–36 V total supply, so it cannot run from the codec's 3.3 V rail. Its cited common-mode limits are V− + 0.5 V to V+ − 2 V; its output limits depend on load (the electrical table specifies V− + 0.8 V to V+ − 0.8 V at 2 kΩ). Recheck both limits at the actual rails and the considerably different I/V/ADC-filter loads; the codec's 1.65 V common mode does not imply that any rail meeting the minimum total voltage will work. [S10, §§6.3/6.6, pp.5,7][S10]

Fit 100 nF from each OPA1654 supply pin to GND, locally. Reserve shared 10 µF bulk on each buffer rail as a project starting provision, consistent with the EVB, and validate rail stability. Keep the specified ADC and DAC output isolation resistors: the OPA1654 datasheet warns that heavy capacitive loading can reduce phase margin and cause peaking or oscillation. [S10, §8.1.3, p.20; §§9/10.1, p.24][S10]; [S03-S, buffer supply examples, pp.4,12][S03S]

OPA1654's typical 4.5 nV/√Hz noise, 18 MHz GBW and 10 V/µs slew rate are compatible with the corresponding Cirrus guideline values, but its quoted −126 dB THD+N test result is not the −128 dB op-amp guideline and was measured under different conditions. Therefore do not promise the codec's headline dynamic range or THD+N for this implementation. Retain the locked OPA1654 and measure the combined chain, including stability and startup behavior. [S10, §6.6, p.7][S10]; [S01, Tables 5-1/5-4, pp.47–48 and measurement notes in Tables 3-4/3-5, p.10][S01]

**8. Reset, configuration, control and unused pins**

| Pin / function | Baseline schematic action | Citation |
|---|---|---|
| CONFIG1, pin 48 | 0 Ω to CODEC_3V3/VDD_A to select software control | [S01, Table 4-1, p.21; §4.3, p.23][S01] |
| CONFIG2/3/4, pins 22/21/23 | Fitted removable 0 Ω ground links; HGC and GPIO/clip functions remain disabled. Remove a grounding link before repurposing its pin as an output | [S01, Table 1-2, p.6; §4.2, p.23; §§4.5.4/4.10, pp.28,44–45][S01] |
| CONFIG5, pin 1 | Address-select positions: 0 Ω to GND gives 7-bit **0x30**; 4.7 kΩ to GND gives **0x31**. Fit one choice only; use different addresses if L/R boards share one I2C bus | Table lists 8-bit write/read pairs 0x60/61 and 0x62/63; the 7-bit values are those pairs shifted right one bit. [S01, Table 4-14, p.41][S01] |
| I2C_SCL, pin 18; I2C_SDA, pin 19 | Host control ports, each with a removable pull-up to CODEC_IO; nominal 4.7 kΩ starting position, final population determined from total bus loading | Guide range 2.2–10 kΩ; electrical rise/fall-time and load limits still apply. [S03-G, §1.2, p.3][S03G]; [S01, Table 3-15, pp.18–19; §4.9.1, p.41][S01] |
| SPI_CS, pin 20; SPI_SCK, pin 17 | In the I2C baseline, connect unused CS to CODEC_IO and SCK to GND through removable 0 Ω links | [S01, Table 1-2, p.6][S01] |
| RESET, pin 5 | `CODEC_RESET_N` to a host/supervisor port. Proposed 10 kΩ pull-down gives reset while the host is high impedance; host must be able to drive high in CODEC_IO domain. Provide isolation/test access, not a push-button short against a push-pull high output | Pull-up to IO or pull-down to GND is allowed when GPIO is not always driven. Timing below. [S03-G, §1.3, p.3][S03G]; [S01, Table 3-13, p.15][S01] |
| NC pins 24,25,26,27,30,31,35,36 | No connection; do not use as ground or routing tie points | [S01, Table 1-1, p.5][S01] |
| Unused MCLK / DIN2 / DOUT2 | If MCLK is unused in BCLK-reference operation, ground through its alternative strap with its source disconnected. For baseline I2S, ground ASP_DIN2 pin 15 and leave ASP_DOUT2 pin 13 floating; optional test/access pads may remain | [S01, Table 1-2, p.6; §4.8.3, p.39][S01] |

CONFIG1 and CONFIG5 straps belong to **VDD_A**; CONFIG2–4 hardware pull-ups, if ever fitted, belong to **VDD_IO**. Do not connect every CONFIG pull-up to a common IO rail by convention. [S01, §4.2, p.21][S01]

The control port selects I2C or SPI from the first valid activity after reset. For an SPI variant, change the termination population and expose CS20/SCK17/SDI19/SDO18, ground CONFIG5 as recommended, and implement the documented SPI framing. Avoid hard-wiring either control mode to an unverified E902 header. [S01, §§4.2/4.9/4.9.2, pp.23,41,43–44][S01]

HGC is excluded from the baseline because the brief defines continuous effect-control paths, not a stepped-gain, daisy-chain SPI preamplifier. Keep HGC_SPI_EN clear, bit-pattern lengths zero and HGC gains at their documented defaults. HGC's external preamp requirements are in [A-HGC, §§1/3.1, pp.2,9][HGC]; the no-associated-preamp gain requirement is in [S01, §4.5.4.3, p.30][S01]. HGC is not an assumed interface for MCP4728 or the effect-control network.

**Firmware/power-up sequence to accompany the schematic:**

1. Hold RESET low while establishing codec and buffer supplies and defined interface levels. Maintain a low pulse of at least **1 ms**; after release wait **5 ms** before control transactions. [S01, Table 3-13, p.15][S01]
2. Read DEVID and silicon revision; use the documented **0x4282** device identity. Keep GLOBAL_EN = 0 while programming clock and ASP fields; those fields take effect on its rising edge. Preserve reserved bits. [S01, §§4.3/4.11, pp.23,45; §§7.1/7.2, pp.55–57][S01]
3. Explicitly select IN12_HIZ = 0 for the external-reference population, enable ADC1/2 as a pair, and configure only populated DAC paths. Keep all audio muted. [S01, §4.5.1, p.26; §§7.3.1/7.3.4/7.4.1, pp.58–60][S01]
4. Program the chosen sample rate, clock reference, channel mapping and digital filters; establish valid clocks, then set GLOBAL_EN. Allow the PLL's specified maximum **1 ms** lock time after valid reference/enabling; do not invent a PLL-lock status pin. Retain the default **1 s DAC startup delay**, which allows the noise floor to settle. [S01, Table 3-13, p.15; §§4.3/4.6.1, pp.23,32; §7.4.10, p.62][S01]
5. After measured bias settling and confirmed quiet digital data, set volumes/mutes and write **IN_VU / OUT_VU** to latch changes. Start at reduced level for characterization. The latter is a project bring-up choice; the update strobes are required by [S01, §§4.5.2/4.6.2, pp.26–27,32–33][S01].
6. On clock/rate changes, mute, clear GLOBAL_EN, reprogram, and re-enable. Before removing buffer/codec power, mute and disable the paths, then assert RESET and stop host drive as needed to stay inside pin limits. This sequence is a project policy derived from [S01, §4.3, p.23; Table 3-3, p.9][S01].

Digital filter/HPF choices remain firmware parameters, not substitutes for the analog input and output networks. For delay-loop characterization, record the chosen ADC and DAC filters because their latency changes the loop behavior. [S01, Tables 3-6/3-8, pp.10–13; §4.7, pp.33–34][S01]

**9. Clock and ASP placeholders**

| Codec pin | Proposed port and direction in secondary mode | Population / constraint |
|---|---|---|
| MCLK 8 | `HOST_MCLK → codec` | Source-select/isolation link and test pad; alternate ground strap for BCLK-only operation, mutually exclusive with an active source |
| ASP_BCLK 9 | `HOST_BCLK → codec` | Series-resistor position; no independent oscillator attached |
| ASP_FSYNC 10 | `HOST_FSYNC → codec` | Series-resistor position; shared sampling/frame reference |
| ASP_DIN1 16 | `HOST_AUDIO_TX → codec` | Carries DAC A/B words, not one separate pin per analog channel |
| ASP_DOUT1 14 | `codec → HOST_AUDIO_RX` | Carries ADC A/B words; source-side series-resistor position |
| DIN2 15 / DOUT2 13 | Optional second data lanes | Baseline unused termination in §8; not needed for normal two-channel I2S |

Pin/direction/data-lane basis: [S01, Table 1-1, p.4; §§4.8.1–4.8.3, pp.35–40][S01]. Start with 33 Ω series-resistor positions following the layout guide/EVB; choose final values and placement from the actual driving end and interconnect. Place codec DOUT resistors at the codec; the host must provide source termination for signals it drives if needed. EVB receiver-side 33 Ω positions are examples, not evidence that both ends need 33 Ω. [S03-G, §§3.1–3.2, p.9][S03G]; [S03-S, R130/R133/R352/R358/R359, p.9][S03S]

The following is a **48 kHz bench configuration**, conditional on a source that supplies it; it does not resolve the Orange Pi Zero 3W header or select the host clock interface:

- I2S, 32-bit slots, channel order A then B, codec secondary; FSYNC = 48 kHz and BCLK = 64fs = 3.072 MHz. [S01, Table 4-13 and Fig.4-13, pp.38–39][S01]
- Preferred MCLK-reference test: MCLK = 24.576 MHz, PLL enabled; SYSCLK_SRC = 1, PLL_REFCLK_SRC = 1, PLL_REFCLK_FREQ = 11b, SAMPLE_RATE = 001b. MCLK, BCLK and FSYNC **must derive from the same source**; arbitrary phase offset is acceptable. [S01, §4.4.2/Tables 4-8/4-9, pp.25–26; §7.2, p.56][S01]
- BCLK-only alternative: PLL enabled, reference = BCLK, PLL_REFCLK_FREQ = 00b for 3.072 MHz, SAMPLE_RATE explicitly set to 48 kHz; unused MCLK grounded. BCLK reference requires secondary mode and does **not** support sample-rate autodetect. [S01, §4.4.2, pp.25–26; Table 1-2, p.6][S01]
- PLL bypass is a separate configuration requiring 49.152 MHz for the 48 kHz family or 45.1584 MHz for the 44.1 kHz family; a 24.576 MHz MCLK is not a valid bypass source. PLL-reference duty cycle must be 45–55%; see Table 3-13 for bypass duty-cycle conditions and frequency tolerance. [S01, Table 3-13, p.15; §4.4.2, p.25][S01]

Do not connect the two boards' DOUT pins together in ordinary I2S mode. Use separate receive lanes, or a verified shared TDM arrangement. In the codec's TDM maximum-slot mode, the documented frames are **16 slots at 48 kHz, 8 at 96 kHz, 4 at 192 kHz**, all at 24.576 MHz BCLK for those rates; allocate nonoverlapping channel pairs, for example slots 0–1 and 2–3. Do not assume a generic four-slot 48 kHz mode from the fact that the system has four analog paths. Check host support and the shared-bus timing before choosing that option. [S01, Table 4-13, p.38; §4.8.3, pp.39–40; Table 3-14, pp.16–18][S01]

No oscillator part is selected. If the Orange Pi Zero 3W interface cannot provide a supported synchronous clock set, revisit the complete clock-master arrangement. An unrelated local MCLK plus host-driven asynchronous BCLK/FSYNC would violate the common-source requirement. The EVB's 22.5792/24.576 MHz oscillator options are examples, not mandatory codec parts. [S01, §4.4.2, p.26][S01]; [S02, §1.5, p.8][S02]; [BRIEF, “Known design direction”][BRIEF]

**10. Test points and characterization access**

Test-point naming and access methods are project choices. Target readings come from the cited source; reference readings are nominal and depend on the block being enabled and settled. Keep probe pads on existing routes, with nearby GND contacts. Avoid large stub headers on clocks, VMID, current-output summing nodes and ADC pins.

| Proposed test access | Purpose / expected check | Source for electrical expectation |
|---|---|---|
| `TP_3V3_A1`, `TP_3V3_A2`, upstream removable supply link | Verify voltage at both pins and codec-rail current/ramp | [S01, Tables 3-2/3-10, pp.9,13][S01] |
| `TP_IO`, `TP_CORE`, `TP_LDO_A`, `TP_BUF_VP/VN` | Verify host domain, internal ~1.2 V output, ~1.8 V analog LDO node, and actual buffer headroom | [S01, Table 3-2, p.9][S01]; [S03-G, §§1.4–1.5, p.3][S03G]; [S10, §6.6, p.7][S10] |
| `TP_ADC_FILTP/FILTN` | Approximately 3.3 V across the ADC reference pair | [S01, Table 3-12, p.14][S01] |
| `TP_DAC_FILTP/FILTN` | Measure VDD_A2 minus FILTP (~2 V), and FILTN minus GND (~2 V); FILTP is not a 3.3 V supply | [S01, Table 3-12, p.14][S01] |
| `TP_ADC_VMID_RAW`, `TP_ADC_BIAS_EXT`, `TP_DAC_VMID_RAW` | Verify independent nominal 1.65 V biases, settling and ripple using high-impedance probes; do not use 50 Ω termination | [S01, Table 3-12, p.14 and Fig.2-2, p.8][S01]; probe choice follows the 10 µA raw-reference load limit |
| `TP_RETURN_A/B_P/N`, `TP_ADC_A/B_P/N` | Measure actual return amplitude, driver gain, common mode and onset of ADC clipping; use differential measurement | [S01, Table 3-4, p.10; §5.1, p.46][S01] |
| `TP_DAC_A/B_IV_P/N`, `TP_DAC_A/B_SEND_P/N` | Probe buffered I/V outputs and final filters, before and after the 100 Ω resistors; nominal 2 Vrms differential at full scale under the reference load assumptions | [S01, Fig.5-2 and Tables 5-2/5-3, pp.47–48][S01] |
| Tiny OUTnP/N pads only if needed | DC/common-mode and carefully controlled active-probe investigation; normal audio measurements use buffered outputs | Project probe provision based on the current-output topology, [S01, Fig.5-2, p.47][S01] |
| `TP_RESET_N`, `TP_SCL/SDA`, `TP_MCLK/BCLK/FSYNC`, `TP_DIN1/DOUT1` | Reset timing, logic levels, I2C edges, clock ratio/duty cycle and bit/frame timing | [S01, Tables 3-11/3-13/3-14/3-15, pp.13,15–19][S01] |

Provide removable **downstream** effect-route links so the codec can be characterized with the analog effect loop open. Provide access for bench stimulus at the return interfaces and a configurable, initially open buffered DAC-to-ADC loopback connection. Do not route a loopback switch or header through the raw DAC summing nodes. These are project measurement provisions derived from the adopted buffered interfaces.

Initial measurements: supply/current and reset; bias settling; serial configuration readback; low-level DAC output; ADC gain/common-mode/clip warning; loopback frequency response, noise and distortion; startup/clock-loss/recovery; channel A-to-B crosstalk. Repeat with the real effect loads before enabling DSP feedback. Poll the ADC clip-warning status during overload tests; clipping thresholds and latching behavior are documented in [S01, §4.5.3, p.27][S01]. No board-level performance has yet been simulated or measured.

**11. Layout-critical nets and capture annotations**

| Nets / structures | Annotation to carry into later capture and layout | Basis |
|---|---|---|
| All codec grounds / paddle | Common plane beneath the device; individual short ground-plane connections for GND_A/GND_D. Return VMID capacitors to the nearest GND_A, avoiding a shared narrow paddle-return trace | [S01, Table 1-1/note 1, p.5][S01]; [S03-G, §§3.4–3.5/3.10, pp.9–10,13][S03G] |
| ADC_FILTP/FILTN | Very compact reference loop; placement priority 470 nF, then 4.7 µF, then 220 µF. Keep the 1 Ω feed and ground connection close to their capacitor network | [S03-G, §§1.9/3.6, pp.4,11][S03G], with source inconsistency noted below |
| DAC_FILTP/VDD_A2 and DAC_FILTN | Short cap return to the **correct** rail; FILTP cap return meets A2 decoupling locally | [S03-G, §3.8, p.12][S03G] |
| LDO_A_FILT, LDO_D_FILT/VDD_D, local supply pairs | Capacitors close to pins; short core interconnect; keep external switching-current routes away | Capacitor placement: [S03-G, §3.3, p.9][S03G]; separation is a project implementation of §2 |
| ADC differential paths | Pair routing and matched lengths; trace resistance from driver to codec no more than 0.5 Ω, excluding the intentionally specified series components. Put final 1 Ω parts and 15 nF next to INnP/N | [S03-G, §3.7/Table 11, p.12][S03G]; interpretation of trace-only resistance follows the simultaneous 1 Ω requirement |
| OUTnP/N to I/V inverting inputs | Very short matched pair; trace resistance no more than 0.5 Ω; feedback R/C local to op amp; no long test branches | [S03-G, §3.9/Table 12, p.13][S03G]; [S10, §10.1, p.24][S10] |
| VMID, external divider and amplifier summing nodes | Short, quiet routes away from clock/control edges and power-converter switching paths; no shared effect-control currents | [S03-G, §2, p.9][S03G]; [S10, §10.1, p.24][S10]; reference loading from [S01, Table 3-12, p.14][S01] |
| ASP/MCLK and control nets | Use the guide's 50 Ω controlled-impedance digital-route target; derive trace dimensions from the actual four-layer stackup. Avoid adjacent analog/digital parallel routing and any plane-gap crossings; perpendicular crossing if unavoidable | [S03-G, §2 and §3.1, p.9][S03G] |

The layout guide §3.10 also illustrates a local ground cutout. For this project's four-layer, continuous-ground direction, the proposed implementation retains an uninterrupted main GND plane and separates analog/digital placement and return paths. Do not copy the EVB's cutout or eight-copper-layer stack directly. This is an explicit project layout decision to review against Cirrus' recommendation during placement, not a claim that the recommendation does not exist. [BRIEF, “Known design direction”][BRIEF]; [S03-G, §3.10/Fig.11, p.13][S03G]; [S03-L, copper layers, pp.1–8][S03L]

Use the production **48-pin, 6 × 6 mm QFN, 0.4 mm pitch, nominal 4.3 × 4.3 mm exposed pad** mechanical drawing when later checking land pattern, paste and via treatment. Package dimensions are not a finished PCB land pattern. Do not import the EVB's preproduction ordering suffix as the project MPN; the production choices are CS4282P-DN (tray) and CS4282P-DNR (tape/reel). [S01, Fig.10-1 and Table 12-1, pp.99–100][S01]; [S03-B, U6, p.2][S03B]

**12. Source discrepancies and decisions to retain with the schematic**

| Observation | Resolution in this plan |
|---|---|
| DESIGN_RULES.md identifies ADC characteristics as Table 3-5 and ASP as §4.7 | Correct references are S01 Table 3-4, p.10, and §4.8, pp.34–40. The typical connection drawing is Fig.2-1/2-2, not Fig.1-1. |
| S01 p.48, S02 p.24 and S03-G p.7 say “220 Hz” next to DAC feedback examples | Their own component tables and 1/(2πRC) give approximately 221 **kHz** for 300 Ω/2.4 nF. Use the calculated/table frequency. |
| S04 Fig.9, p.8 labels one feedback capacitor 270 nF while the other is 2.4 nF | Do not copy that asymmetric example. Use both 2.4 nF capacitors from CS4282P S01 Fig.5-2 and Table 5-3, pp.47–48. |
| S03-G §3.6, p.11 mentions “2 × 470 µF,” while its placement table lists 220 µF and §1.9 describes 220 µF | Use S01 Fig.2-2 and C0 sheet p.9: one 220 µF fitted (C34); the second 220 µF C42 is unpopulated. No 470 µF value is adopted. |
| C0 ADC driver p.4 uses 820 Ω/200 Ω; S02 §6.1 and S01 §5.1 use 1.2 kΩ/300 Ω | Adopt the production datasheet baseline; do not mix C0 BOM values with the datasheet's filter calculations. |
| ADC filter drawings differ between S01 Fig.2-2 and Fig.5-1 | Carry the explicit Fig.2-2 network; verify its complete response with both 15 nF capacitors rather than copying the simplified response claim. |
| EVB DAC circuit is 1.2 kΩ/620 pF, approximately 8 Vrms differential | Adopt 300 Ω/2.4 nF, approximately 2 Vrms differential. [S02, §6.2, pp.23–24][S02]; [S03-S, pp.12–13][S03S]; [S01, Tables 5-2/5-3, p.48][S01] |
| E-BASE §1.2, p.5 prescribes powering VDD_A first for that evaluation system | Do not turn that into a codec sequencing requirement; S01 §4.1 explicitly permits either supply order. External-drive limits still apply. |
| Product bulletin/index include headline figures/features that differ from the production datasheet | Do not infer a DSD interface, current budget or performance guarantee from marketing copy. Use S01's supported ASP formats and characterized figures. |
| CONFIG4's power-domain labels differ between S01's pin/strap information and its clip/GPO tables; A-HGC also says HGC SPI is 3.3 V only | Baseline CONFIG4 remains grounded and HGC/GPO disabled. If repurposed, resolve domain applicability before wiring it to host logic. [S01, Tables 1-1/3-11/4-10/4-16, pp.5,13,27,45][S01]; [A-HGC, §3.4, p.11][HGC] |

**13. Work order for subsequent schematic capture**

1. Capture codec power/reference connections and all 48 pins plus the paddle; check every pin against S01 Tables 1-1/1-2.
2. Capture the independently generated ADC bias and two complete differential input filters, with the feedback nodes named explicitly.
3. Capture two matching 300 Ω/2.4 nF DAC I/V filters and downstream measurement/isolation access; reserve DAC2's functional routing.
4. Capture I2C address options, software-mode strap, reset policy and mutually exclusive unused-pin/source straps.
5. Capture named host audio ports and clock/test positions; assign no Orange Pi Zero 3W header pins until verified.
6. Close the system-dependent items: buffer rails/power budget; actual return/send format and amplitude; OPA1654 section count and stability; Orange Pi Zero 3W clock/data/IO mapping; exact capacitor MPNs/effective values and production package mapping.
7. Validate the complete analog network and tolerances, then perform ERC and a manual pin-to-source review after capture. At layout review, check every net class/placement note in §11 and explicitly resolve the continuous-plane versus EVB-cutout choice.

**Ready to carry into capture:** codec pin map; 3.3 V supply topology; internal-LDO connection; all reference/decoupling networks and derating limits; ADC/DAC reference circuit populations; control/reset provisions; clock alternatives; test-point list and layout annotations. **Not released as final system values:** Orange Pi Zero 3W header mapping, buffer rails, effect level/format adaptation, final gain/loading, exact MPNs and measured performance. This is the intended distinction between a concrete block plan and a completed board design.

[BRIEF]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/PROJECT_BRIEF.md
[RULES]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/DESIGN_RULES.md
[MANIFEST]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/CS4282P_SOURCE_MANIFEST_2026-10-07.json
[INDEX]: https://master-nq.webp2.cirrus.com/products/cs4282p
[S01]: https://statics.cirrus.com/pubs/proDatasheet/CS4282P_DS1318F1.pdf
[S02]: https://statics.cirrus.com/pubs/manual/CDB-DC4282P-CODEC_User_Guide.pdf
[S03]: https://statics.cirrus.com/pubs/software/DC4282P-CODEC_Schematic_Layout.zip
[S03G]: </Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/eval_boards/DC4282P-CODEC_C0_sources/CS4282P Schematic Layout Guidelines.pdf>
[S03S]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/eval_boards/DC4282P-CODEC_C0_sources/DC4282P-CODEC-SCH-REV-C0.pdf
[S03B]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/eval_boards/DC4282P-CODEC_C0_sources/DC4282P-CODEC-BOM-REV-C0.pdf
[S03L]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/eval_boards/DC4282P-CODEC_C0_sources/DC4282P-CODEC-PCB-REV-C0.pdf
[S03H]: </Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/eval_boards/DC4282P-CODEC_C0_sources/DC4282P-CODEC Schematic & Layout Header File.pdf>
[S04]: https://statics.cirrus.com/pubs/appNote/CS430xx_Output_Buffer_Filter_Circuits.pdf
[AIN]: https://statics.cirrus.com/pubs/appNote/CS530x_Input_Buffer_Filter_Circuits.pdf
[HGC]: https://statics.cirrus.com/pubs/appNote/AN0596R2.pdf
[EBASE]: /Users/humgic/Documents/OrangePi_Zero3W_Analog_FX_RevA/reference/eval_boards/CDB-PROAUDIO_User_Guide_DS1352R4.pdf
[PBUL]: https://statics.cirrus.com/pubs/proBulletin/CS4282P_Product_Bulletin.pdf
[S10]: https://www.ti.com/lit/ds/symlink/opa1654.pdf
