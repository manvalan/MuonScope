# Scheda RK3588: scelte di progetto dello schema

Data 2026-12-11. Schema gerarchico KiCad 10 generato da `generatori/build.sh` (Python + kicad-cli), nello stile della scheda RK3568
(`SchedaH616`). Solo schema: niente placement né sbroglio. ERC: **0 errori, 0 avvisi** (`progetto-kicad/erc.rpt` viene rigenerato a ogni build).

## Fogli

| Pag. | Foglio | File | Serie | Contenuto |
|---|---|---|---|---|
| 1 | radice | `SchedaRK3588.kicad_sch` | | fogli e rail di alimentazione |
| 2 | CPU | `cpu.kicad_sch` | 3xx (disacc. C3001+) | RK3588 in 11 unità, 24 MHz, RESET/MASKROM, console UART2, REXT/ZQ, disaccoppiamento |
| 3 | DDR | `ddr.kicad_sch` | 4xx | 2x K4UCE3Q4AB-MGCL LPDDR4X (16 GB, 4 canali x16), terminazioni, disaccoppiamento |
| 4 | PMIC | `pmic.kicad_sch` | 2xx (C2001+) | RK806-1, 3x RK860 (BIG0, BIG1, NPU), SY8089 per gli NLDO, TPS22965 per VCC_3V3_S0 |
| 5 | Alimentazione | `alimentazione.kicad_sch` | 1xx | jack 12 V, strip 2x5 dello stack, eFuse TPS259474L, 2x MP8759GD (4.04 V e 5.15 V), TPS563201 per l'M.2, ventola |
| 6 | Memorie di massa | `memorie.kicad_sch` | 5xx | eMMC 64 GB HS400, microSD, slot M.2 M-key (NVMe o SATA) |
| 7 | Rete | `rete.kicad_sch` | 6xx | RTL8211F-CG su GMAC1 RGMII + RJ45 HR911130C |
| 8 | USB | `usb.kicad_sch` | 7xx | USB-C1 OTG (FUSB302B), USB-C2 host USB 3 (HD3SS3220), 2x SY6280, ESD |
| 9 | Stack | `stack.kicad_sch` | 8xx | J807 QSH (sopra) e J808 QTH (sotto), refclk 9FGV0241 + 9DBL0242, catena ID, PRESENT, PWR_EN, pull-up, buffer PPS |
| 10 | GNSS e RTC | `gnss.kicad_sch` | 9xx | NEO-M9N + SMA (solo master), RTC HYM8563S, pila CR1220 |
| 11 | Bus MikiLab | `bus-mikilab.kicad_sch` | 10xx | FPC BUS_POWER 30 pin + MAIN 28 pin (solo master), TCA9535 |

753 componenti (442 C, 218 R, 37 U, 19 L, 14 J, 8 D, 4 Y, 3 FB, 3 SW, 3 TP, 1 Q, 1 BT).
Varianti nel campo Value: **(M)** solo master, **(N)** solo nodo, DNP dove indicato.

## Convenzioni (uguali alla RK3568)

- Rail: etichette gerarchiche collegate nel foglio radice; un rail usato da un solo foglio diventa etichetta locale (`add_flags.py`).
- Segnali tra fogli: etichette globali riconosciute dal prefisso (`comune.py`, `GP`); `GND_D` sempre globale; il resto locale.
  `add_flags.py` si ferma se una stessa etichetta locale compare in due fogli.
- Riferimenti per foglio (U3xx sul foglio CPU, ecc.); sui fogli con più di 99 condensatori i condensatori hanno 4 cifre.
- Passivi 0603; 0402 solo per il disaccoppiamento sotto le BGA e per serie/terminazioni/accoppiamento AC delle linee veloci
  vicino ai pin (come sulla RK3568). Mai 0201: i 0201 della ROCK 5B sono diventati 0402.
- Simboli e footprint MIKILAB dove esistono (X322524/X322525MOB4SI, SY6280AAC, TPS563201DDCR, TPS22965DSGR, HR911130C,
  FEMDNN064G-C9A61, FH12-30S-0.5SH, FPC-05F-28PH20, DC-005, BWSMA-KE-P001, CR1220-2, RTL8211F-CG). Per DC-005, TPS22965 e RTL8211F
  il simbolo è di progetto (simbolo MIKILAB in formato 2021 o con pin di alimentazione nascosti), il footprint resta MIKILAB.
