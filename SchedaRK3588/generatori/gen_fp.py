"""Footprint generati della scheda RK3588: python3 gen_fp.py ../progetto-kicad/Scheda.pretty

1. Rockchip_FCBGA-1088_23x23mm_P0.65mm: package FCBGA1088L 23x23 mm, griglia 34x34 passo 0.65 mm (righe A-AP senza I, O, Q, S, X, Z),
   1088 sfere da 0.36 mm (datasheet RK3588 Rev 1.1, par. 1.2/2.3). Sfere dalla ball map Rockchip (rk3588_balls.json), vista dall'alto
   con A1 in alto a sinistra, righe lungo Y e colonne lungo X come nel footprint EasyEDA di LCSC C5156490 (stesse 1088 posizioni).
   Pad NSMD da 0.30 mm (via-in-pad 0.25/0.15, piste da 5 mil tra le sfere), come per la RK3568.
2. Samtec_QTH-060-07-L-D-A_2x60_P0.5mm: header Q Strip lato sotto. EasyEDA/LCSC non ha il footprint del QTH-060-07 (C5852185):
   è ricavato dal QSH-060-01-L-D-A di EasyEDA (C5199901) con le stesse posizioni dei pin, che si accoppiano pin su pin.
   DA VERIFICARE sul disegno Samtec QTH-xxx-xx-x-D-A (passo tra le file, barre di massa e fori di allineamento) prima del PCB.
"""
import json
import os
import re
import sys
import uuid

SC = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
BALLS = json.load(open(os.path.join(SC, "rk3588_balls.json")))
ROWS = ["A", "B", "C", "D", "E", "F", "G", "H", "J", "K", "L", "M", "N", "P", "R", "T", "U", "V", "W", "Y",
        "AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH", "AJ", "AK", "AL", "AM", "AN", "AP"]
P, BODY, PAD = 0.65, 23.0, 0.30
U = lambda: str(uuid.uuid4())
NAME = "Rockchip_FCBGA-1088_23x23mm_P0.65mm"


def line(x1, y1, x2, y2, layer, w):
    return (f'\t(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) '
            f'(layer "{layer}") (uuid "{U()}"))')


def text_prop(name, val, x, y, layer, hide=False, size=1.0):
    h = " (hide yes)" if hide else ""
    return (f'\t(property "{name}" "{val}" (at {x} {y} 0) (layer "{layer}"){h} (uuid "{U()}") '
            f'(effects (font (size {size} {size}) (thickness 0.15))))')


h = BODY / 2
items = [f'(footprint "{NAME}"', '\t(version 20260206)', '\t(generator "pcbnew")', '\t(generator_version "10.0")', '\t(layer "F.Cu")',
         text_prop("Reference", "REF**", 0, -h - 1.2, "F.SilkS"),
         text_prop("Value", NAME, 0, h + 1.2, "F.Fab"),
         text_prop("Datasheet", "", 0, 0, "F.Fab", hide=True, size=1.27),
         text_prop("Description", "Rockchip RK3588 FCBGA1088L 23x23 mm passo 0.65 mm", 0, 0, "F.Fab", hide=True, size=1.27),
         text_prop("LCSC", "C5156490", 0, 0, "F.Fab", hide=True, size=1.27),
         '\t(attr smd)', '\t(duplicate_pad_numbers_are_jumpers no)']
c = 1.0
items += [line(-h + c, -h, h, -h, "F.Fab", 0.1), line(h, -h, h, h, "F.Fab", 0.1), line(h, h, -h, h, "F.Fab", 0.1),
          line(-h, h, -h, -h + c, "F.Fab", 0.1), line(-h, -h + c, -h + c, -h, "F.Fab", 0.1)]
s, k = h + 0.11, 1.5
for sx in (-1, 1):
    for sy in (-1, 1):
        if sx == -1 and sy == -1:
            continue
        items += [line(sx * s, sy * s, sx * (s - k), sy * s, "F.SilkS", 0.12), line(sx * s, sy * s, sx * s, sy * (s - k), "F.SilkS", 0.12)]
items += [line(-s, -s + k, -s, -s, "F.SilkS", 0.12), line(-s, -s, -s + k, -s, "F.SilkS", 0.12),
          f'\t(fp_circle (center {-s - 0.6:.3f} {-s - 0.6:.3f}) (end {-s - 0.35:.3f} {-s - 0.6:.3f}) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS") (uuid "{U()}"))']
cy = h + 0.5
items += [line(-cy, -cy, cy, -cy, "F.CrtYd", 0.05), line(cy, -cy, cy, cy, "F.CrtYd", 0.05), line(cy, cy, -cy, cy, "F.CrtYd", 0.05),
          line(-cy, cy, -cy, -cy, "F.CrtYd", 0.05)]
items.append(f'\t(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))')


def rc(ball):
    m = re.match(r"([A-Z]+)(\d+)$", ball)
    return ROWS.index(m.group(1)), int(m.group(2))


n = 0
for ball in sorted(BALLS, key=rc):
    r, col = rc(ball)
    x, y = (col - 17.5) * P, (r - 16.5) * P
    items.append(f'\t(pad "{ball}" smd circle (at {x:.4f} {y:.4f}) (size {PAD} {PAD}) (layers "F.Cu" "F.Paste" "F.Mask") (uuid "{U()}"))')
    n += 1
assert n == 1088
items += ["\t(embedded_fonts no)", ")"]
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, NAME + ".kicad_mod"), "w").write("\n".join(items) + "\n")

# ---------------- QTH-060-07-L-D-A dal QSH-060-01-L-D-A ------------------------------------------------------------------------
q = open(os.path.join(OUT, "Samtec_QSH-060-01-L-D-A_2x60_P0.5mm.kicad_mod")).read()
q = q.replace('"Samtec_QSH-060-01-L-D-A_2x60_P0.5mm"', '"Samtec_QTH-060-07-L-D-A_2x60_P0.5mm"', 1)
q = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "QTH-060-07-L-D-A (da QSH-060, DA VERIFICARE)"', q, count=1)
q = re.sub(r'\(uuid "[0-9a-f-]+"\)', lambda m: f'(uuid "{U()}")', q)
open(os.path.join(OUT, "Samtec_QTH-060-07-L-D-A_2x60_P0.5mm.kicad_mod"), "w").write(q)
print("pad:", n)
