# Scheda RK3588 16 GB impilabile

Scheda Linux Rockchip RK3588 con 16 GB LPDDR4X, eMMC 64 GB, microSD per il primo avvio, slot M.2 (NVMe sul master, SSD SATA sui nodi)
e bus impilabile PCIe 3.0 punto-punto per il calcolo parallelo. BOM e architettura in `docs/`.

Schema gerarchico KiCad 10 nello stile di `SchedaH616` (RK3568): generatori Python in `generatori/`, progetto in `progetto-kicad/`.

- `generatori/build.sh`: rigenera lo schema, esegue l'ERC (0 errori, 0 avvisi), esporta `schema-rk3588.pdf` e `docs/pinmap-rk3588.md`.
- `generatori/rk3588_balls.json`: ball map RK3588 (1088 sfere, datasheet Rev 1.1); `generatori/gen_fp.py`: footprint FCBGA-1088.
- `generatori/importa_easyeda.py`: importa simboli e footprint EasyEDA/LCSC delle parti non presenti nella libreria MIKILAB.
- `docs/scelte-progetto.md`: fogli, convenzioni, fonti, scelte e punti aperti.
- Solo schema: placement e sbroglio non ancora fatti.