- Le altre parti vengono da EasyEDA/LCSC (`importa_easyeda.py`, `parti_easyeda.json`, footprint in `Scheda.pretty`) con simbolo a
  blocco generato dai nomi dei pin EasyEDA.

## Fonti

- **Ball map RK3588:** datasheet Rockchip RK3588 Rev 1.1, tabella 2-1 (1088 sfere) in `generatori/rk3588_balls.json`, confrontata
  con il simbolo EasyEDA di LCSC C5156490: 1088/1088 sfere coincidono; 21 nomi differiscono solo per funzioni I2S in più, AD4 è NC
  nella Rev 1.1 (OTP_VPP in EasyEDA). Package 34x34, righe A-AP senza I O Q S X Z, passo 0.65 mm, 23x23 mm (`gen_fp.py`).
- **Domini IO, alimentazioni, PMIC, DDR, refclk dei PHY:** schema Radxa ROCK 5B v1.45 (pagine 4, 10-23, 25).
- **Pinout LPDDR4X 200 sfere:** JEDEC JESD209-4, controllato con il simbolo EasyEDA di LCSC C29073172.
- **Pinout M.2 M-key:** PCI Express M.2 Specification rev 4.0, socket 3.
- **Bus MikiLab:** pinout della scheda RK3568 (BPS-MIKILAB-2026-REV5.1 e BUS_POWER di Michele).
- **Bus impilabile:** `docs/note-bom-rk3588.md` par. 3.
- Mappa completa delle sfere usate: `docs/pinmap-rk3588.md` (968 sfere collegate, 120 libere: PHY video, TYPEC1, PCIE20_1, HOST0).

## Scelte principali

- **IO:** PMUIO1 1.8 V (PMIC su SPI2_M2, VSEL dei RK860, SD detect), PMUIO2 3.3 V (console UART2, I2C0/I2C1 dei RK860 e dell'RTC,
  sideband pcie3x4), EMMCIO 1.8 V, VCCIO2 = VCCIO_SD_S0, VCCIO4/5/6 3.3 V (bus MikiLab, RGMII, stack, USB, M.2). VCCIO1 e VCCIO3
  (solo 1.8 V) non usati ma alimentati.
- **PMIC:** mappatura buck/LDO identica alla ROCK 5B (BUCK1 GPU, 2 CPU little, 3 LOGIC, 4 VDENC, 5 DDR, 6 VDD2 1.1 V, 7 2.0 V PLDO,
  8 3.3 V S3, 9 VDDQ 0.6 V, 10 1.8 V S3; RK860-2/-3 per BIG0/BIG1 su I2C0, RK860-2 per NPU su I2C1). Accensione automatica con VDC.
- **DDR:** chip 1 = canali CH0 A/B, chip 2 = CH1 C/D, collegamento per nome come la ROCK 5B; CKE con 49.9R vicino alla DRAM,
  ODT_CA 10k a VDD2, ZQ 240R a VDDQ, RESET_n comune con 1 nF DNP.
- **PCIe 3.0:** porta 0 (lane 0-1, pcie3x4 endpoint) verso la scheda sotto, porta 1 (lane 2-3, pcie3x2 root complex) verso quella
  sopra; accoppiamento AC 220 nF sui TX. Refclk unico per lo stack: 9FGV0241 (M) o refclk da sotto (N) con 0R, buffer 9DBL0242
  in bypass verso il PHY e verso la scheda sopra.
