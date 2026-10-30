# Adafruit 5358 right-angle magnetic receiver

Custom footprint and simplified STEP model for MG04254FRA1S1N, based on the supplied C17000-001 drawing, revision X1, sheet 1/1. This is the board-mounted flat-contact receiver, not the USB cable or spring-contact mate.

## Install in KiCad 9

1. Copy `SmartShoe_Connectors.pretty` and `3dmodels` into your KiCad project folder, beside the `.kicad_pcb` file. Merge the model folder if it already exists; do not replace unrelated files.
2. PCB Editor > Preferences > Manage Footprint Libraries > Project Specific Libraries: add the `.pretty` folder as an existing library. Use nickname `SmartShoe_Connectors`.
3. In the schematic, set J303's footprint to `SmartShoe_Connectors:Adafruit_5358_Magnetic_4Pin_RA`. Update PCB from Schematic and enable replacement of footprints whose library assignment changed. Review the change list before applying. Alternatively replace the old library footprint file and update J303 from that library.
4. Preserve J303's position, rotation, reference, and schematic net assignments. Pad 1 is still at the original origin; pads 2/3/4 remain at X=2.5/5/7.5, Y=0. Nothing has been renumbered or shifted.
5. The model path is `${KIPRJMOD}/3dmodels/Adafruit_5358_Magnetic_4Pin_RA.step`. Scale 1/1/1, rotation 0/0/0, offset 0/0/0. If it is missing, open Footprint Properties > 3D Models and browse to that STEP file.
6. Inspect in the 3D Viewer, refill zones, and run DRC. Hide Dwgs.User when checking silkscreen; its notes are not printed.

## What changed

- Corrected footprint classification from SMD to through-hole.
- Preserved manufacturer-recommended 2.50 mm pitch, 0.80 mm plated drills and 1.80 mm pads. Pad 1 remains rounded rectangular. All four are real plated solder pads, including electrically unused contacts 2 and 3.
- Retained copper annuli on every copper layer (removed the old unused-layer-removal option).
- Added a closed 0.05 mm-line front courtyard with 0.50 mm allowance around the body envelope and pad extents: X=-7.25 to 14.75, Y=-6.00 to 1.40 mm.
- Added F.Fab body projection and pin-1 indication, limited rear/side silkscreen and a visible pin-1 triangle. No paste apertures or board-edge cuts added.
- Added advisory board-edge and mating-direction markings on Dwgs.User, source URL and description.
- Added a registered, colored STEP assembly and preview. The model uses millimeters; model +Y corresponds to footprint -Y.

## Mechanical placement -- important

The connector faces negative Y in the unrotated footprint. The 21 mm-wide front flange projects 5.5 mm from the pin row, and its rear face is 4.5 mm from the row. The proposed board-edge line is at Y=-4.25 mm, leaving a nominal 0.25 mm gap behind the low flange. It is guidance, not an automatic board cut and not a mandatory manufacturer board-edge specification. Check your PCB edge tolerance and physical connector before fixing this dimension.

The rear housing seating plane is modeled at PCB top Z=0. From the drawing, the flange extends to Z=-1 mm (below the PCB top) and Z=6 mm; the contacts are centered at Z=2.5 mm. Therefore the flange must overhang an edge or suitable cutout. Do not put board material beneath it. The front mating face must remain accessible through the enclosure; the courtyard does NOT reserve the entire cable plug or finger-access volume.

The body extends 6.75 mm beyond each outer pin center. A footprint near a PCB corner can therefore overhang sideways too. Check nearby components, enclosure walls and the RF antenna keepout after updating. A magnetic connector and its cable should not crowd the antenna.

The nominal pin tail extends 1.8 mm below the rear housing seating plane, only about 0.2 mm beyond a 1.6 mm PCB. Confirm seating and solder access with the actual part and assembler. Capture/support the housing in the enclosure so plug removal does not load only the solder joints. The STEP model does not design a strain-relief fixture for you.

## Electrical and assembly checks

The supplied mechanical drawing does not assign electrical pin numbers or 5V/GND. Numbering here deliberately preserves YOUR existing footprint. It does not certify USB cable polarity or magnet orientation. Mate the real cable and receiver and verify continuity/polarity with a multimeter before connecting power. Do not infer 5V from the magnet poles alone.

Leave contacts 2 and 3 electrically unused in the schematic if desired, but solder all four pins for mechanical support. Do not connect unused pads to a plane just for support. This is a through-hole component: confirm separately whether the PCBA service will install it or whether you will hand-solder it.

## Model accuracy and validation

Dimensioned features represented: 21 x 7 mm capsule face, 14 mm magnet-center spacing, 2.50 mm contact/tail pitch, 1.50 mm contact faces, 0.60 mm tails, 5.5 mm pin-row-to-face distance, 1 mm front flange, 5 mm rear housing height and 1.8 mm tail extension. Rear housing widths, web profile and magnet diameter are approximated from the drawing because they are not fully dimensioned. Pin bends are simplified. Magnet polarity is intentionally not labeled. This is a visual/envelope aid, not a certified tooling or production model; verify actual dimensions before making a close-fitting enclosure.

The STEP was exported, re-imported and checked for valid solids. Pad numbering, coordinate preservation and courtyard geometry were checked programmatically; the footprint and actual STEP mesh were visually inspected. Native KiCad loading and DRC were not available here, so run those on your machine before ordering. A clean DRC does not replace a physical fit/polarity check.

`build_magnetic.py` is included for reproducibility. It requires CadQuery and Matplotlib; adjust its ROOT output path before rerunning.
