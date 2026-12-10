# Scheda RK3588 16 GB impilabile: BOM e architettura

Data 2026-12-10. Solo BOM e proposta: niente schema né placement finché Michele non dà il via.
BOM: `bom-rk3588.csv`. Un solo PCB con due montaggi: **M = master** (in fondo allo stack) e **N = nodo**.

## 1. Scelte principali

| Blocco | Scelta | Perché |
|---|---|---|
| SoC | RK3588, FCBGA-1088 23x23 mm, **passo 0.65 mm** | Stesso passo dell'H616: via-in-pad 0.15/0.25, una pista da 5 mil tra due via |
| RAM | 2x Samsung K4UCE3Q4AB-MGCL (LPDDR4X 64 Gb x32 ciascuna) = **16 GB**, 4 canali x16 | Stessa topologia della Rock 5B (2 package BGA-200). LPDDR4X invece di LPDDR5: supporto più maturo nel BSP e in mainline |
| PMIC | RK806-1 + 2x RK860-2 + RK860-3 | Schema di riferimento Rockchip, identico a Rock 5B (CPU big0, big1, NPU sui RK860) |
| Ingresso | 12 V dallo stack o dal jack, eFuse TPS25947, poi MP8759 a 4.0 V (PMIC) e 5.0 V | Come la Rock 5B, che usa gli stessi MP8759 |
| eMMC | FORESEE 64 GB eMMC 5.1 HS400, su tutte le schede | Taglia usata sulle altre schede |
| Storage extra | **Stesso slot M.2 su tutte le schede**: master con SSD NVMe, nodi con **SSD SATA M.2** (B+M key) | Richiesta di Michele (2026-12-10: SSD SATA sui nodi). Il combo PHY0 dell'RK3588 fa sia PCIe 2.0 sia SATA 3: un solo slot, scelta da device tree |
| microSD | Su tutte le schede, per il primo avvio e il recupero (Michele 2026-12-10) | Usa il controller SDMMC0 con i suoi pin, separato dal controller eMMC: nessun conflitto. VCCIO_SD 3.3/1.8 V dal PLDO del RK806 per l'UHS-I. Ordine di boot della ROM: SPI → eMMC → SD. Con l'eMMC vuota la scheda parte dalla microSD e da lì si scrive l'eMMC. Dopo, U-Boot sull'eMMC cerca prima la microSD, oppure si usa il tasto MASKROM |
| Rete | 1x Gigabit RTL8211F + RJ45 su ogni scheda | Come le altre schede, serve per la rete esterna e il debug |
| GNSS | NEO-M9N + SMA solo sul master, PPS distribuito a tutto lo stack | Tempo comune a tutte le schede |
| USB | USB-C 1 OTG/maskrom, USB-C 2 host USB 3.0 | Le due USB-C affiancate come preferisce Michele |
| Bus MikiLab | FPC BUS_POWER 30 pin + MAIN 28 pin, solo sul master | Il VIN_SYS del BUS_POWER (1.5 A) **non** basta per un RK3588: la scheda non si alimenta da lì |

## 2. Linee PCIe dell'RK3588 e come le divido

L'RK3588 ha un PHY PCIe 3.0 a 4 lane (divisibile in 2+2) e 3 combo PHY PCIe 2.0/SATA/USB3 a una lane.

| Risorsa | Uso | Banda |
|---|---|---|
| PCIe3 lane 0-1, controller **pcie3x4** in modalità **endpoint** | Link verso la scheda SOTTO (connettore J8) | 8 GT/s x2, circa 1.6 GB/s per verso |
| PCIe3 lane 2-3, controller **pcie3x2** in modalità **root complex** | Link verso la scheda SOPRA (connettore J7) | come sopra |
| Combo PHY0, PCIe 2.0 x1 **oppure SATA 3** | Slot M.2: NVMe sul master, SSD SATA sui nodi | circa 450 MB/s NVMe, circa 550 MB/s SATA |
| Combo PHY2 | USB 3.0 host (USB-C 2) | 5 Gb/s |
| Combo PHY1 | Libero (riserva: 2.5 GbE RTL8125B o SATA) | |

Solo il controller pcie3x4 può fare da endpoint, per questo il link verso il basso usa lui. Il supporto endpoint RK3588 è nel kernel mainline (serie "dw-rockchip: Add endpoint mode support" di Niklas Cassel, 2024). Sopra al link si usa `pci-epf-vntb` + `ntb_netdev`: ogni collegamento diventa un'interfaccia di rete e il cluster si usa con MPI, Dask, ecc.

**Clock:** il PHY PCIe3 ha un solo refclk per tutte e 4 le lane, quindi tutto lo stack gira su un **clock comune**. Il master lo genera (9FGV0241), ogni scheda lo riceve da sotto e lo ripete con il buffer 9DBL0242 verso il proprio PHY e verso la scheda sopra. La scelta tra le due sorgenti si fa con resistenze 0 Ω montate in base alla variante.

## 3. Bus impilabile

- **Connettore segnali:** Samtec Q Strip, QSH-060-01-L-D-A sopra e QTH-060-07-L-D-A sotto. Ha 120 pin passo 0.5 mm su 2 banchi, piano di massa centrale, **25 mm** tra due schede, ed è caratterizzato da Samtec per PCIe Gen3. Una strip DIP 2.54 mm non regge 8 Gb/s.
- **Connettore alimentazione:** strip 2x5 passo 2.54 mm a pin lunghi (Samtec ESQ-105, la lunghezza va scelta per 25.0 mm). Ha 5 pin a 12 V e 5 a GND da 3 A l'uno, quindi 15 A su tutto lo stack.
- **Collegamento punto-punto:** i pin del connettore sopra e di quello sotto hanno lo stesso numero ma net diverse (UP_x e DN_x). Passano invariati solo GND e i segnali "bus" della tabella.

