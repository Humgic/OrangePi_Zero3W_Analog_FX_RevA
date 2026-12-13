"""Verify the Rev A codec bench circuit and require a clean KiCad ERC."""

import argparse
import hashlib
import itertools
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "OrangePi_Zero3W_Analog_FX_RevA.kicad_sch"
PREFIX = "CS4282P_CORE_"
BASELINE = ROOT / "output"
PROTECTED = {
    SHEET.with_suffix(".kicad_pcb").name: "9732c37867cd081621490a6345db7caeb4599f087175afcdd57d0df064127de4",
    SHEET.with_suffix(".kicad_pro").name: "8aed086327c0edf3c7a455603357d9a6b048822cae255d5ad4fdf7543696708e",
    "CS4282P_IMPLEMENTATION_PLAN.md": "e0134f8d5273d8cd1cff6a934763893ef013e8f0f1553c232ffa8f912d58104f",
}

# Order gives the connector and test point numbers. These are schematic
# contacts for an external fixture, not Orange Pi header pin assignments.
RAILS = ("CODEC_3V3", "CODEC_IO", "BUF_VP", "BUF_VN", "GND")
PROBES = (
    ("MCLK", "HOST_MCLK"), ("BCLK", "HOST_BCLK"), ("FSYNC", "HOST_FSYNC"),
    ("AUDIO_TX", "HOST_AUDIO_TX"), ("AUDIO_RX", "HOST_AUDIO_RX"),
    ("RESET_N", "CODEC_RESET_N"), ("SCL", "HOST_I2C_SCL"), ("SDA", "HOST_I2C_SDA"),
    ("GND", "GND"),
    ("RETURN_A_N", "FX_A_RETURN_N"), ("RETURN_A_P", "FX_A_RETURN_P"),
    ("SEND_A_P", "DAC_A_SEND_P"), ("SEND_A_N", "DAC_A_SEND_N"),
    ("RETURN_B_N", "FX_B_RETURN_N"), ("RETURN_B_P", "FX_B_RETURN_P"),
    ("SEND_B_P", "DAC_B_SEND_P"), ("SEND_B_N", "DAC_B_SEND_N"),
) + (("GND", "GND"),) * 4  # TP18–21, one local ground per differential pair
ERC_SEVERITIES = ("error", "warning", "exclusion")
IGNORED_CHECKS = ("single_global_label", "four_way_junction", "simulation_model_issue", "footprint_filter")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_sexpr(path):
    """Read KiCad lists and quoted atoms, including escaped field strings."""
    stack = [[]]
    for token in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+', path.read_text(encoding="utf-8")):
        if token == "(":
            stack[-1].append([])
            stack.append(stack[-1][-1])
        elif token == ")":
            if len(stack) == 1:
                raise ValueError(f"Unmatched ) in {path}")
            stack.pop()
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError(f"Malformed KiCad document {path}")
    return stack[0][0]


def children(node, tag):
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]


def one(node, tag):
    result, = children(node, tag)
    return result


def compare(label, expected, actual, failures):
    """Use multisets so an extra copy of a valid endpoint also fails."""
    expected, actual = Counter(expected), Counter(actual)
    if expected != actual:
        failures.append({
            "check": label,
            "missing": sorted((expected - actual).elements()),
            "unexpected": sorted((actual - expected).elements()),
        })


def bench_spec():
    """Apply only the reviewed fixture changes to the original capture."""
    original = read_json(BASELINE / (PREFIX + "CAPTURE_SPEC.json"))
    nets = {n["name"]: [e["reference"] + "." + e["pin"] for e in n["endpoints"]]
            for n in original["nets"]}
    units = original["symbols"]

    def part(ref, value, library, symbol_name, **fields):
        units.append(dict(reference=ref, value=value, library=library, symbol_name=symbol_name,
                          unit=1, footprint="", properties=fields))

    for i, name in enumerate(RAILS, 1):
        part(f"J{i}", name, "Connector", "Conn_01x01_Pin")
        nets[name].append(f"J{i}.1")
    for i, (value, name) in enumerate(PROBES, 1):
        part(f"TP{i}", value, "Connector", "TestPoint")
        nets[name].append(f"TP{i}.1")

    # Plan §4. Return all three reference capacitors to pin 41 on the
    # codec side of the populated link. A wire bypassing R44 must fail.
    part("R44", "0", "Device", "R", Role="ADC_FILTN ground link, fit for operation",
         Source="Plan section 4 / S01 Fig.2-2 / S03-S R274 p.9")
    returns = ["U1.41", "C9.2", "C10.2", "C11.2"]
    for pin in returns:
        nets["GND"].remove(pin)
    nets["ADC_FILTN"] = returns + ["R44.1"]
    nets["GND"].append("R44.2")

    # Three separate idle followers. No active signal or bias node is shared.
    nets["GND"].extend(["U4.5", "U4.10", "U4.12"])
    nets["U4B_FB"] = ["U4.6", "U4.7"]
    nets["U4C_FB"] = ["U4.9", "U4.8"]
    nets["U4D_FB"] = ["U4.13", "U4.14"]
    for unit in units:
        if unit["reference"] == "U4" and unit["unit"] in (2, 3, 4):
            unit["properties"].update(Role="Reserved / idle unity follower on split supplies",
                                      Source="TI SBOA204A / SBOS477B sections 6.6 and 7")
        if unit["reference"] == "C9":
            unit["properties"]["Polarity"] = "Pin 1 positive to ADC_FILTP, pin 2 to ADC_FILTN before R44"

    # Only the original global ports have unscoped names in the KiCad XML.
    scoped = {n if n in original["abstract_nets"] else "/" + n: pins for n, pins in nets.items()}
    return dict(nets=scoped, symbols=units, no_connect=original["no_connect"], dnp=original["dnp"])


