"""Run with python3 -m unittest discover -s tests -v from the project root."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from tools import verify_core as core


class CoreChecks(unittest.TestCase):
    def test_no_error_warning_or_exclusion_is_accepted(self):
        report = core.read_json(core.BASELINE / (core.PREFIX + "ERC.json"))
        for severity in ("error", "warning", "exclusion"):
            with self.subTest(severity=severity):
                report["sheets"][0]["violations"] = [{
                    "severity": severity, "type": "pin_not_driven", "items": [{"uuid": "test-pin"}],
                }]
                failures = []
                stats = core.check_erc(report, failures)
                self.assertEqual(stats["counts"][severity], 1)
                self.assertEqual([f["check"] for f in failures], ["ERC findings"])

    def test_zero_findings_cannot_mask_disabled_checks(self):
        report = core.read_json(core.BASELINE / (core.PREFIX + "ERC.json"))
        report["included_severities"].remove("warning")
        report["ignored_checks"].append({"key": "pin_not_driven"})
        failures = []
        core.check_erc(report, failures)
        self.assertEqual([f["check"] for f in failures], ["ERC severities", "ignored ERC rules"])

    def test_ground_link_must_be_populated_and_flags_present(self):
        doc = core.parse_sexpr(core.SHEET)
        symbols = {core.children(s, "property")[0][2]: s for s in core.children(doc, "symbol")}
        core.one(symbols["R44"], "dnp")[1] = "yes"
        doc.remove(symbols["#FLG001"])
        failures = []
        core.check_symbols(doc, core.bench_spec(), failures)
        self.assertEqual({f["check"] for f in failures}, {"DNP", "power flags"})

    def test_duplicate_nc_markers_fail_even_with_nine_markers(self):
        doc = core.parse_sexpr(core.SHEET)
        markers = core.children(doc, "no_connect")
        core.one(markers[0], "at")[:] = core.one(markers[1], "at")
        failures = []
        core.check_symbols(doc, core.bench_spec(), failures)
        self.assertEqual([f["check"] for f in failures], ["miscounted or coincident NC markers"])

    def test_text_collision_and_wire_through_label(self):
        svg = ET.fromstring("""
            <svg xmlns="http://www.w3.org/2000/svg">
              <g class="stroked-text"><desc>R5</desc><path d="M2 3 L5 4"/></g>
              <g class="stroked-text"><desc>ADC</desc><path d="M4 3 L8 4"/></g>
            </svg>""")
        doc = ["kicad_sch", ["label", "ADC"], ["wire", ["pts", ["xy", 6, 2], ["xy", 6, 6]]]]
        failures = []
        core.check_drawing(doc, svg, failures)
        self.assertEqual([f["check"] for f in failures], ["text_text", "text_wire"])

    def test_baseline_cannot_be_overwritten(self):
        result = subprocess.run(
            [sys.executable, core.__file__, "--export-dir", str(core.BASELINE)],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("reviewed capture specification", result.stderr)


@unittest.skipUnless(os.getenv("KICAD_CLI") or shutil.which("kicad-cli"), "requires KiCad 10")
class NativeExport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Rev A"
        self.root.mkdir()
        for folder in ("tools", "output", "symbols"):
            shutil.copytree(core.ROOT / folder, self.root / folder)
        for name in (*core.PROTECTED, core.SHEET.name, "sym-lib-table"):
            shutil.copy(core.ROOT / name, self.root / name)
        self.sheet = self.root / core.SHEET.name

    def run_check(self, code):
        result = subprocess.run(
            [sys.executable, "tools/verify_core.py"], cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def test_saved_sheet_passes_without_archived_netlist_or_erc(self):
        for suffix in ("CAPTURE.net.xml", "ERC.json", "ERC_SUMMARY.json"):
            (self.root / "output" / (core.PREFIX + suffix)).unlink()
        audit = self.run_check(0)
        self.assertEqual(audit["status"], "PASS")
        self.assertEqual(audit["erc"]["counts"], {"error": 0, "warning": 0, "exclusion": 0})

    def test_shorting_two_idle_amplifiers_fails_netlist_and_erc(self):
        text = self.sheet.read_text(encoding="utf-8")
        self.sheet.write_text(text.replace('"U4B_FB"', '"U4C_FB"'), encoding="utf-8")
        audit = self.run_check(1)
        checks = {f["check"] for f in audit["failures"]}
        self.assertTrue({"/U4B_FB", "/U4C_FB", "ERC findings"} <= checks)
        self.assertGreater(audit["erc"]["counts"]["error"], 0)

    def test_crossed_return_contacts_fail_even_with_clean_erc(self):
        text = self.sheet.read_text(encoding="utf-8")
        # Exchange the two fixture contacts, keeping the capacitor nets intact.
        for left, right in (("TP10", "TP11"), ("RETURN_A_N", "RETURN_A_P")):
            text = text.replace(f'"{left}"', '"swap"').replace(f'"{right}"', f'"{left}"')
            text = text.replace('"swap"', f'"{right}"')
        self.sheet.write_text(text, encoding="utf-8")
        audit = self.run_check(1)
        self.assertEqual(audit["erc"]["total"], 0)
        failures = {f["check"]: f for f in audit["failures"]}
        self.assertEqual(set(failures), {"FX_A_RETURN_N", "FX_A_RETURN_P"})
        self.assertEqual(failures["FX_A_RETURN_N"]["missing"], ["TP10.1"])
        self.assertEqual(failures["FX_A_RETURN_N"]["unexpected"], ["TP11.1"])
        self.assertEqual(failures["FX_A_RETURN_P"]["missing"], ["TP11.1"])
        self.assertEqual(failures["FX_A_RETURN_P"]["unexpected"], ["TP10.1"])

    def test_r44_bypass_breaks_the_reference_return(self):
        text = self.sheet.read_text(encoding="utf-8")
        self.sheet.write_text(text.replace('(label "ADC_FILTN"', '(label "GND"'), encoding="utf-8")
        checks = {f["check"] for f in self.run_check(1)["failures"]}
        self.assertTrue({"/ADC_FILTN", "/GND"} <= checks)

    def test_stale_xml_cannot_hide_a_wrong_value_or_swapped_labels(self):
        text = self.sheet.read_text(encoding="utf-8")
        text = text.replace('(property "Value" "1.2k"', '(property "Value" "12k"', 1)
        text = text.replace('"ADC_A_AC_P"', '"swap"').replace('"ADC_A_AC_N"', '"ADC_A_AC_P"')
        self.sheet.write_text(text.replace('"swap"', '"ADC_A_AC_N"'), encoding="utf-8")
        checks = {f["check"] for f in self.run_check(1)["failures"]}
        self.assertTrue({"value, footprint or library", "/ADC_A_AC_P", "/ADC_A_AC_N"} <= checks)


if __name__ == "__main__":
    unittest.main()
