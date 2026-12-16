# Roomie PCB (v0.8)

KiCad 10 hardware for the "roomie" home-automation device: an ESP32-S3 mainboard plus a small
expansion board (microphone + addressable LED), joined by a 12-pin 0.5 mm FPC cable.

## Layout

This folder (`roomie-hardware/`) is the git repo and the **only place to edit**.
Remote: GitHub `roomie-edu/roomie-hardware` (organization; moved from `DominikMWeber/` on 2026-12-13), branch `main` (may become public).

Git rules (owner's wishes):
- Commit and push only when asked. Commits go out **under the owner's name only**: author and committer
  are the owner, and there's **no** `Co-Authored-By: Claude` trailer.
- Never commit datasheets (PDFs) or other third-party documents. Datasheet fields should hold plain LCSC
  links (`https://www.lcsc.com/product-detail/<C-number>.html`), never signed JLCPCB/Aliyun download
  URLs (`...aliyuncs.com/...x-oss-security-token...`). EasyEDA imports bring those in, so clean them before
  committing. Note: the first commit (`ca95e49`) still contains 80 such URLs, with expired tokens;
  `00a9ada` replaced them.

| Path | What it is |
|---|---|
| `mainboard/roomie_v08.kicad_{pro,sch,pcb}` | Mainboard project. `NOTES.txt` = original to-do notes (German). `U4_KNOB_REVERT.md` = U4 position before the 2026-12-15 shift. |
| `expansion-board/roomie_v08_exp_board.kicad_{pro,sch,pcb}` | Expansion board project. |
| `expansion-board/jlcpcb/` | JLCPCB order outputs (Gerber zip, BOM, CPL, ordering notes). |
| `*/libs/` | Project-local symbol/footprint libs, loaded via `${KIPRJMOD}/libs/...` (`project-roomie-main` / `project-roomie`). |

Outside the repo (in `../`, not committed):
- `../_old/`: old project copies (IW, PG, PG-new, PG-fix as it was, v0_8). Reference only.
- `../../housing/fit/`: FreeCAD fit check of both boards in the housing (see "Housing" under Open points).
- `../all_datasheets/`: datasheets. **Never commit datasheets** (the repo may be public; `.gitignore` blocks `*.pdf`).
- `../libs/`: raw EasyEDA/vendor part downloads (.elibz etc.) the project libs were imported from. Not referenced by the projects.

3D models for the EasyEDA-imported parts live in each board's `EASYEDA_MODELS/` (committed;
`.gitignore` re-allows `*.step` only there). Fetched 2026-12-13 with
`uvx easyeda2kicad --3d --lcsc_id=<C-number> --output <dir>/m` (v1.0.1), STEP files only.
Mainboard: C88360 (J6 FH12), C269272 (U7/U8 keys), C42372553 (J3), C1121874 (J8 microSD), C470766 (U4 pot),
C7542972 (F1 PTC fuse; KiCad's stock library has no 1812 fuse model).
Expansion: C88360 (J6), C4154873 (U2 WS2812B), C7484 (U1 SOT-23-5). Alignment checked in 3D renders.
These are EasyEDA/LCSC models with no explicit redistribution licence.

Decision (2026-12): PG is the base going forward. Its J6 pinout matches the expansion board; IW's
J6 has the mic I2S pins in a different order and does **not** match the expansion board.
Layout for both boards: Patrick Gerling. The title blocks say "Patrick Gerling (layout) / Dominik Weber".

**Title blocks** (bottom right, all four sheets, schematic and PCB): title, date 2026-12-13, Rev **A**
(nothing fabricated yet; bump the rev after an ordered version changes), company as above. Comments 1–4:
board summary (chip, 2 layers, 1.6 mm, size); J6 FFC (type A, same-side contacts); stacking (mainboard)
or assembly note (expansion: JLCPCB, MK1 bottom port, do not wash); "Source: roomie-hardware repo".

## Board facts

**Mainboard:** 42 × 72.5 mm (72 mm until 2026-12-15) plus a 15.4 × 3.1 mm knob tab on the south edge (x 160.8–176.2, to y 133.6; since 2026-12-16), 2 layers, board origin (147.5, 58.0). ESP32-S3-WROOM-1 (U1) on B.Cu,
antenna along the right edge (keepout x ≥ 183.1, y 71–119). Mounting holes 3.7 mm at relative
(6, 11) MH1, (36, 11) MH2, (36, 61) MH3, (6, 61) MH4 mm, numbered clockwise from top left (USB-C at the
top, seen from F). They are board-only footprints, not in the schematic; renamed 2026-12-13, the old names were
MH3/MH2/MH4/MH4 (one duplicate). Their labels sit diagonally next to each hole. J6 = FH12-12S FPC on F.Cu at (164.85, 114.527), rot 180.

**Expansion board:** 42 × 22 mm (same width as the mainboard), board origin (136.65, 103.96).
Mic MK1 (ICS-43434, bottom port, hole through PCB) on B.Cu, J6 FPC on B.Cu at (154.0, 110.484).
Mounting holes MH3 (142.65, 114.957) and MH4 (172.65, 114.957), i.e. relative (6, 11) and (36, 11).

**Stack:** the expansion board sits 21.3 mm above the mainboard's *bottom* hole pair (the end
away from USB-C), not rotated, component side (B) facing down. That gap comes from the housing: the mainboard
sits on the shallow part's PCB bosses, the expansion board's F side on the deep part's bosses (see Open points). The two J6 connectors are then
directly above each other (within 0.01 mm) and face the same way. Mainboard pin N lands on
expansion pin 13−N, which matches both schematics (checked for every signal). Use a U-loop
FFC with contacts on the **same side** at both ends ("type A"), about 35–40 mm long (verify
with a real cable at the 21.3 mm gap).

