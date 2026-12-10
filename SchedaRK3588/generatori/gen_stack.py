"""Foglio KiCad 10 'Stack' della scheda RK3588: connettori Samtec Q Strip J807 (QSH, verso la scheda SOPRA) e J808 (QTH, verso
la scheda SOTTO), refclk PCIe comune (9FGV0241 sul master, buffer 9DBL0242 su ogni scheda), catena ID (74HC283), PRESENT, bus lenti,
buffer PPS. Pinout: docs/note-bom-rk3588.md par. 3. Serie 8xx. Varianti nel campo Value: (M) solo master, (N) solo nodo."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet
from comune import GP, RAILS, C0402, C0603, C0805, ee_part, own_part, caps

PRJ = sys.argv[1]
s = Sheet("Stack", "stack.kicad_sch", 800, 9, RAILS, GP, paper="A1")
for k in ["Device:R", "Device:C", "Device:FerriteBead", "Device:D_Schottky", "74xGxx:74LVC1G125"]:
    s.std(k)
XT_ID, XT_FP = s.mik("X322525MOB4SI")
CG, CG_FP, CG_LCSC = ee_part(s, "9FGV0241AKILF", left=lambda n: not n.startswith(("DIF", "~{DIF")), desc="Renesas 9FGV0241 generatore refclk PCIe 2 uscite LP-HCSL 1.8 V")
BF, BF_FP, BF_LCSC = ee_part(s, "9DBL0242BKILF", left=lambda n: not n.startswith(("DIF", "~{DIF")), desc="Renesas 9DBL0242 buffer refclk PCIe 2 uscite LP-HCSL 3.3 V")
ADD = own_part(s, "CD74HC283M96", [("5", "A1", "L"), ("3", "A2", "L"), ("14", "A3", "L"), ("12", "A4", "L"), ("6", "B1", "L"), ("2", "B2", "L"),
                                    ("15", "B3", "L"), ("11", "B4", "L"), ("7", "C0", "L"), ("16", "VCC", "R"), ("4", "S1", "R"), ("1", "S2", "R"),
                                    ("13", "S3", "R"), ("10", "S4", "R"), ("9", "C4", "R"), ("8", "GND", "R")],
               "TI CD74HC283 sommatore binario 4 bit, SOIC-16 (LCSC C543032)")
QPINS = [(str(n), str(n), "L" if n % 2 else "R") for n in range(1, 121)] + [(str(n), "GND_PLANE", "R" if n % 2 else "L") for n in range(121, 129)]
Q_ID = own_part(s, "Samtec_Q-Strip_2x60", QPINS, "Samtec Q Strip 120 pin passo 0.5 mm, 2 banchi, piano di massa (pin 121-128)")
cnt = {"R": 1, "C": 1, "D": 1, "FB": 1}


def nxt(k):
    v = cnt[k]
    cnt[k] += 1
    return f"{k}{v}"


def qmap(side):
    """Net dei 128 pin di J807 (side 'UP') o J808 (side 'DN'). Banco 1 alta velocita, banco 2 segnali lenti 3.3 V."""
    up = side == "UP"
    n = {}
    if up:   # questa scheda e' root complex (pcie3x2, lane 2-3) verso la scheda sopra (endpoint)
        n.update({1: "PCIE_UP_TX0_P", 3: "PCIE_UP_TX0_N", 2: "PCIE_UP_RX0_P", 4: "PCIE_UP_RX0_N", 7: "PCIE_UP_TX1_P", 9: "PCIE_UP_TX1_N",
                  8: "PCIE_UP_RX1_P", 10: "PCIE_UP_RX1_N", 13: "REFCLK_UP_P", 15: "REFCLK_UP_N", 19: "PCIE3X2_PERST_L",
                  20: "PCIE3X2_CLKREQ_L", 21: "PCIE3X2_WAKE_L"})
    else:    # questa scheda e' endpoint (pcie3x4, lane 0-1) verso la scheda sotto (root complex)
        n.update({1: "PCIE_DN_RX0_P", 3: "PCIE_DN_RX0_N", 2: "PCIE_DN_TX0_P", 4: "PCIE_DN_TX0_N", 7: "PCIE_DN_RX1_P", 9: "PCIE_DN_RX1_N",
                  8: "PCIE_DN_TX1_P", 10: "PCIE_DN_TX1_N", 13: "REFCLK_DN_P", 15: "REFCLK_DN_N", 19: "PCIE3X4_PERST_L",
                  20: "PCIE3X4_CLKREQ_L", 21: "PCIE3X4_WAKE_L"})
    n.update({14: "NC", 16: "NC"})
    for p in range(23, 61):
        n[p] = "GND_D" if p % 4 in (3, 0) else "NC"          # GND alternati a riservati alta velocita
    if up:
        n.update({63: "STK_ID_OUT0", 65: "STK_ID_OUT1", 67: "STK_ID_OUT2", 64: "STK_PRESENT_UP_L", 66: "GND_D",
                  76: "STK_UART_UP_TX", 78: "STK_UART_UP_RX", 79: "STK_PWR_EN_UP"})
    else:
        n.update({63: "STK_ID_IN0", 65: "STK_ID_IN1", 67: "STK_ID_IN2", 64: "GND_D", 66: "STK_PRESENT_DN_L",
                  76: "STK_DN_UART_RX", 78: "STK_DN_UART_TX", 79: "STK_PWR_EN_DN"})
    n.update({70: "STK_PPS", 71: "STK_I2C_SCL", 73: "STK_I2C_SDA", 75: "STK_SYNC_L", 77: "STK_RESET_ALL_L", 81: "STK_ALERT_L",
              83: "STK_12V_SENSE"})
    return {str(p): n.get(p, "GND_D") for p in range(1, 129)}


s.text("STACK (serie 8xx). J807 Samtec QSH-060-01-L-D-A verso la scheda SOPRA (questa scheda = root complex pcie3x2, lane 2-3), J808 QTH-060-07-L-D-A verso la scheda SOTTO", 20, 15)
s.text("(questa scheda = endpoint pcie3x4, lane 0-1). Stesso numero di pin, net diverse (UP/DN); passano invariati GND e i segnali bus (I2C, PPS, SYNC#, RESET_ALL#, ALERT#, 12V_SENSE).", 20, 21)
s.text("Banco 1: 1/3 TX0 (RC->EP), 2/4 RX0, 7/9 TX1, 8/10 RX1, 13/15 REFCLK (da sotto a sopra), 14/16 riservati, 19 PERST#, 20 CLKREQ#, 21 WAKE#, 23-60 GND alternati a riservati. Banco 2: vedi testo vicino ai connettori.", 20, 27)
s.place(Q_ID, "J7", "QSH-060-01-L-D-A", "Scheda:Samtec_QSH-060-01-L-D-A_2x60_P0.5mm", 90, 230, qmap("UP"), mpn="QSH-060-01-L-D-A", lcsc="C5199901")
s.place(Q_ID, "J8", "QTH-060-07-L-D-A", "Scheda:Samtec_QTH-060-07-L-D-A_2x60_P0.5mm", 260, 230, qmap("DN"), mpn="QTH-060-07-L-D-A", lcsc="C5852185")
s.text("Banco 2: 63/65/67 ID0-2 (J808 = ID da sotto, J807 = ID+1 verso sopra), 64 PRESENT_A (J807: PRESENT_UP# letto qui, J808: GND), 66 PRESENT_B (J808: PRESENT_DN# letto qui, J807: GND),", 20, 395)
s.text("70 PPS, 71/73 I2C_STACK SCL/SDA, 75 SYNC#, 77 RESET_ALL#, 79 PWR_EN (J808 ingresso, J807 uscita), 81 ALERT#, 76 UART_TX (pilotato dalla scheda sotto), 78 UART_RX (pilotato da quella sopra), 83 12V_SENSE. Altri pin GND.", 20, 401)

# ---------------- PCIe: accoppiamento AC sui TX --------------------------------------------------------------------------------------
X, Y = 360, 60
s.text("Accoppiamento AC 220 nF 0402 (PCIe Gen3: 176-265 nF) sui TX di questa scheda vicino al connettore; i RX li ricevono gia accoppiati dalla scheda vicina.", X - 10, Y - 12)
items = []
for d in ("UP", "DN"):
    for l in (0, 1):
        for p in ("P", "N"):
            items.append((nxt("C"), "220nF", f"PCIE_{d}_TX{l}_{p}_S", f"PCIE_{d}_TX{l}_{p}", C0402))
caps(s, items, X, Y)

# ---------------- refclk comune ------------------------------------------------------------------------------------------------------
X, Y = 360, 120
s.text("REFCLK 100 MHz comune a tutto lo stack (il PHY PCIe3 ha un solo refclk per le 4 lane). U801 9FGV0241 (master): quarzo 25 MHz, spread spectrum spento (SS_EN a GND), DIF0 -> 0R (M) -> buffer.", X - 10, Y - 12)
s.text("Sui nodi il refclk arriva da sotto (J808 13/15) -> 0R (N) -> buffer. U802 9DBL0242 in bypass (HIBW_BYPM_LOBW libero = livello medio): DIF0 -> PHY PCIe3 (REFCLK_PHY), DIF1 -> J807 verso sopra.", X - 10, Y - 7)
s.text("Uscite LP-HCSL con terminazione interna 85/100 ohm: niente resistenze esterne. SMBus di entrambi su I2C5 (0x68 e 0x6C). PCIE30_PORT1_REFCLK del SoC libero (refclk unico).", X - 10, Y - 2)
s.place(CG, "U1", "9FGV0241AKILF (M)", CG_FP, X + 30, Y + 45, {
    "X1_25": "CLKGEN_X1", "X2": "CLKGEN_X2", "VDDXTAL1.8": "CLKGEN_VDDA", "vSADR/REF1.8": "NC", "GNDREF": "GND_D", "GNDDIG": "GND_D",
    "VDDDIG1.8": "VCC_1V8_S0", "SCLK_3.3": "I2C5_SCL", "SDATA_3.3": "I2C5_SDA", "GND": "GND_D", "VDD1.8": "VCC_1V8_S0",
    "~{vOE0}": "GND_D", "DIF0": "CLKGEN_DIF0_P", "~{DIF0}": "CLKGEN_DIF0_N", "GNDA": "GND_D", "VDDA1.8": "CLKGEN_VDDA",
    "DIF1": "NC", "~{DIF1}": "NC", "~{vOE1}": "CLKGEN_OE1_L", "~{&#94;CKPWRGD_PD}": "CLKGEN_PWRGD", "vSS_EN_tri": "GND_D",
    "GNDXTAL": "GND_D", "EP": "GND_D"}, mpn="9FGV0241AKILF", lcsc=CG_LCSC)
s.place(XT_ID, "Y1", "25MHz (M)", XT_FP, X + 90, Y + 30, {"1": "CLKGEN_X1", "3": "CLKGEN_X2", "2": "GND_D", "4": "GND_D"}, mpn="X322525MOB4SI")
s.place("Device:FerriteBead", nxt("FB"), "120R@100MHz", "Inductor_SMD:L_0603_1608Metric", X + 90, Y + 50, {"1": "VCC_1V8_S0", "2": "CLKGEN_VDDA"},
        mpn="BLM18PG121SN1D")
caps(s, [(nxt("C"), "12pF (M)", "CLKGEN_X1", "GND_D", None), (nxt("C"), "12pF (M)", "CLKGEN_X2", "GND_D", None),
         (nxt("R"), "10k (M)", "VCC_1V8_S0", "CLKGEN_PWRGD", None), (nxt("R"), "10k (M)", "VCC_1V8_S0", "CLKGEN_OE1_L", None),
         (nxt("C"), "10uF", "CLKGEN_VDDA", "GND_D", None), (nxt("C"), "100nF", "CLKGEN_VDDA", "GND_D", None),
         (nxt("C"), "100nF", "VCC_1V8_S0", "GND_D", None), (nxt("C"), "100nF", "VCC_1V8_S0", "GND_D", None),
         (nxt("R"), "0R (M)", "CLKGEN_DIF0_P", "CLKBUF_IN_P", None), (nxt("R"), "0R (M)", "CLKGEN_DIF0_N", "CLKBUF_IN_N", None),
         (nxt("R"), "0R (N)", "REFCLK_DN_P", "CLKBUF_IN_P", None), (nxt("R"), "0R (N)", "REFCLK_DN_N", "CLKBUF_IN_N", None)], X + 130, Y + 20, cols=6)
Y = 230
s.place(BF, "U2", "9DBL0242BKILF", BF_FP, X + 30, Y + 45, {
    "FB_DNC": "NC", "~{FB_DNC}": "NC", "VDDR3.3": "CLKBUF_VDDA", "CLK_IN": "CLKBUF_IN_P", "~{CLK_IN}": "CLKBUF_IN_N", "GNDDIG": "GND_D",
    "SDATA_3.3": "I2C5_SDA", "VDDDIG3.3": "VCC_3V3_S0", "SCLK_3.3": "I2C5_SCL", "VDDO3.3": "VCC_3V3_S0", "NC": "NC",
    "DIF0": "REFCLK_PHY_P", "~{DIF0}": "REFCLK_PHY_N", "~{vOE0}": "GND_D", "VDDA3.3": "CLKBUF_VDDA", "DIF1": "REFCLK_UP_P",
    "~{DIF1}": "REFCLK_UP_N", "~{vOE1}": "GND_D", "~{&#94;CKPWRGD_PD}": "CLKBUF_PWRGD", "vSADR_tri": "GND_D",
    "~{&#94;vHIBW_BYPM_LOBW}": "NC", "GND": "GND_D"}, mpn="9DBL0242BKILF", lcsc=BF_LCSC)
s.place("Device:FerriteBead", nxt("FB"), "120R@100MHz", "Inductor_SMD:L_0603_1608Metric", X + 90, Y + 30, {"1": "VCC_3V3_S0", "2": "CLKBUF_VDDA"},
        mpn="BLM18PG121SN1D")
caps(s, [(nxt("R"), "10k", "VCC_3V3_S0", "CLKBUF_PWRGD", None), (nxt("C"), "10uF", "CLKBUF_VDDA", "GND_D", None),
         (nxt("C"), "100nF", "CLKBUF_VDDA", "GND_D", None), (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None),
         (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None), (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None)], X + 130, Y + 20, cols=6)

# ---------------- catena ID, PRESENT, PWR_EN ----------------------------------------------------------------------------------------
X, Y = 360, 330
s.text("ID: STK_ID_IN0-2 da J808 (10k a GND: il master, senza schede sotto, legge 000) -> GPIO1_B2-B4 e 74HC283 (A = ID_IN, B = 001) -> STK_ID_OUT0-2 su J807. Massimo 8 schede.", X - 10, Y - 12)
s.text("PRESENT_UP#/PRESENT_DN# 10k a VCC_3V3_S0: bassi se c'e una scheda sopra/sotto (il pin corrispondente della scheda vicina e' a GND). Senza vicino sotto la scheda fa da master.", X - 10, Y - 7)
s.place(ADD, "U3", "CD74HC283M96", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", X + 25, Y + 30, {
    "A1": "STK_ID_IN0", "A2": "STK_ID_IN1", "A3": "STK_ID_IN2", "A4": "GND_D", "B1": "VCC_3V3_S0", "B2": "GND_D", "B3": "GND_D", "B4": "GND_D",
    "C0": "GND_D", "VCC": "VCC_3V3_S0", "S1": "STK_ID_OUT0", "S2": "STK_ID_OUT1", "S3": "STK_ID_OUT2", "S4": "NC", "C4": "NC", "GND": "GND_D"},
    mpn="CD74HC283M96", lcsc="C543032")
caps(s, [(nxt("R"), "10k", "STK_ID_IN0", "GND_D", None), (nxt("R"), "10k", "STK_ID_IN1", "GND_D", None), (nxt("R"), "10k", "STK_ID_IN2", "GND_D", None),
         (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None), (nxt("R"), "10k", "VCC_3V3_S0", "STK_PRESENT_UP_L", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "STK_PRESENT_DN_L", None)], X + 75, Y + 10, cols=6)
Y = 400
s.text("PWR_EN: GPIO4_B1 (STK_PWR_EN_OUT) -> 1k -> J807 pin 79 (10k a GND: nodo sopra spento finche il SoC non lo abilita). Su J808 il PWR_EN da sotto -> 0R (N) -> BUCK_EN (foglio Alimentazione).", X - 10, Y - 12)
s.text("12V_SENSE (pin 83): riservato, 0R DNP verso VIN_12V. UART della console: J808 76 -> 100R -> UART2_RX, UART2_TX -> 100R -> J808 78 (la scheda sotto la legge con la sua UART5).", X - 10, Y - 7)
caps(s, [(nxt("R"), "1k", "STK_PWR_EN_OUT", "STK_PWR_EN_UP", None), (nxt("R"), "10k", "STK_PWR_EN_UP", "GND_D", None),
         (nxt("R"), "0R (N)", "STK_PWR_EN_DN", "BUCK_EN", None), (nxt("R"), "10k", "STK_PWR_EN_DN", "GND_D", None),
         (nxt("R"), "0R DNP", "VIN_12V", "STK_12V_SENSE", None), (nxt("R"), "100R", "STK_DN_UART_RX", "UART2_RX", None),
         (nxt("R"), "100R", "UART2_TX", "STK_DN_UART_TX", None), (nxt("R"), "10k", "VCC_3V3_S0", "STK_UART_UP_RX", None)], X, Y + 5, cols=8)

# ---------------- bus open-drain, pull-up sul master ---------------------------------------------------------------------------------
Y = 450
s.text("Pull-up dei bus solo sul master (M): I2C_STACK 2.2k, SYNC#/ALERT#/RESET_ALL# 4.7k a VCC_3V3_S0. RESET_ALL#: Schottky verso RESET_L (RK806 RESETB/NPOR) solo sui nodi (N).", X - 10, Y - 12)
caps(s, [(nxt("R"), "2.2k (M)", "VCC_3V3_S0", "STK_I2C_SCL", None), (nxt("R"), "2.2k (M)", "VCC_3V3_S0", "STK_I2C_SDA", None),
         (nxt("R"), "4.7k (M)", "VCC_3V3_S0", "STK_SYNC_L", None), (nxt("R"), "4.7k (M)", "VCC_3V3_S0", "STK_ALERT_L", None),
         (nxt("R"), "4.7k (M)", "VCC_3V3_S0", "STK_RESET_ALL_L", None)], X, Y + 5)
s.place("Device:D_Schottky", nxt("D"), "B5819WS (N)", "Diode_SMD:D_SOD-323", X + 60, Y + 10, {"1": "STK_RESET_ALL_L", "2": "RESET_L"}, mpn="B5819WS", lcsc="C22624")

# ---------------- PPS ----------------------------------------------------------------------------------------------------------------
Y = 500
s.text("PPS: GNSS_PPS (NEO-M9N del master) -> 74LVC1G125 -> 33R -> STK_PPS (bus, letto da GPIO4_A3 su ogni scheda). OE# = STK_PPS_DRV_L (GPIO4_A5) con 10k a 3.3 V: buffer spento di default, lo accende solo il master.", X - 10, Y - 12)
s.place("74xGxx:74LVC1G125", "U4", "74LVC1G125GW", "Package_TO_SOT_SMD:SOT-353_SC-70-5", X + 15, Y + 15,
        {"1": "STK_PPS_DRV_L", "2": "GNSS_PPS", "3": "GND_D", "4": "STK_PPS_BUF", "5": "VCC_3V3_S0"}, mpn="74LVC1G125GW", lcsc="C52140430")
caps(s, [(nxt("R"), "33R", "STK_PPS_BUF", "STK_PPS", None), (nxt("R"), "10k", "VCC_3V3_S0", "STK_PPS_DRV_L", None),
         (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None), (nxt("R"), "100k", "GNSS_PPS", "GND_D", None)], X + 40, Y + 5)
print("porte:", s.write(PRJ, 243.84, 210.82, f"{PRJ}/Scheda.kicad_sym"))
