"""Foglio KiCad 10 'CPU' della scheda RK3588: SoC in 11 unità, 24 MHz, RESET/MASKROM, console UART2, resistenze REXT/ZQ,
disaccoppiamento. Serie 3xx. Ball map: datasheet Rockchip RK3588 Rev 1.1 (tabella 2-1), 1088 sfere, in rk3588_balls.json."""
import json
import os
import re
import sys
SC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SC)
from kisheet import Sheet, multi_symbol, place_multi, G
from kilib import LIBNAME
from comune import GP, RAILS, C0402, C0603, R0603, FERR, caps

PRJ = sys.argv[1]
BALLS = json.load(open(os.path.join(SC, "rk3588_balls.json")))
assert len(BALLS) == 1088

# ---------------- assegnazione dei GPIO: gpio -> (net, funzione della sfera usata) -----------------------------------------------
# Domini (schema Radxa ROCK 5B v1.45, pagine 11, 13, 15, 19): PMUIO1 GPIO0_A0-B4 1.8 V; PMUIO2 GPIO0_B5-D6 3.3 V; VCCIO1 GPIO1_C0-D5
# 1.8 V (non usato); EMMCIO GPIO2_A0-A3/D0-D7 1.8 V; VCCIO2 GPIO4_D0-D5 = VCCIO_SD_S0; VCCIO3 GPIO2_A4-C5/GPIO4_C2-C6 1.8 V (non usato);
# VCCIO4 GPIO1_A0-B7/D6-D7 3.3 V; VCCIO5 GPIO3_A0-D5 3.3 V; VCCIO6 GPIO4_A0-C1 3.3 V.
GPIO = {
    # PMUIO1 1.8 V: PMIC RK806 su SPI2_M2 (come ROCK 5B), sleep, VSEL dei RK860, SD detect
    "GPIO0_A1": ("TSADC_SHUT", "TSADC_SHUT"), "GPIO0_A2": ("PMIC_SLEEP1", "PMIC_SLEEP1"), "GPIO0_A3": ("CPU_BIG0_VSEL", "GPIO"),
    "GPIO0_A4": ("SD_DET_L", "SDMMC_DET"), "GPIO0_A5": ("PMIC_SPI_CLK", "SPI2_CLK_M2"), "GPIO0_A6": ("PMIC_SPI_MOSI", "SPI2_MOSI_M2"),
    "GPIO0_A7": ("PMIC_INT_L", "PMIC_INT_L"), "GPIO0_B1": ("PMIC_SPI_CS_L", "SPI2_CS0_M2"), "GPIO0_B3": ("PMIC_SPI_MISO", "SPI2_MISO_M2"),
    # PMUIO2 3.3 V (VCC_3V3_S3): console, I2C dei RK860 e dell'RTC, sideband pcie3x4 (endpoint, scheda sotto)
    "GPIO0_B5": ("UART2_TX", "UART2_TX_M0"), "GPIO0_B6": ("UART2_RX", "UART2_RX_M0"), "GPIO0_C1": ("NPU_VSEL", "GPIO"),
    "GPIO0_C6": ("PCIE3X4_CLKREQ_L", "PCIE30X4_CLKREQN_M0"), "GPIO0_C7": ("PCIE3X4_WAKE_L", "PCIE30X4_WAKEN_M0"),
    "GPIO0_D0": ("PCIE3X4_PERST_L", "PCIE30X4_PERSTN_M0"), "GPIO0_D1": ("I2C0_SCL", "I2C0_SCL_M2"), "GPIO0_D2": ("I2C0_SDA", "I2C0_SDA_M2"),
    "GPIO0_D3": ("RTC_INT_L", "GPIO"), "GPIO0_D4": ("I2C1_SCL", "I2C1_SCL_M2"), "GPIO0_D5": ("I2C1_SDA", "I2C1_SDA_M2"),
    "GPIO0_D6": ("CPU_BIG1_VSEL", "GPIO"),
    # EMMCIO 1.8 V: eMMC 8 bit HS400
    "GPIO2_D0": ("EMMC_D0", "EMMC_D0"), "GPIO2_D1": ("EMMC_D1", "EMMC_D1"), "GPIO2_D2": ("EMMC_D2", "EMMC_D2"), "GPIO2_D3": ("EMMC_D3", "EMMC_D3"),
    "GPIO2_D4": ("EMMC_D4", "EMMC_D4"), "GPIO2_D5": ("EMMC_D5", "EMMC_D5"), "GPIO2_D6": ("EMMC_D6", "EMMC_D6"), "GPIO2_D7": ("EMMC_D7", "EMMC_D7"),
    "GPIO2_A0": ("EMMC_CMD", "EMMC_CMD"), "GPIO2_A1": ("EMMC_CLK", "EMMC_CLKOUT"), "GPIO2_A2": ("EMMC_DS", "EMMC_DATA_STROBE"),
    "GPIO2_A3": ("EMMC_RST_L", "EMMC_RSTN"),
    # VCCIO2 = VCCIO_SD_S0 (3.3/1.8 V): microSD su SDMMC
    "GPIO4_D0": ("SD_D0", "SDMMC_D0"), "GPIO4_D1": ("SD_D1", "SDMMC_D1"), "GPIO4_D2": ("SD_D2", "SDMMC_D2"), "GPIO4_D3": ("SD_D3", "SDMMC_D3"),
    "GPIO4_D4": ("SD_CMD", "SDMMC_CMD"), "GPIO4_D5": ("SD_CLK_S", "SDMMC_CLK"),
    # VCCIO4 3.3 V: bus MikiLab (MAIN su SPI4_M2, BUS_POWER su SPI2_M0), ID/PRESENT dello stack, sideband pcie3x2 (root, scheda sopra)
    "GPIO1_A0": ("MIKI_MAIN_MISO", "SPI4_MISO_M2"), "GPIO1_A1": ("MIKI_MAIN_MOSI", "SPI4_MOSI_M2"), "GPIO1_A2": ("MIKI_MAIN_SCLK", "SPI4_CLK_M2"),
    "GPIO1_A3": ("MAIN_SPI_CS_MASTER", "SPI4_CS0_M2"),
    "GPIO1_A4": ("MIKI_PWR_MISO", "SPI2_MISO_M0"), "GPIO1_A5": ("MIKI_PWR_MOSI", "SPI2_MOSI_M0"), "GPIO1_A6": ("MIKI_PWR_SCLK", "SPI2_CLK_M0"),
    "GPIO1_A7": ("PWR_SPI_INA239A_CS", "SPI2_CS0_M0"), "GPIO1_B0": ("PWR_SPI_INA239B_CS", "SPI2_CS1_M0"), "GPIO1_B1": ("PWR_SPI_DAC_CS", "GPIO"),
    "GPIO1_B2": ("STK_ID_IN0", "GPIO"), "GPIO1_B3": ("STK_ID_IN1", "GPIO"), "GPIO1_B4": ("STK_ID_IN2", "GPIO"),
    "GPIO1_B5": ("STK_PRESENT_DN_L", "GPIO"),
    "GPIO1_B6": ("PCIE3X2_WAKE_L", "PCIE30X2_WAKEN_M3"), "GPIO1_B7": ("PCIE3X2_PERST_L", "PCIE30X2_PERSTN_M3"),
    "GPIO1_D7": ("PCIE3X2_CLKREQ_L", "PCIE30X2_CLKREQN_M3"), "GPIO1_D6": ("MAIN_HIT_N", "GPIO"),
    # VCCIO5 3.3 V: GMAC1 RGMII verso RTL8211F, I2C dello stack, UART verso la scheda sopra, slot M.2 (pcie2x1l2), I2C MikiLab, GNSS
    "GPIO3_A0": ("RGMII_TXD2", "GMAC1_TXD2"), "GPIO3_A1": ("RGMII_TXD3", "GMAC1_TXD3"), "GPIO3_A2": ("RGMII_RXD2", "GMAC1_RXD2"),
    "GPIO3_A3": ("RGMII_RXD3", "GMAC1_RXD3"), "GPIO3_A4": ("RGMII_TXCLK", "GMAC1_TXCLK"), "GPIO3_A5": ("RGMII_RXCLK", "GMAC1_RXCLK"),
    "GPIO3_A7": ("RGMII_RXD0", "GMAC1_RXD0"), "GPIO3_B0": ("RGMII_RXD1", "GMAC1_RXD1"), "GPIO3_B1": ("RGMII_RXCTL", "GMAC1_RXDV_CRS"),
    "GPIO3_B2": ("PHY_RST_L", "GPIO"), "GPIO3_B3": ("RGMII_TXD0", "GMAC1_TXD0"), "GPIO3_B4": ("RGMII_TXD1", "GMAC1_TXD1"),
    "GPIO3_B5": ("RGMII_TXCTL", "GMAC1_TXEN"), "GPIO3_B6": ("RGMII_MCLK", "GMAC1_MCLKINOUT"),
    "GPIO3_B7": ("STK_I2C_SCL", "I2C3_SCL_M1"), "GPIO3_C0": ("STK_I2C_SDA", "I2C3_SDA_M1"), "GPIO3_C1": ("PHY_INT_L", "GPIO"),
    "GPIO3_C2": ("PHY_MDC", "GMAC1_MDC"), "GPIO3_C3": ("PHY_MDIO", "GMAC1_MDIO"),
    "GPIO3_C4": ("STK_UART_UP_TX", "UART5_TX_M1"), "GPIO3_C5": ("STK_UART_UP_RX", "UART5_RX_M1"), "GPIO3_C6": ("M2_PEDET", "GPIO"),
    "GPIO3_C7": ("M2_CLKREQ_L", "PCIE20X1_2_CLKREQN_M0"), "GPIO3_D0": ("M2_WAKE_L", "PCIE20X1_2_WAKEN_M0"),
    "GPIO3_D1": ("M2_PERST_L", "PCIE20X1_2_PERSTN_M0"), "GPIO3_D2": ("MAIN_I2C_SCL", "I2C7_SCL_M2"), "GPIO3_D3": ("MAIN_I2C_SDA", "I2C7_SDA_M2"),
    "GPIO3_D4": ("GNSS_UART_RX", "UART9_RX_M2"), "GPIO3_D5": ("GNSS_UART_TX", "UART9_TX_M2"),
    # VCCIO6 3.3 V: segnali lenti dello stack, I2C locale, USB, ventola, controlli
    "GPIO4_A0": ("STK_SYNC_L", "GPIO"), "GPIO4_A1": ("STK_RESET_ALL_L", "GPIO"), "GPIO4_A2": ("STK_ALERT_L", "GPIO"),
    "GPIO4_A3": ("STK_PPS", "GPIO"), "GPIO4_A4": ("GNSS_EXTINT", "GPIO"), "GPIO4_A5": ("STK_PPS_DRV_L", "GPIO"),
    "GPIO4_A6": ("I2C5_SCL", "I2C5_SCL_M2"), "GPIO4_A7": ("I2C5_SDA", "I2C5_SDA_M2"),
    "GPIO4_B0": ("STK_PRESENT_UP_L", "GPIO"), "GPIO4_B1": ("STK_PWR_EN_OUT", "GPIO"), "GPIO4_B2": ("FAN_PWM", "PWM14_M1"),
    "GPIO4_B3": ("HOST_VBUS_EN", "GPIO"), "GPIO4_B4": ("HOST_OC_L", "GPIO"), "GPIO4_B5": ("FUSB_INT_L", "GPIO"),
    "GPIO4_B6": ("HOST_INT_L", "GPIO"), "GPIO4_B7": ("IOX_INT_L", "GPIO"), "GPIO4_C0": ("OTG_VBUS_EN", "GPIO"),
    "GPIO4_C1": ("M2_PWR_EN", "GPIO"),
}