## Changes made since the PG-new original (formerly the "PG-fix" copy)

### Mainboard (DRC: 0 unconnected, 0 schematic mismatches)
Known DRC baseline with `--severity-all`: **13 items**, all intentional or pre-existing. They are
4 hole_clearance (J1's peg holes 0.194 mm from its own GND pads, stock GCT footprint, 6 µm short; harmless), 3 items_not_allowed (MH2/MH3 in the
antenna keepout), 5 silk_edge_clearance and 1 silk_over_copper (silk the fab clips anyway). Anything above 13 is new.
All 13 are excluded in `.kicad_pro` (2026-12-17), so DRC shows only excluded items; anything not excluded is new.
Exclusion keys are `type|x_nm|y_nm|uuidA|uuidB`, with the marker's exact collision point, which kicad-cli doesn't report
(the item positions it prints are different). For the J1 hole_clearance items the point is the pad's rounded-corner centre
(165.45 / 171.55, 64.255), pad UUID first. To add one from outside KiCad: put candidate keys in, rerun DRC, keep the one that
matches. KiCad overwrites `.kicad_pro`/`.kicad_pcb` when it saves, so don't edit them while it's open (check for `~*.lck`).
(It was 26 until 2026-12-15, when the J1 shield's starved_thermal went away with the USB4110 swap, and 25 until
2026-12-17, when the board's minimum through-hole went from 0.3 to 0.2 mm and the 12 drill_out_of_range items went away.)
- **GND fixes.**
  - U5 (MAX98357-type amp, TQFN-16): pins 3/11/15 tied to the exposed pad. The exposed pad was
    floating; it now reaches GND through pin 11 and a new via at (176.75, 115.1).
  - New GND vias or tracks for U2 pad 2, C19, C10 (to J6 pad 13), the C4/C2 island
    (via at 161.1, 73.7), J1 A12/B1 to the shield, and U1 pad 1 to the nearby via.
- **Removed:** the unreferenced duplicate footprint on top of MH1 (then called MH3), 6 floating vias, the dead-end
  +3V3SD track.
- **Thermals:** 20 small GND pads set to a solid zone connection (they were single-spoke).
- **Track widths.**
  - ESP32 +3V3 feed: 0.5 mm (0.3 mm on the segment next to the ESP_RESET via).
  - Amp VBUSF from C14: 0.5 mm, with 0.25 mm necks at U5's pins.
  - Speaker outputs: 0.5 mm where room allows, 0.2 mm where the pair runs tight.
- **Silkscreen:** 33 reference labels repositioned; 0 silk warnings left.
- **Left as-is on purpose:**
  - MH2/MH3 inside the antenna keepout (owner says this is fine).
  - The 12 thermal vias in U1's ground pad (stock footprint): 0.2 mm drill, 0.6 mm pad. JLCPCB's capabilities page
    (checked 2026-12-17) allows 0.15 mm holes / 0.25 mm vias on 2-layer boards. A 0.2 mm hole costs extra only with a via
    diameter below 0.45 mm, so the standard via option applies. The annular ring of 0.2 mm is above JLCPCB's 0.18 mm
    minimum but below its 0.25 mm recommendation. An older help-centre answer still says 0.3 mm for 2-layer boards; it's
    outdated. The board's minimum through-hole is now 0.2 mm, and the stale drill_out_of_range exclusions were removed.

### Expansion board (DRC: 0 violations, 0 unconnected)
- **Test points.** TP5 (SD), TP6 (WS) and TP7 (CLK) were placed off the board; all three are now
  on F.Cu.
  - TP5 sits right above J6. SD runs up between J6's GND pins under the housing, then through a
    via at (154.255, 108.8). J6 pin 6's GND via moved to (153.6, 109.7) to make room.
  - TP6 and TP7 are near the bottom edge, fed through vias at (155.7, 113.375) and
    (152.38, 114.45).
- **Second mounting hole:** MH3 added (board-only footprint, a copy of MH4), mirrored to MH4.
- **LED:** U2 (WS2812B) moved to **F.Cu (faces up)**. Its centre is 4.30 mm north and 3.85 mm
  west of MH3's centre. The spec was 5.7 mm west, but 3.85 is the limit before the courtyard
  leaves the board / pads break the 0.5 mm copper-edge clearance. DIN comes up through a via at
  (147.35, 119.8) and runs on F.Cu past MH3 (VBUSF routing: see "JLCPCB prep"). GND goes to the
  F.Cu pour.
- Dead-end CLK stub removed; silkscreen cleaned.
- **JLCPCB prep (2026-12-13).**
  - C2 moved to F.Cu at (138.3, 107.7), right above U2's VDD pin, with its own GND via at
    (139.3, 108.1). VBUSF now runs TP3 → via (151.5, 120.1) → F.Cu → C2 → U2 pin 2.
  - J6, U1, U2 now have the SMD attribute (they were missing from the position file).
  - TP1–TP7 are excluded from BOM and position files; JP1 from position files too. The TPs are
    also `in_bom no` in the schematic.
  - C1–C3 changed from C960916 (CL05B104KB5, extended) to **C1525** (CL05B104KO5NNNC, basic), in
    both the schematic and the PCB.
  - Bottom-side reference labels re-placed at the nearest free spot (they had drifted up to 4.5 mm away).
  - Outputs are in `expansion-board/jlcpcb/`: `gerber_roomie_v08_exp_board.zip` (Gerbers +
    PTH/NPTH drill), `BOM_JLCPCB.csv`, `CPL_JLCPCB.csv`. **Regenerate them after any board change.**
  - DRC: 0 items (the 3 lib_footprint_mismatch warnings went away once the library got the SMD type).
    ERC: 3 pin-type conflicts, all harmless (the symbol-library mismatch is gone since 2026-12-14, see below).

### Test-pad labels (both boards, 2026-12-13)
- Test pads show their **signal name** on the silkscreen instead of "TPx": the Value field is on
  silk, and the Reference field is hidden (still in the design).
- Mainboard: VBUSF, 3V3, 3V3SD, GND (values unchanged). Expansion: GND, 3V3, VBUSF, DIN, SD, WS,
  CLK. The last four values were renamed from LED / I2S_SD / I2S_WS / I2S_CLK in both schematic
  and PCB.
- Text is 1.0 mm high with a 0.15 mm stroke. Mainboard VBUSF is 0.8 mm (JLCPCB minimum). Its
  label and GND are hand-placed to the right of their own pads; C4's label moved to make room.
- Buttons are labelled the same way: U7 = **BOOT** (below the button), U8 = **RST** (to its right, in the
  copper-free antenna strip). U8's value was renamed RESET → RST in the schematic and PCB.
- The expansion Gerber zip was regenerated after this change.
- Hand-plugged connectors have silk user texts (not fields, so the schematic is untouched) with the
  reference hidden: J4 **BTN RED**, J5 **BTN GREEN**, J7 **SPEAKER**, J2 **JTAG** (TC2050 Tag-Connect),
  J3 **UART** (ESP-PROG UART header). BTN RED and SPEAKER run vertically
  on the outer side of their connectors (towards the board edge), because the MH4/MH3 screw heads would cover them above.
- **J7 (speaker) moved to F.Cu** (it was on B.Cu). Rotated so the housing faces the board edge like J4;
  facing MH3 it would sit ~3.3 mm from the hole centre, in the way of a top-side standoff. Since the pads
  swap places in that orientation, J7's pins were swapped in both schematic (symbol at rot 180, no mirror)
  and PCB: pin 1 = SPK_OUTN, pin 2 = SPK_OUTP. Speaker polarity doesn't matter (owner).
- Tooling: `tplabel.py` (switches the label to the value) and `silk_near.py` (`FIELD=value`,
  `SILKGAP=<mm>`; keeps the stroke at 0.15 mm or more and 0.5 mm clear of holes).

### Customised symbols moved to the project libraries (both boards, 2026-12-14)
- The 10 `lib_symbol_mismatch` ERC warnings were stock KiCad symbols that differ from today's library. They
  were moved unchanged into the project libs, and the schematics now point there. Wiring is unchanged (netlists identical).
  **Don't relink them to the stock library or run "Update Symbols from Library" against it**:
  - `SolderJumper_2_Open` (mainboard JP3–JP6, JP8; expansion JP1): older version, pins at ±3.81 mm (stock: ±5.08).
  - `SolderJumper_2_Bridged` (mainboard JP1/JP2, USB D−/D+, **normally closed**; 2026-12-17): a copy of the project's
    `SolderJumper_2_Open` with the stock bridge bar added, same ±3.81 mm pins. Footprint: stock
    `Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm` (copper bar between the pads, net tie, so DRC accepts it).
    Cut the bar to open the jumper.
  - `USB_C_Receptacle_USB2.0_16P` (J1): D+/D−/CC1/CC2 pins rearranged by hand; carries the USB4105 fields as library defaults (the J1 instance has the USB4110 ones since 2026-12-15).
  - `TC2050` (J2): JTAG pin names/types, wider body, right pins at 20.32 mm (stock: bare passive pins at 7.62).
  - `Micro_SD_Card_Det1` (J8): shield pin numbered `10` (stock: `SH`), which matches footprint pad 10.
- J2 pins 7 and 9 were renamed RTCLK/nTRST → **GND** (power_in). That matches the ESP-Prog 10-pin JTAG layout the board uses
  (1 VDD, 2 TMS, 3/5/7/9 GND, 4 TCK, 6 TDO, 8 TDI, 10 NC) and removed the 2 J2-vs-PWR_FLAG warnings.
- Gotcha: `kicad-cli sch erc` lists **every stored exclusion from `.kicad_pro`** as "warning (excluded)", even when the
  violation is gone. The stale entries were removed from `erc_exclusions` in both `.kicad_pro` files. To test whether
  a warning is real, rerun ERC on a copy with the exclusion deleted.
- `MAX98357A` (U5) moved too, with pin 17 (PAD) changed from unspecified to **passive**. Per the datasheet the exposed
  pad is not internally connected and only needs a ground plane for heat; it's wired to GND.
- ERC now (`--severity-all`): **mainboard 0**, expansion 3 (U2 pin types). No ERC exclusions left in the mainboard project.
  DRC unchanged.

### Footprint types and library sync (both boards, 2026-12-13)
- All project-library footprints (`*/libs/footprints/*.pretty`) were EasyEDA imports with no footprint type.
  They now have `(attr smd)`, except RES-SMD_RK10J11R0A0H (THT pegs).
- Mainboard J6, J3, J8, U7, U8 were also untyped on the board and missing from `--smd-only` position
  files; they are now SMD.
- U5: its silkscreen was replaced with the current KiCad library version (pin-1 arrow at the corner),
  and its reference label was moved. Copper is unchanged.
- U5 3D model: the stock footprint points to `TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm.step`, which KiCad's
  3D library doesn't ship, so U5 rendered empty. It now uses the stock `..._EP1.6x1.6mm.step` (same body and
  pins, only the hidden exposed pad differs). Pin-1 orientation checked in a bottom render (2026-12-14).
