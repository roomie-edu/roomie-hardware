# roomie hardware

Circuit boards and housing for **roomie**, a small home-automation device with two arcade buttons, a volume wheel,
a microphone, a speaker and a status light.

<p align="center"><img src="docs/images/device.png" width="560" alt="3D view of the closed roomie device"></p>

> **Status:** v0.8, revision A. This version hasn't been manufactured yet.

## What's inside

<img src="docs/images/exploded.png" width="430" align="right" alt="Exploded view: housing, buttons, expansion board, mainboard, spacers and speaker">

- **ESP32-S3** (WROOM-1 module) with Wi-Fi and Bluetooth
- **USB-C** for power and data
- **microSD** card slot
- **Speaker** with I2S amplifier (MAX98357A)
- **Microphone** (ICS-43434, I2S)
- **Addressable RGB LED** (WS2812B) behind a light pipe
- **Two arcade buttons** and a **volume wheel**
- **JTAG** (Tag-Connect) and **UART** (ESP-Prog) for development

The electronics are split over two boards, joined by a 12-pin ribbon cable. They fit into a
Hammond 1556B housing.

<br clear="right">

## Mainboard

42 × 74 mm, 2 layers. Front on the left, back on the right.

<p align="center"><img src="docs/images/boards-mainboard.png" width="620" alt="Mainboard, front and back"></p>

| Schematic | Layout, front | Layout, back |
|:---:|:---:|:---:|
| <a href="docs/images/schematic-mainboard.svg"><img src="docs/images/schematic-mainboard.svg" width="430" alt="Mainboard schematic"></a> | <a href="docs/images/layout-mainboard-top.svg"><img src="docs/images/layout-mainboard-top.svg" width="170" alt="Mainboard layout, front"></a> | <a href="docs/images/layout-mainboard-bottom.svg"><img src="docs/images/layout-mainboard-bottom.svg" width="170" alt="Mainboard layout, back"></a> |

Schematic as PDF: [`schematic-mainboard.pdf`](docs/schematic-mainboard.pdf)

## Expansion board

42 × 22 mm, 2 layers, with the microphone and the LED.

<p align="center"><img src="docs/images/boards-expansion.png" width="760" alt="Expansion board, front and back"></p>

| Schematic | Layout, front | Layout, back |
|:---:|:---:|:---:|
| <a href="docs/images/schematic-expansion.svg"><img src="docs/images/schematic-expansion.svg" width="330" alt="Expansion board schematic"></a> | <a href="docs/images/layout-expansion-top.svg"><img src="docs/images/layout-expansion-top.svg" width="220" alt="Expansion board layout, front"></a> | <a href="docs/images/layout-expansion-bottom.svg"><img src="docs/images/layout-expansion-bottom.svg" width="220" alt="Expansion board layout, back"></a> |

Schematic as PDF: [`schematic-expansion.pdf`](docs/schematic-expansion.pdf)

Click a picture to see it full size. The layouts of the back are mirrored, as if you were looking at the back.

## Folders

| Folder | Contents |
|---|---|
| [`mainboard/`](mainboard) | KiCad 10 project of the mainboard |
| [`expansion-board/`](expansion-board) | KiCad 10 project of the expansion board, with the JLCPCB order files |
| [`housing/`](housing) | Fit check of the boards in the housing, drilling template |
| [`docs/`](docs) | Schematics as PDF, pictures on this page, and the script that makes them |

## Credits

Layout: Patrick Gerling. Hardware: Dominik Weber.
