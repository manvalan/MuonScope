"""Importa nella libreria di progetto i footprint EasyEDA dei componenti che non sono nella libreria MIKILAB.

Uso (una volta, serve la rete):  python3 importa_easyeda.py <cartella_di_lavoro>
Per ogni codice LCSC qui sotto esegue `uvx easyeda2kicad --full --lcsc_id C...` in <cartella_di_lavoro>/C..., copia il footprint in
../progetto-kicad/Scheda.pretty con il nome scelto qui (senza il blocco model, numeri dei pad senza zeri iniziali) e scrive in
parti_easyeda.json i pin del simbolo EasyEDA (numero -> nome), usati dai generatori per costruire i simboli di progetto.
Il risultato è nel repository: build.sh non ha bisogno della rete.
"""
import json
import os
import re
import subprocess
import sys

SC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SC, "..", "progetto-kicad", "Scheda.pretty")
PARTS = {  # codice LCSC: (nome del footprint di progetto, MPN)
    "C5156490": ("Rockchip_RK3588_FCBGA-1088_EasyEDA", "RK3588"),           # solo per il confronto della ball map
    "C5156483": ("Rockchip_RK806-1_QFN-68_7x7mm_P0.35mm", "RK806-1"),
    "C5156489": ("Rockchip_RK860_WLCSP-20_1.6x2.0mm_P0.4mm", "RK860-2"),
    "C5156487": ("Rockchip_RK860_WLCSP-20_1.6x2.0mm_P0.4mm", "RK860-3"),
    "C29073172": ("Samsung_FBGA-200_10x15mm_LPDDR4X", "K4UCE3Q4AB-MGCL"),
    "C2908904": ("MPS_MP8759GD_QFN-12_2x3mm", "MP8759GD"),
    "C2864845": ("TI_TPS25947_VQFN-10_2x2mm", "TPS259474LRPWR"),
    "C1527285": ("Renesas_VFQFPN-24_4x4mm_EP2.5mm", "9FGV0241AKILF"),
    "C1520221": ("Renesas_VFQFPN-24_4x4mm_EP2.5mm", "9DBL0242BKILF"),
    "C155754": ("MSOP-8_3x3mm_P0.65mm_HYM8563", "HYM8563S"),
    "C91145": ("Hoplite_TF-01A_microSD", "TF-01A"),
    "C5199901": ("Samtec_QSH-060-01-L-D-A_2x60_P0.5mm", "QSH-060-01-L-D-A"),
    "C2927698": ("Amphenol_MDT420M02001_M.2_M-key", "MDT420M02001"),
    "C318884": ("XKB_TS-1187A_SW_5.1x5.1mm", "TS-1187A-B-A-B"),
    "C701817": ("TI_HD3SS3220_WQFN-30_2.5x4.5mm", "HD3SS3220IRNHR"),
    "C78988": ("SOT-23-5_SY8089", "SY8089AAAC"),
    "C2689970": ("HRO_TYPE-C-31-M-30_USB3_24P", "TYPE-C-31-M-30"),
}


def block(t, i):
    d = 0
    for j in range(i, len(t)):
        d += t[j] == "("
        d -= t[j] == ")"
        if d == 0:
            return t[i:j + 1]


def clean_fp(src, name):
    t = open(src).read()
    i = t.find("(model ")
    if i >= 0:
        t = t[:i] + t[i + len(block(t, i)):]
    t = re.sub(r'\((generator(?:_version)?)\s+([^\s"()]+)\)', r'(\1 "\2")', t)
    t = re.sub(r'^\((?:footprint|module) "?[^"\s]+"?', f'(module "{name}"', t, count=1)
    t = re.sub(r'\(pad "?0*(\d+)"? ', r'(pad "\1" ', t)                 # 01 -> 1 (Samtec QSH)
    t = re.sub(r'\(pad ([A-Z]+\d+) ', r'(pad "\1" ', t)                 # sfere BGA tra virgolette
    open(os.path.join(OUT, name + ".kicad_mod"), "w").write(t)


def main():
    work = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    data = {}
    for code, (name, mpn) in PARTS.items():
        d = os.path.join(work, code)
        if not os.path.isfile(os.path.join(d, "lib.kicad_sym")):
            os.makedirs(d, exist_ok=True)
            subprocess.run(["uvx", "easyeda2kicad", "--full", "--lcsc_id", code, "--output", os.path.join(d, "lib")], check=True)
        sym = open(os.path.join(d, "lib.kicad_sym")).read()
        pins = {re.sub(r"^0+(\d)", r"\1", n): nm for nm, n in re.findall(r'\(name "([^"]*)".*?\(number "([^"]+)"', sym, re.S)}
        data[mpn] = {"lcsc": code, "footprint": f"Scheda:{name}", "pins": pins}
        if code != "C5156490":
            fp = [f for f in os.listdir(os.path.join(d, "lib.pretty")) if f.endswith(".kicad_mod")][0]
            clean_fp(os.path.join(d, "lib.pretty", fp), name)
    subprocess.run(["kicad-cli", "fp", "upgrade", "--force", OUT], check=True, capture_output=True)   # formato KiCad 10
    json.dump(data, open(os.path.join(SC, "parti_easyeda.json"), "w"), indent=1, sort_keys=True)
    print("parti:", len(data))


if __name__ == "__main__":
    main()
