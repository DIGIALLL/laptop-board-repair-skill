# Tools

All scripts: Python 3.10+, run with `python -I` (isolated mode). Paths below are relative to this folder.

## boardview/
| Script | What it does |
|---|---|
| `gencad.py FILE.cad net\|part\|find\|parts ARG` | GenCAD boardview: nodes of a net, nets on every pin of a part, net names by regex, parts by regex (`parts "^Y[0-9]"` lists all crystals) |
| `board_card.py FILE.cad [CARD.md]` | Generates a "board card": test points grouped by input/charger, ALW, S0, power sequence, SPI flash, UART/P80, plus a crystal checklist and an empty "Measured" column |
| `bdv2txt.py in.bdv out.txt` | Decodes a Honhan `.bdv` boardview to text |
| `bdvq.py board.txt nets [REGEX]\|net NAME\|part REF` | Queries the decoded `.bdv` |

## schnet/
For boards with a **schematic PDF but no boardview** (common for LCFC/OrCAD schematics). Needs `pip install pymupdf pillow`.
| Script | What it does |
|---|---|
| `schnet.py build sch.pdf netlist.json [TOP.pdf BOT.pdf]` | Extracts a netlist from wire/pin colours in the PDF |
| `schnet.py net\|part netlist.json NAME` | Parts on a net / nets of a part |
| `schnet.py show netlist.json NET\|REF TOP.pdf BOT.pdf out` | Highlights them on placement PDFs |
| `board_pic.py placement.pdf out.png "title" REF=note …` | Picture with numbered markers and a legend |

Heuristics were tuned on LCFC schematics. Other vendors may need colour constants adjusted (PRs welcome).

## psu/
| Script | What it does |
|---|---|
| `xy_esphome_log.py <host> [seconds] [out.csv]` | Logs V/I/P of an XY-series bench supply running ESPHome (web_server SSE stream) to CSV. Entity names match the firmware from [xy-sk120-esp-control](https://github.com/DIGIALLL/xy-sk120-esp-control). For Riden/Korad use their Modbus/serial libraries — PRs with loggers for other supplies welcome |

## p80sniff/
ESP32-C3 SuperMini as a 2-channel edge recorder (GPIO3/GPIO4, **3.3 V logic only**, common ground) for EC UART / power sequence / SMBus. Flash `p80sniff.ino` with Arduino IDE (ESP32 core). Open the COM port with `dtr=False, rts=False` or the board resets.
Host scripts need `pip install pyserial`.
- `capture.py` — arm a short/long capture and save edges; `ring.py` — ring recorder (start, dump after the event).
- `uartlog.py` — continuous EC UART log (115200), optional auto-capture of both pins.
- `decode.py` — UART on channel B + burst summary on A; `smbus_decode.py` — SMBus/I2C (SCL=A, SDA=B), annotates BQ24735 registers.
- `watch.py` — 15 s logic level watch of both pins.
