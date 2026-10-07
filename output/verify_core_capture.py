"""Read-only checks against the exported native KiCad XML netlist."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
spec = json.loads((OUT / 'CS4282P_CORE_CAPTURE_SPEC.json').read_text())
tree = ET.parse(OUT / 'CS4282P_CORE_CAPTURE.net.xml')
nets = tree.findall('./nets/net')
actual_nets = {}
for net in nets:
    name = net.attrib['name']
    # KiCad prefixes sheet-local labels with '/' on the root sheet.
    if name.startswith('/'):
        name = name[1:]
    actual_nets[name] = {n.attrib['ref'] + '.' + n.attrib['pin'] for n in net.findall('node')}

expected_nets = {n['name']: {p['reference'] + '.' + p['pin'] for p in n['endpoints']} for n in spec['nets']}
failures = []
for name, expected in expected_nets.items():
    actual = actual_nets.get(name, set())
    if actual != expected:
        failures.append({'net': name, 'missing': sorted(expected - actual), 'unexpected': sorted(actual - expected)})
for name, actual in actual_nets.items():
    if name not in expected_nets and not name.startswith('unconnected-'):
        failures.append({'unexpected_net': name, 'pins': sorted(actual)})

expected_unused = {p['reference']+'.'+p['pin'] for p in spec['no_connect']+spec['reserved']}
actual_unused = set()
for name, actual in actual_nets.items():
    if name.startswith('unconnected-'):
        actual_unused.update(actual)
        if len(actual) != 1:
            failures.append({'unconnected_net': name, 'unexpected_connected_pins': sorted(actual)})
if actual_unused != expected_unused:
    failures.append({'unused_pin_classification': 'mismatch', 'missing': sorted(expected_unused-actual_unused), 'unexpected': sorted(actual_unused-expected_unused)})

components = tree.findall('./components/comp')
expected_components = {s['reference']: s for s in spec['symbols']}
actual_components = {c.attrib['ref']: c for c in components}
if set(expected_components) != set(actual_components):
    failures.append({'component_references': 'mismatch', 'missing': sorted(set(expected_components)-set(actual_components)), 'unexpected': sorted(set(actual_components)-set(expected_components))})
for ref, s in expected_components.items():
    c = actual_components.get(ref)
    if c is None:
        continue
    if c.findtext('value') != s['value']:
        failures.append({'reference': ref, 'expected_value': s['value'], 'actual_value': c.findtext('value')})
    if c.findtext('footprint', ''):
        failures.append({'reference': ref, 'unexpected_footprint': c.findtext('footprint')})
    lib = c.find('libsource')
    if lib is None or (lib.attrib.get('lib'),lib.attrib.get('part')) != (s['library'],s['symbol_name']):
        failures.append({'reference': ref, 'library_source': 'mismatch'})

schematic = (ROOT / 'OrangePi_Zero3W_Analog_FX_RevA.kicad_sch').read_text()

def parse_sexpr(text):
    stack = []
    roots = []
    for token in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+', text):
        if token == '(':
            child = []
            (stack[-1] if stack else roots).append(child)
            stack.append(child)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    assert not stack
    return roots[0]

def children(node, tag):
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]

def one(node, tag):
    found = children(node, tag)
    return found[0] if found else None

def pins_by_unit(symbol):
    result = {}
    for sub in children(symbol, 'symbol'):
        unit = int(sub[1].rsplit('_', 2)[1])
        for pin in children(sub, 'pin'):
            number = one(pin, 'number')[1]
            result[number] = {'name': one(pin, 'name')[1], 'type': pin[1], 'unit': unit}
    return result

document = parse_sexpr(schematic)
cache = {s[1]: s for s in children(one(document, 'lib_symbols'), 'symbol')}
for name in ('CS4282P', 'OPA1654'):
    mapping = json.loads((ROOT/'symbols'/f'{name}_pin_mapping.json').read_text())
    expected = {p['datasheet_pin_number']: {'name':p['kicad_pin_name'], 'type':p['electrical_type'], 'unit':p['kicad_unit']} for p in mapping['pins']}
    actual_cache = pins_by_unit(cache[mapping['library_id']])
    local_library = parse_sexpr((ROOT/'symbols'/f'{name}.kicad_sym').read_text())
    actual_library = pins_by_unit(children(local_library, 'symbol')[0])
    if expected != actual_cache or expected != actual_library:
        failures.append({'custom_symbol': name, 'pin_function_name_type_unit_mapping': 'mismatch'})
placed = children(document, 'symbol')
actual_units = []
actual_dnp = []
for s in placed:
    props = {p[1]:p[2] for p in children(s,'property')}
    lib_id = one(s,'lib_id')[1]
    if lib_id.startswith('Project_'):
        actual_units.append((props['Reference'],int(one(s,'unit')[1]),lib_id))
    if one(s,'dnp')[1] == 'yes':
        actual_dnp.append(props['Reference'])
expected_units = [(s['reference'],s['unit'],s['library']+':'+s['symbol_name']) for s in spec['symbols'] if s['library'].startswith('Project_')]
if sorted(actual_units) != sorted(expected_units):
    failures.append({'placed_custom_units': 'mismatch'})
if sorted(actual_dnp) != sorted(p['reference'] for p in spec['dnp']):
    failures.append({'dnp_references': 'mismatch', 'actual': actual_dnp})
footprints = re.findall(r'\(property "Footprint" "([^"]*)"', schematic)
if any(footprints):
    failures.append({'schematic': 'nonempty footprint property'})
if 'PWR_FLAG' in schematic:
    failures.append({'schematic': 'unexpected automatic power flag'})
if len(re.findall(r'\(no_connect\b',schematic)) != len(spec['no_connect']):
    failures.append({'schematic': 'no-connect marker count mismatch'})
expected_hashes = {
    'OrangePi_Zero3W_Analog_FX_RevA.kicad_pcb': '9732c37867cd081621490a6345db7caeb4599f087175afcdd57d0df064127de4',
    'CS4282P_IMPLEMENTATION_PLAN.md': 'cf5aaaf36ebdaed94e3a257e69ea2840f4e663c362129ddf98b8d1ac7ca219b6',
}
hashes = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in expected_hashes}
for name, digest in hashes.items():
    if digest != expected_hashes[name]:
        failures.append({'protected_file': name, 'hash_changed': digest})
result = {
    'status': 'PASS' if not failures else 'FAIL',
    'physical_components': len(components),
    'expected_named_nets': len(expected_nets),
    'verified_connected_pins': sum(len(n) for n in expected_nets.values()),
    'verified_unused_pins': len(actual_unused),
    'custom_symbol_pins_verified': 63,
    'custom_symbol_unit_instances': len(actual_units),
    'footprint_fields_empty': not any(footprints),
    'no_connect_markers': len(re.findall(r'\(no_connect\b',schematic)),
    'dnp_flags': len(re.findall(r'\(dnp yes\)',schematic)),
    'protected_file_hashes': hashes,
    'failures': failures,
}
(OUT/'CS4282P_CORE_CONNECTIVITY_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
raise SystemExit(0 if not failures else 1)
