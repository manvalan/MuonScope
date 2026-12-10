"""Ritocchi dopo la generazione dei fogli (come add_flags.py della RK3568):
1. rail usati da un solo foglio: etichetta gerarchica -> etichetta locale, tolti pin, filo ed etichetta nel foglio radice;
2. controllo: nessuna etichetta locale con lo stesso nome in due fogli (sarebbero net diverse senza volerlo);
3. PWR_FLAG sulle net alimentate solo da pin passivi/unspecified dove l'ERC le chiede;
4. matrice ERC del progetto: pin unspecified (simboli EasyEDA/MIKILAB) OK con tutto tranne no_connect."""
import json
import os
import re
import sys
import uuid
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kilib import extract, PROJ, ROOT_UUID

D = sys.argv[1]
U = lambda: str(uuid.uuid4())
rp = f"{D}/{PROJ}.kicad_sch"
root = open(rp).read()
sheets = re.findall(r'\(property "Sheetfile" "([^"]+)"', root)

# ---------------- 1. rail usati da un solo foglio --------------------------------------------------------------------------------------
users = defaultdict(list)
for f in sheets:
    for n in set(re.findall(r'\(hierarchical_label "([^"]+)"', open(f"{D}/{f}").read())):
        users[n].append(f)
single = sorted(n for n, fs in users.items() if len(fs) == 1)
for n in single:
    f = users[n][0]
    t = open(f"{D}/{f}").read()
    t = re.sub(r'\(hierarchical_label "%s" \(shape [a-z]+\)' % re.escape(n), f'(label "{n}"', t)
    t = re.sub(r'(\(label "%s" \(at [-\d.]+ [-\d.]+ \d+\)) \(effects \(font \(size 1.27 1.27\)\) \(justify (left|right)\)\)' % re.escape(n),
               r'\1 (effects (font (size 1.27 1.27)) (justify \2 bottom))', t)
    open(f"{D}/{f}", "w").write(t)
    m = re.search(r'\(pin "%s" passive \(at ([\d.]+) ([\d.]+) 180\) \(uuid "[^"]+"\) \(effects \(font \(size 1.27 1.27\)\) \(justify left\)\)\)' % re.escape(n), root)
    x, y = float(m.group(1)), float(m.group(2))
    root = root.replace(m.group(0), "")
    root = re.sub(r'\(wire \(pts \(xy %.2f %.2f\) \(xy %.2f %.2f\)\) \(stroke \(width 0\) \(type default\)\) \(uuid "[^"]+"\)\)\n?\t?' % (x, y, x - 5.08, y), "", root)
    root = re.sub(r'\(label "%s" \(at %.2f %.2f 180\) [^\n]*?\(uuid "[^"]+"\)\)\n?\t?' % (re.escape(n), x - 5.08, y), "", root)
open(rp, "w").write(root)
print("rail locali (un solo foglio):", single)

# ---------------- 2. etichette locali in piu fogli --------------------------------------------------------------------------------------
loc = defaultdict(set)
for f in sheets:
    for n in set(re.findall(r'\(label "([^"]+)"', open(f"{D}/{f}").read())):
        loc[n].add(f)
dup = {n: sorted(fs) for n, fs in loc.items() if len(fs) > 1}
if dup:
    raise SystemExit(f"etichette locali con lo stesso nome in piu fogli (net separate): {dup}")

# ---------------- 3. PWR_FLAG ---------------------------------------------------------------------------------------------------------
FLAG = extract("power", "PWR_FLAG")
WANT = {"alimentazione.kicad_sch": ["VIN_STACK", "GND_D", "VCC4V0_SYS"],
        "pmic.kicad_sch": ["VCC_3V3_S3", "VCC_3V3_S0"],
        "gnss.kicad_sch": ["BCKP_3V"]}
n = 0
for fname, nets in WANT.items():
    if not nets:
        continue
    t = open(f"{D}/{fname}").read()
    if '"power:PWR_FLAG"' not in t:
        t = t.replace("(lib_symbols ", "(lib_symbols " + FLAG + " ", 1)
    i = root.find(f'"Sheetfile" "{fname}"')
    j = root.rfind("(sheet ", 0, i)
    path = f"/{ROOT_UUID}/" + re.search(r'\(uuid "([0-9a-f-]+)"\)', root[j:i]).group(1)
    out = []
    for k, net in enumerate(nets):
        n += 1
        x, y = 20.32 + 20.32 * k, 30.48 + 5.08
        lab = (f'(global_label "{net}" (shape passive) (at {x:.2f} {y + 5.08:.2f} 270) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify right)) (uuid "{U()}"))'
               if net == "GND_D" else
               f'(hierarchical_label "{net}" (shape passive) (at {x:.2f} {y + 5.08:.2f} 270) (effects (font (size 1.27 1.27)) (justify right)) (uuid "{U()}"))'
               if f'(hierarchical_label "{net}"' in t else
               f'(label "{net}" (at {x:.2f} {y + 5.08:.2f} 270) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid "{U()}"))')
        out.append(f'(wire (pts (xy {x:.2f} {y:.2f}) (xy {x:.2f} {y + 5.08:.2f})) (stroke (width 0) (type default)) (uuid "{U()}"))')
        out.append(lab)
        out.append(f'(symbol (lib_id "power:PWR_FLAG") (at {x:.2f} {y:.2f} 0) (unit 1) (body_style 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes) (dnp no) (uuid "{U()}") '
                   f'(property "Reference" "#FLG0{n:02d}" (at {x:.2f} {y - 1.9:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) '
                   f'(property "Value" "PWR_FLAG" (at {x:.2f} {y - 3.81:.2f} 0) (effects (font (size 1.27 1.27)))) '
                   f'(property "Footprint" "" (at {x:.2f} {y:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) '
                   f'(property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) '
                   f'(property "Description" "" (at {x:.2f} {y:.2f} 0) (hide yes) (effects (font (size 1.27 1.27)))) '
                   f'(pin "1" (uuid "{U()}")) (instances (project "{PROJ}" (path "{path}" (reference "#FLG0{n:02d}") (unit 1)))))')
    t = t.rstrip()
    t = t[:t.rfind("(embedded_fonts no)")] + " ".join(out) + " (embedded_fonts no))"
    open(f"{D}/{fname}", "w").write(t)
print("flag:", n)

# ---------------- 4. matrice ERC ------------------------------------------------------------------------------------------------------
pro = f"{D}/{PROJ}.kicad_pro"
d = json.load(open(pro))
pm = d["erc"]["pin_map"]
UNSPEC, NOCONN = 6, 11
for k in range(12):
    if k != NOCONN:
        pm[UNSPEC][k] = pm[k][UNSPEC] = 0
json.dump(d, open(pro, "w"), indent=2)
print("ERC: unspecified OK")