def gpio_of(name):
    m = re.search(r"GPIO\d_[A-D]\d", name)
    return m.group(0) if m else None


# controllo: la funzione scelta esiste davvero su quella sfera (datasheet Rev 1.1 + funzioni I2S aggiunte nelle revisioni successive)
_EE = json.load(open(os.path.join(SC, "parti_easyeda.json")))["RK3588"]["pins"]
for b, (name, dom) in BALLS.items():
    g = gpio_of(name)
    if g in GPIO and GPIO[g][1] != "GPIO":
        assert GPIO[g][1] in name.split("/") or GPIO[g][1] in _EE[b].split("/"), (g, GPIO[g], name)
assert all(any(gpio_of(n) == g for n, _ in BALLS.values()) for g in GPIO)

# ---------------- alimentazioni: nome della sfera (senza indice) -> rail (come ROCK 5B v1.45 pagine 10-19) -----------------------
PWR = {
    "VDD_CPU_BIG0": "VDD_CPU_BIG0_S0", "VDD_CPU_BIG0_MEM": "VDD_CPU_BIG0_S0", "VDD_CPU_BIG1": "VDD_CPU_BIG1_S0",
    "VDD_CPU_BIG1_MEM": "VDD_CPU_BIG1_MEM_S0", "VDD_CPU_LIT": "VDD_CPU_LIT_S0", "VDD_CPU_LIT_MEM": "VDD_CPU_LIT_S0",
    "VDD_GPU": "VDD_GPU_S0", "VDD_GPU_MEM": "VDD_GPU_S0", "VDD_NPU": "VDD_NPU_S0", "VDD_NPU_MEM": "VDD_NPU_S0",
    "VDD_LOGIC": "VDD_LOG_S0", "VDD_VDENC": "VDD_VDENC_S0", "VDD_VDENC_MEM": "VDD_VDENC_S0",
    "DDR_CH0_VDD": "VDD_DDR_S0", "DDR_CH1_VDD": "VDD_DDR_S0", "DDR_CH0_VDD_MIF": "VDD_DDR_S0", "DDR_CH1_VDD_MIF": "VDD_DDR_S0",
    "DDR_CH0_VDDQ": "VDDQ_DDR_S0", "DDR_CH1_VDDQ": "VDDQ_DDR_S0", "DDR_CH0_VDDQ_CK": "VDDQ_DDR_S0", "DDR_CH1_VDDQ_CK": "VDDQ_DDR_S0",
    "DDR_CH0_VDDQ_CKE": "VDD2_DDR_S3", "DDR_CH1_VDDQ_CKE": "VDD2_DDR_S3",
    "DDR_CH0_PLL_DVDD": "VDDA_DDR_PLL_S0", "DDR_CH1_PLL_DVDD": "VDDA_DDR_PLL_S0",
    "DDR_CH0_PLL_AVDD1V8": "VCCA_1V8_S0", "DDR_CH1_PLL_AVDD1V8": "VCCA_1V8_S0",
    "PLL_DVDD0V75": "VDD_0V75_S0", "PLL_AVDD1V8": "VCCA_1V8_S0", "OSC_1V8": "VCCA_1V8_S0", "PMU_0V75": "VDD_0V75_S3",
    "PMUIO1_1V8": "VCC1V8_PMU_DDR_S3", "PMUIO2_1V8": "VCC1V8_PMU_DDR_S3", "PMUIO2": "VCC_3V3_S3",
    "OTP_VDDOTP_0V75": "VDD_0V75_S0", "SARADC_AVDD_1V8": "VCCA_1V8_S0", "EMMCIO_1V8": "VCC_1V8_S3",
    "VCCIO1_1V8": "VCC_1V8_S0", "VCCIO2_1V8": "VCC_1V8_S0", "VCCIO2": "VCCIO_SD_S0", "VCCIO3_1V8": "VCC_1V8_S0",
    "VCCIO4_1V8": "VCC_1V8_S0", "VCCIO4": "VCC_3V3_S0", "VCCIO5_1V8": "VCC_1V8_S0", "VCCIO5": "VCC_3V3_S0",
    "VCCIO6_1V8": "VCC_1V8_S0", "VCCIO6": "VCC_3V3_S0",
    "USB20_DVDD_0V75": "VDDA_0V75_S0", "USB20_AVDD_1V8": "VCCA_1V8_S0", "USB20_AVDD_3V3": "VCCA_3V3_S0",
    "TYPEC0_DP0_VDD_0V85": "VDDA_0V85_S0", "TYPEC0_DP0_VDDA_0V85": "VDDA_0V85_S0", "TYPEC0_DP0_VDDH_1V8": "VCCA_1V8_S0",
    "TYPEC1_DP1_VDD_0V85": "VDDA_0V85_S0", "TYPEC1_DP1_VDDA_0V85": "VDDA_0V85_S0", "TYPEC1_DP1_VDDH_1V8": "VCCA_1V8_S0",
    "PCIE20_SATA30_0_AVDD_0V85": "VDDA_0V85_S0", "PCIE20_SATA30_0_AVDD_1V8": "VCCA_1V8_S0",
    "PCIE20_SATA30_1_AVDD_0V85": "VDDA_0V85_S0", "PCIE20_SATA30_1_AVDD_1V8": "VCCA_1V8_S0",
    "PCIE20_SATA30_USB30_2_AVDD_0V85": "VDDA_0V85_S0", "PCIE20_SATA30_USB30_2_AVDD_1V8": "VCCA_1V8_S0",
    "PCIE30_PORT0_AVDD0V75": "VDD_0V75_S0", "PCIE30_PORT0_AVDD1V8": "VCCA_1V8_S0",
    "PCIE30_PORT1_AVDD0V75": "VDD_0V75_S0", "PCIE30_PORT1_AVDD1V8": "VCCA_1V8_S0",
    # PHY video non usati: alimentati come sulla ROCK 5B (niente sfere di alimentazione flottanti), segnali liberi
    "HDMI/eDP_TX0_AVDD_0V75": "VDDA_0V75_S0", "HDMI/eDP_TX0_VDD_0V75": "VDDA_0V75_S0", "HDMI/eDP_TX0_VDD_CMN_1V8": "VCCA_1V8_S0",
    "HDMI/eDP_TX0_VDD_IO_1V8": "VCCA_1V8_S0", "HDMI/eDP_TX1_AVDD_0V75": "VDDA_0V75_S0", "HDMI/eDP_TX1_VDD_0V75": "VDDA_0V75_S0",
    "HDMI/eDP_TX1_VDD_CMN_1V8": "VCCA_1V8_S0", "HDMI/eDP_TX1_VDD_IO_1V8": "VCCA_1V8_S0",
    "HDMI_RX_AVDD0V75": "VDDA_0V75_S0", "HDMI_RX_DVDD3V3": "VCCA_3V3_S0",
    "MIPI_CSI0_AVCC0V75": "VDDA_0V75_S0", "MIPI_CSI0_AVCC1V8": "VCCA_1V8_S0", "MIPI_CSI1_AVCC0V75": "VDDA_0V75_S0",
    "MIPI_CSI1_AVCC1V8": "VCCA_1V8_S0", "MIPI_D/C_PHY0_VDD": "VDDA_0V75_S0", "MIPI_D/C_PHY0_VDD_1V2": "VDDA_1V2_S0",
    "MIPI_D/C_PHY0_VDD_1V8": "VCCA_1V8_S0", "MIPI_D/C_PHY1_VDD": "VDDA_0V75_S0", "MIPI_D/C_PHY1_VDD_1V2": "VDDA_1V2_S0",
    "MIPI_D/C_PHY1_VDD_1V8": "VCCA_1V8_S0",
}

