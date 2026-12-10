"""Foglio KiCad 10 'Rete' della scheda RK3588: PHY Gigabit RTL8211F-CG su GMAC1 RGMII + RJ45 HR911130C (dal foglio Rete della RK3568). Serie 6xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet, box_symbol
from kilib import LIBNAME
from comune import GP, RAILS, C0603

PRJ = sys.argv[1]
LIBF = f"{PRJ}/{LIBNAME}.kicad_sym"
# =============================== RETE: RTL8211F-CG ==============================================
s = Sheet("Rete", "rete.kicad_sch", 600, 7, RAILS, GP, paper="A3")
RTL = [("20", "TXC", "L"), ("18", "TXD0", "L"), ("17", "TXD1", "L"), ("16", "TXD2", "L"), ("15", "TXD3", "L"), ("19", "TXCTL", "L"),
       ("27", "RXC/PHYAD1", "L"), ("25", "RXD0/RXDLY", "L"), ("24", "RXD1/TXDLY", "L"), ("23", "RXD2/PLLOFF", "L"), ("22", "RXD3/PHYAD0", "L"),
       ("26", "RXCTL/PHYAD2", "L"), ("13", "MDC", "L"), ("14", "MDIO", "L"), ("31", "INTB/PMEB", "L"), ("12", "PHYRSTB", "L"),
       ("35", "CLKOUT", "L"), ("36", "XTAL_IN", "L"), ("37", "XTAL_OUT", "L"),
       ("1", "MDIP0", "R"), ("2", "MDIN0", "R"), ("4", "MDIP1", "R"), ("5", "MDIN1", "R"), ("6", "MDIP2", "R"), ("7", "MDIN2", "R"),
       ("9", "MDIP3", "R"), ("10", "MDIN3", "R"), ("32", "LED0/CFG_EXT", "R"), ("33", "LED1/CFG_LDO0", "R"), ("34", "LED2/CFG_LDO1", "R"),
       ("39", "RSET", "R"), ("30", "REG_OUT", "R"), ("21", "DVDD10", "R"), ("3", "AVDD10", "R"), ("8", "AVDD10", "R"), ("38", "AVDD10", "R"),
       ("11", "AVDD33", "R"), ("40", "AVDD33", "R"), ("29", "DVDD33", "R"), ("28", "DVDD_RG", "R"), ("41", "EPAD_GND", "R")]
# simbolo di progetto (pin dal datasheet, tutti visibili): quello MIKILAB ha AVDD10/AVDD33 come pin di alimentazione nascosti,
# che KiCad collega a net globali con quel nome (VCC_3V3_S0 diventerebbe "AVDD33"). Footprint dalla libreria MIKILAB.
RTL_ID = f"{LIBNAME}:RTL8211F-CG"
s.add_sym(RTL_ID, box_symbol(LIBNAME, "RTL8211F-CG", RTL, "Realtek RTL8211F-CG, PHY Gigabit RGMII, QFN-40 5x5"))
_, _, RTL_FP = __import__("kilib").mik("RTL8211F-CG")
for k in ["Device:R", "Device:C", "Device:L", "Device:Crystal_GND24"]:
    s.std(k)
RJ_ID, RJ_FP = s.mik("HR911130C")
s.text("RETE: PHY Realtek RTL8211F-CG (datasheet rev. 1.7) su GMAC1 RGMII dell'RK3588 (VCCIO5 3.3 V), alimentato da VCC_3V3_S0. Serie 6xx. Net RGMII_*/PHY_* globali verso il foglio CPU.", 20, 15)
s.text("Strap (4.7k): PHYAD = 001, PLLOFF = 0, TXDLY = 1 e RXDLY = 1 (rgmii-id, ritardi nel PHY), CFG_EXT = 1 con CFG_LDO = 00: pad RGMII alimentati da fuori a 3.3 V.", 20, 20)
s.place(RTL_ID, "U1", "RTL8211F-CG", RTL_FP, 110, 120, {
    "20": "PHY_TXC_P", "18": "PHY_TXD0_P", "17": "PHY_TXD1_P", "16": "PHY_TXD2_P", "15": "PHY_TXD3_P", "19": "PHY_TXCTL_P",
    "27": "PHY_RXC_P", "25": "PHY_RXD0_P", "24": "PHY_RXD1_P", "23": "PHY_RXD2_P", "22": "PHY_RXD3_P", "26": "PHY_RXCTL_P",
    "13": "PHY_MDC", "14": "PHY_MDIO", "31": "PHY_INT_L", "12": "PHY_RST_L", "35": "PHY_CLKOUT", "36": "PHY_XI", "37": "PHY_XO",
    "1": "MDI0_P", "2": "MDI0_N", "4": "MDI1_P", "5": "MDI1_N", "6": "MDI2_P", "7": "MDI2_N", "9": "MDI3_P", "10": "MDI3_N",
    "32": "PHY_LED0", "33": "PHY_LED1", "34": "PHY_LED2", "39": "PHY_RSET", "30": "PHY_REG_OUT", "21": "PHY_VDD10",
    "3": "PHY_VDD10", "8": "PHY_VDD10", "38": "PHY_VDD10", "11": "VCC_3V3_S0", "40": "VCC_3V3_S0", "29": "VCC_3V3_S0", "28": "VCC_3V3_S0",
    "41": "GND_D"}, mpn="RTL8211F-CG")
X, Y = 200, 50
s.text("22R serie vicino al SoC su TXC, TXD0-3, TXCTL (MAC -> PHY) e vicino al PHY su RXC, RXD0-3, RXCTL (come Hardware Design Guide RK3568 tab. 2-42; RK3588 uguale).", X - 5, Y - 10)
for i, (a, b) in enumerate([("RGMII_TXCLK", "PHY_TXC_P"), ("RGMII_TXD0", "PHY_TXD0_P"), ("RGMII_TXD1", "PHY_TXD1_P"),
                            ("RGMII_TXD2", "PHY_TXD2_P"), ("RGMII_TXD3", "PHY_TXD3_P"), ("RGMII_TXCTL", "PHY_TXCTL_P")]):
    s.R(f"R{1 + i}", "22R", X + 10 * i, Y, a, b, fp="Resistor_SMD:R_0402_1005Metric")   # serie RGMII vicino al SoC
for i, (a, b) in enumerate([("PHY_RXC_P", "RGMII_RXCLK"), ("PHY_RXD0_P", "RGMII_RXD0"), ("PHY_RXD1_P", "RGMII_RXD1"),
                            ("PHY_RXD2_P", "RGMII_RXD2"), ("PHY_RXD3_P", "RGMII_RXD3"), ("PHY_RXCTL_P", "RGMII_RXCTL")]):
    s.R(f"R{24 + i}", "22R", X + 65 + 10 * i, Y, a, b, fp="Resistor_SMD:R_0402_1005Metric")   # serie RGMII vicino al PHY
X, Y = 200, 90
s.text("Strap su RXD/RXC/RXCTL e LED (4.7k). LED1/LED2 attivi alti verso i LED dell'RJ45 (510R); LED0 solo strap CFG_EXT.", X - 5, Y - 10)
straps = [("R7", "VCC_3V3_S0", "PHY_RXD3_P"), ("R8", "PHY_RXC_P", "GND_D"), ("R9", "PHY_RXCTL_P", "GND_D"), ("R10", "PHY_RXD2_P", "GND_D"),
          ("R11", "VCC_3V3_S0", "PHY_RXD1_P"), ("R12", "VCC_3V3_S0", "PHY_RXD0_P"), ("R13", "VCC_3V3_S0", "PHY_LED0"),
          ("R14", "PHY_LED1", "GND_D"), ("R15", "PHY_LED2", "GND_D")]
for i, (ref, a, b) in enumerate(straps):
    s.R(ref, "4.7k", X + 10 * i, Y, a, b)
X, Y = 200, 130
s.text("MDIO 1.5k a 3.3 V, INT 4.7k, PHYRSTB 10k + 100 nF (il PHY esce dal reset da solo, Linux puo' ripeterlo da GPIO3_B2). RSET 2.49k 1%.", X - 5, Y - 10)
s.R("R16", "1.5k", X, Y, "VCC_3V3_S0", "PHY_MDIO")
s.R("R17", "4.7k", X + 10, Y, "VCC_3V3_S0", "PHY_INT_L")
s.R("R18", "10k", X + 20, Y, "VCC_3V3_S0", "PHY_RST_L")
s.C("C1", "100nF", X + 30, Y, "PHY_RST_L", "GND_D")
s.R("R19", "2.49k 1%", X + 40, Y, "PHY_RSET", "GND_D")
s.R("R20", "0R", X + 55, Y, "PHY_CLKOUT", "RGMII_MCLK", dnp=True)
s.text("R620 DNP: CLKOUT 125 MHz verso GMAC1_MCLKINOUT (GPIO3_B6), non usato di default. PHY_RST_L su GPIO3_B2, PHY_INT_L su GPIO3_C1.", X - 5, Y + 14)
X, Y = 200, 175
s.text("Quarzo 25 MHz +-50 ppm (requisito datasheet) con 2x 15 pF. Switching regulator 1.0 V: REG_OUT -> 2.2 uH -> AVDD10/DVDD10.", X - 5, Y - 12)
s.place("Device:Crystal_GND24", "Y1", "25MHz", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", X + 10, Y, {"1": "PHY_XI", "3": "PHY_XO", "2": "GND_D", "4": "GND_D"})
s.C("C2", "15pF", X, Y + 10, "PHY_XI", "GND_D")
s.C("C3", "15pF", X + 20, Y + 10, "PHY_XO", "GND_D")
s.place("Device:L", "L1", "2.2uH", "Inductor_SMD:L_0805_2012Metric", X + 40, Y, {"1": "PHY_REG_OUT", "2": "PHY_VDD10"})
for i, (ref, val, net, fp) in enumerate([("C4", "22uF", "PHY_VDD10", C0603), ("C5", "0.1uF", "PHY_VDD10", None), ("C6", "0.1uF", "PHY_VDD10", None),
                                         ("C7", "0.1uF", "PHY_VDD10", None), ("C8", "0.1uF", "PHY_VDD10", None), ("C9", "10uF", "VCC_3V3_S0", C0603),
                                         ("C10", "0.1uF", "VCC_3V3_S0", None), ("C11", "0.1uF", "VCC_3V3_S0", None), ("C12", "0.1uF", "VCC_3V3_S0", None),
                                         ("C13", "0.1uF", "VCC_3V3_S0", None)]):
    if fp:
        s.C(ref, val, X + 55 + 10 * i, Y, net, "GND_D", fp)
    else:
        s.C(ref, val, X + 55 + 10 * i, Y, net, "GND_D")
X, Y = 120, 220
s.text("RJ45 HanRun HR911130C (100/1000Base-T, magnetici e LED integrati). Prese centrali lato PHY (P1, comuni) a GND con 100 nF. P10 = rete Bob Smith verso lo schermo.", 20, Y - 30)
s.place(RJ_ID, "J1", "HR911130C", RJ_FP, X, Y, {
    "P2": "MDI0_P", "P3": "MDI0_N", "P4": "MDI1_P", "P7": "MDI1_N", "P5": "MDI2_P", "P6": "MDI2_N", "P8": "MDI3_P", "P9": "MDI3_N",
    "P1": "ETH_CT", "11": "ETH_LED1_A", "12": "GND_D", "14": "ETH_LED2_A", "13": "GND_D", "P10": "GND_D",
    "SHIELD0": "GND_D", "SHIELD1": "GND_D"}, mpn="HR911130C")
s.C("C14", "100nF", X + 40, Y + 15, "ETH_CT", "GND_D")
s.R("R22", "510R", X + 85, Y + 15, "PHY_LED1", "ETH_LED1_A")
s.R("R23", "510R", X + 95, Y + 15, "PHY_LED2", "ETH_LED2_A")
s.text("LED verde = LED1 del PHY (100M), giallo = LED2 (1000M), entrambi attivi alti.", 20, Y + 30)
s.text("Niente EEPROM MAC (la 25AA02E48 della RK3568): la MAC del GMAC1 si ricava dall'ID univoco dell'OTP dell'RK3588 (U-Boot), come sulla ROCK 5B.", 20, 280)
print("porte:", s.write(PRJ, 40.64, 210.82, LIBF))