### Pinout J7/J8 (120 pin)

Banco 1 (pin 1-60), alta velocità. Il verso è quello del link visto dalla scheda di sotto (RC), verso quella di sopra (EP).

| Pin dispari | Segnale | Pin pari | Segnale |
|---|---|---|---|
| 1, 3 | PCIE_TX0_P/N (RC→EP) | 2, 4 | PCIE_RX0_P/N (EP→RC) |
| 5 | GND | 6 | GND |
| 7, 9 | PCIE_TX1_P/N | 8, 10 | PCIE_RX1_P/N |
| 11 | GND | 12 | GND |
| 13, 15 | REFCLK_P/N (da sotto a sopra) | 14, 16 | riservati (secondo link x2 futuro) |
| 17 | GND | 18 | GND |
| 19 | PERST# (RC→EP) | 20 | CLKREQ# |
| 21 | WAKE# | 22 | GND |
| 23-59 | GND alternati a riservati alta velocità | 24-60 | idem |

Banco 2 (pin 61-120), segnali lenti a 3.3 V.

| Segnale | Tipo | Note |
|---|---|---|
| ID[2:0] | catena | La scheda legge l'ID da sotto, il 74HC283 fa +1 e lo passa sopra. Il master legge 000 tramite pull-down. Massimo 8 schede |
| PRESENT_DN# / PRESENT_UP# | catena | Ogni scheda sa se ha vicini sopra e sotto. Senza vicino sotto, la scheda fa da master |
| I2C_STACK SCL/SDA | bus | Gestione: il master legge temperatura e stato di tutti |
| PPS | bus | Dal NEO-M9N del master, buffer 74LVC1G125 su ogni scheda |
| SYNC/HIT# | bus open-drain | Trigger comune, stessa logica dell'HIT# del bus MikiLab |
| RESET_ALL# | bus open-drain | Reset di tutto lo stack dal master |
| PWR_EN | bus | Accensione in sequenza: il master tiene spenti i nodi finché non è pronto |
| ALERT# | bus open-drain | Pull-up unico sul master |
| UART_UP TX/RX | punto-punto | Console della scheda sopra, letta dalla scheda sotto |
| 12V_SENSE, GND | | I pin restanti sono GND |

## 4. Alimentazione

- 12 V entra da un solo jack (su qualunque scheda, di solito il master) e risale lo stack sulla strip 2.54.
- Ogni scheda ha un eFuse TPS25947 limitato a 4 A: un nodo in corto non spegne gli altri. L'accensione morbida limita lo spunto.
- Consumo per scheda: circa 7-8 W a riposo e 15-18 W a pieno carico (CPU + NPU), più 3-5 W per l'NVMe sul master. Con 8 schede servono **12 V 15 A** (180 W).

## 5. PCB

- **10 strati** con via-in-pad POFV, dove 8 sono il minimo. Con 1088 sfere a 0.65 mm, 4 canali LPDDR4X a 4266 MT/s e PCIe Gen3, servono 10 strati per non passare all'HDI.
- Fanout a 0.65 mm: via 0.15/0.25 in pad, 0.40 mm tra due via, quindi una pista da 5 mil con 5.4 mil di isolamento. È lo stesso vincolo già accettato per l'H616.
- Componenti sul top. Decoupling del SoC e delle RAM sul bottom in **0402, solo sotto i BGA** (come per la RK3568), 0603 ovunque altrove. Sul bottom vanno anche la microSD e l'header QTH.
- Dimensioni indicative 100x80 mm, 4 fori M3 agli angoli per i distanziali da 25 mm.

## 6. Costo stimato (componenti, 1 scheda, prezzi dicembre 2026)

| Variante | USD |
|---|---|
| Master | circa 440 |
| Nodo | circa 425 |

La **RAM pesa il 60 %** (2x 132 USD su LCSC): da fine 2025 il prezzo delle DRAM è più che raddoppiato. Le stesse parti Micron su Digikey sono esaurite e costano molto di più. Il PCB a 10 strati con via-in-pad costa a parte, circa 40-60 USD a scheda su 5 pezzi. Il montaggio va fatto da JLCPCB: le BGA a 0.65 mm non si saldano a mano.

## 7. Rischi principali

1. **RAM:** costo e disponibilità (20 pezzi in stock su LCSC). Va comprata subito o va valutato un modulo.
2. **DDR training:** con LPDDR4X a 4 canali servono il blob DDR Rockchip e lunghezze accoppiate al picosecondo. È il punto più difficile del progetto.
3. **Link PCIe endpoint scheda-scheda:** funziona in mainline, ma il vNTB su RK3588 ha pochi esempi pubblici. Ripiego senza rifare il PCB: lo stesso connettore porta UART e I2C, e il Gigabit esterno con uno switch resta sempre disponibile.
4. **Calore:** 8 schede a 25 mm l'una dall'altra richiedono ventole su ogni scheda o un flusso d'aria laterale.
5. **Complessità:** circa 550-600 componenti, più della RK3568 che Michele aveva trovato troppo complessa.

## 8. Alternativa da valutare

Un carrier impilabile per un modulo RK3588 già pronto, con RAM ed eMMC sul modulo (es. Turing RK1 16 GB, Mixtile Core 3588E). Elimina i rischi 1 e 2 e scende a 6 strati. Il bus impilabile resta identico.
