"""Foglio KiCad 10 'DDR' della scheda RK3588: 2x Samsung K4UCE3Q4AB-MGCL (LPDDR4X 64 Gb x32 dual channel = 8 GB ciascuna, 16 GB),
4 canali x16 come la Radxa ROCK 5B v1.45 (pagina 4). Serie 4xx."""
import os
import re
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet, multi_symbol, place_multi
from kilib import LIBNAME
from comune import GP, RAILS, C0402, C0603, EE, caps

PRJ = sys.argv[1]

# ---------------- ballout LPDDR4/4X 200 sfere x32 dual channel (JEDEC JESD209-4, uguale al simbolo LPDDR4_200P della ROCK 5B) ------
CH = {  # segnale: (sfera canale a, sfera canale b)
    "DQ0": ("B2", "AA2"), "DQ1": ("C2", "Y2"), "DQ2": ("E2", "V2"), "DQ3": ("F2", "U2"), "DQ4": ("F4", "U4"), "DQ5": ("E4", "V4"),
    "DQ6": ("C4", "Y4"), "DQ7": ("B4", "AA4"), "DQS0_t": ("D3", "W3"), "DQS0_c": ("E3", "V3"), "DMI0": ("C3", "Y3"),
    "DQ8": ("B11", "AA11"), "DQ9": ("C11", "Y11"), "DQ10": ("E11", "V11"), "DQ11": ("F11", "U11"), "DQ12": ("F9", "U9"),
    "DQ13": ("E9", "V9"), "DQ14": ("C9", "Y9"), "DQ15": ("B9", "AA9"), "DQS1_t": ("D10", "W10"), "DQS1_c": ("E10", "V10"),
    "DMI1": ("C10", "Y10"), "CA0": ("H2", "R2"), "CA1": ("J2", "P2"), "CA2": ("H9", "R9"), "CA3": ("H10", "R10"), "CA4": ("H11", "R11"),
    "CA5": ("J11", "P11"), "CK_t": ("J8", "P8"), "CK_c": ("J9", "P9"), "CKE0": ("J4", "P4"), "CKE1": ("J5", "P5"), "CKE2_NC": ("K8", "N8"),
    "CS0": ("H4", "R4"), "CS1": ("H3", "R3"), "CS2_NC": ("K5", "N5"), "ODT_CA": ("G2", "T2")}
OTHER = {"A5": "ZQ0", "A8": "ZQ1", "G11": "ZQ2_NC", "T11": "RESET_n"}
DNU = ["A1", "A2", "A11", "A12", "B1", "B12", "AA1", "AA12", "AB1", "AB2", "AB11", "AB12"]
VDD1 = ["F1", "F12", "G4", "G9", "T4", "T9", "U1", "U12"]
VDD2 = ["A4", "A9", "F5", "F8", "H1", "H5", "H8", "H12", "K1", "K3", "K10", "K12", "N1", "N3", "N10", "N12", "R1", "R5", "R8", "R12",
        "U5", "U8", "AB4", "AB9"]
VDDQ = ["B3", "B5", "B8", "B10", "D1", "D5", "D8", "D12", "F3", "F10", "U3", "U10", "W1", "W5", "W8", "W12", "AA3", "AA5", "AA8", "AA10"]
VSS = ["A3", "A10", "C1", "C5", "C8", "C12", "D2", "D4", "D9", "D11", "E1", "E5", "E8", "E12", "G1", "G3", "G5", "G8", "G10", "G12",
       "J1", "J3", "J10", "J12", "K2", "K4", "K9", "K11", "N2", "N4", "N9", "N11", "P1", "P3", "P10", "P12", "T1", "T3", "T5", "T8",
       "T10", "T12", "V1", "V5", "V8", "V12", "W2", "W4", "W9", "W11", "Y1", "Y5", "Y8", "Y12", "AB3", "AB5", "AB8", "AB10"]
BALL = {}
for sg, (a, b) in CH.items():
    BALL[a], BALL[b] = sg + "_a", sg + "_b"
