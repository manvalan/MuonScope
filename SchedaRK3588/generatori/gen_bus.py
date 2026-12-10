"""Foglio KiCad 10 'Bus MikiLab' della scheda RK3588 (solo master): FPC BUS_POWER 30 pin (Hirose FH12-30S) e MAIN 28 pin
(XUNPU FPC-05F-28PH20), pinout come la scheda RK3568, logica a 3.3 V. Espansore TCA9535 per ADDR/PREFIX/VREF/VBIAS/FAULT/ALERT. Serie 10xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet
from comune import GP, RAILS, C0603, caps

PRJ = sys.argv[1]
b = Sheet("Bus MikiLab", "bus-mikilab.kicad_sch", 1000, 11, RAILS, GP, paper="A2")
for k in ["Device:R", "Device:C", "Interface_Expansion:TCA9535PWR", "Power_Protection:TPD4E05U06DQA", "Connector:TestPoint"]:
    b.std(k)
FH_ID, FH_FP = b.mik("FH12-30S-0.5SH")
FPC_ID, FPC_FP = b.mik("FPC-05F-28PH20")
USON = "Package_SON:USON-10_2.5x1.0mm_P0.5mm"
cnt = {"R": 1, "C": 1}


def nxt(k):
    v = cnt[k]
    cnt[k] += 1
    return f"{k}{v}"


# MAIN 28 pin, BPS-MIKILAB-2026-REV5.1 (pin 28 = HIT#; la scheda e' J_OUT, testa della catena) - uguale alla RK3568
MAIN = {1: "GND_D", 2: "BUS_5V", 3: "BUS_3V3", 4: "GND_D", 5: "BUS_2V5_REF", 6: "BUS_1V25_REF", 7: "GND_A",
        8: "BUS_VBIAS_1", 9: "BUS_VBIAS_2", 10: "GND_D", 11: "MAIN_SPI_SCLK", 12: "MAIN_SPI_MOSI",
        13: "MAIN_SPI_MISO", 14: "MAIN_I2C_SDA", 15: "MAIN_I2C_SCL", 16: "GND_D", 17: "MAIN_SPI_CS_MASTER",
        18: "MAIN_SPI_ADDR_0", 19: "MAIN_SPI_ADDR_1", 20: "MAIN_SPI_ADDR_2", 21: "MAIN_SPI_PREFIX_0",
        22: "MAIN_SPI_PREFIX_1", 23: "MAIN_SPI_PREFIX_2", 24: "MAIN_SPI_ALERT_N", 25: "SPI_ID_0",
        26: "SPI_ID_1", 27: "SPI_ID_2", 28: "MAIN_HIT_N", 29: "GND_D", 30: "GND_D"}
# BUS_POWER_MIKILAB 30 pin (pinout di Michele); 24-26 VIN_SYS NON alimenta la scheda; 31/32 pad di montaggio
PWR = {1: "GND_A", 2: "BUS_VBIAS_1", 3: "BUS_VBIAS_2", 4: "GND_A", 5: "BUS_2V5_REF", 6: "BUS_1V25_REF",
       7: "GND_A", 8: "BUS_5V", 9: "BUS_3V3", 10: "GND_D", 11: "PWR_SPI_SCLK", 12: "PWR_SPI_MOSI",
       13: "PWR_SPI_MISO", 14: "GND_D", 15: "PWR_SPI_INA239A_CS", 16: "PWR_SPI_INA239B_CS",
       17: "PWR_SPI_DAC_CS", 18: "VREF_ENABLE", 19: "VBIAS_ENABLE", 20: "DAC61402_FAULT", 21: "GND_D",
       22: "GND_D", 23: "GND_D", 24: "BUS_VIN_SYS", 25: "BUS_VIN_SYS", 26: "BUS_VIN_SYS", 27: "GND_D", 28: "GND_D",
       29: "BUS_3V3", 30: "GND_D", 31: "GND_D", 32: "GND_D"}

b.text("BUS MIKILAB (serie 10xx, montato solo sul master: tutte le parti del foglio sono (M)). Pinout identico alla scheda RK3568: J1001 BUS_POWER 30 pin, J1002 MAIN 28 pin (BPS-MIKILAB-2026-REV5.1).", 20, 15)
b.text("Logica del bus a 3.3 V (VCC_3V3_S0, domini VCCIO4/VCCIO5/VCCIO6 dell'RK3588). Rail BUS_* passanti tra J1001 e J1002, non collegati ai rail della scheda.", 20, 21)
b.text("VIN_SYS (J1001 pin 24-26, 12 V 1.5 A) NON alimenta la scheda: un RK3588 assorbe fino a 18 W. Resta su BUS_VIN_SYS con un test point; la scheda si alimenta dal jack o dallo stack.", 20, 27)
b.place(FH_ID, "J1", "FH12-30S-0.5SH (M)", FH_FP, 70, 120, {str(k): v for k, v in PWR.items()}, mpn="FH12-30S-0.5SH(55)")
b.place(FPC_ID, "J2", "FPC-05F-28PH20 (M)", FPC_FP, 170, 120, {str(k): v for k, v in MAIN.items()}, mpn="FPC-05F-28PH20", lcsc="C2856807")
b.place("Connector:TestPoint", "TP1", "BUS_VIN_SYS", "TestPoint:TestPoint_Pad_D1.5mm", 70, 40, {"1": "BUS_VIN_SYS"})

X, Y = 260, 60
b.text("SPI: MAIN su SPI4_M2 (GPIO1_A0-A3), BUS_POWER su SPI2_M0 (GPIO1_A4-B1): 33R serie (SCLK/MOSI vicino al SoC, MISO vicino al connettore). CS: 10k a 3.3 V.", X - 10, Y - 12)
caps(b, [(nxt("R"), "33R", "MIKI_MAIN_SCLK", "MAIN_SPI_SCLK", None), (nxt("R"), "33R", "MIKI_MAIN_MOSI", "MAIN_SPI_MOSI", None),
         (nxt("R"), "33R", "MAIN_SPI_MISO", "MIKI_MAIN_MISO", None), (nxt("R"), "33R", "MIKI_PWR_SCLK", "PWR_SPI_SCLK", None),
         (nxt("R"), "33R", "MIKI_PWR_MOSI", "PWR_SPI_MOSI", None), (nxt("R"), "33R", "PWR_SPI_MISO", "MIKI_PWR_MISO", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "MAIN_SPI_CS_MASTER", None), (nxt("R"), "10k", "VCC_3V3_S0", "PWR_SPI_INA239A_CS", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "PWR_SPI_INA239B_CS", None), (nxt("R"), "10k", "VCC_3V3_S0", "PWR_SPI_DAC_CS", None)], X, Y, cols=10)
X, Y = 260, 100
b.text("I2C MAIN su I2C7_M2 (GPIO3_D2/D3): 2.2k. ALERT# e HIT# open drain: 4.7k. HIT# su GPIO1_D6 (ingresso, interrupt). ID iniziale 000: SPI_ID_0-2 a GND con 0R. GND_A-GND_D: 0R DNP.", X - 10, Y - 12)
caps(b, [(nxt("R"), "2.2k", "VCC_3V3_S0", "MAIN_I2C_SCL", None), (nxt("R"), "2.2k", "VCC_3V3_S0", "MAIN_I2C_SDA", None),
         (nxt("R"), "4.7k", "VCC_3V3_S0", "MAIN_SPI_ALERT_N", None), (nxt("R"), "4.7k", "VCC_3V3_S0", "MAIN_HIT_N", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "DAC61402_FAULT", None),
         (nxt("R"), "0R", "SPI_ID_0", "GND_D", None), (nxt("R"), "0R", "SPI_ID_1", "GND_D", None), (nxt("R"), "0R", "SPI_ID_2", "GND_D", None)], X, Y, cols=10)
b.R(nxt("R"), "0R", X + 90, Y + 20, "GND_A", "GND_D", dnp=True)

X, Y = 260, 150
b.text("U1001 TCA9535PWR (LCSC C130204) su I2C5_M2, indirizzo 0x20 (A0-A2 a GND), INT -> IOX_INT_L (GPIO4_B7, 10k). P00-P05 ADDR_0-2/PREFIX_0-2 con 100R serie, P06 VREF_ENABLE, P07 VBIAS_ENABLE,", X - 10, Y - 12)
b.text("P10 <- DAC61402_FAULT, P11 <- MAIN_SPI_ALERT_N (ALERT# arriva al SoC tramite INT), P12-P17 liberi. All'accensione tutti ingressi: ENABLE con 100k a GND.", X - 10, Y - 7)
b.place("Interface_Expansion:TCA9535PWR", "U1", "TCA9535PWR (M)", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", X + 20, Y + 35, {
    "1": "IOX_INT_L", "2": "GND_D", "3": "GND_D", "21": "GND_D", "22": "I2C5_SCL", "23": "I2C5_SDA", "24": "VCC_3V3_S0", "12": "GND_D",
    "4": "IOX_ADDR0", "5": "IOX_ADDR1", "6": "IOX_ADDR2", "7": "IOX_PREFIX0", "8": "IOX_PREFIX1", "9": "IOX_PREFIX2",
    "10": "VREF_ENABLE", "11": "VBIAS_ENABLE", "13": "DAC61402_FAULT", "14": "MAIN_SPI_ALERT_N",
    "15": "NC", "16": "NC", "17": "NC", "18": "NC", "19": "NC", "20": "NC"}, mpn="TCA9535PWR", lcsc="C130204")
caps(b, [(nxt("R"), "100R", "IOX_ADDR0", "MAIN_SPI_ADDR_0", None), (nxt("R"), "100R", "IOX_ADDR1", "MAIN_SPI_ADDR_1", None),
         (nxt("R"), "100R", "IOX_ADDR2", "MAIN_SPI_ADDR_2", None), (nxt("R"), "100R", "IOX_PREFIX0", "MAIN_SPI_PREFIX_0", None),
         (nxt("R"), "100R", "IOX_PREFIX1", "MAIN_SPI_PREFIX_1", None), (nxt("R"), "100R", "IOX_PREFIX2", "MAIN_SPI_PREFIX_2", None),
         (nxt("R"), "100k", "VREF_ENABLE", "GND_D", None), (nxt("R"), "100k", "VBIAS_ENABLE", "GND_D", None),
         (nxt("R"), "10k", "VCC_3V3_S0", "IOX_INT_L", None), (nxt("C"), "100nF", "VCC_3V3_S0", "GND_D", None)], X + 60, Y + 20, cols=10)

X, Y = 260, 230
b.text("ESD TPD4E05U06DQA vicino ai connettori su SPI MAIN, I2C MAIN, ALERT#/HIT# e SPI BUS_POWER.", X - 10, Y - 12)
for i, (p, q, r_, t) in enumerate([("MAIN_SPI_SCLK", "MAIN_SPI_MOSI", "MAIN_SPI_MISO", "MAIN_SPI_CS_MASTER"),
                                   ("MAIN_I2C_SDA", "MAIN_I2C_SCL", "MAIN_SPI_ALERT_N", "MAIN_HIT_N"),
                                   ("PWR_SPI_SCLK", "PWR_SPI_MOSI", "PWR_SPI_MISO", "DAC61402_FAULT")]):
    b.place("Power_Protection:TPD4E05U06DQA", f"U{2 + i}", "TPD4E05U06DQA (M)", USON, X + 10 + 45 * i, Y + 15,
            {"1": p, "2": q, "4": r_, "5": t, "3": "GND_D", "8": "GND_D"}, mpn="TPD4E05U06DQAR")
print("porte:", b.write(PRJ, 447.04, 210.82, f"{PRJ}/Scheda.kicad_sym"))