- F1: now uses the LCSC model `EASYEDA_MODELS/F1812_L4.5-W3.2-H1.0.step`, and its Datasheet field is an LCSC link.

## Open points

- [ ] Before ordering the expansion board:
      - (Done: owner confirmed U2's pinout: 1 = DIN, 2 = VDD, 3 = DOUT, 4 = GND.)
      - If JLCPCB's placement editor won't load, order with "Confirm Parts Placement: Yes" and
        "Confirm Production file: Yes" and check the confirmation photos instead.
      - Check every rotation in JLCPCB's placement preview, especially MK1 (stock KiCad
        footprint), U2, J6 and U1.
      - It's a two-sided assembly (C2 + U2 on top). Alternative: hand-solder those two
        (recommended: bottom-only Economic assembly, then hand-solder C2/U2).
      - The board is 42 × 22 mm, below JLCPCB's 70 × 70 mm minimum for standard assembly, so let
        JLCPCB add edge rails, or use Economic. No stencil needed when JLCPCB assembles.
- [ ] Expansion ERC: 3 warnings (U2 pin types, harmless). Mainboard ERC is clean.
- [ ] **U5 exposed pad has no thermal via (mainboard).** It reaches GND only through 0.2 mm B.Cu tracks to pins 3/11/15.
      A 0.3/0.6 mm via in the pad isn't possible: the gain jumpers JP3–JP6 sit right above it on F.Cu
      (JP5 pad 1, Net-(JP3-A), would short). The nearest free GND via spot is 2.4 mm away, about where the existing via
      (176.75, 115.1) already is. Probably fine (class-D losses are a few hundred mW). If U5 runs hot, move JP3–JP6 off
      the pad and add vias in it.
