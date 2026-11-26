# Brand quirks — read when the board's brand is known

✔ = seen and confirmed in our repairs, ○ = widely known and useful in practice. Please add yours (see CONTRIBUTING.md).

## HP
- ✔ Without the adapter ID wire the EC sets minimum input current → B+/+19VB drops within a fraction of a second. Power-on tests only on the original adapter.
- ✔ Error codes by Caps Lock blinking (keyboard connected).
- ✔ Flashing from a non-HP PC: HPQFlash with ROM.CAB, run from the folder with BIOSUpdate, rename the .BIN to `<family>.BIN`. Official image — softpaq, **Copy** mode.
- ○ Emergency BIOS recovery: Win+B (some models Win+V) + power, USB stick with `HP\BIOS\Current\<family>.bin`. EliteBook/ProBook with Sure Start keep a second copy in a separate flash — a "bricked BIOS" can self-heal.

## Lenovo
- ✔ Y50-70: without the original adapter (ID pin) the input FETs stay closed, B+ 2–4 V — not a fault.
- ✔ IdeaPad 330: "no dGPU" was BIOS Graphic Device = UMA Only. Check that setting before measuring.
- ○ ThinkPad: Lenovo publishes free Hardware Maintenance Manuals (disassembly, beep codes, FRU numbers).
- ○ ThinkPad before ~2015: Wi-Fi card whitelist in BIOS (error 1802) — a foreign card is not a board fault.

## Dell
- ○ Adapter with a centre ID pin (1-Wire, DS2501/DS2502 inside the adapter). Without ID: "unknown adapter", no charging, CPU throttled. A broken ID wire in the cable/jack is a common "not charging" cause.
- ○ BIOS password/service tag live in EC/SPI — a CMOS reset does not clear them.

## Acer
- ✔ ES1-711 (Bay Trail): Windows Update drivers hang the system ~5 min after boot; do not install TXE 0F18.
- ○ EC ENE KB9012/KB9022, ITE IT85xx: EC firmware often shares the SPI flash with BIOS. A failed BIOS update kills the EC too → no reaction to the button. Flash EC and BIOS of the same version together.

## MSI / ASUS (AMI Aptio)
- ○ AMI crisis recovery: FAT32 USB stick with the image under the name the board expects (often `AMIBOOT.ROM`; ASUS/MSI model-specific), Ctrl+Home on power-on. Works only if the boot block is intact and the chipset reads the flash.
- ✔ MSI GL63 (MS-16P71): "no SLP_S4#" was a blown-off RTC crystal, not BIOS.

## AMD (any brand)
- ✔ The S0 window is short (~0.6 s on HP) — catch signals with a scope, otherwise a false "no signal".
- ✔ Check dumps with PSPTool: are module signatures intact, not only directories.
