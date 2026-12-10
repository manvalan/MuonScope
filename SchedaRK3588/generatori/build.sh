#!/bin/sh
# Rigenera da zero lo schema KiCad della scheda RK3588 in ../progetto-kicad, esegue l'ERC ed esporta PDF e mappa dei pin.
# Servono python3 e KiCad 10 (kicad-cli e librerie standard: vedi kilib.py per i percorsi cercati, Linux o macOS) e la libreria MIKILAB.
# I footprint EasyEDA in Scheda.pretty e parti_easyeda.json sono nel repository (importa_easyeda.py, da rifare solo se cambiano le parti).
set -e
G="$(cd "$(dirname "$0")" && pwd)"
P="$G/../progetto-kicad"
export LC_ALL=C LANG=C
[ -d "$HOME/Develop/kicad-libs/usr/share/kicad" ] && export KICAD10_SYMBOL_DIR="$HOME/Develop/kicad-libs/usr/share/kicad/symbols" KICAD10_FOOTPRINT_DIR="$HOME/Develop/kicad-libs/usr/share/kicad/footprints"
[ -z "$MIKILAB" ] && [ -d "$HOME/Develop/mikilab-kicad-library" ] && export MIKILAB="$HOME/Develop/mikilab-kicad-library"
K=$(command -v kicad-cli || echo /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli)
PRJ=SchedaRK3588
mkdir -p "$P"
rm -f "$P"/*.kicad_sch "$P/Scheda.kicad_sym"
python3 "$G/gen_fp.py" "$P/Scheda.pretty"
printf '(kicad_symbol_lib (version 20251024) (generator "kicad_symbol_editor") (generator_version "10.0"))\n' > "$P/Scheda.kicad_sym"
cat > "$P/$PRJ.kicad_sch" <<'SCH'
(kicad_sch
	(version 20260306)
	(generator "eeschema")
	(generator_version "10.0")
	(uuid "9b37a110-8bb2-4ad1-a127-83ee621f0e1f")
	(paper "A2")
	(title_block
		(title "Scheda RK3588 16 GB impilabile")
		(company "MikiLab - MuonScope")
	)
	(lib_symbols)
	(sheet_instances
		(path "/"
			(page "1")
		)
	)
	(embedded_fonts no)
)
SCH
for s in gen_cpu gen_ddr gen_pmic gen_pwr gen_mem gen_rete gen_usb gen_stack gen_gnss gen_bus; do
	[ -f "$G/$s.py" ] && python3 "$G/$s.py" "$P" > /dev/null
done
python3 "$G/add_flags.py" "$P"
"$K" sch erc --severity-error --severity-warning -o "$P/erc.rpt" "$P/$PRJ.kicad_sch" 2>/dev/null | grep -i violations
"$K" sch export pdf -o "$G/../schema-rk3588.pdf" "$P/$PRJ.kicad_sch" 2>/dev/null | tail -1
"$K" sch export netlist --format kicadxml -o "$P/netlist.xml" "$P/$PRJ.kicad_sch" 2>/dev/null | tail -1
python3 "$G/gen_pinmap.py" "$P/netlist.xml"
rm -f "$P/netlist.xml"