BALL.update(OTHER)
BALL.update({b: "DNU" for b in DNU})
BALL.update({b: "VDD1" for b in VDD1})
BALL.update({b: "VDD2" for b in VDD2})
BALL.update({b: "VDDQ" for b in VDDQ})
BALL.update({b: "VSS" for b in VSS})
assert len(BALL) == 200
# controllo con il simbolo EasyEDA di LCSC C29073172 (stesse sfere; stessi nomi per segnali e alimentazioni)
EEP = EE["K4UCE3Q4AB-MGCL"]["pins"]
assert set(EEP) == set(BALL)
for b, n in BALL.items():
    e = EEP[b].replace("1)/2)", "")
    if n in ("VDD1", "VDD2", "VDDQ", "VSS", "DNU"):
        assert e.startswith(n), (b, n, e)
    elif "_NC" not in n:
        assert e.lower() == n.lower(), (b, n, e)

sig = [(b, n) for b, n in BALL.items() if not re.match(r"(VDD|VSS|DNU)", n)]
pwr = [(b, n) for b, n in BALL.items() if re.match(r"(VDD|VSS|DNU)", n)]
def key(t):
    m = re.match(r"([A-Za-z]+)(\d*)_?(.*)$", t[1])
    return (t[1].endswith("_b"), m.group(1), int(m.group(2) or 0), m.group(3))
sig.sort(key=key)
pwr.sort(key=lambda t: (t[1], t[0]))
DR_SYM, DR_PINS = multi_symbol(LIBNAME, "K4UCE3Q4AB-MGCL", [sig, pwr], "Samsung LPDDR4X 64 Gb x32 dual channel, FBGA-200 10x15 mm",
                               w=17.78, titles=["SEGNALI (canale a | canale b)", "ALIMENTAZIONI"])

m = Sheet("DDR", "ddr.kicad_sch", 400, 3, RAILS, GP, paper="A1")
m.add_sym(f"{LIBNAME}:K4UCE3Q4AB-MGCL", DR_SYM)
for k in ["Device:R", "Device:C"]:
    m.std(k)
R0402 = "Resistor_SMD:R_0402_1005Metric"
FP = EE["K4UCE3Q4AB-MGCL"]["footprint"]

m.text("DDR: 2x Samsung K4UCE3Q4AB-MGCL (LCSC C29073172), LPDDR4X 4266 MT/s, 64 Gb x32 = 8 GB ciascuna, 16 GB su 4 canali x16. Topologia come Radxa ROCK 5B v1.45 pag. 4. Serie 4xx.", 20, 15)
m.text("U401: canale a = DDR_CH0_*_A, canale b = DDR_CH0_*_B. U402: canale a = DDR_CH1_*_C, canale b = DDR_CH1_*_D. Due rank (CS0/CS1, CKE0/CKE1). DQ/DQS/DMI/CA collegati per nome come la ROCK 5B (il loader Rockchip conosce la mappa).", 20, 21)
m.text("VDD1 1.8 V = VCC1V8_PMU_DDR_S3, VDD2 1.1 V = VDD2_DDR_S3 (BUCK6), VDDQ 0.6 V = VDDQ_DDR_S0 (BUCK9, LPDDR4X). ZQ0/ZQ1 240R 1% a VDDQ, ODT_CA 10k a VDD2, CKE con 49.9R vicino alla DRAM, RESET_n comune con 1 nF DNP.", 20, 27)
R = {"n": 1}
Cn = {"n": 1}