- [ ] **J8 microSD part number doesn't agree with itself (not fixed).**
      - Schematic and PCB fields: Value / `MFR.Part #` = **XKTF-015-G**, `JLCPCB Part #` = **C1121874**.
      - Footprint `TF-SMD_XKTF-015-N` and 3D model `TF-SMD_XKTF-015-N.step` (fetched for C1121874) carry the **-N** name.
      - The symbol's library default Datasheet points to a PDF for **XKTF-015-N, C381082**
        (`datasheet.lcsc.com/...C381082.pdf`, not an LCSC product link).
      - The instance's own Datasheet field is empty.
      - To do: check on LCSC which part C1121874 is and whether -G and -N share a footprint. Then make Value, MFR and LCSC
        agree, and set the Datasheet to `https://www.lcsc.com/product-detail/<C-number>.html`.
- [ ] **Mainboard assembly files: U4 (pot) is missing from the placement file. Fix this when creating them.**
      - U4 (RES-SMD_RK10J11R0A0H) has no footprint type in the board or library: it mixes SMD pins with a
        THT peg. So a `--smd-only` CPL export silently drops it, and JLCPCB would not place the pot at all.
      - It is a reflow part (C470766, Extended, in stock at JLCPCB on 2026-12-15) and JLCPCB should place it.
      - Fix: export the CPL without `--smd-only` (then drop real THT parts by hand), or set U4 to SMD and accept
        the one DRC footprint-type warning for its peg hole. Either way, check that U4 is in the CPL and the BOM.
      - Order notes for the mainboard:
        - Edge rails on the **two long sides only** (left/right). A rail on the bottom edge would clash with the
          overhanging knob and the knob tab.
        - Use "Confirm Parts Placement: Yes" and check U4's position and rotation in the preview. A wrong rotation
          puts the knob inside the board.
        - If JLCPCB refuses the overhang, revert with `mainboard/U4_KNOB_REVERT.md`.
