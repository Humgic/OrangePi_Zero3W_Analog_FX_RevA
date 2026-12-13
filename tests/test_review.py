"""Offline checks for the checked-in review set. No KiCad or installed symbols needed."""

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

from tools import verify_core as core


def snapshot(suffix):
    return core.BASELINE / (core.PREFIX + suffix)


class ReviewFiles(unittest.TestCase):
    def test_review_files_belong_to_this_schematic(self):
        audit = core.read_json(snapshot("CONNECTIVITY_VERIFICATION.json"))
        self.assertEqual(audit["status"], "PASS")
        self.assertEqual(audit["failures"], [])
        self.assertEqual(audit["schematic_sha256"], core.digest(core.SHEET))
        self.assertEqual(audit["protected_file_hashes"], core.PROTECTED)
        for path, expected in core.PROTECTED.items():
            self.assertEqual(core.digest(core.ROOT / path), expected, path)
        files = [snapshot(s) for s in ("CAPTURE.net.xml", "ERC.json", "ERC_SUMMARY.json", "REVIEW.pdf")]
        self.assertEqual(audit["export_sha256"], {p.name: core.digest(p) for p in files})

    def test_erc_summary_matches_the_native_report(self):
        failures = []
        native = core.read_json(snapshot("ERC.json"))
        erc = core.check_erc(native, failures)
        self.assertEqual(failures, [])
        self.assertEqual(native["source"], core.SHEET.name)
        self.assertEqual(erc, core.read_json(snapshot("CONNECTIVITY_VERIFICATION.json"))["erc"])
        self.assertEqual(core.read_json(snapshot("ERC_SUMMARY.json")),
                         dict(erc, ignored_checks=native["ignored_checks"],
                              snapshot_sha256=core.digest(core.SHEET),
                              schematic_unchanged_during_native_checks=True))

    def test_saved_xml_and_local_symbols_match_reviewed_circuit(self):
        xml = ET.parse(snapshot("CAPTURE.net.xml"))
        self.assertEqual(xml.findtext("design/source"), core.SHEET.name)
        failures = []
        spec = core.bench_spec()
        values = core.check_netlist(xml, spec, failures)
        values.update(core.check_symbols(core.parse_sexpr(core.SHEET), spec, failures))
        self.assertEqual(failures, [])
        audit = core.read_json(snapshot("CONNECTIVITY_VERIFICATION.json"))
        for key, result in values.items():
            self.assertEqual(audit[key], result, key)
        self.assertEqual(set(values["dac_feedback"]), {"U3A", "U3B", "U3C", "U3D"})
        for branch in values["dac_feedback"].values():
            self.assertAlmostEqual(branch["pole_hz"], 221048.53, places=2)

    def test_feedback_rejects_a_capacitor_on_the_wrong_side_of_r22(self):
        xml = ET.parse(snapshot("CAPTURE.net.xml"))
        iv = xml.find('nets/net[@name="/DAC_A_IV_P"]')
        contact = xml.find('nets/net[@name="DAC_A_SEND_P"]')
        pin = iv.find('node[@ref="C32"]')
        iv.remove(pin)
        contact.append(pin)
        failures = []
        result = core.check_netlist(xml, core.bench_spec(), failures)
        self.assertIn({"check": "DAC feedback endpoints", "unit": "U3A"}, failures)
        self.assertNotIn("U3A", result["dac_feedback"])

    def test_feedback_calculation_uses_the_exported_values(self):
        xml = ET.parse(snapshot("CAPTURE.net.xml"))
        xml.find('components/comp[@ref="C32"]/value').text = "4.8n"
        failures = []
        branches = core.check_netlist(xml, core.bench_spec(), failures)["dac_feedback"]
        self.assertIn({"check": "value, footprint or library", "ref": "C32"}, failures)
        self.assertAlmostEqual(branches["U3A"]["pole_hz"], 110524.27, places=2)
        self.assertEqual(branches["U3B"]["pole_hz"], 221048.53)

    def test_project_library_table_resolves_local_symbols(self):
        table = core.parse_sexpr(core.ROOT / "sym-lib-table")
        libs = {core.one(lib, "name")[1]: core.one(lib, "uri")[1] for lib in core.children(table, "lib")}
        for name in ("CS4282P", "OPA1654"):
            data = core.read_json(core.ROOT / "symbols" / (name + "_pin_mapping.json"))
            lib = data["library_id"].split(":")[0]
            self.assertEqual(libs[lib], "${KIPRJMOD}/symbols/" + name + ".kicad_sym")
        for lib in ("Device", "Connector", "power"):
            self.assertEqual(libs[lib], "${KICAD10_SYMBOL_DIR}/" + lib + ".kicad_sym")

    def test_relative_document_links(self):
        # Check inline links, image paths and the plan's reference definitions.
        docs = [*core.ROOT.glob("*.md"), *core.BASELINE.glob("*.md"),
                *(core.ROOT / "docs").rglob("*.md")]
        for path in docs:
            text = path.read_text(encoding="utf-8")
            targets = re.findall(r"\]\(([^)]+)\)", text)
            targets += re.findall(r"^\[[^\]]+\]:\s+(.+)$", text, flags=re.MULTILINE)
            for target in targets:
                with self.subTest(document=path.name, target=target):
                    url = urlsplit(target.strip("<>"))
                    if url.scheme in ("https", "http"):
                        continue
                    self.assertEqual(url.scheme, "")
                    local = Path(unquote(url.path))
                    self.assertFalse(local.is_absolute())
                    file = (path.parent / local).resolve() if url.path else path
                    self.assertTrue(file.is_relative_to(core.ROOT) and file.is_file(), file)
                    if url.fragment and file.suffix == ".md":
                        headings = re.findall(r"^#+ +(.+)$", file.read_text(encoding="utf-8"), re.MULTILINE)
                        anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                        self.assertIn(unquote(url.fragment), anchors)
