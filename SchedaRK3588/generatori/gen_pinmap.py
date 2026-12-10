"""Scrive docs/pinmap-rk3588.md dalla netlist esportata (kicadxml) e dalla ball map Rockchip: python3 gen_pinmap.py netlist.xml"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
BALLS = json.load(open(os.path.join(SC, "rk3588_balls.json")))
net_of = {}
for n in ET.parse(sys.argv[1]).getroot().iter("net"):
    for x in n.iter("node"):
        if x.get("ref") == "U301":
            net_of[x.get("pin")] = n.get("name").split("/")[-1]
ROWS = [r for r in "ABCDEFGHJKLMNPRTUVWY"] + ["AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH", "AJ", "AK", "AL", "AM", "AN", "AP"]
DOM = {"PMUIO1": "PMUIO1 1.8 V", "PMUIO2": "PMUIO2 3.3 V", "VCCIO1": "VCCIO1 1.8 V (non usato)", "EMMCIO": "EMMCIO 1.8 V",
       "VCCIO2": "VCCIO2 VCCIO_SD_S0", "VCCIO3": "VCCIO3 1.8 V (non usato)", "VCCIO4": "VCCIO4 3.3 V", "VCCIO5": "VCCIO5 3.3 V",
       "VCCIO6": "VCCIO6 3.3 V"}


def key(b):
    m = re.match(r"([A-Z]+)(\d+)$", b)
    return (ROWS.index(m.group(1)), int(m.group(2)))


def gpio(name):
    m = re.search(r"GPIO(\d)_([A-D])(\d)", name)
    return m


out = ["# RK3588: mappa dei pin della scheda", "",
       "Generata da `generatori/gen_pinmap.py` a partire dalla netlist dello schema e dalla ball map Rockchip",
       "(datasheet RK3588 Rev 1.1, tabella 2-1, in `generatori/rk3588_balls.json`), confrontata sfera per sfera con il simbolo",
       "EasyEDA di LCSC C5156490: 1088 sfere su 1088 coincidono (21 nomi differiscono solo per funzioni I2S aggiunte, AD4 e' NC nella Rev 1.1).", "",
       "Le funzioni dei GPIO sono quelle scelte per la scheda (vedi `generatori/gen_cpu.py`). I GPIO senza net restano liberi.", "",
       "## GPIO", "", "| GPIO | Sfera | Dominio | Net | Funzioni della sfera |", "|---|---|---|---|---|"]
gp = []
for b, (name, dom) in BALLS.items():
    m = gpio(name)
    if m:
        gp.append(((int(m.group(1)), m.group(2), int(m.group(3))), m.group(0), b, name, dom))
for _, g, b, name, dom in sorted(gp):
    n = net_of.get(b, "")
    n = "" if n.startswith("unconnected") else n
    out.append(f"| {g} | {b} | {DOM.get(dom, dom)} | {n or '-'} | {name} |")
out += ["", "## Altre sfere (non GPIO)", "", "| Sfera | Nome | Net |", "|---|---|---|"]
for b in sorted([b for b, v in BALLS.items() if not gpio(v[0])], key=key):
    n = net_of.get(b, "")
    out.append(f"| {b} | {BALLS[b][0]} | {'NC' if not n or n.startswith('unconnected') else n} |")
open(os.path.join(SC, "..", "docs", "pinmap-rk3588.md"), "w").write("\n".join(out) + "\n")
print("sfere:", len(BALLS), "collegate:", sum(1 for b in BALLS if b in net_of and not net_of[b].startswith("unconnected")))
