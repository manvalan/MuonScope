"""Foglio KiCad 10 'PMIC' della scheda RK3588: RK806-1 (10 buck + 10 LDO), 3x RK860 (BIG0, BIG1, NPU), SY8089 per l'ingresso
degli NLDO, interruttore TPS22965 per VCC_3V3_S0. Schema di riferimento: Radxa ROCK 5B v1.45 pagine 20-23. Serie 2xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet
from comune import GP, RAILS, C0402, C0603, C0805, C1206, R0603, L1210, L1008, ee_part, own_part, caps

PRJ = sys.argv[1]
s = Sheet("PMIC", "pmic.kicad_sch", 200, 4, RAILS, GP, paper="A1")
for k in ["Device:R", "Device:C", "Device:L", "Device:D_Schottky", "Switch:SW_Push"]:
    s.std(k)
SW_FP = "Scheda:XKB_TS-1187A_SW_5.1x5.1mm"
cnt = {"R": 1, "C": 1801, "L": 1}   # condensatori a 4 cifre (C2001...): piu di 99 sul foglio


def nxt(k):
    v = cnt[k]
    cnt[k] += 1
    return f"{k}{v}"


CTRL = ("VCC", "PWRON", "MOSI", "MISO", "CLK", "CS", "INT", "SYNC", "EXT_EN", "RESETB", "PWRCRTL", "VDC", "PAD")
RK806, RK806_FP, RK806_LCSC = ee_part(s, "RK806-1", left=lambda n: n.startswith(CTRL), desc="Rockchip RK806-1 PMIC, QFN-68 7x7 mm")
RK860_2, RK860_FP, RK860_2_LCSC = ee_part(s, "RK860-2", left=lambda n: n in ("VIN", "EN", "VSEL", "SCL", "SDA"), desc="Rockchip RK860-2 buck 6 A I2C 0x42")
RK860_3, _, RK860_3_LCSC = ee_part(s, "RK860-3", left=lambda n: n in ("VIN", "EN", "VSEL", "SCL", "SDA"), desc="Rockchip RK860-3 buck 6 A I2C 0x43")
SY, SY_FP, SY_LCSC = ee_part(s, "SY8089AAAC", left=lambda n: n in ("IN", "EN"), desc="Silergy SY8089A buck 2 A")
SWI_FP = s.mik("TPS22965DSGR")[1]   # footprint MIKILAB; simbolo di progetto con tutti i pin visibili (quello MIKILAB ha GND nascosti power_in)
SWI_ID = own_part(s, "TPS22965DSGR", [("1", "VIN", "L"), ("2", "VIN", "L"), ("3", "ON", "L"), ("4", "VBIAS", "L"), ("6", "CT", "L"),
                                      ("7", "VOUT", "R"), ("8", "VOUT", "R"), ("5", "GND", "R"), ("9", "EP", "R")], "TI TPS22965 load switch 4 A")

s.text("PMIC: Rockchip RK806-1 (LCSC C5156483) su SPI2_M2 (dominio PMUIO1 1.8 V), come Radxa ROCK 5B v1.45 pag. 20-22. Ingresso VCC4V0_SYS (4.04 V dal foglio Alimentazione). Serie 2xx.", 20, 15)
s.text("Ogni VOUTx (sense del buck) va al rail con 100R e 1 uF sul pin; FB1/FB2/FB5 al rail (sense remoto vicino al SoC). FB6 120k/100k = 1.1 V (VDD2 LPDDR4X), FB9 20k/100k = 0.6 V (VDDQ LPDDR4X).", 20, 21)
s.text("Tensioni iniziali dalla OTP dell'RK806-1, poi impostate dal kernel (device tree della ROCK 5B). Sequenza di accensione gestita dall'RK806 (S3 -> S0).", 20, 27)

# ---------------- RK806-1 ----------------------------------------------------------------------------------------------------------
BUCK = {1: ("VDD_GPU_S0", "0.22uH"), 2: ("VDD_CPU_LIT_S0", "0.22uH"), 3: ("VDD_LOG_S0", "0.22uH"), 4: ("VDD_VDENC_S0", "0.22uH"),
        5: ("VDD_DDR_S0", "0.22uH"), 6: ("VDD2_DDR_S3", "0.47uH"), 7: ("VCC_2V0_PLDO_S3", "0.47uH"), 8: ("VCC_3V3_S3", "0.47uH"),
        9: ("VDDQ_DDR_S0", "0.47uH"), 10: ("VCC_1V8_S3", "0.47uH")}
LDO = {"PLDO1": "VCCA_1V8_S0", "PLDO2": "VCC_1V8_S0", "PLDO3": "VDDA_1V2_S0", "PLDO4": "VCCA_3V3_S0", "PLDO5": "VCCIO_SD_S0",
       "NLDO1": "VDD_0V75_S3", "NLDO2": "VDDA_DDR_PLL_S0", "NLDO3": "VDDA_0V75_S0", "NLDO4": "VDDA_0V85_S0", "NLDO5": "VDD_0V75_S0"}
n = {}
for b in range(1, 11):
    n[f"VCC{b}"] = "VCC4V0_SYS"
    n[f"SW{b}"] = f"PMIC_SW{b}"
    n[f"VOUT{b}"] = f"PMIC_VOUT{b}"
n.update({"VCC11": "VCC_2V0_PLDO_S3", "VCC12": "VCC4V0_SYS", "VCC13": "VCC_1V1_NLDO_S3", "VCC14": "VCC_1V1_NLDO_S3",
          "VCCA": "VCC4V0_SYS", "VCCIO": "PMIC_VCCIO", "FB1": "VDD_GPU_S0", "FB2": "VDD_CPU_LIT_S0", "FB5": "VDD_DDR_S0",
          "FB6": "PMIC_FB6", "FB9": "PMIC_FB9", "PWRON": "PWRON_L", "INT": "PMIC_INT_L", "RESETB": "RESET_L",
          "EXT_EN": "PMIC_EXT_EN_OUT", "PWRCRTL1": "PMIC_SLEEP1", "PWRCRTL2": "PMIC_PWRCTRL2", "MISO/PWRCRTL3": "PMIC_SPI_MISO",
          "MOSI/SDA": "PMIC_SPI_MOSI", "CLK/SCL": "PMIC_SPI_CLK", "CS": "PMIC_SPI_CS_L", "SYNC": "NC", "SYNC_CLK": "NC",
          "VDC": "PMIC_VDC", "PAD": "GND_D"})
n.update(LDO)
s.place(RK806, "U1", "RK806-1", RK806_FP, 90, 160, n, mpn="RK806-1", lcsc=RK806_LCSC)

X, Y = 200, 60
s.text("Buck RK806: induttore 1210 (0.22 uH per GPU/LIT/LOG/VDENC/DDR, 0.47 uH per gli altri, Isat >= 4 A), 2x22 uF 0805 in uscita, 10 uF + 100 nF all'ingresso di ogni buck.", X - 10, Y - 10)
for b, (rail, lv) in BUCK.items():
    yy = Y + (b - 1) * 22
    s.place("Device:L", nxt("L"), lv, L1210, X, yy, {"1": f"PMIC_SW{b}", "2": rail})
    caps(s, [(nxt("R"), "100R", rail, f"PMIC_VOUT{b}", None), (nxt("C"), "1uF", f"PMIC_VOUT{b}", "GND_D", None),
             (nxt("C"), "22uF", rail, "GND_D", C0805), (nxt("C"), "22uF", rail, "GND_D", C0805),
             (nxt("C"), "10uF", "VCC4V0_SYS", "GND_D", C0805), (nxt("C"), "100nF", "VCC4V0_SYS", "GND_D", None)], X + 15, yy - 10, cols=6)
X, Y = 200, 290
s.text("FB6 (VDD2_DDR_S3 1.1 V) e FB9 (VDDQ_DDR_S0 0.6 V): partitori con riferimento 0.5 V come ROCK 5B pag. 21.", X - 10, Y - 10)
caps(s, [(nxt("R"), "120k 1%", "VDD2_DDR_S3", "PMIC_FB6", None), (nxt("R"), "100k 1%", "PMIC_FB6", "GND_D", None),
         (nxt("C"), "100pF", "VDD2_DDR_S3", "PMIC_FB6", None),
         (nxt("R"), "20k 1%", "VDDQ_DDR_S0", "PMIC_FB9", None), (nxt("R"), "100k 1%", "PMIC_FB9", "GND_D", None)], X, Y)
X, Y = 200, 330
s.text("LDO: 2.2 uF su ogni uscita PLDO/NLDO, 4.7 uF sugli ingressi VCC11-VCC14 e VCCA.", X - 10, Y - 10)
items = [(nxt("C"), "2.2uF", r, "GND_D", None) for r in LDO.values()]
items += [(nxt("C"), "4.7uF", r, "GND_D", None) for r in ("VCC_2V0_PLDO_S3", "VCC4V0_SYS", "VCC_1V1_NLDO_S3", "VCC4V0_SYS")]
caps(s, items, X, Y, cols=10)
X, Y = 200, 390
s.text("VCCIO dell'RK806 e VCC1V8_PMU_DDR_S3 (PMUIO1, VDD1 LPDDR4X) da VCC_1V8_S3 con 0R. PWRCTRL2 non usato: 10k a GND. SYNC/SYNC_CLK liberi.", X - 10, Y - 10)
caps(s, [(nxt("R"), "0R", "VCC_1V8_S3", "PMIC_VCCIO", None), (nxt("C"), "1uF", "PMIC_VCCIO", "GND_D", None),
         (nxt("R"), "0R", "VCC_1V8_S3", "VCC1V8_PMU_DDR_S3", None), (nxt("C"), "1uF", "VCC1V8_PMU_DDR_S3", "GND_D", None),
         (nxt("R"), "10k", "PMIC_PWRCTRL2", "GND_D", None)], X, Y)
X, Y = 200, 430
s.text("VDC: accensione automatica all'arrivo di VCC4V0_SYS (diodo B5819WS + 200k/200k + 1 nF, ROCK 5B pag. 20). PWRON con tasto a GND (pull-up interno).", X - 10, Y - 10)
s.place("Device:D_Schottky", "D1", "B5819WS", "Diode_SMD:D_SOD-323", X, Y + 5, {"2": "VCC4V0_SYS", "1": "PMIC_VDC_D"}, mpn="B5819WS", lcsc="C22624")
caps(s, [(nxt("R"), "200k", "PMIC_VDC_D", "PMIC_VDC", None), (nxt("R"), "200k", "PMIC_VDC", "GND_D", None),
         (nxt("C"), "1nF", "PMIC_VDC", "GND_D", None)], X + 15, Y)
s.place("Switch:SW_Push", "SW1", "POWER", SW_FP, X + 60, Y + 5, {"1": "PWRON_L", "2": "GND_D"}, mpn="TS-1187A-B-A-B", lcsc="C318884")

# ---------------- RK860 ------------------------------------------------------------------------------------------------------------
X, Y = 380, 60
s.text("RK860 (ROCK 5B pag. 23): VIN = VCC4V0_SYS, 0.22 uH 1210, VOUT al rail con 100R e 1 uF, EN a VCC_3V3_S3 con 100k, VSEL da GPIO (100k a GND sul foglio CPU).", X - 10, Y - 10)
s.text("U202 RK860-2 VDD_CPU_BIG0_S0 (I2C0 0x42), U203 RK860-3 VDD_CPU_BIG1_S0 (I2C0 0x43), U204 RK860-2 VDD_NPU_S0 (I2C1 0x42).", X - 10, Y - 5)
for i, (ref, sym, lcsc, mpn, rail, scl, sda, vsel, outc) in enumerate([
        ("U2", RK860_2, RK860_2_LCSC, "RK860-2", "VDD_CPU_BIG0_S0", "I2C0_SCL", "I2C0_SDA", "CPU_BIG0_VSEL", ["22uF"] * 5),
        ("U3", RK860_3, RK860_3_LCSC, "RK860-3", "VDD_CPU_BIG1_S0", "I2C0_SCL", "I2C0_SDA", "CPU_BIG1_VSEL", ["22uF"] * 5),
        ("U4", RK860_2, RK860_2_LCSC, "RK860-2", "VDD_NPU_S0", "I2C1_SCL", "I2C1_SDA", "NPU_VSEL", ["47uF", "47uF", "22uF", "22uF", "22uF"])]):
    yy = Y + 20 + i * 70
    tag = rail.replace("VDD_", "").replace("_S0", "")
    s.place(sym, ref, mpn, RK860_FP, X + 20, yy + 20, {"VIN": "VCC4V0_SYS", "EN": f"{tag}_EN", "VSEL": vsel, "SCL": scl, "SDA": sda,
                                                     "LX": f"{tag}_LX", "VOUT": f"{tag}_VOUT", "GND": "GND_D", "AGND": "GND_D"},
            mpn=mpn, lcsc=lcsc)
    s.place("Device:L", nxt("L"), "0.22uH", L1210, X + 75, yy + 5, {"1": f"{tag}_LX", "2": rail})
    items = [(nxt("R"), "100k", "VCC_3V3_S3", f"{tag}_EN", None), (nxt("R"), "100R", rail, f"{tag}_VOUT", None),
             (nxt("C"), "1uF", f"{tag}_VOUT", "GND_D", None), (nxt("C"), "10uF", "VCC4V0_SYS", "GND_D", C0805),
             (nxt("C"), "10uF", "VCC4V0_SYS", "GND_D", C0805), (nxt("C"), "100nF", "VCC4V0_SYS", "GND_D", None)]
    items += [(nxt("C"), v, rail, "GND_D", C1206 if v == "47uF" else C0805) for v in outc]
    caps(s, items, X + 90, yy, cols=6)

# ---------------- SY8089 e TPS22965 ------------------------------------------------------------------------------------------------
X, Y = 380, 290
s.text("VCC_1V1_NLDO_S3 (ingresso NLDO1-5): SY8089AAAC da VCC4V0_SYS, EN = EXT_EN dell'RK806, FB 82k/100k (0.6 V rif.) = 1.09 V, 1 uH (ROCK 5B pag. 22).", X - 10, Y - 10)
s.place(SY, "U5", "SY8089AAAC", SY_FP, X + 20, Y + 15, {"IN": "VCC4V0_SYS", "EN": "PMIC_EXT_EN_OUT", "GND": "GND_D", "LX": "NLDO_LX", "FB": "NLDO_FB"},
        mpn="SY8089AAAC", lcsc=SY_LCSC)
s.place("Device:L", nxt("L"), "1uH", L1008, X + 60, Y + 5, {"1": "NLDO_LX", "2": "VCC_1V1_NLDO_S3"})
caps(s, [(nxt("R"), "82k 1%", "VCC_1V1_NLDO_S3", "NLDO_FB", None), (nxt("R"), "100k 1%", "NLDO_FB", "GND_D", None),
         (nxt("C"), "22pF", "VCC_1V1_NLDO_S3", "NLDO_FB", None), (nxt("C"), "10uF", "VCC4V0_SYS", "GND_D", C0805),
         (nxt("C"), "22uF", "VCC_1V1_NLDO_S3", "GND_D", C0805), (nxt("C"), "22uF", "VCC_1V1_NLDO_S3", "GND_D", C0805),
         (nxt("R"), "100k", "PMIC_EXT_EN_OUT", "GND_D", None)], X + 75, Y)
X, Y = 380, 350
s.text("VCC_3V3_S0: TPS22965 (MIKILAB) da VCC_3V3_S3, ON = VCC_1V8_S0 (PLDO2, ramo S0) con 10k, VBIAS = VCC4V0_SYS, CT 1 nF (ROCK 5B pag. 22).", X - 10, Y - 10)
s.place(SWI_ID, "U6", "TPS22965DSGR", SWI_FP, X + 20, Y + 15, {"1": "VCC_3V3_S3", "2": "VCC_3V3_S3", "3": "S0_SW_ON", "4": "VCC4V0_SYS",
                                                           "5": "GND_D", "6": "S0_SW_CT", "7": "VCC_3V3_S0", "8": "VCC_3V3_S0", "9": "GND_D"},
        mpn="TPS22965DSGR", lcsc="C122837")
caps(s, [(nxt("R"), "10k", "VCC_1V8_S0", "S0_SW_ON", None), (nxt("C"), "1nF", "S0_SW_CT", "GND_D", None),
         (nxt("C"), "10uF", "VCC_3V3_S3", "GND_D", C0805), (nxt("C"), "22uF", "VCC_3V3_S0", "GND_D", C0805),
         (nxt("C"), "100nF", "VCC4V0_SYS", "GND_D", None)], X + 60, Y)
print("porte:", s.write(PRJ, 243.84, 40.64, f"{PRJ}/Scheda.kicad_sym"))