def chip(ref, chn, sa, sb, x, y):
    def net(num, nm):
        n = BALL[num]
        if n in ("VDD1",):
            return "VCC1V8_PMU_DDR_S3"
        if n == "VDD2":
            return "VDD2_DDR_S3"
        if n == "VDDQ":
            return "VDDQ_DDR_S0"
        if n == "VSS":
            return "GND_D"
        if n == "DNU" or n.endswith("_NC_a") or n.endswith("_NC_b") or n == "ZQ2_NC":
            return "NC"
        if n == "RESET_n":
            return "DDR_RESET"
        if n in ("ZQ0", "ZQ1"):
            return f"{ref}_{n}"
        sg, side = n.rsplit("_", 1)
        sub = sa if side == "a" else sb
        if sg == "ODT_CA":
            return f"{ref}_ODT_{side}"
        if sg in ("CKE0", "CKE1"):
            return f"{ref}_{sg}_{side}"
        s2 = {"DQS0_t": "DQS0P", "DQS0_c": "DQS0N", "DQS1_t": "DQS1P", "DQS1_c": "DQS1N", "DMI0": "DM0", "DMI1": "DM1",
              "CK_t": "CK", "CK_c": "CKB"}.get(sg, sg)
        s2 = re.sub(r"^CA(\d)$", r"A\1", s2)
        return f"DDR_{chn}_{s2}_{sub}"
    place_multi(m, f"{LIBNAME}:K4UCE3Q4AB-MGCL", ref, "K4UCE3Q4AB-MGCL", FP, DR_PINS, net, {1: (x, y), 2: (x + 110, y - 20)},
                mpn="K4UCE3Q4AB-MGCL", lcsc="C29073172")
    full = f"U{400 + int(ref[1:])}"
    X, Y = x + 200, y - 110
    m.text(f"{full}: CKE 49.9R 1% serie vicino alla DRAM, ODT_CA 10k a VDD2, ZQ0/ZQ1 240R 1% a VDDQ (ROCK 5B R3801-R3810).", X - 10, Y - 10)
    items = []
    for side, sub in (("a", sa), ("b", sb)):
        for k in ("CKE0", "CKE1"):
            items.append((f"R{R['n']}", "49.9R 1%", f"DDR_{chn}_{k}_{sub}", f"{ref}_{k}_{side}", R0402)); R["n"] += 1
        items.append((f"R{R['n']}", "10k", f"{ref}_ODT_{side}", "VDD2_DDR_S3", None)); R["n"] += 1
    for z in ("ZQ0", "ZQ1"):
        items.append((f"R{R['n']}", "240R 1%", f"{ref}_{z}", "VDDQ_DDR_S0", R0402)); R["n"] += 1
    caps(m, items, X, Y)
    Y += 45
    m.text(f"Disaccoppiamento {full} (ROCK 5B C3800-C3842, 0201 -> 0402 sotto il BGA): VDD1 2x10uF + 7x100nF, VDD2 22uF + 2x10uF + 2x1uF + 10x100nF, VDDQ 22uF + 2x10uF + 2x1uF + 14x100nF.", X - 10, Y - 10)
    dl = [("10uF", "VCC1V8_PMU_DDR_S3")] * 2 + [("100nF", "VCC1V8_PMU_DDR_S3")] * 7 + \
         [("22uF", "VDD2_DDR_S3"), ("10uF", "VDD2_DDR_S3"), ("10uF", "VDD2_DDR_S3"), ("1uF", "VDD2_DDR_S3"), ("1uF", "VDD2_DDR_S3")] + \
         [("100nF", "VDD2_DDR_S3")] * 10 + \
         [("22uF", "VDDQ_DDR_S0"), ("10uF", "VDDQ_DDR_S0"), ("10uF", "VDDQ_DDR_S0"), ("1uF", "VDDQ_DDR_S0"), ("1uF", "VDDQ_DDR_S0")] + \
         [("100nF", "VDDQ_DDR_S0")] * 14
    items = []
    for v, n in dl:
        items.append((f"C{Cn['n']}", v, n, "GND_D", C0603 if v in ("22uF", "10uF") else C0402)); Cn["n"] += 1
    caps(m, items, X, Y, cols=12)


chip("U1", "CH0", "A", "B", 90, 200)
chip("U2", "CH1", "C", "D", 90, 480)
m.C(f"C{Cn['n']}", "1nF", 420, 720, "DDR_RESET", "GND_D", dnp=True)
m.text("C DNP su DDR_RESET (anti-ESD, ROCK 5B C3844/C9314 DNP).", 400, 708)
print("porte:", m.write(PRJ, 142.24, 40.64, f"{PRJ}/{LIBNAME}.kicad_sym"))
