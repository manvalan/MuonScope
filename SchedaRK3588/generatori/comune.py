"""Costanti e funzioni comuni ai generatori dei fogli della scheda RK3588."""
import json
import os
import re

from kilib import LIBNAME
from kisheet import box_symbol

SC = os.path.dirname(os.path.abspath(__file__))
EE = json.load(open(os.path.join(SC, "parti_easyeda.json")))

# Passivi: 0603 ovunque, 0402 solo per il disaccoppiamento sotto le BGA, mai 0201 (regola di Michele).
C0402, C0603, C0805, C1206 = ("Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric",
                              "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric")
R0603 = "Resistor_SMD:R_0603_1608Metric"
L1210, L1008, L0603 = "Inductor_SMD:L_1210_3225Metric", "Inductor_SMD:L_1008_2520Metric", "Inductor_SMD:L_0603_1608Metric"
FERR = "Inductor_SMD:L_0603_1608Metric"

# Net fra fogli: le alimentazioni sono etichette gerarchiche (pin sui fogli, collegati nel foglio radice), i segnali sono etichette
# globali riconosciute dal prefisso. Le net interne a un foglio usano nomi che NON iniziano con questi prefissi.
GP = ("DDR_", "PMIC_", "EMMC_", "SD_", "M2_", "PCIE", "SATA", "USB", "TYPEC", "OTG_", "RGMII_", "PHY_", "GNSS_", "RTC_", "STK_",
      "I2C", "SPI", "UART", "MAIN_", "PWR_SPI_", "VREF_ENABLE", "VBIAS_ENABLE", "DAC61402", "FAN_", "IOX_", "REFCLK", "CLKGEN_",
      "CPU_", "NPU_", "RESET_L", "PWRON_L", "SARADC", "TSADC", "HOST_", "FUSB_", "BUCK_EN", "VIN_SENSE", "MIKI_")

RAILS = ["VIN_STACK", "VIN_12V", "VCC4V0_SYS", "VCC5V0_SYS", "VCC3V3_M2",
         "VDD_CPU_BIG0_S0", "VDD_CPU_BIG1_S0", "VDD_CPU_LIT_S0", "VDD_GPU_S0", "VDD_NPU_S0", "VDD_LOG_S0", "VDD_VDENC_S0",
         "VDD_DDR_S0", "VDD2_DDR_S3", "VDDQ_DDR_S0", "VCC_2V0_PLDO_S3", "VCC_3V3_S3", "VCC_1V8_S3", "VCCA_1V8_S0", "VCC_1V8_S0",
         "VDDA_1V2_S0", "VCCA_3V3_S0", "VCCIO_SD_S0", "VCC1V8_PMU_DDR_S3", "VCC_1V1_NLDO_S3", "VDD_0V75_S3", "VDDA_DDR_PLL_S0",
         "VDDA_0V75_S0", "VDDA_0V85_S0", "VDD_0V75_S0", "VCC_3V3_S0"]


def ee_part(sheet, mpn, left=None, sym_name=None, desc=""):
    """Simbolo di progetto a blocco costruito dai pin del simbolo EasyEDA (numero -> nome): (lib_id, footprint, lcsc).
    left: funzione nome -> True se il pin va a sinistra (default: metà e metà in ordine di numero)."""
    d = EE[mpn]
    def key(n):
        m = re.match(r"([A-Z]*)(\d+)$", n)
        return (m.group(1), int(m.group(2))) if m else (n, 0)
    nums = sorted(d["pins"], key=key)
    if left is None:
        half = (len(nums) + 1) // 2
        sides = {n: ("L" if i < half else "R") for i, n in enumerate(nums)}
    else:
        sides = {n: ("L" if left(d["pins"][n]) else "R") for n in nums}
    pl = [(n, d["pins"][n].replace('"', "'"), sides[n]) for n in nums]
    name = sym_name or mpn
    lib_id = f"{LIBNAME}:{name}"
    sheet.add_sym(lib_id, box_symbol(LIBNAME, name, pl, desc or mpn))
    return lib_id, d["footprint"], d["lcsc"]


def own_part(sheet, name, pinlist, desc):
    """Simbolo di progetto da una lista [(numero, nome, lato)] presa dal datasheet."""
    lib_id = f"{LIBNAME}:{name}"
    sheet.add_sym(lib_id, box_symbol(LIBNAME, name, pinlist, desc))
    return lib_id


def caps(sheet, items, x0, y0, cols=12, dx=10, dy=20):
    """Griglia di condensatori/resistenze: items = [(ref, valore, net_a, net_b, footprint o None)]."""
    for i, (ref, val, a, b, fp) in enumerate(items):
        x, y = x0 + dx * (i % cols), y0 + dy * (i // cols)
        if ref.startswith("C"):
            sheet.C(ref, val, x, y, a, b, fp or C0603)
        else:
            sheet.R(ref, val, x, y, a, b, fp or R0603)