def feedback_poles(named, components, failures):
    """Calculate only the ideal R || C feedback poles, not the complete DAC response."""
    net_for = {pin: net for net, pins in named.items() for pin in pins}
    values = {c.attrib["ref"]: c.findtext("value", "") for c in components}
    poles = {}
    for amp, inv, out, r, c in (
        ("U3A", 2, 1, "R21", "C32"), ("U3B", 6, 7, "R23", "C33"),
        ("U3C", 9, 8, "R25", "C36"), ("U3D", 13, 14, "R27", "C37"),
    ):
        pair = {net_for.get(f"U3.{i}") for i in (inv, out)}
        if None in pair or len(pair) != 2 or any(
            {net_for.get(ref + ".1"), net_for.get(ref + ".2")} != pair for ref in (r, c)
        ):
            failures.append({"check": "DAC feedback endpoints", "unit": amp})
            continue
        # The reviewed BOM uses bare ohms and the KiCad 'n' suffix for nF.
        # Reject unrecognized units instead of silently scaling them.
        ohms, capacitance = values.get(r, ""), values.get(c, "")
        if not (re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", ohms)
                and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?n", capacitance)):
            failures.append({"check": "DAC feedback values", "unit": amp})
            continue
        resistance, nf = float(ohms), float(capacitance[:-1])
        tau = resistance * nf * 1e-9
        if not math.isfinite(tau) or tau <= 0:
            failures.append({"check": "DAC feedback values", "unit": amp})
            continue
        poles[amp] = {"resistor": r, "capacitor": c, "ohms": resistance, "nF": nf,
                      "pole_hz": round(1 / (2 * math.pi * tau), 2)}
    return poles


def check_netlist(tree, spec, failures):
    expected = spec["nets"]
    named = {}
    unused = []
    for net in tree.findall("nets/net"):
        name = net.attrib["name"]
        nodes = net.findall("node")
        pins = [n.attrib["ref"] + "." + n.attrib["pin"] for n in nodes]
        if name.startswith("unconnected-"):
            if len(pins) != 1:
                failures.append({"check": "shorted unused pins", "pins": pins})
            unused.extend((p, "no_connect" in n.attrib["pintype"]) for p, n in zip(pins, nodes))
        else:
            if name in named:
                failures.append({"check": "duplicate named net", "net": name})
            named[name] = pins

    for name in sorted(expected.keys() | named.keys()):
        compare(name, expected.get(name, []), named.get(name, []), failures)
    compare("unused pins and NC status", [
        (p["reference"] + "." + p["pin"], True) for p in spec["no_connect"]
    ], unused, failures)

    refs = {s["reference"]: s for s in spec["symbols"]}
    components = tree.findall("components/comp")
    compare("component references", list(refs), [c.attrib["ref"] for c in components], failures)
    for comp in components:
        ref = comp.attrib["ref"]
        if ref not in refs:
            continue
        s = refs[ref]
        lib = comp.find("libsource")
        if (comp.findtext("value") != s["value"] or comp.findtext("footprint", "")
                or lib is None or (lib.get("lib"), lib.get("part")) != (s["library"], s["symbol_name"])):
            failures.append({"check": "value, footprint or library", "ref": ref})
    return {
        "physical_components": len(components),
        "named_nets": len(named),
        "connected_pins": sum(map(len, named.values())),
        "unused_pins": len(unused),
        "dac_feedback": feedback_poles(named, components, failures),
    }


def library_pins(symbol):
    for sub in children(symbol, "symbol"):
        unit = int(sub[1].rsplit("_", 2)[1])
        for pin in children(sub, "pin"):
            yield one(pin, "number")[1], one(pin, "name")[1], pin[1], unit


def check_symbols(doc, spec, failures):
    cache = {s[1]: s for s in children(one(doc, "lib_symbols"), "symbol")}
    count = 0
    for name in ("CS4282P", "OPA1654"):
        mapping = read_json(ROOT / "symbols" / f"{name}_pin_mapping.json")
        expected = [(p["datasheet_pin_number"], p["kicad_pin_name"], p["electrical_type"], p["kicad_unit"])
                    for p in mapping["pins"]]
        local = one(parse_sexpr(ROOT / "symbols" / f"{name}.kicad_sym"), "symbol")
        for source, symbol in (("library", local), ("cache", cache[mapping["library_id"]])):
            compare(name + " " + source, expected, library_pins(symbol), failures)
            if any(p[1] == "Footprint" and p[2] for p in children(symbol, "property")):
                failures.append({"check": "symbol footprint", "source": source, "symbol": name})
        count += len(expected)

    placed = children(doc, "symbol")
    expected_units = {(s["reference"], s["unit"]): s for s in spec["symbols"]}
    actual_units = []
    flags = []
    dnp = []
    for symbol in placed:
        props = {p[1]: p[2] for p in children(symbol, "property")}
        ref = props["Reference"]
        key = ref, int(one(symbol, "unit")[1])
        if one(symbol, "dnp")[1] == "yes":
            dnp.append(ref)
        # KiCad omits virtual power flags from the exported XML.
        if one(symbol, "lib_id")[1] == "power:PWR_FLAG":
            flags.append((ref, props["Value"]))
            continue
        actual_units.append(key)
        if key not in expected_units:
            continue
        s = expected_units[key]
        fields = {**s["properties"], "Value": s["value"], "Footprint": s["footprint"]}
        changed = [k for k, v in fields.items() if props.get(k) != v]
        if one(symbol, "lib_id")[1] != s["library"] + ":" + s["symbol_name"]:
            changed.append("lib_id")
        include = "no" if s["symbol_name"] == "TestPoint" else "yes"
        for field, value in (("in_bom", include), ("in_pos_files", include), ("on_board", "yes")):
            if one(symbol, field)[1] != value:
                changed.append(field)
        if changed:
            failures.append({"check": "symbol fields", "unit": key, "fields": changed})
    compare("power flags", [(f"#FLG{i:03d}", "PWR_FLAG") for i in range(1, len(RAILS) + 1)],
            flags, failures)
    compare("placed units", list(expected_units), actual_units, failures)
    compare("DNP", [p["reference"] for p in spec["dnp"]], dnp, failures)
    markers = [tuple(map(float, one(n, "at")[1:])) for n in children(doc, "no_connect")]
    if len(set(markers)) != len(markers) or len(markers) != len(spec["no_connect"]):
        failures.append({"check": "miscounted or coincident NC markers"})
    return {
        "symbol_units": len(placed),
        "power_flags": len(flags),
        "custom_symbol_pins": count,
        "no_connect_markers": len(markers),
        "dnp": sorted(dnp),
    }


def erc_items(report):
    for sheet in report["sheets"]:
        for item in sheet["violations"]:
            # Coordinates change when moving a part. The affected pin/label UUID does not.
            ids = tuple(sorted(i["uuid"] for i in item["items"]))
            yield sheet["uuid_path"], item["severity"], item["type"], ids


def check_erc(actual, failures):
    # A stale or edited report in output/ must never authorize a violation.
    items = list(erc_items(actual))
    compare("ERC findings", [], items, failures)
    compare("ERC severities", ERC_SEVERITIES, actual["included_severities"], failures)
    compare("ignored ERC rules", IGNORED_CHECKS, [r["key"] for r in actual["ignored_checks"]], failures)
    compare("ERC sheets", ["/"], [s["path"] for s in actual["sheets"]], failures)
    counts = Counter(dict.fromkeys(ERC_SEVERITIES, 0))
    counts.update(item[1] for item in items)
    return {
        "kicad_version": actual["kicad_version"],
        "counts": counts,
        "types": Counter(item[2] for item in items),
        "ignored_checks": sorted(r["key"] for r in actual["ignored_checks"]),
        "total": len(items),
    }


def text_boxes(svg):
    # Native stroke-font paths already use page millimetres, even for vertical text.
    # KiCad can repeat an identical stroke group when drawing a symbol in passes.
    boxes = set()
    for group in svg.findall('.//{*}g[@class="stroked-text"]'):
        points = [tuple(map(float, pair)) for p in group.findall("{*}path")
                  for pair in re.findall(r"(-?[\d.]+)[ ,]+(-?[\d.]+)", p.attrib["d"])]
        if points:
            xs, ys = zip(*points)
            boxes.add((min(xs), min(ys), max(xs), max(ys), group.findtext("{*}desc")))
    return sorted(boxes)


def overlaps(a, b):
    # Leave room for the default plot stroke on both sides of a gap.
    return (min(a[2], b[2]) + 0.19 > max(a[0], b[0])
            and min(a[3], b[3]) + 0.19 > max(a[1], b[1]))


def check_drawing(doc, svg, failures):
    boxes = text_boxes(svg)
    wires = []
    for wire in children(doc, "wire"):
        (x1, y1), (x2, y2) = [tuple(map(float, p[1:])) for p in children(one(wire, "pts"), "xy")]
        if x1 != x2 and y1 != y2:
            failures.append({"check": "not an orthogonal wire", "at": [x1, y1]})
            continue
        wires.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2), "wire"))
    labels = children(doc, "label") + children(doc, "global_label")
    # Fail explicitly if this renderer no longer emits the native stroke data.
    # A few signal names also appear inside U1 as pin names.
    missing = Counter(s[1] for s in labels) - Counter(b[4] for b in boxes)
    if missing or not boxes:
        failures.append({"check": "missing stroke text", "labels": sorted(missing.elements())})
    results = {"text_boxes": len(boxes), "labels": len(labels), "wires": len(wires)}
    for kind, pairs in (("text_text", itertools.combinations(boxes, 2)),
                        ("text_wire", itertools.product(boxes, wires))):
        hits = [(a[4], b[4], a[:2]) for a, b in pairs if overlaps(a, b)]
        results[kind] = len(hits)
        if hits:
            failures.append({"check": kind, "items_mm": hits})
    return results