- [x] **USB-C J1 vs microSD J8: fixed 2026-12-15 by swapping J1 to the SMD-shell GCT USB4110-GF-A.**
      - Before, the USB4105's 4 THT shield legs and 2 pegs came out on the bottom inside J8's body outline.
      - New part: LCSC/JLCPCB **C5143397**, Extended, Economic + Standard PCBA, "assembly difficulty: High".
        Footprint `Connector_USB:USB_C_Receptacle_GCT_USB4110` (stock). Same 16 signal pads and 2 NPTH peg holes as the
        USB4105, so the USB routing is unchanged. The shell tabs are 4 SMD pads (2.18 × 2.0 mm at ±5.11 mm), set to a solid
        zone connection. Per the GCT drawing the plastic pegs (Ø0.50) stick out 0.63 mm, so they stay inside the 1.6 mm board.
      - F1 moved 1.2 mm west to (159.8, 67.5), together with its GND via (now 159.8, 67.8); before, it shorted the left shell
        tab. GND vias (162.5, 63.5) and (162.1, 60.3) moved to (161.6, 63.5) and (161.6, 60.3): one was inside a shell tab,
        the other caused a pour neck. The J1 label was re-placed.
      - 3D: KiCad has no USB4110 model and LCSC/easyeda2kicad has none either. J1 uses the stock USB4105 model (same housing);
        renders show its THT legs, which the real part doesn't have.
      - Backups from before the swap: `~/.cache/claude-kicad-review/backup/*.before-usb4110`.