- **Stack bus lenti:** pinout del banco 2 definito qui (63/65/67 ID, 64/66 PRESENT, 70 PPS, 71/73 I2C, 75 SYNC#, 76/78 UART,
  77 RESET_ALL#, 79 PWR_EN, 81 ALERT#, 83 12V_SENSE, il resto GND). ID +1 con CD74HC283 (il 74HC283PW della BOM non è su LCSC).
- **M.2:** il TX del SoC va ai pin 41/43 con la polarità SATA (41 = SATA-B+ = PERn0): corretta per SATA; in PCIe il ricevitore del
  modulo inverte la polarità da solo (obbligatorio nella specifica PCIe). Condensatori TX 100 nF (M) / 10 nF (N), RX 0R (M) / 10 nF (N).
- **USB-C:** connettore cambiato in HRO TYPE-C-31-M-30 (24 pin, USB 3): il TYPE-C-31-M-12 della BOM è solo USB 2.0.
- **Bus MikiLab:** solo master, logica 3.3 V, VIN_SYS del BUS_POWER **non** collegato all'alimentazione della scheda (test point).

## Parti aggiunte o cambiate rispetto alla BOM

| Parte | LCSC | Motivo |
|---|---|---|
| HD3SS3220IRNHR | C701817 | CC e mux SuperSpeed della USB-C host |
| FUSB302BMPX | C132291 | CC della USB-C OTG |
| SY8089AAAC | C78988 | VCC_1V1_NLDO_S3 per gli NLDO dell'RK806 (come ROCK 5B) |
| SY6280AAC (seconda) | | VBUS della USB-C OTG |
| TPS22965DSGR | C122837 | VCC_3V3_S0 da VCC_3V3_S3 (come ROCK 5B) |
| AO3416 + B5819WS | C43307, C22624 | ventola |
| TCA9535PWR | C130204 | ADDR/PREFIX/VREF/VBIAS/FAULT/ALERT del bus MikiLab |
| CD74HC283M96 (SOIC-16) | C543032 | al posto del 74HC283PW, assente su LCSC |
| TYPE-C-31-M-30 | C2689970 | al posto del TYPE-C-31-M-12 (USB 2.0) |
| TPS259474L | C2864845 | il package è VQFN-10 2x2 mm, non QFN-20 come scritto nella BOM |

## Punti aperti (da verificare prima del layout)

1. **Footprint QTH-060-07-L-D-A:** EasyEDA non lo fornisce (C5852185, C5836406, C6633273 falliscono); è derivato dal QSH ed è
   marcato DA VERIFICARE sul disegno Samtec.
2. **Accoppiamento AC 0402** sulle linee PCIe/USB 3/M.2: eccezione alla regola 0603 (integrità del segnale); da confermare con Michele.
3. **PCIe3 PORT1 refclk** lasciato libero (refclk unico del PHY); 9DBL0242 in bypass, spread spectrum del 9FGV0241 spento: da
   verificare con il driver di endpoint.
4. **RGMII a 3.3 V** su GMAC1 (VCCIO5): Rockchip consiglia 1.8 V per il Gigabit; da validare (in alternativa VCCIO3 a 1.8 V con
   CFG_LDO del PHY a 1.8 V).
5. **Pila CR1220** condivisa tra RTC e V_BCKP del GNSS (durata della pila); polarità del footprint MIKILAB da controllare.
6. **RK806:** PWRCTRL2 e SYNC non usati; valori degli induttori (0.22/0.47 uH) e tensioni OTP da confermare sul datasheet RK806-1.
7. **RK860:** EN fisso a VCC_3V3_S3 con 100k (come ROCK 5B).
8. **VDDQ_CK** del PHY DDR sul rail VDDQ_DDR_S0; PHY HDMI/eDP/MIPI non usati: alimentati, REXT liberi.
9. **DDR:** training e blob Rockchip; lunghezze accoppiate da definire nelle regole di sbroglio.
10. **TPS259474L:** ITIMER 4.7 nF e soglie UVLO/OVLO da ricontrollare con il calcolatore TI.
11. **SY6280AAC:** RSET 3.3k (circa 2 A) da verificare sul datasheet; HOST_OC_L (GPIO4_B4) riservato, solo pull-up.
12. **HD3SS3220:** PORT alto (DFP) con 0R a 3.3 V e VBUS_DET 900k da confermare sul datasheet.
13. **MP8759GD:** MODE a GND (PFM a basso carico) e induttori 1.5 uH/10 A (SRP7028A) da confermare con il calcolo termico.
14. **Console UART2:** la stessa UART va al header J301 e alla scheda sotto (J808 pin 76/78): non usare J301 con una scheda sotto.
15. **Parti nuove non ancora nella libreria MIKILAB** (repository separato, non modificato).