SIG = {  # sfere non GPIO usate
    "XIN_24M": "XIN24M", "XOUT_24M": "XOUT24M", "NPOR_u": "RESET_L", "SARADC_IN0_BOOT": "SARADC_BOOT", "SARADC_IN2": "VIN_SENSE",
    "TYPEC0_USB20_OTG_DP": "USB_OTG_DP", "TYPEC0_USB20_OTG_DM": "USB_OTG_DM", "TYPEC0_USB20_VBUSDET": "USB_OTG_VBUSDET",
    "TYPEC0_SSTX1P/DP0_TX1P": "TYPEC0_TX1_P_S", "TYPEC0_SSTX1N/DP0_TX1N": "TYPEC0_TX1_N_S",
    "TYPEC0_SSTX2P/DP0_TX3P": "TYPEC0_TX2_P_S", "TYPEC0_SSTX2N/DP0_TX3N": "TYPEC0_TX2_N_S",
    "TYPEC0_SSRX1P/DP0_TX0P": "TYPEC0_RX1_P", "TYPEC0_SSRX1N/DP0_TX0N": "TYPEC0_RX1_N",
    "TYPEC0_SSRX2P/DP0_TX2P": "TYPEC0_RX2_P", "TYPEC0_SSRX2N/DP0_TX2N": "TYPEC0_RX2_N",
    "USB20_HOST1_DP": "USB_HOST1_DP", "USB20_HOST1_DM": "USB_HOST1_DM",
    "PCIE20_2_TXP/SATA30_2_TXP/USB30_SSTXP": "USB3_HOST_TX_P_S", "PCIE20_2_TXN/SATA30_2_TXN/USB30_SSTXN": "USB3_HOST_TX_N_S",
    "PCIE20_2_RXP/SATA30_2_RXP/USB30_SSRXP": "USB3_HOST_RX_P", "PCIE20_2_RXN/SATA30_2_RXN/USB30_SSRXN": "USB3_HOST_RX_N",
    "PCIE20_0_TXP/SATA30_0_TXP": "M2_TX_P_S", "PCIE20_0_TXN/SATA30_0_TXN": "M2_TX_N_S",
    "PCIE20_0_RXP/SATA30_0_RXP": "M2_RX_P", "PCIE20_0_RXN/SATA30_0_RXN": "M2_RX_N",
    "PCIE20_0_REFCLKP": "M2_REFCLK_P", "PCIE20_0_REFCLKN": "M2_REFCLK_N",
    # PHY PCIe 3.0: lane 0-1 (porta 0, controller pcie3x4 endpoint) verso la scheda SOTTO, lane 2-3 (porta 1, pcie3x2 root) verso SOPRA
    "PCIE30_PORT0_TX0P": "PCIE_DN_TX0_P_S", "PCIE30_PORT0_TX0N": "PCIE_DN_TX0_N_S", "PCIE30_PORT0_TX1P": "PCIE_DN_TX1_P_S",
    "PCIE30_PORT0_TX1N": "PCIE_DN_TX1_N_S", "PCIE30_PORT0_RX0P": "PCIE_DN_RX0_P", "PCIE30_PORT0_RX0N": "PCIE_DN_RX0_N",
    "PCIE30_PORT0_RX1P": "PCIE_DN_RX1_P", "PCIE30_PORT0_RX1N": "PCIE_DN_RX1_N",
    "PCIE30_PORT1_TX0P": "PCIE_UP_TX0_P_S", "PCIE30_PORT1_TX0N": "PCIE_UP_TX0_N_S", "PCIE30_PORT1_TX1P": "PCIE_UP_TX1_P_S",
    "PCIE30_PORT1_TX1N": "PCIE_UP_TX1_N_S", "PCIE30_PORT1_RX0P": "PCIE_UP_RX0_P", "PCIE30_PORT1_RX0N": "PCIE_UP_RX0_N",
    "PCIE30_PORT1_RX1P": "PCIE_UP_RX1_P", "PCIE30_PORT1_RX1N": "PCIE_UP_RX1_N",
    "PCIE30_PORT0_REF_CLKP": "REFCLK_PHY_P", "PCIE30_PORT0_REF_CLKN": "REFCLK_PHY_N",
    "PCIE30_PORT0_RESREF": "SOC_PCIE30_RESREF0", "PCIE30_PORT1_RESREF": "SOC_PCIE30_RESREF1",
    "TYPEC0_USB20_OTG0_REXT": "SOC_OTG0_REXT", "TYPEC0_DP0_REXT": "SOC_TYPEC0_REXT", "TYPEC1_USB20_OTG1_REXT": "SOC_OTG1_REXT",
    "TYPEC1_DP1_REXT": "SOC_TYPEC1_REXT", "USB20_HOST0_REXT": "SOC_HOST0_REXT", "USB20_HOST1_REXT": "SOC_HOST1_REXT",
}