- [ ] **U4 knob moved past the board edge (mainboard, 2026-12-15; knob tab 2026-12-16); confirm with JLCPCB.** The ALPS RK10J11R0A0H
      (C470766, 14 mm flat thumbwheel on B.Cu) was kept instead of being replaced:
      - **Owner is still not happy with the knob pot (2026-12-17).** The knob tab is in, but the U4 solution as a whole is
        not settled. Revisit it before ordering; options include a different pot or knob, or a recessed wall around the notch.
      - **Knob tab (2026-12-16, owner's idea):** the south edge has a tab only where U4 sits: x 160.8–176.2 (15.4 mm; the
        side tabs, pad 6, span 14.4 mm, so this leaves 0.5 mm copper-to-edge), from y 130.5 to **133.6**, corners R 1 mm.
        U4 is back on the full footprint `RES-SMD_RK10J11R0A0H` (both frame pegs) and moved another 1.07 mm south, to
        **(168.5, 125.7)**: rear peg hole at y 132.3 (0.75 mm of board left past its drill), pad 6 on the tab, wheel edge
        y 135.14, about **1.3 mm** past the outer wall face (was 0.2). The tab ends 0.28 mm inside the outer face, so it sits
        in the knob notch. The pad 2/3 tracks were lengthened to the new pad row (y 119.1), the GND via (168.5, 124.0) was
        removed (the front peg sits there now), and the GND zone outlines go to y 134.5. Backups:
        `~/.cache/claude-kicad-review/backup/*.before-nose`. The `_NoRearPeg` footprint is still in the library but unused.
        The history below is from 2026-12-15:
      - U4 moved 2.55 mm south, to (168.5, 124.631). It now uses the project footprint `RES-SMD_RK10J11R0A0H_NoRearPeg`
        (the rear frame-peg hole is removed; the peg hangs off the board). The bottom edge moved from y 130.0 to **130.5**
        (board now 42 × 72.5 mm), and the GND pours were extended. Four GND vias moved; J6 pins 1/3 now reach GND
        through an F.Cu track to a via at (163.4, 117.45).
      - All old values and the revert path are in `mainboard/U4_KNOB_REVERT.md`. Revert if JLCPCB won't assemble
        a part that overhangs the edge.
      - The wheel now sits just under the rim of the housing's shallow part and sticks out only about 0.2 mm
        (see "Housing" below). The knob position was planned for the deep part, before the mounting was swapped.
      - Not checked yet: the real pot against the slot (check with a print).