def verify(work, cli, export):
    def run(*args):
        subprocess.run([cli, "sch", *args, str(SHEET)], check=True, capture_output=True, text=True)

    before = digest(SHEET)
    spec = bench_spec()
    xml = work / (PREFIX + "CAPTURE.net.xml")
    erc = work / (PREFIX + "ERC.json")
    run("export", "netlist", "--format", "kicadxml", "-o", str(xml))
    run("erc", "--severity-all", "--format", "json", "-o", str(erc))
    run("export", "svg", "-n", "-e", "-o", str(work))
    if export:
        run("export", "pdf", "-o", str(work / (PREFIX + "REVIEW.pdf")))

    failures = []
    doc = parse_sexpr(SHEET)
    erc_report = read_json(erc)
    result = {
        "schematic_sha256": before,
        **check_netlist(ET.parse(xml), spec, failures),
        **check_symbols(doc, spec, failures),
        "erc": check_erc(erc_report, failures),
        "drawing": check_drawing(doc, ET.parse(work / (SHEET.stem + ".svg")), failures),
        "protected_file_hashes": {p: digest(ROOT / p) for p in PROTECTED},
    }
    for name, expected in PROTECTED.items():
        if result["protected_file_hashes"][name] != expected:
            failures.append({"check": "protected file changed", "file": name})
    unchanged = before == digest(SHEET)
    if not unchanged:
        failures.append({"check": "schematic changed during export"})
    result.update(status="FAIL" if failures else "PASS", failures=failures)
    if export:
        # Do not publish the checkout's absolute path or modify comparison inputs.
        xml.write_text(re.sub(r"<source>[^<]+</source>", f"<source>{SHEET.name}</source>",
                              xml.read_text(encoding="utf-8"), count=1), encoding="utf-8")
        summary = dict(result["erc"], ignored_checks=erc_report["ignored_checks"],
                       snapshot_sha256=before, schematic_unchanged_during_native_checks=unchanged)
        (work / (PREFIX + "ERC_SUMMARY.json")).write_text(json.dumps(summary, indent=2) + "\n",
                                                         encoding="utf-8")
        # Keep the main audit as the index of the four matching exports.
        result["export_sha256"] = {f.name: digest(f) for f in sorted(work.glob(PREFIX + "*"))}
        report = work / (PREFIX + "CONNECTIVITY_VERIFICATION.json")
        report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        export.mkdir(parents=True, exist_ok=True)
        for file in work.glob(PREFIX + "*"):
            shutil.copyfile(file, export / file.name)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-dir", type=Path, help="write a fresh PDF, netlist, ERC and check report")
    args = parser.parse_args()
    if args.export_dir and args.export_dir.resolve() == BASELINE.resolve():
        parser.error("output/ contains the reviewed capture specification. Choose another directory.")
    cli = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli")
    if not cli:
        parser.error("KiCad 10 is required. Put kicad-cli on PATH or set KICAD_CLI.")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            result = verify(Path(tmp), cli, args.export_dir)
    except subprocess.CalledProcessError as error:
        print(f"KiCad export failed: {error.stderr or error.stdout or error}", file=sys.stderr)
        return 2
    except (OSError, KeyError, ValueError, IndexError, ET.ParseError) as error:
        print(f"Could not verify the current schematic: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(bool(result["failures"]))


if __name__ == "__main__":
    sys.exit(main())