def ddr_net(name):
    """Sfere DDR del SoC: stessi nomi di net della ROCK 5B (DQ/DQS/DM/A/CK diretti, CKE con 49.9R vicino alla DRAM sul foglio DDR)."""
    m = re.match(r"DDR_(CH[01])_(.+)_([ABCD])$", name)
    if not m:
        return None
    ch, sg, sub = m.groups()
    if sg.startswith(("WCK", "A6")):
        return "NC"                                   # solo LPDDR5
    if sg == "RESET":
        return "DDR_RESET"
    if sg == "ZQ":
        return f"SOC_DDR_{ch}_ZQ_{sub}"
    sg = {"LP4/4X_CKE0/LP5_CS0": "CKE0", "LP4/4X_CKE1/LP5_CS1": "CKE1", "LP4/4X_CS0": "CS0", "LP4/4X_CS1": "CS1"}.get(sg, sg)
    return f"DDR_{ch}_{sg}_{sub}"


def net(num, nm):
    name, dom = BALLS[num]
    g = gpio_of(name)
    if g:
        return GPIO.get(g, ("NC",))[0]
    if dom == "VSS" or name.startswith("TVSS"):
        return "GND_D"
    base = re.sub(r"_\d+$", "", name)
    if name in SIG:
        return SIG[name]
    if base in PWR:
        return PWR[base]
    if name.startswith("DDR_"):
        d = ddr_net(name)
        if d:
            return d
    return "NC"   # PHY video, TYPEC1, PCIE20_1, HOST0, SARADC liberi, TSADC_TEST_OUT, AD4 (NC)


