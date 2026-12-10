"""Foglio KiCad 10 'Memorie di massa' della scheda RK3588: eMMC 64 GB HS400, microSD (primo avvio), slot M.2 2280 M-key
(NVMe PCIe 2.0 x1 sul master, SSD SATA sui nodi: combo PHY0). Serie 5xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet, place_multi, pins_by_unit
from comune import GP, RAILS, C0402, C0603, C0805, R0603, ee_part, own_part, caps

PRJ = sys.argv[1]
m = Sheet("Memorie di massa", "memorie.kicad_sch", 500, 6, RAILS, GP, paper="A2")
for k in ["Device:R", "Device:C", "Power_Protection:TPD4E05U06DQA"]:
    m.std(k)
R0402 = "Resistor_SMD:R_0402_1005Metric"
cnt = {"R": 1, "C": 1}


def nxt(k):
    v = cnt[k]
    cnt[k] += 1
    return f"{k}{v}"


m.text("MEMORIE DI MASSA: eMMC 8 bit HS400 (EMMCIO 1.8 V), microSD su SDMMC (VCCIO2 = VCCIO_SD_S0), slot M.2 M-key su combo PHY0 (PCIe 2.0 x1 oppure SATA 3). Serie 5xx.", 20, 15)

# ---------------- eMMC (come foglio Memorie della RK3568) -------------------------------------------------------------------------
EMMC_BALLS = [("A3", "DAT0"), ("A4", "DAT1"), ("A5", "DAT2"), ("B2", "DAT3"), ("B3", "DAT4"), ("B4", "DAT5"), ("B5", "DAT6"),
              ("B6", "DAT7"), ("M5", "CMD"), ("M6", "CLK"), ("K5", "RST_n"), ("H5", "DS"), ("C2", "VDDI"),
              ("E6", "VCC"), ("F5", "VCC"), ("J10", "VCC"), ("K9", "VCC"), ("C6", "VCCQ"), ("M4", "VCCQ"), ("N4", "VCCQ"),
              ("P3", "VCCQ"), ("P5", "VCCQ"), ("E7", "VSS"), ("G5", "VSS"), ("H10", "VSS"), ("K8", "VSS"), ("A6", "VSS"), ("J5", "VSS"),
              ("C4", "VSSQ"), ("N2", "VSSQ"), ("N5", "VSSQ"), ("P4", "VSSQ"), ("P6", "VSSQ")]
EM_ID, EM_FP = m.mik("FEMDNN064G-C9A61")
EM_PINS = pins_by_unit(m.syms[EM_ID])
EMB = dict(EMMC_BALLS)
EMN = {"DAT0": "EMMC_D0", "DAT1": "EMMC_D1", "DAT2": "EMMC_D2", "DAT3": "EMMC_D3", "DAT4": "EMMC_D4", "DAT5": "EMMC_D5",
       "DAT6": "EMMC_D6", "DAT7": "EMMC_D7", "CMD": "EMMC_CMD", "CLK": "EMMC_CLK_M", "RST_n": "EMMC_RST_L", "DS": "EMMC_DS",
       "VDDI": "EMMC_VDDI", "VCC": "VCC_3V3_S3", "VCCQ": "VCC_1V8_S3", "VSS": "GND_D", "VSSQ": "GND_D"}
X, Y = 230, 60
m.text("U502 eMMC FORESEE FEMDNN064G-C9A61 (64 GB, eMMC 5.1 HS400, LCSC C49284704): VCC = VCC_3V3_S3, VCCQ = VCC_1V8_S3 (= EMMCIO, come ROCK 5B pag. 25).", X - 10, Y - 12)
m.text("CLK 22R serie vicino al SoC, pull-up 10k a VCCQ su CMD/DAT0-7, DS 10k a GND (ROCK 5B), RST_n 10k a VCCQ. VDDI 1 uF.", X - 10, Y - 7)
place_multi(m, EM_ID, "U2", "FEMDNN064G-C9A61", EM_FP, EM_PINS, lambda num, n: EMN[EMB[num]] if num in EMB else "NC",
            {1: (150, 120), 2: (60, 120)}, mpn="FEMDNN064G-C9A61", lcsc="C49284704")
items = [(nxt("R"), "22R", "EMMC_CLK", "EMMC_CLK_M", R0402)]
items += [(nxt("R"), "10k", "VCC_1V8_S3", n, None) for n in ["EMMC_CMD"] + [f"EMMC_D{i}" for i in range(8)] + ["EMMC_RST_L"]]
items += [(nxt("R"), "10k", "EMMC_DS", "GND_D", None)]
caps(m, items, X, Y + 5)
caps(m, [(nxt("C"), "1uF", "EMMC_VDDI", "GND_D", None), (nxt("C"), "2.2uF", "VCC_3V3_S3", "GND_D", None),
         (nxt("C"), "100nF", "VCC_3V3_S3", "GND_D", None), (nxt("C"), "100nF", "VCC_3V3_S3", "GND_D", None),
         (nxt("C"), "2.2uF", "VCC_1V8_S3", "GND_D", None), (nxt("C"), "100nF", "VCC_1V8_S3", "GND_D", None),
         (nxt("C"), "100nF", "VCC_1V8_S3", "GND_D", None)], X, Y + 45)

# ---------------- microSD --------------------------------------------------------------------------------------------------------
X, Y = 230, 150
SD, SD_FP, SD_LCSC = ee_part(m, "TF-01A", desc="Hoplite TF-01A microSD push-push")
m.text("J501 microSD Hoplite TF-01A (LCSC C91145) su SDMMC (VCCIO2 = VCCIO_SD_S0, 3.3 V o 1.8 V per UHS-I da PLDO5). VDD = VCC_3V3_S0. CLK 22R serie vicino al SoC, 47k di pull-up a VCCIO_SD_S0.", X - 10, Y - 12)
m.text("SD_DET_L su SDMMC_DET (GPIO0_A4, PMUIO1 1.8 V) con 10k a VCC1V8_PMU_DDR_S3: basso con la scheda inserita. Primo avvio: la boot ROM prova SPI, eMMC e poi SD.", X - 10, Y - 7)
m.place(SD, "J1", "TF-01A", SD_FP, X + 15, Y + 25, {"1": "SD_D2", "2": "SD_D3", "3": "SD_CMD", "4": "VCC_3V3_S0", "5": "SD_CLK", "6": "GND_D",
                                                   "7": "SD_D0", "8": "SD_D1", "9": "SD_DET_L", "10": "GND_D", "11": "GND_D", "12": "GND_D",
                                                   "13": "GND_D"}, mpn="TF-01A", lcsc=SD_LCSC)
items = [(nxt("R"), "22R", "SD_CLK_S", "SD_CLK", R0402)]
items += [(nxt("R"), "47k", "VCCIO_SD_S0", n, None) for n in ["SD_CMD", "SD_D0", "SD_D1", "SD_D2", "SD_D3"]]
items += [(nxt("R"), "10k", "VCC1V8_PMU_DDR_S3", "SD_DET_L", None), (nxt("C"), "10uF", "VCC_3V3_S0", "GND_D", None),
          (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None)]
caps(m, items, X + 60, Y + 5, cols=9)
m.text("ESD TPD4E05U06DQA vicino allo slot su CLK, CMD, DAT0-3.", X + 60, Y + 40)
m.place("Power_Protection:TPD4E05U06DQA", "U3", "TPD4E05U06DQA", "Package_SON:USON-10_2.5x1.0mm_P0.5mm", X + 70, Y + 60,
        {"1": "SD_CLK", "2": "SD_CMD", "4": "SD_D0", "5": "SD_D1", "3": "GND_D", "8": "GND_D"}, mpn="TPD4E05U06DQAR")
m.place("Power_Protection:TPD4E05U06DQA", "U4", "TPD4E05U06DQA", "Package_SON:USON-10_2.5x1.0mm_P0.5mm", X + 115, Y + 60,
        {"1": "SD_D2", "2": "SD_D3", "4": "NC", "5": "NC", "3": "GND_D", "8": "GND_D"}, mpn="TPD4E05U06DQAR")

# ---------------- slot M.2 M-key -------------------------------------------------------------------------------------------------
# pinout PCI Express M.2 Specification rev 4.0, socket 3 key M (nomi dal lato del modulo: PET = trasmette il modulo, PER = riceve)
M2 = {1: "GND", 2: "3.3V", 3: "GND", 4: "3.3V", 5: "PETn3", 6: "N/C", 7: "PETp3", 8: "N/C", 9: "GND", 10: "LED1#", 11: "PERn3", 12: "3.3V",
      13: "PERp3", 14: "3.3V", 15: "GND", 16: "3.3V", 17: "PETn2", 18: "3.3V", 19: "PETp2", 20: "N/C", 21: "GND", 22: "N/C", 23: "PERn2",
      24: "N/C", 25: "PERp2", 26: "N/C", 27: "GND", 28: "N/C", 29: "PETn1", 30: "N/C", 31: "PETp1", 32: "N/C", 33: "GND", 34: "N/C",
      35: "PERn1", 36: "N/C", 37: "PERp1", 38: "DEVSLP", 39: "GND", 40: "SMB_CLK", 41: "PERn0/SATA-B+", 42: "SMB_DATA",
      43: "PERp0/SATA-B-", 44: "ALERT#", 45: "GND", 46: "N/C", 47: "PETn0/SATA-A-", 48: "N/C", 49: "PETp0/SATA-A+", 50: "PERST#",
      51: "GND", 52: "CLKREQ#", 53: "REFCLKn", 54: "PEWAKE#", 55: "REFCLKp", 56: "MFG_DATA", 57: "GND", 58: "MFG_CLK",
      67: "N/C", 68: "SUSCLK", 69: "PEDET", 70: "3.3V", 71: "GND", 72: "3.3V", 73: "GND", 74: "3.3V", 75: "GND", 76: "GND_TAB1", 77: "GND_TAB2"}
LEFT = {"3.3V", "PERST#", "CLKREQ#", "PEWAKE#", "REFCLKn", "REFCLKp", "PEDET", "SUSCLK", "DEVSLP", "LED1#", "PERn0/SATA-B+",
        "PERp0/SATA-B-", "PETn0/SATA-A-", "PETp0/SATA-A+"}
M2_ID = own_part(m, "M.2_M-key_2280", [(str(k), v, "L" if v in LEFT else "R") for k, v in sorted(M2.items())],
                 "Slot M.2 socket 3 key M (Amphenol MDT420M02001)")
M2NET = {"3.3V": "VCC3V3_M2", "GND": "GND_D", "GND_TAB1": "GND_D", "GND_TAB2": "GND_D", "PERST#": "M2_PERST_L", "CLKREQ#": "M2_CLKREQ_L",
         "PEWAKE#": "M2_WAKE_L", "REFCLKn": "M2_REFCLK_N", "REFCLKp": "M2_REFCLK_P", "PEDET": "M2_PEDET",
         "PERn0/SATA-B+": "M2_TX_P", "PERp0/SATA-B-": "M2_TX_N", "PETn0/SATA-A-": "M2_RX_N_C", "PETp0/SATA-A+": "M2_RX_P_C"}
X, Y = 40, 250
m.text("J502 slot M.2 2280 M-key Amphenol MDT420M02001 (LCSC C2927698): master con SSD NVMe (PCIE20_0, controller pcie2x1l2), nodi con SSD SATA M.2 (SATA30_0): stesso slot, scelta da device tree.", X - 10, Y - 12)
m.text("Il TX del SoC va ai pin 41/43 con la polarita SATA (41 = SATA-B+ = PERn0): giusta per SATA; in PCIe la polarita invertita sulla coppia la corregge il ricevitore del modulo (inversione obbligatoria nella specifica PCIe).", X - 10, Y - 7)
m.text("Condensatori di accoppiamento: TX 100 nF (M, PCIe) / 10 nF (N, SATA); RX 0R (M, i 100 nF sono sul modulo NVMe) / 10 nF (N, SATA richiede i condensatori anche in ricezione sull'host).", X - 10, Y - 2)
m.text("PEDET (pin 69): a GND con un SSD SATA, aperto con NVMe; 10k a VCC_3V3_S0 verso GPIO3_C6 (M2_PEDET). Alimentazione VCC3V3_M2 3 A dal TPS563201 (foglio Alimentazione), accesa da M2_PWR_EN.", X - 10, Y + 3)
m.place(M2_ID, "J2", "MDT420M02001", "Scheda:Amphenol_MDT420M02001_M.2_M-key", X + 40, Y + 75, {str(k): M2NET.get(v, "NC") for k, v in M2.items()},
        mpn="MDT420M02001", lcsc="C2927698")
X2 = X + 120
caps(m, [(nxt("C"), "100nF (M) / 10nF (N)", "M2_TX_P_S", "M2_TX_P", C0402), (nxt("C"), "100nF (M) / 10nF (N)", "M2_TX_N_S", "M2_TX_N", C0402),
         (nxt("C"), "0R (M) / 10nF (N)", "M2_RX_P_C", "M2_RX_P", C0402), (nxt("C"), "0R (M) / 10nF (N)", "M2_RX_N_C", "M2_RX_N", C0402)], X2, Y + 20)
caps(m, [(nxt("R"), "10k", "VCC_3V3_S0", "M2_PEDET", None), (nxt("R"), "10k", "VCC_3V3_S0", "M2_CLKREQ_L", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "M2_WAKE_L", None), (nxt("R"), "100k", "M2_PERST_L", "GND_D", None)], X2, Y + 45)
caps(m, [(nxt("C"), "22uF", "VCC3V3_M2", "GND_D", C0805), (nxt("C"), "22uF", "VCC3V3_M2", "GND_D", C0805),
         (nxt("C"), "100nF", "VCC3V3_M2", "GND_D", None), (nxt("C"), "100nF", "VCC3V3_M2", "GND_D", None)], X2, Y + 70)
m.text("I condensatori dei TX sono 0402 vicino al connettore (linee veloci: eccezione alla regola 0603, vedi docs/scelte-progetto.md).", X2 - 10, Y + 95)
print("porte:", m.write(PRJ, 447.04, 40.64, f"{PRJ}/Scheda.kicad_sym"))