- [ ] **Housing: Hammond 1556B, fit check in FreeCAD (2026-12-15; no cutouts modelled or built yet).**
      - **Mounting (owner's decision):** the mainboard sits in the **shallow part** (Hammond calls it "1556B Bottom",
        15 mm; called *Base* in the fit model), B side down on its 4 PCB bosses (30 × 50 mm pattern, same as the
        mainboard holes). The expansion board sits in the **deep part** ("1556B TOP", 30 mm; *Lid* in the model), F side
        screwed against its bosses, B side (mic) facing down to the mainboard. Gap mainboard F → expansion B = **21.3 mm**.
      - **Fit model:** `../../housing/fit/` (outside the repo). `roomie_fit.py` places both board STEPs in
        `../../housing/cad/1556BBK.stp`, computes every part's overlap with or distance to the housing, and writes
        `fit_report.txt` and `roomie_fit.FCStd` (about 80 s). Run it as a FreeCAD macro, or headless:
        `~/Desktop/FreeCAD.AppImage freecadcmd -c "exec(open('<path>/roomie_fit.py').read())"`.
        After a board change, re-export (`kicad-cli pcb export step --force --subst-models --user-origin 0x0mm`) and
        rebuild `refs_*.json` (`~/.cache/claude-kicad-review/fc_refs.py`). Report heights are "h", mm above the shallow
        part's outer floor.
      - **Heights (h):** shallow part inner floor 2.5, bosses 12.5, rim 15. Mainboard B 12.5, F 14.1. Expansion F on
        the deep part's bosses at 37.0; deep part inner ceiling 42.5. Housing centre = mainboard (168.5, 94).
      - **Shallow part's wall** (2.5 mm, 2° draft) at board height: inner face 37.38 mm from the centre (board y 131.38
        south, 56.62 north), outer face 39.88 (y 133.88 / 54.12). The mainboard has 0.88 mm of play to the south wall and
        1.38 mm to the north wall.
      - **Results (`fit_report.txt`, 2026-12-15):**
        - U4 wheel into the south wall (21.9 mm³) at h 10.4–12.6, x 163–174. Expected: there's no slot yet.
        - Expansion U2 (LED, F side) grazes the deep part's boss under expansion MH3 (0.009 mm³). Check this with
          the real part; if needed, move U2 about 0.5 mm away from MH3.
        - R7 is 0.375 mm from the shallow part's MH4 boss. Nothing else is within 0.5 mm.
      - **Wheel (U4):** cut a **notch open from the rim**, about 16.5 mm wide (wheel 14 mm, knob tab 15.4 mm), down to
        h about 10 (5 mm deep). The knob tab sits in the same notch, and the deep part closes it on top. The board can
        then simply be dropped in. Since the knob tab (2026-12-16) the wheel edge is at y 135.14, about 1.3 mm past the outer
        face (y 133.88); it was 0.2 mm before. The fit report above predates the tab: rerun it.
      - **USB J1:** J1 is on F at h 14.1–17.4, so it sits across the joint between the two parts (rim at 15). Its front is
        at y 57.27, more than 0.5 mm from the walls. The GCT mating drawing needs at least 1.85 mm from the receptacle
        face to the plug overmold, so the plug face ends up at y ≈ 55.4, inside the wall. Cut an **overmold-sized
        opening of about 13 × 7.2 mm**, centred on the receptacle (h ≈ 15.7), split between the two parts. The USB-C spec,
        from memory, limits the overmold to 12.35 × 6.5 mm.
      - **microSD J8:** J8 is on B at h about 10.5–12.5, its front at y about 58.5, about 1.9 mm behind the north wall.
        It needs a card slot opening in the shallow part's wall below the USB opening, about 16.5 mm wide (J8's body).
        J8's real height (1.8–2.0 mm per drawing; its 3D model is 1.45 mm) no longer matters.
      - **SD card and USB cable at the same time: OK.** Locked, the card sticks out about 2.5 mm past J8's front
        (y ≈ 56.0, inside the wall), about 5.6 mm when ejected (XKB drawing, labels unclear). The plug's lower edge
        stays above the card. With a plug in, the card can't be ejected, which the owner accepts. Without a cable,
        ejecting the recessed card needs a fingernail or a pen tip.
      - **Microphone:** MK1's sound hole goes through the expansion board to its F side, which faces the deep part's
        closed end about 5.5 mm away. The deep part probably needs a sound hole above MK1.
      - To do: model the openings as pockets in the fit model and rerun it.