# ---------------- simbolo in 11 unità ----------------------------------------------------------------------------------------------
def pin_name(name):
    g = gpio_of(name)
    if g:
        f = GPIO.get(g, (None, None))[1]
        return f"{f}/{g}" if f and f != "GPIO" else g
    return re.sub(r"_[duz]$", "", name).replace("LP4/4X_", "").replace("/LP5_CS0", "").replace("/LP5_CS1", "")


def unit_of(name, dom):
    if name.startswith("DDR_CH0") and "PLL" not in name and "VDD" not in name:
        return 1
    if name.startswith("DDR_CH1") and "PLL" not in name and "VDD" not in name:
        return 2
    if re.match(r"VDD_(CPU|GPU|NPU|LOGIC|VDENC)", name):
        return 3
    if dom == "VSS":
        return 5
    if dom == "POWER" or name.startswith(("DDR_", "PMU_")):
        return 4
    if dom in ("PMUIO1", "PMUIO2") or name.startswith(("XIN", "XOUT", "NPOR", "TSADC", "SARADC", "TVSS", "NC")):
        return 7
    if dom in ("VCCIO1", "EMMCIO", "VCCIO2", "VCCIO3"):
        return 8
    if dom in ("VCCIO4", "VCCIO5", "VCCIO6"):
        return 9
    if name.startswith(("PCIE", "USB", "TYPEC")):
        return 10
    return 11


