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
    def test_erc_identity_matters_even_when_counts_match(self):
        report = core.read_json(core.BASELINE / (core.PREFIX + "ERC.json"))
        changed = json.loads(json.dumps(report))
        item = changed["sheets"][0]["violations"][0]["items"][0]
        item["pos"]["x"] += 2.54
        failures = []
        core.check_erc(changed, report, failures)
        self.assertEqual(failures, [])
        item["uuid"] = "different-pin"
        core.check_erc(changed, report, failures)
        self.assertEqual(failures[0]["check"], "ERC findings")

    def test_duplicate_nc_markers_fail_even_with_nine_markers(self):
        doc = core.parse_sexpr(core.SHEET)
        markers = core.children(doc, "no_connect")
        core.one(markers[0], "at")[:] = core.one(markers[1], "at")
        failures = []
        spec = core.read_json(core.BASELINE / (core.PREFIX + "CAPTURE_SPEC.json"))
        core.check_symbols(doc, spec, failures)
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
        self.assertIn("reviewed ERC baseline", result.stderr)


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

    def test_saved_sheet_passes_without_an_archived_netlist(self):
        (self.root / "output" / (core.PREFIX + "CAPTURE.net.xml")).unlink()
        self.assertEqual(self.run_check(0)["status"], "PASS")

    def test_stale_xml_cannot_hide_a_wrong_value_or_swapped_labels(self):
        text = self.sheet.read_text(encoding="utf-8")
        text = text.replace('(property "Value" "1.2k"', '(property "Value" "12k"', 1)
        text = text.replace('"ADC_A_AC_P"', '"swap"').replace('"ADC_A_AC_N"', '"ADC_A_AC_P"')
        self.sheet.write_text(text.replace('"swap"', '"ADC_A_AC_N"'), encoding="utf-8")
        checks = {f["check"] for f in self.run_check(1)["failures"]}
        self.assertTrue({"value, footprint or library", "/ADC_A_AC_P", "/ADC_A_AC_N"} <= checks)


if __name__ == "__main__":
    unittest.main()