- [ ] **Expansion GND pour vs. ESP32 antenna keepout (left as-is on purpose, 2026-12-14).** Measured with the
      expansion board stacked (J6 over J6, offset exp → main = +10.85, +4.043 mm):
      - Antenna (module end) in mainboard coordinates: x 183.1–189.1, y 86–104. U1's footprint keepout: x ≥ 183.1, y 71–119.
      - The expansion GND pour (F.Cu and B.Cu) overlaps the keepout in a strip of about 5.9 × 10.5 mm (58 mm²),
        main x 183.1–189, y 108.5–119. That is the corner around expansion MH4 (over mainboard MH3).
      - So it's only over the keepout margin, not over the antenna: about 4.5 mm past its end sideways and
        about 2 cm above it, roughly 20 mm away in a straight line. DRC can't see it (separate boards).
      - Decision: leave it and test Wi-Fi range on the first boards. If range is weak, add a no-copper area on both
        layers of the expansion board over that corner (check MH4's GND stays connected, then DRC and regenerate
        `jlcpcb/`). The housing fixes the gap at 21.3 mm (see "Housing").
- [ ] Nobody has reviewed the changes interactively in the KiCad GUI yet. Do that before ordering.

## Tooling notes (for Claude)

- KiCad runs as a Flatpak: `flatpak run --command=kicad-cli org.kicad.KiCad ...` and
  `flatpak run --command=python3 org.kicad.KiCad script.py` (pcbnew API, KiCad 10.0.8).
- The Flatpak has its **own /tmp**: write outputs under `$HOME` (e.g. `~/.cache/claude-kicad-review/`).
- DRC: `kicad-cli pcb drc --severity-all --schematic-parity --refill-zones [--save-board] -o out.rpt board.kicad_pcb`.
- Datasheet-link cleanup: regex `"https?://jlc-prod-smt\.oss-[^"]*?-(C\d+)\.pdf\?[^"]*"` →
  `"https://www.lcsc.com/product-detail/\1.html"` over `.kicad_sch`, `.kicad_pcb` and `libs/symbols/*.kicad_sym`.
  A second kind, `https://jlcpcb.com/api/file/downloadByFileSystemAccessId/<id>`, carries no C-number, so
  the regex misses it. Map each one by hand to the part's `JLCPCB Part #` / LCSC field. All of them were
  fixed on 2026-12-14 (22 links, 7 IDs): ...3008272306176 = C269272, ...6712352878592 = C470766,
  ...8147360378880 = C1592, ...8161255567360 = C1713, ...5895094087680 = C21189, ...5913233424384 = C25117,
  ...6866429190144 = C45783 (mainboard C1, CL21A226MAQNNNE; its `JLCPCB Part #` field was missing and was added as C45783
  in the schematic and PCB).
  Check with `grep -rE 'jlcpcb\.com/api/file|aliyuncs|jlc-prod-smt' --include=*.kicad_*` (should be empty).
- 3D render check: `kicad-cli pcb render --side top|bottom --quality high --zoom N -o out.png board.kicad_pcb`.
- Helper scripts from this session live in `~/.cache/claude-kicad-review/s/` (that cache may be cleared):
  - `findvia.py` — search clearance-checked via spots.
  - `route.py` — grid A* router for one layer, with edge and hole clearance.
  - `silk.py` — move colliding reference labels (first free spot; can drift far).
  - `silk_near.py` — place labels at the nearest free spot, avoiding courtyards (preferred).
    Args: `board F|B maxdist [refs]`. Env: `FIELD=value` moves the Value field; `SILKGAP=<mm>` sets
    text-to-text spacing (use about 0.5 mm so labels don't read as one word). Check the result visually:
    it can put a label next to the wrong one of two adjacent pads.
  - `tplabel.py` — show TP values on silk and hide the TP references.
  - `islands.py` — list disconnected copper of a net.
  - `near.py`, `nets.py`, `fpinspect.py` — dump copper items, nets and pads.
  - `crop.sh` — SVG export plus Inkscape crop to PNG.
- Gotchas:
  - Never name a script `inspect.py`: it shadows the stdlib and crashes pcbnew scripts.
  - After `board.Remove()`, iterating `GetFootprints()` in the same session can yield broken SWIG
    objects. Do footprint edits first, removals last.
  - Inkscape needs `LC_ALL=C` (the German locale breaks `--export-area`).
- Before a risky edit, back up the `.kicad_pcb` file. Re-run DRC after every change.
