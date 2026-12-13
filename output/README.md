# CS4282P review files

The [schematic PDF](CS4282P_CORE_REVIEW.pdf) is a native KiCad export with component pop-ups. The self-contained [English](../docs/CS4282P_Review_EN.pdf) and [Chinese](../docs/CS4282P_Review_ZH.pdf) briefs include the same drawing without interactive actions. [Current project scope](../CS4282P_CORE_CAPTURE_STATUS.md) · [Historical checks](../docs/history/2026-10-07/README.md)

| File | Purpose |
| --- | --- |
| [Electrical audit](CS4282P_CORE_CONNECTIVITY_VERIFICATION.json) | Net and pin checks, nominal feedback poles, drawing checks and file hashes |
| [Netlist](CS4282P_CORE_CAPTURE.net.xml) | Physical component and net data from KiCad |
| [ERC](CS4282P_CORE_ERC.json) · [Summary](CS4282P_CORE_ERC_SUMMARY.json) | Full KiCad report and counts tied to the source schematic |
| [Original capture specification](CS4282P_CORE_CAPTURE_SPEC.json) | Input to the checks. It predates the fixture contacts and the A2 placement. The [verifier](../tools/verify_core.py) applies the reviewed bench changes separately. |

Run `python3 tools/verify_core.py --export-dir build` from the project root to produce a new review set. Compare the files before updating the snapshots. Keep the original capture specification unchanged. The old `verify_core_capture.py` command forwards to the same verifier.
