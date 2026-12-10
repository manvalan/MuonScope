"""Foglio KiCad 10 'GNSS e RTC' della scheda RK3588: u-blox NEO-M9N con antenna attiva su SMA, RTC HYM8563S su I2C0,
pila CR1220 di backup condivisa. Serie 9xx."""
import os
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet
from comune import GP, RAILS, C0603, ee_part, caps

PRJ = sys.argv[1]
g = Sheet("GNSS e RTC", "gnss.kicad_sch", 900, 10, RAILS, GP, paper="A3")
for k in ["RF_GPS:NEO-M9N", "Device:R", "Device:C", "Device:L", "Device:D_Schottky", "Device:D_TVS", "Device:Crystal", "Connector:TestPoint"]:
    g.std(k)
SMA_ID, SMA_FP = g.mik("BWSMA-KE-P001")
BAT_ID, BAT_FP = g.mik("CR1220-2")
RTC, RTC_FP, RTC_LCSC = ee_part(g, "HYM8563S", left=lambda n: n in ("OSCI", "OSCO", "VDD", "VSS"), desc="Haoyangmeng HYM8563S RTC I2C 0x51")

g.text("GNSS: u-blox NEO-M9N-00B (LCSC C5119087), pin dal datasheet UBX-19014285 tabella 9 (= simbolo NEO-M9N di KiCad), come sulla RK3568. Serie 9xx. GNSS solo sul master (M), RTC su tutte le schede.", 20, 15)
g.text("UART9_M2: TXD del modulo -> GNSS_UART_RX (GPIO3_D4), RXD <- GNSS_UART_TX (GPIO3_D5). TIMEPULSE -> 33R -> GNSS_PPS: buffer 74LVC1G125 verso STK_PPS sul foglio Stack (solo master). EXTINT da GPIO4_A4.", 20, 20)
g.text("Alimentazione VCC_3V3_S3 (resta accesa in sospensione: hot start). D_SEL aperto = UART + I2C, V_USB a GND (USB non usata), LNA_EN e riservati liberi.", 20, 25)
g.place("RF_GPS:NEO-M9N", "U1", "NEO-M9N-00B (M)", "RF_GPS:ublox_NEO", 100, 110, {
    "1": "GNSS_SAFEBOOT_L", "2": "NC", "3": "GNSS_TP", "4": "GNSS_EXTINT", "5": "NC", "6": "NC", "7": "GND_D", "8": "GNSS_RESET_L",
    "9": "GNSS_VCC_RF", "10": "GND_D", "11": "GNSS_RF_IN", "12": "GND_D", "13": "GND_D", "14": "NC", "15": "NC", "16": "NC",
    "17": "NC", "18": "NC", "19": "NC", "20": "GNSS_UART_RX", "21": "GNSS_UART_TX", "22": "BCKP_3V", "23": "VCC_3V3_S3",
    "24": "GND_D"}, mpn="NEO-M9N-00B", lcsc="C5119087")
g.place("Connector:TestPoint", "TP1", "SAFEBOOT_N", "TestPoint:TestPoint_Pad_D1.0mm", 60, 70, {"1": "GNSS_SAFEBOOT_L"})
g.place("Connector:TestPoint", "TP2", "RESET_N", "TestPoint:TestPoint_Pad_D1.0mm", 75, 70, {"1": "GNSS_RESET_L"})
X, Y = 200, 55
g.text("VCC 10 uF + 100 nF. Antenna attiva su SMA (MIKILAB BWSMA-KE-P001): VCC_RF -> 10R -> 27 nH -> RF_IN, ESD a bassa capacita sul centrale, linea 50 ohm corta.", X - 5, Y - 10)
caps(g, [("C1", "10uF", "VCC_3V3_S3", "GND_D", None), ("C2", "100nF", "VCC_3V3_S3", "GND_D", None),
         ("R1", "10R", "GNSS_VCC_RF", "GNSS_ANT_BIAS", None), ("C3", "10nF", "GNSS_ANT_BIAS", "GND_D", None)], X, Y)
g.place("Device:L", "L1", "27nH", "Inductor_SMD:L_0603_1608Metric", X + 45, Y, {"1": "GNSS_ANT_BIAS", "2": "GNSS_RF_IN"})
g.place("Device:D_TVS", "D1", "ESD5V3U1U-02LS", "Diode_SMD:D_0603_1608Metric", X + 60, Y, {"1": "GNSS_RF_IN", "2": "GND_D"})
g.place(SMA_ID, "J1", "BWSMA-KE-P001 (M)", SMA_FP, X + 85, Y, {"1": "GNSS_RF_IN", "2": "GND_D", "3": "GND_D", "4": "GND_D", "5": "GND_D"}, mpn="BWSMA-KE-P001")
g.R("R2", "33R", X, Y + 30, "GNSS_TP", "GNSS_PPS")
g.text("TIMEPULSE 1 PPS -> 33R -> GNSS_PPS (foglio Stack).", X - 5, Y + 22)

# ---------------- RTC e backup -----------------------------------------------------------------------------------------------------
X, Y = 200, 120
g.text("RTC HYM8563S (LCSC C155754, compatibile PCF8563) su I2C0_M2 (0x51, pull-up sul foglio CPU), INT -> RTC_INT_L (GPIO0_D3). Quarzo 32.768 kHz 12.5 pF con 2x 10 pF.", X - 5, Y - 12)
g.text("BCKP_3V = OR di diodi Schottky tra VCC_3V3_S3 e la pila CR1220 (MIKILAB CR1220-2): alimenta VDD dell'RTC e V_BCKP del GNSS. Nessuna ricarica della pila.", X - 5, Y - 7)
g.place(RTC, "U2", "HYM8563S", RTC_FP, X + 20, Y + 20, {"OSCI": "RTC_XI", "OSCO": "RTC_XO", "VDD": "BCKP_3V", "VSS": "GND_D", "SDA": "I2C0_SDA",
                                                       "SCL": "I2C0_SCL", "~{INT}": "RTC_INT_L", "CLKOUT": "NC"}, mpn="HYM8563S", lcsc=RTC_LCSC)
g.place("Device:Crystal", "Y1", "32.768kHz", "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", X + 60, Y + 10, {"1": "RTC_XI", "2": "RTC_XO"}, mpn="Q13FC1350000400")
caps(g, [("C4", "10pF", "RTC_XI", "GND_D", None), ("C5", "10pF", "RTC_XO", "GND_D", None), ("C6", "100nF", "BCKP_3V", "GND_D", None),
         ("C7", "1uF", "BCKP_3V", "GND_D", None)], X + 75, Y)
g.place("Device:D_Schottky", "D2", "BAT54", "Diode_SMD:D_SOD-323", X + 20, Y + 50, {"2": "VCC_3V3_S3", "1": "BCKP_3V"}, mpn="BAT54WS")
g.place("Device:D_Schottky", "D3", "BAT54", "Diode_SMD:D_SOD-323", X + 20, Y + 65, {"2": "BCKP_BAT", "1": "BCKP_3V"}, mpn="BAT54WS")
g.place(BAT_ID, "BT1", "CR1220", BAT_FP, X + 50, Y + 65, {"1": "BCKP_BAT", "2": "GND_D"}, mpn="CR1220-2")
g.text("BT901: pin 1 = +, pin 2 = - (da verificare sul footprint MIKILAB prima del layout).", X - 5, Y + 80)
print("porte:", g.write(PRJ, 345.44, 210.82, f"{PRJ}/Scheda.kicad_sym"))
