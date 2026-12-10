"""Foglio KiCad 10 'Alimentazione' della scheda RK3588: jack 12 V, strip di potenza dello stack, eFuse TPS259474L, buck MP8759GD
4.04 V (PMIC) e 5.15 V (USB, ventola), buck TPS563201 3.3 V per lo slot M.2, ventola. Serie 1xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet
from comune import GP, RAILS, C0603, C0805, C1206, R0603, ee_part, own_part, caps

PRJ = sys.argv[1]
s = Sheet("Alimentazione", "alimentazione.kicad_sch", 100, 5, RAILS, GP, paper="A2")
for k in ["Device:R", "Device:C", "Device:L", "Device:D_Schottky", "Device:D_TVS", "Device:LED", "Transistor_FET:Q_NMOS_GSD",
          "Connector_Generic:Conn_02x05_Odd_Even", "Connector_Generic:Conn_01x02"]:
    s.std(k)
cnt = {"R": 1, "C": 1, "L": 1, "D": 1}


def nxt(k):
    v = cnt[k]
    cnt[k] += 1
    return f"{k}{v}"


L1265 = "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm"
MP, MP_FP, MP_LCSC = ee_part(s, "MP8759GD", left=lambda n: n in ("VIN", "EN", "MODE", "VCC", "PG"), desc="MPS MP8759 buck sincrono 26 V 8 A")
EF, EF_FP, EF_LCSC = ee_part(s, "TPS259474LRPWR", left=lambda n: n in ("IN", "EN/UVLO", "OVLO/OVCSEL", "DVDT", "ILM", "ITIMER"),
                             desc="TI TPS259474L eFuse 2.7-23 V 5.5 A")
JACK_FP = s.mik("DC-005", "DC-005-5A-2.0")[1]   # footprint MIKILAB; simbolo di progetto (quello MIKILAB e' in formato 2021)
JACK_ID = own_part(s, "DC-005-5A-2.0", [("1", "+ (centrale)", "R"), ("2", "- (manicotto)", "R"), ("3", "- (switch)", "R")], "XKB DC-005-5A-2.0 jack 5.5x2.0 mm 5 A")
BK_ID, BK_FP = s.mik("TPS563201DDCR")

s.text("ALIMENTAZIONE (note BOM par. 4): il 12 V entra da un solo jack (di solito sul master) e sale lungo lo stack sulla strip 2x5 2.54 mm (5 pin 12 V + 5 GND, 3 A per pin). Serie 1xx.", 20, 15)
s.text("Ogni scheda: eFuse TPS259474L 4 A (un nodo in corto non spegne gli altri) -> VIN_12V -> MP8759GD 4.04 V (VCC4V0_SYS, ingresso PMIC) e 5.15 V (VCC5V0_SYS, VBUS USB e ventola).", 20, 21)
s.text("Il VIN_SYS del connettore BUS_POWER MikiLab NON alimenta la scheda (1.5 A non bastano): vedi foglio Bus MikiLab.", 20, 27)

# ---------------- ingresso -----------------------------------------------------------------------------------------------------------
X, Y = 40, 60
s.text("J101 jack DC-005 5 A (LCSC C381116), centrale positivo. J102 strip di potenza dello stack (Samtec ESQ-105 pin lunghi, passante: stesso VIN_STACK sopra e sotto).", X - 10, Y - 12)
s.place(JACK_ID, "J1", "DC-005-5A-2.0", JACK_FP, X, Y + 10, {"1": "VIN_STACK", "2": "GND_D", "3": "GND_D"}, mpn="DC-005-5A-2.0", lcsc="C381116")
s.place("Connector_Generic:Conn_02x05_Odd_Even", "J2", "ESQ-105 12V stack", "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical", X + 45, Y + 12,
        {str(i): ("VIN_STACK" if i % 2 else "GND_D") for i in range(1, 11)}, mpn="ESQ-105-xx-G-D")
s.place("Device:D_TVS", nxt("D"), "SMBJ15A", "Diode_SMD:D_SMB", X + 80, Y + 10, {"1": "VIN_STACK", "2": "GND_D"}, mpn="SMBJ15A")
caps(s, [(nxt("C"), "22uF/25V", "VIN_STACK", "GND_D", C1206), (nxt("C"), "100nF/50V", "VIN_STACK", "GND_D", None)], X + 95, Y)

# ---------------- eFuse --------------------------------------------------------------------------------------------------------------
X, Y = 40, 120
s.text("U101 eFuse TPS259474L (VQFN-10 2x2, latch-off): ILM 825R = 4.0 A (I = 3334/R), UVLO 470k/62k = 10.3 V, OVLO 470k/39k = 15.7 V, dVdT 22 nF (circa 1.5 ms), ITIMER 4.7 nF.", X - 10, Y - 12)
s.place(EF, "U1", "TPS259474LRPWR", EF_FP, X + 20, Y + 20, {"IN": "VIN_STACK", "OUT": "VIN_12V", "EN/UVLO": "EF_UVLO", "OVLO/OVCSEL": "EF_OVLO",
                                                         "DVDT": "EF_DVDT", "ILM": "EF_ILM", "ITIMER": "EF_ITIMER", "PG/AUXOFF": "EF_PG",
                                                         "PGTH/~{FLT}": "EF_FLT_L", "GND": "GND_D"}, mpn="TPS259474LRPWR", lcsc=EF_LCSC)
caps(s, [(nxt("R"), "470k 1%", "VIN_STACK", "EF_UVLO", None), (nxt("R"), "62k 1%", "EF_UVLO", "GND_D", None),
         (nxt("R"), "470k 1%", "VIN_STACK", "EF_OVLO", None), (nxt("R"), "39k 1%", "EF_OVLO", "GND_D", None),
         (nxt("C"), "22nF", "EF_DVDT", "GND_D", None), (nxt("R"), "825R 1%", "EF_ILM", "GND_D", None),
         (nxt("C"), "4.7nF", "EF_ITIMER", "GND_D", None), (nxt("R"), "100k", "VIN_12V", "EF_PG", None),
         (nxt("R"), "100k", "VIN_12V", "EF_FLT_L", None)], X + 65, Y, cols=9)
caps(s, [(nxt("C"), "22uF/25V", "VIN_12V", "GND_D", C1206), (nxt("C"), "22uF/25V", "VIN_12V", "GND_D", C1206),
         (nxt("C"), "100nF/50V", "VIN_12V", "GND_D", None)], X + 65, Y + 25)
s.place("Device:LED", nxt("D"), "verde", "LED_SMD:LED_0603_1608Metric", X + 110, Y + 45, {"1": "EF_LED_K", "2": "VIN_12V"})
s.R(nxt("R"), "10k", X + 125, Y + 45, "EF_LED_K", "GND_D")
s.text("LED VIN_12V presente (dopo l'eFuse).", X + 100, Y + 35)

# ---------------- BUCK_EN ------------------------------------------------------------------------------------------------------------
X, Y = 40, 200
s.text("BUCK_EN abilita i due MP8759. Master (M): 510k da VIN_12V e 100k a GND = 2.0 V (acceso all'arrivo del 12 V). Nodo (N): 510k DNP, BUCK_EN = PWR_EN dello stack", X - 10, Y - 12)
s.text("dalla scheda sotto (0R sul foglio Stack): il master accende i nodi in sequenza. Soglia EN MP8759 1.2 V, massimo 20 V.", X - 10, Y - 7)
caps(s, [(nxt("R"), "510k (M)", "VIN_12V", "BUCK_EN", None), (nxt("R"), "100k", "BUCK_EN", "GND_D", None),
         (nxt("C"), "100nF", "BUCK_EN", "GND_D", None)], X, Y + 5)


def mp8759(ref, rail, rtop, rbot, X, Y, tag):
    s.text(f"{ref.replace('U', 'U1')} MP8759GD -> {rail}: FB {rtop}/{rbot} (rif. 0.6 V), 1.5 uH, BST 220 nF + 3.3R, VCC 1 uF, MODE a GND (PFM a basso carico), PG 100k a VCC.", X - 10, Y - 12)
    s.place(MP, ref, "MP8759GD", MP_FP, X + 20, Y + 20, {"VIN": "VIN_12V", "EN": "BUCK_EN", "MODE": "GND_D", "VCC": f"{tag}_VCC", "PG": f"{tag}_PG",
                                                         "PGND": "GND_D", "AGND": "GND_D", "NC": "NC", "VOUT": rail, "SW": f"{tag}_SW",
                                                         "BST": f"{tag}_BST", "FB": f"{tag}_FB"}, mpn="MP8759GD", lcsc=MP_LCSC)
    s.place("Device:L", nxt("L"), "1.5uH 10A", L1265, X + 65, Y + 5, {"1": f"{tag}_SW", "2": rail}, mpn="SRP7028A-1R5M")
    caps(s, [(nxt("R"), "3.3R", f"{tag}_BST", f"{tag}_BSTR", None), (nxt("C"), "220nF", f"{tag}_BSTR", f"{tag}_SW", None),
             (nxt("C"), "1uF", f"{tag}_VCC", "GND_D", None), (nxt("R"), "100k", f"{tag}_VCC", f"{tag}_PG", None),
             (nxt("R"), f"{rtop} 1%", rail, f"{tag}_FB", None), (nxt("R"), f"{rbot} 1%", f"{tag}_FB", "GND_D", None),
             (nxt("C"), "22pF", rail, f"{tag}_FB", None)], X + 80, Y)
    caps(s, [(nxt("C"), "10uF/25V", "VIN_12V", "GND_D", C1206), (nxt("C"), "10uF/25V", "VIN_12V", "GND_D", C1206),
             (nxt("C"), "100nF/50V", "VIN_12V", "GND_D", None)] +
         [(nxt("C"), "22uF", rail, "GND_D", C0805) for _ in range(4)], X + 80, Y + 25)


mp8759("U2", "VCC4V0_SYS", "47k", "8.2k", 40, 250, "BK4V0")
mp8759("U3", "VCC5V0_SYS", "47k", "6.2k", 40, 320, "BK5V0")

# ---------------- 3.3 V slot M.2 -----------------------------------------------------------------------------------------------------
X, Y = 260, 60
s.text("U104 TPS563201 (MIKILAB) da VIN_12V -> VCC3V3_M2 (3 A, slot M.2 NVMe/SATA): FB 33.2k/10k (0.768 V) = 3.32 V, 3.3 uH, EN = M2_PWR_EN (GPIO4_C1) con 100k a GND.", X - 10, Y - 12)
s.place(BK_ID, "U4", "TPS563201DDCR", BK_FP, X + 15, Y + 15, {"1": "GND_D", "2": "M2BK_SW", "3": "VIN_12V", "4": "M2BK_FB", "5": "M2_PWR_EN",
                                                          "6": "M2BK_BST"}, mpn="TPS563201DDCR")
s.place("Device:L", nxt("L"), "3.3uH 4A", "Inductor_SMD:L_Bourns_SRP5030T", X + 55, Y + 5, {"1": "M2BK_SW", "2": "VCC3V3_M2"}, mpn="SRP5030T-3R3M")
caps(s, [(nxt("C"), "100nF", "M2BK_BST", "M2BK_SW", None), (nxt("R"), "33.2k 1%", "VCC3V3_M2", "M2BK_FB", None),
         (nxt("R"), "10k 1%", "M2BK_FB", "GND_D", None), (nxt("R"), "100k", "M2_PWR_EN", "GND_D", None),
         (nxt("C"), "10uF/25V", "VIN_12V", "GND_D", C1206), (nxt("C"), "100nF/50V", "VIN_12V", "GND_D", None),
         (nxt("C"), "22uF", "VCC3V3_M2", "GND_D", C0805), (nxt("C"), "22uF", "VCC3V3_M2", "GND_D", C0805)], X + 70, Y)

# ---------------- ventola ------------------------------------------------------------------------------------------------------------
X, Y = 260, 130
s.text("Ventola 5 V (JST GH 2 pin SM02B-GHS-TB, LCSC C189893): AO3416 low side comandato da FAN_PWM (PWM14_M1, GPIO4_B2), 100R gate, 100k a GND, diodo B5819WS di ricircolo.", X - 10, Y - 12)
s.place("Connector_Generic:Conn_01x02", "J3", "FAN 5V", "Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal", X, Y + 10,
        {"1": "VCC5V0_SYS", "2": "FANDRV_N"}, mpn="SM02B-GHS-TB", lcsc="C189893")
s.place("Transistor_FET:Q_NMOS_GSD", "Q1", "AO3416", "Package_TO_SOT_SMD:SOT-23", X + 40, Y + 15, {"1": "FANDRV_G", "2": "GND_D", "3": "FANDRV_N"},
        mpn="AO3416", lcsc="C43307")
s.place("Device:D_Schottky", nxt("D"), "B5819WS", "Diode_SMD:D_SOD-323", X + 25, Y + 25, {"1": "VCC5V0_SYS", "2": "FANDRV_N"}, mpn="B5819WS", lcsc="C22624")
caps(s, [(nxt("R"), "100R", "FAN_PWM", "FANDRV_G", None), (nxt("R"), "100k", "FANDRV_G", "GND_D", None),
         (nxt("C"), "10uF", "VCC5V0_SYS", "GND_D", C0805)], X + 60, Y)
print("porte:", s.write(PRJ, 345.44, 40.64, f"{PRJ}/Scheda.kicad_sym"))
