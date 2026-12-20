#!/bin/sh
# Rebuild the housing fit model: export both boards from KiCad, run the FreeCAD script, make the drilling template.
# Work folder (big files, not in git): $ROOMIE_FIT_DIR, default housing/build. Put Hammond's 1556BBK.stp there first.
# FREECADCMD / KICAD_CLI / KICAD_PYTHON can be set if your installation differs (KiCad default: Flatpak).
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
export ROOMIE_FIT_DIR="${ROOMIE_FIT_DIR:-$REPO/housing/build}"
: "${KICAD_CLI:=flatpak run --command=kicad-cli org.kicad.KiCad}"
: "${KICAD_PYTHON:=flatpak run --command=python3 org.kicad.KiCad}"
: "${FREECADCMD:=freecadcmd}"
mkdir -p "$ROOMIE_FIT_DIR"
for b in mainboard/roomie_v08 expansion-board/roomie_v08_exp_board; do
    n=$(basename $b)
    $KICAD_CLI pcb export step --force --subst-models --user-origin 0x0mm -o "$ROOMIE_FIT_DIR/$n.step" "$REPO/$b.kicad_pcb" >/dev/null
    $KICAD_PYTHON "$REPO/housing/export_refs.py" "$REPO/$b.kicad_pcb" "$ROOMIE_FIT_DIR/refs_$n.json" 2>/dev/null
done
$FREECADCMD -c "exec(open('$REPO/housing/roomie_fit.py').read())"
python3 "$REPO/housing/make_template.py" "$ROOMIE_FIT_DIR/template_data.json" "$REPO/housing/drill_and_foam_template.pdf"
cp "$ROOMIE_FIT_DIR/fit_report.txt" "$REPO/housing/"
cp "$ROOMIE_FIT_DIR"/ekulit_lsm_34mf_simplified.step "$ROOMIE_FIT_DIR"/joyit_button_micro_envelope.step "$REPO/housing/parts/"