def natkey(t):
    s_ = t[1]
    g = re.search(r"GPIO(\d)_([A-D])(\d)", s_)
    if g:
        return ("GPIO", int(g.group(1)), g.group(2), int(g.group(3)), "")
    m = re.match(r"([A-Za-z_/]+?)(\d+)(.*)$", s_)
    return (m.group(1), 0, "", int(m.group(2)), m.group(3)) if m else (s_, 0, "", 0, "")


units = [[] for _ in range(11)]
for ball, (name, dom) in BALLS.items():
    units[unit_of(name, dom) - 1].append((ball, pin_name(name)))
units = [sorted(u, key=natkey) for u in units]
vss = units[4]                                   # unit_of non usa la 6: le VSS (421) vanno su due unità
assert not units[5]
units[4], units[5] = vss[:len(vss) // 2], vss[len(vss) // 2:]
TITLES = ["DDR CH0 (A, B)", "DDR CH1 (C, D)", "CORE (CPU, GPU, NPU, LOGIC, VDENC)", "ALIMENTAZIONI PHY/PLL/IO", "VSS 1/2", "VSS 2/2",
          "PMUIO1 / PMUIO2 / OSC / SARADC", "VCCIO1 / EMMCIO / VCCIO2 / VCCIO3", "VCCIO4 / VCCIO5 / VCCIO6", "PCIe / SATA / USB / Type-C",
          "VIDEO: HDMI / eDP / MIPI (non usati)"]
assert len(units) == len(TITLES) and sum(len(u) for u in units) == 1088
RK_SYM, RK_PINS = multi_symbol(LIBNAME, "RK3588", units, "Rockchip RK3588, FCBGA1088L 23x23 mm passo 0.65 mm", w=30.48, titles=TITLES)

s = Sheet("CPU", "cpu.kicad_sch", 300, 2, RAILS, GP, paper="A0")
s.add_sym(f"{LIBNAME}:RK3588", RK_SYM)
for k in ["Device:R", "Device:C", "Device:FerriteBead", "Switch:SW_Push", "Connector_Generic:Conn_01x03"]:
    s.std(k)
XTAL_ID, XTAL_FP = s.mik("X322524MOB4SI")
SW_FP = "Scheda:XKB_TS-1187A_SW_5.1x5.1mm"

# posizioni delle unità: colonne da 160 mm, unità impilate dall'alto
COLS = [[1, 10], [2, 7], [3, 4, 8], [5], [6], [9, 11]]
pos = {}
for c, col in enumerate(COLS):
    y = 50
    for uu in col:
        half = (len(RK_PINS[uu]) + 1) // 2
        hgt = 2.54 * (half + 1)
        pos[uu] = (90 + 165 * c, y + G(hgt / 2) + 8)
        y += hgt + 30
place_multi(s, f"{LIBNAME}:RK3588", "U1", "RK3588", f"{LIBNAME}:Rockchip_FCBGA-1088_23x23mm_P0.65mm", RK_PINS, net, pos,
            mpn="RK3588", lcsc="C5156490")
s.text("CPU: Rockchip RK3588 (FCBGA1088L 23x23 mm, passo 0.65 mm, LCSC C5156490). Ball map: datasheet Rockchip RK3588 Rev 1.1 tabella 2-1, confrontata con il simbolo EasyEDA di C5156490 (1088/1088 sfere). Serie 3xx.", 20, 20)
s.text("Domini IO: PMUIO1 1.8 V (VCC1V8_PMU_DDR_S3), PMUIO2 3.3 V (VCC_3V3_S3), EMMCIO 1.8 V (VCC_1V8_S3), VCCIO2 = VCCIO_SD_S0 (microSD), VCCIO4/5/6 3.3 V (VCC_3V3_S0, *_1V8 = VCC_1V8_S0). VCCIO1 e VCCIO3 (solo 1.8 V) non usati ma alimentati.", 20, 26)
s.text("Alimentazioni come Radxa ROCK 5B v1.45 (pagine 10-19). PHY video (HDMI/eDP/MIPI/HDMI RX), TYPEC1, PCIE20_1 e USB HOST0 non usati: alimentati, segnali liberi. Mappa completa in docs/pinmap-rk3588.md.", 20, 32)

X0, Y0 = 1080, 60

# ---------------- clock 24 MHz, reset, maskrom, console ----------------------------------------------------------------------------
X, Y = X0, Y0
s.text("24 MHz (come ROCK 5B pag. 11): quarzo 3225 X322524MOB4SI, 22R serie su XOUT_24M, 1M tra XIN e XOUT, 18 pF per lato (da adattare al CL del quarzo).", X - 10, Y - 12)
s.place(XTAL_ID, "Y1", "24MHz", XTAL_FP, X + 15, Y + 4, {"1": "XTAL24_X1", "3": "XIN24M", "2": "GND_D", "4": "GND_D"}, mpn="X322524MOB4SI")
s.C("C1", "18pF", X, Y + 14, "XTAL24_X1", "GND_D")
s.C("C2", "18pF", X + 30, Y + 14, "XIN24M", "GND_D")
s.R("R1", "22R", X + 40, Y + 14, "XOUT24M", "XTAL24_X1")
s.R("R2", "1M", X + 50, Y + 14, "XIN24M", "XOUT24M")

X, Y = X0, Y0 + 45
s.text("NPOR_u (dominio PMUIO1): rete RESET_L = RESETB dell'RK806 (open drain), 10k a VCC1V8_PMU_DDR_S3 e 100 nF; TSADC_SHUT con 0R; tasto RESET a GND.", X - 10, Y - 12)
s.R("R3", "10k", X, Y + 5, "VCC1V8_PMU_DDR_S3", "RESET_L")
s.C("C3", "100nF", X + 10, Y + 5, "RESET_L", "GND_D")
s.R("R4", "0R", X + 20, Y + 5, "TSADC_SHUT", "RESET_L")
s.place("Switch:SW_Push", "SW1", "RESET", SW_FP, X + 40, Y + 5, {"1": "RESET_L", "2": "GND_D"}, mpn="TS-1187A-B-A-B", lcsc="C318884")
s.text("Boot: SARADC_IN0_BOOT 10k a VCCA_1V8_S0 = avvio normale (SPI -> eMMC -> SD). Tasto MASKROM a GND = 0 V = maskrom USB (tabella boot ROCK 5B pag. 15).", X - 10, Y + 22)
s.R("R5", "10k", X, Y + 32, "VCCA_1V8_S0", "SARADC_BOOT")
s.C("C4", "1nF", X + 10, Y + 32, "SARADC_BOOT", "GND_D")
s.place("Switch:SW_Push", "SW2", "MASKROM", SW_FP, X + 30, Y + 32, {"1": "SARADC_BOOT", "2": "GND_D"}, mpn="TS-1187A-B-A-B", lcsc="C318884")
s.place("Connector_Generic:Conn_01x03", "J1", "UART2 debug", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", X + 60, Y + 32,
        {"1": "UART2_TX", "2": "UART2_RX", "3": "GND_D"})
s.text("J301 console UART2_M0 (GPIO0_B5 TX, GPIO0_B6 RX, PMUIO2 3.3 V), 1500000 baud. La stessa UART va anche alla scheda SOTTO (foglio Stack): non usare J301 con una scheda sotto collegata.", X - 10, Y + 47)
s.text("VIN_SENSE (SARADC_IN2, 1.8 V fondo scala): VIN_12V con partitore 100k/12k = 1.29 V a 12 V (fino a 15 V).", X - 10, Y + 60)
s.R("R6", "100k 1%", X, Y + 70, "VIN_12V", "VIN_SENSE")
s.R("R7", "12k 1%", X + 10, Y + 70, "VIN_SENSE", "GND_D")
s.C("C5", "100nF", X + 20, Y + 70, "VIN_SENSE", "GND_D")

# ---------------- pull-up ---------------------------------------------------------------------------------------------------------
X, Y = X0, Y0 + 150
s.text("I2C0_M2 (RK860-2 BIG0 0x42, RK860-3 BIG1 0x43, RTC HYM8563 0x51) e I2C1_M2 (RK860-2 NPU 0x42): 2.2k a VCC_3V3_S3 (dominio PMUIO2), come ROCK 5B.", X - 10, Y - 12)
s.text("PMIC_INT_L 10k a VCC1V8_PMU_DDR_S3 (PMUIO1). VSEL dei RK860 100k a GND (tensione VSEL=0 all'accensione). RTC_INT_L 10k a VCC_3V3_S3.", X - 10, Y - 7)
caps(s, [("R8", "2.2k", "VCC_3V3_S3", "I2C0_SCL", None), ("R9", "2.2k", "VCC_3V3_S3", "I2C0_SDA", None),
         ("R10", "2.2k", "VCC_3V3_S3", "I2C1_SCL", None), ("R11", "2.2k", "VCC_3V3_S3", "I2C1_SDA", None),
         ("R12", "10k", "VCC1V8_PMU_DDR_S3", "PMIC_INT_L", None), ("R13", "100k", "CPU_BIG0_VSEL", "GND_D", None),
         ("R14", "100k", "CPU_BIG1_VSEL", "GND_D", None), ("R15", "100k", "NPU_VSEL", "GND_D", None),
         ("R16", "10k", "VCC_3V3_S3", "RTC_INT_L", None)], X, Y + 5)

# ---------------- REXT / RESREF / ZQ ----------------------------------------------------------------------------------------------
X, Y = X0, Y0 + 190
s.text("Resistenze di riferimento dei PHY (ROCK 5B pag. 14 e 18): REXT USB2 200R 1%, REXT Type-C/DP 8.2k 1%, RESREF PCIe 3.0 200R 1%. ZQ DDR del SoC 240R 1% a VDDQ_DDR_S0 (pag. 12).", X - 10, Y - 12)
R0402 = "Resistor_SMD:R_0402_1005Metric"
rx = [("R17", "200R 1%", "SOC_OTG0_REXT"), ("R18", "8.2k 1%", "SOC_TYPEC0_REXT"), ("R19", "200R 1%", "SOC_OTG1_REXT"),
      ("R20", "8.2k 1%", "SOC_TYPEC1_REXT"), ("R21", "200R 1%", "SOC_HOST0_REXT"), ("R22", "200R 1%", "SOC_HOST1_REXT"),
      ("R23", "200R 1%", "SOC_PCIE30_RESREF0"), ("R24", "200R 1%", "SOC_PCIE30_RESREF1")]
caps(s, [(r, v, n, "GND_D", None) for r, v, n in rx], X, Y + 5)
zq = [("R25", "SOC_DDR_CH0_ZQ_A"), ("R26", "SOC_DDR_CH0_ZQ_B"), ("R27", "SOC_DDR_CH1_ZQ_C"), ("R28", "SOC_DDR_CH1_ZQ_D")]
caps(s, [(r, "240R 1%", n, "VDDQ_DDR_S0", None) for r, n in zq], X + 90, Y + 5)

# ---------------- disaccoppiamento (ROCK 5B v1.45 pagine 10-18; 0201 -> 0402, solo sotto il BGA) ----------------------------------
X, Y = X0, Y0 + 230
s.text("Disaccoppiamento come la ROCK 5B (C3001...): 100 nF/1 uF/4.7 uF/10 uF in 0402 sotto il package (i 0201 della ROCK 5B diventano 0402, mai 0201), 22 uF 0603 vicino.", X - 10, Y - 12)
s.text("VDD_CPU_BIG1_MEM_S0 da VDD_CPU_BIG1_S0 con ferrite 120R@100MHz + 22 uF (ROCK 5B pag. 23, FB2300); gli altri _MEM sul rail del core.", X - 10, Y - 7)
D = []
def dec(net, vals):
    for v in vals:
        D.append((v, net, C0603 if v in ("22uF", "47uF") else C0402))
dec("VDD_GPU_S0", ["22uF", "22uF", "22uF", "10uF", "10uF", "4.7uF", "1uF", "100nF", "100nF", "1uF"])
dec("VDD_CPU_BIG0_S0", ["100nF", "1uF", "1uF", "4.7uF", "10uF", "10uF", "22uF", "22uF", "22uF", "100nF", "1uF"])
dec("VDD_CPU_BIG1_S0", ["100nF", "100nF", "1uF", "1uF", "4.7uF", "10uF", "10uF", "22uF", "22uF", "22uF"])
dec("VDD_CPU_BIG1_MEM_S0", ["100nF", "1uF", "22uF"])
dec("VDD_CPU_LIT_S0", ["100nF", "4.7uF", "10uF", "10uF", "22uF", "22uF", "22uF", "100nF", "1uF"])
dec("VDD_LOG_S0", ["22uF", "22uF", "10uF", "10uF", "4.7uF", "1uF", "100nF", "100nF", "1uF"])
dec("VDD_VDENC_S0", ["22uF", "22uF", "10uF", "10uF", "1uF", "100nF", "100nF", "1uF"])
dec("VDD_NPU_S0", ["22uF", "22uF", "22uF", "22uF", "10uF", "1uF", "100nF", "1uF", "100nF"])
dec("VDD_DDR_S0", ["22uF", "10uF", "1uF", "100nF", "100nF", "100nF", "100nF"])
dec("VDDQ_DDR_S0", ["22uF", "4.7uF", "1uF", "100nF", "100nF", "100nF", "100nF"])
dec("VDD2_DDR_S3", ["1uF", "100nF", "100nF"])
dec("VDDA_DDR_PLL_S0", ["1uF", "100nF", "100nF"])
dec("VCCA_1V8_S0", ["4.7uF", "1uF", "100nF", "100nF", "100nF", "100nF", "100nF", "100nF"])
dec("VDD_0V75_S0", ["2.2uF", "1uF", "100nF", "100nF", "100nF"])
dec("VDD_0V75_S3", ["1uF", "100nF"])
dec("VCC1V8_PMU_DDR_S3", ["1uF", "100nF", "100nF"])
dec("VCC_3V3_S3", ["1uF", "100nF"])
dec("VCC_1V8_S3", ["1uF", "100nF"])
dec("VCC_1V8_S0", ["1uF", "100nF", "100nF", "100nF", "100nF", "100nF", "100nF"])
dec("VCC_3V3_S0", ["1uF", "100nF", "100nF", "100nF"])
dec("VCCIO_SD_S0", ["1uF", "100nF"])
dec("VDDA_0V75_S0", ["2.2uF", "1uF", "100nF", "100nF", "100nF"])
dec("VDDA_0V85_S0", ["2.2uF", "1uF", "100nF", "100nF", "100nF"])
dec("VDDA_1V2_S0", ["1uF", "100nF"])
dec("VCCA_3V3_S0", ["1uF", "100nF", "100nF"])
caps(s, [(f"C{2701 + i}", v, n, "GND_D", fp) for i, (v, n, fp) in enumerate(D)], X, Y + 5, cols=14)
nrow = (len(D) + 13) // 14
Y2 = Y + 5 + 20 * nrow + 10
s.place("Device:FerriteBead", "FB1", "120R@100MHz", FERR, X, Y2, {"1": "VDD_CPU_BIG1_S0", "2": "VDD_CPU_BIG1_MEM_S0"}, mpn="BLM18PG121SN1D")
print("disaccoppiamento:", len(D))
print("porte:", s.write(PRJ, 40.64, 40.64, f"{PRJ}/{LIBNAME}.kicad_sym"))
