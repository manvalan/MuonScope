"""Foglio KiCad 10 'USB' della scheda RK3588: USB-C1 OTG (USBDP PHY0 + FUSB302B) e USB-C2 host USB 3 (combo PHY2 + USB20_HOST1,
HD3SS3220 per CC e mux SuperSpeed), VBUS con SY6280, ESD TPD4E05U06. Serie 7xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet
from comune import GP, RAILS, C0402, C0603, C0805, ee_part, caps

PRJ = sys.argv[1]
u = Sheet("USB", "usb.kicad_sch", 700, 8, RAILS, GP, paper="A2")
for k in ["Device:R", "Device:C", "Interface_USB:FUSB302BMPX", "Power_Protection:TPD4E05U06DQA"]:
    u.std(k)
SY_ID, SY_FP = u.mik("SY6280AAC")
TC, TC_FP, TC_LCSC = ee_part(u, "TYPE-C-31-M-30", left=lambda n: n.startswith(("TX", "RX", "D", "CC", "SUB")), desc="HRO TYPE-C-31-M-30 USB-C 24P USB 3")
HD, HD_FP, HD_LCSC = ee_part(u, "HD3SS3220IRNHR", left=lambda n: n in ("TXp", "TXn", "RXp", "RXn", "VDD5", "VCC33", "ADDR", "PORT", "ENn_MUX",
                                                                       "ENn_CC", "CURRENT_MODE", "SDA/OUT1", "SCL/OUT2", "INT_N/OUT3",
                                                                       "VCONN_FAULT_N", "ID", "DIR", "VBUS_DET"),
                             desc="TI HD3SS3220 controller USB-C DRP con mux SuperSpeed")
USON = "Package_SON:USON-10_2.5x1.0mm_P0.5mm"
cnt = {"R": 1, "C": 1}


def nxt(k):
    v = cnt[k]
    cnt[k] += 1
    return f"{k}{v}"


def esd(ref, x, y, a, b, c, d):
    u.place("Power_Protection:TPD4E05U06DQA", ref, "TPD4E05U06DQA", USON, x, y, {"1": a, "2": b, "4": c, "5": d, "3": "GND_D", "8": "GND_D"},
            mpn="TPD4E05U06DQAR")


u.text("USB (serie 7xx). Connettori HRO TYPE-C-31-M-30 (24 pin, USB 3; il TYPE-C-31-M-12 della BOM e' solo USB 2.0). I2C5_M2 locale (VCC_3V3_S0): FUSB302B 0x22, HD3SS3220 0x47, TCA9535 0x20 (foglio Stack).", 20, 15)
u.text("Accoppiamento AC 100 nF 0402 sui TX SuperSpeed del SoC (lato SoC, net *_S); i TX del dispositivo hanno i loro condensatori. VBUS da VCC5V0_SYS (MP8759 5.15 V) con SY6280 (limite 2 A con RSET 3.3k).", 20, 21)

# ---------------- USB-C1 OTG -----------------------------------------------------------------------------------------------------
X, Y = 40, 60
u.text("J701 USB-C1 OTG/maskrom: TYPEC0 (USBDP PHY0, la PHY gestisce il ribaltamento delle lane SS) + USB20_OTG0. CC con FUSB302B (INT -> GPIO4_B5). DP alt mode non usato (SBU liberi).", X - 10, Y - 12)
TCN1 = {"GND": "GND_D", "EH": "GND_D", "VBUS": "USB_OTG_VBUS", "CC1": "OTG_CC1", "CC2": "OTG_CC2", "D+": "USB_OTG_DP", "D-": "USB_OTG_DM",
        "SUB1": "NC", "SUB2": "NC", "TX1+": "TYPEC0_TX1_P", "TX1-": "TYPEC0_TX1_N", "RX1+": "TYPEC0_RX1_P", "RX1-": "TYPEC0_RX1_N",
        "TX2+": "TYPEC0_TX2_P", "TX2-": "TYPEC0_TX2_N", "RX2+": "TYPEC0_RX2_P", "RX2-": "TYPEC0_RX2_N"}
u.place(TC, "J1", "TYPE-C-31-M-30", TC_FP, X + 20, Y + 40, TCN1, mpn="TYPE-C-31-M-30", lcsc=TC_LCSC)
caps(u, [(nxt("C"), "100nF", f"TYPEC0_TX{l}_{p}_S", f"TYPEC0_TX{l}_{p}", C0402) for l in (1, 2) for p in ("P", "N")], X + 80, Y)
u.place("Interface_USB:FUSB302BMPX", "U1", "FUSB302BMPX", "Package_DFN_QFN:WQFN-14-1EP_2.5x2.5mm_P0.5mm_EP1.45x1.45mm", X + 100, Y + 50,
        {"1": "OTG_CC2", "14": "OTG_CC2", "10": "OTG_CC1", "11": "OTG_CC1", "2": "USB_OTG_VBUS", "3": "VCC_3V3_S0", "4": "VCC_3V3_S0",
         "5": "FUSB_INT_L", "6": "I2C5_SCL", "7": "I2C5_SDA", "8": "GND_D", "9": "GND_D", "15": "GND_D", "12": "NC", "13": "NC"},
        mpn="FUSB302BMPX", lcsc="C132291")
u.place(SY_ID, "U2", "SY6280AAC", SY_FP, X + 100, Y + 100, {"5": "VCC5V0_SYS", "1": "USB_OTG_VBUS", "4": "OTG_VBUS_EN", "3": "OTG_ISET", "2": "GND_D"},
        mpn="SY6280AAC")
caps(u, [(nxt("R"), "3.3k 1%", "OTG_ISET", "GND_D", None), (nxt("R"), "100k", "OTG_VBUS_EN", "GND_D", None),
         (nxt("C"), "10uF", "VCC5V0_SYS", "GND_D", C0805), (nxt("C"), "22uF", "USB_OTG_VBUS", "GND_D", C0805),
         (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None), (nxt("C"), "1uF", "VCC_3V3_S0", "GND_D", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "FUSB_INT_L", None),
         (nxt("R"), "10k 1%", "USB_OTG_VBUS", "USB_OTG_VBUSDET", None), (nxt("R"), "15k 1%", "USB_OTG_VBUSDET", "GND_D", None)], X + 140, Y + 40, cols=9)
u.text("VBUSDET (TYPEC0_USB20_VBUSDET, max 3.3 V): partitore 10k/15k da VBUS = 3.1 V. In maskrom (device) il VBUS arriva dal PC, SY6280 spento (EN 100k a GND).", X + 130, Y + 30)
esd("U3", X + 140, Y + 80, "TYPEC0_TX1_P", "TYPEC0_TX1_N", "TYPEC0_RX1_P", "TYPEC0_RX1_N")
esd("U4", X + 185, Y + 80, "TYPEC0_TX2_P", "TYPEC0_TX2_N", "TYPEC0_RX2_P", "TYPEC0_RX2_N")
esd("U5", X + 230, Y + 80, "USB_OTG_DP", "USB_OTG_DM", "OTG_CC1", "OTG_CC2")

# ---------------- USB-C2 host --------------------------------------------------------------------------------------------------------
X, Y = 40, 220
u.text("J702 USB-C2 host USB 3: combo PHY2 (USB30_SS) + USB20_HOST1. HD3SS3220 (LCSC C701817): CC in modo DFP (PORT alto), mux 2:1 della lane SS secondo l'orientamento, INT -> GPIO4_B6.", X - 10, Y - 12)
u.text("HD3SS3220: ADDR a GND = 0x47, ENn_MUX e ENn_CC a GND (sempre attivi), CURRENT_MODE a GND (corrente default), VBUS_DET con 900k da VBUS (datasheet), ID/DIR/VCONN_FAULT liberi.", X - 10, Y - 7)
TCN2 = {"GND": "GND_D", "EH": "GND_D", "VBUS": "USB_HOST_VBUS", "CC1": "HOST_CC1", "CC2": "HOST_CC2", "D+": "USB_HOST1_DP", "D-": "USB_HOST1_DM",
        "SUB1": "NC", "SUB2": "NC", "TX1+": "HOST_C_TX1_P", "TX1-": "HOST_C_TX1_N", "RX1+": "HOST_C_RX1_P", "RX1-": "HOST_C_RX1_N",
        "TX2+": "HOST_C_TX2_P", "TX2-": "HOST_C_TX2_N", "RX2+": "HOST_C_RX2_P", "RX2-": "HOST_C_RX2_N"}
u.place(TC, "J2", "TYPE-C-31-M-30", TC_FP, X + 20, Y + 40, TCN2, mpn="TYPE-C-31-M-30", lcsc=TC_LCSC)
u.place(HD, "U6", "HD3SS3220IRNHR", HD_FP, X + 110, Y + 50, {
    "TXp": "USB3_HOST_TX_P", "TXn": "USB3_HOST_TX_N", "RXp": "USB3_HOST_RX_P", "RXn": "USB3_HOST_RX_N",
    "TX1p": "HOST_C_TX1_P", "TX1n": "HOST_C_TX1_N", "RX1p": "HOST_C_RX1_P", "RX1n": "HOST_C_RX1_N",
    "TX2p": "HOST_C_TX2_P", "TX2n": "HOST_C_TX2_N", "RX2p": "HOST_C_RX2_P", "RX2n": "HOST_C_RX2_N",
    "CC1": "HOST_CC1", "CC2": "HOST_CC2", "VDD5": "VCC5V0_SYS", "VCC33": "VCC_3V3_S0", "ADDR": "GND_D", "PORT": "HOST_PORT",
    "ENn_MUX": "GND_D", "ENn_CC": "GND_D", "CURRENT_MODE": "GND_D", "SDA/OUT1": "I2C5_SDA", "SCL/OUT2": "I2C5_SCL",
    "INT_N/OUT3": "HOST_INT_L", "VCONN_FAULT_N": "NC", "ID": "NC", "DIR": "NC", "VBUS_DET": "HOST_VBUS_DET", "GND": "GND_D", "EP": "GND_D"},
    mpn="HD3SS3220IRNHR", lcsc=HD_LCSC)
caps(u, [(nxt("C"), "100nF", "USB3_HOST_TX_P_S", "USB3_HOST_TX_P", C0402), (nxt("C"), "100nF", "USB3_HOST_TX_N_S", "USB3_HOST_TX_N", C0402)],
     X + 170, Y)
u.place(SY_ID, "U7", "SY6280AAC", SY_FP, X + 110, Y + 120, {"5": "VCC5V0_SYS", "1": "USB_HOST_VBUS", "4": "HOST_VBUS_EN", "3": "HOST_ISET", "2": "GND_D"},
        mpn="SY6280AAC")
caps(u, [(nxt("R"), "3.3k 1%", "HOST_ISET", "GND_D", None), (nxt("R"), "100k", "HOST_VBUS_EN", "GND_D", None),
         (nxt("C"), "10uF", "VCC5V0_SYS", "GND_D", C0805), (nxt("C"), "22uF", "USB_HOST_VBUS", "GND_D", C0805),
         (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None), (nxt("C"), "100nF", "VCC5V0_SYS", "GND_D", None),
         (nxt("R"), "900k 1%", "USB_HOST_VBUS", "HOST_VBUS_DET", None), (nxt("R"), "0R", "VCC_3V3_S0", "HOST_PORT", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "HOST_INT_L", None), (nxt("R"), "10k", "VCC_3V3_S0", "HOST_OC_L", None)], X + 160, Y + 40, cols=10)
u.text("HOST_OC_L (GPIO4_B4): riservato, solo pull-up (SY6280AAC non ha uscita di guasto; limite di corrente interno).", X + 150, Y + 30)
esd("U8", X + 160, Y + 80, "HOST_C_TX1_P", "HOST_C_TX1_N", "HOST_C_RX1_P", "HOST_C_RX1_N")
esd("U9", X + 205, Y + 80, "HOST_C_TX2_P", "HOST_C_TX2_N", "HOST_C_RX2_P", "HOST_C_RX2_N")
esd("U10", X + 250, Y + 80, "USB_HOST1_DP", "USB_HOST1_DM", "HOST_CC1", "HOST_CC2")

X, Y = 330, 60
u.text("Pull-up I2C5_M2: 2.2k a VCC_3V3_S0.", X - 10, Y - 10)
caps(u, [(nxt("R"), "2.2k", "VCC_3V3_S0", "I2C5_SCL", None), (nxt("R"), "2.2k", "VCC_3V3_S0", "I2C5_SDA", None)], X, Y)
print("porte:", u.write(PRJ, 142.24, 210.82, f"{PRJ}/Scheda.kicad_sym"))
