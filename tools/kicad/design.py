"""Single source of truth for the dev kit's parts, nets and placement.

Shared by gen_libs.py, gen_sch.py and gen_pcb.py.

The booster circuit and FPC pinout follow the standard 24-pin e-paper
reference circuit.
"""

PROJECT = "epaper-devkit"
TITLE = 'ePaper Dev Kit: ESP32-C3 + 4.2" 4-colour e-paper'
REV = "0.1"
DATE = "2026-12-09"

POWER_NETS = {"VBUS", "+3V3", "GND"}

# ESP32-C3 Super Mini pin order: pads 1-8 = top row (USB end first),
# pads 9-16 = bottom row (USB end first).
SUPERMINI_PINS = [
    ("1", "5V", "power_in"), ("2", "GND", "power_in"), ("3", "3V3", "power_out"),
    ("4", "GPIO4", "bidirectional"), ("5", "GPIO3", "bidirectional"),
    ("6", "GPIO2", "bidirectional"), ("7", "GPIO1", "bidirectional"),
    ("8", "GPIO0", "bidirectional"),
    ("9", "GPIO5", "bidirectional"), ("10", "GPIO6", "bidirectional"),
    ("11", "GPIO7", "bidirectional"), ("12", "GPIO8", "bidirectional"),
    ("13", "GPIO9", "bidirectional"), ("14", "GPIO10", "bidirectional"),
    ("15", "GPIO20", "bidirectional"), ("16", "GPIO21", "bidirectional"),
]

R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
SOD323 = "Diode_SMD:D_SOD-323"

# FPC pinout (Good Display standard 24-pin, 4-wire SPI: BS1 = GND)
FPC = {
    "1": None, "2": "GDR", "3": "RESE", "4": None, "5": None, "6": None, "7": None,
    "8": "GND", "9": "EPD_BUSY", "10": "EPD_RST", "11": "EPD_DC", "12": "EPD_CS",
    "13": "SPI_CLK", "14": "SPI_MOSI", "15": "+3V3", "16": "+3V3", "17": "GND",
    "18": "VDD", "19": None, "20": "VSH", "21": "PREVGH", "22": "VSL", "23": "PREVGL",
    "24": "VCOM",
}
FPC_NAMES = {
    "1": "NC", "2": "GDR", "3": "RESE", "4": "NC", "5": "NC", "6": "TSCL", "7": "TSDA",
    "8": "BS1", "9": "BUSY", "10": "RES#", "11": "D/C#", "12": "CS#", "13": "SCL",
    "14": "SDA", "15": "VDDIO", "16": "VCI", "17": "VSS", "18": "VDD", "19": "VPP",
    "20": "VSH", "21": "PREVGH", "22": "VSL", "23": "PREVGL", "24": "VCOM",
}

# ref, lib_id, value, footprint, sch (x, y, rot), pcb (x, y, rot, side), {pin: net}
# pcb x/y are relative to the board's top-left corner (board is 53 x 36 mm).
PARTS = [
    ("U1", "epaper-devkit:ESP32-C3_SuperMini", "ESP32-C3 Super Mini",
     "epaper-devkit:ESP32-C3_SuperMini", (101.6, 76.2, 0), (12.2, 17.6, 0),
     {"1": "VBUS", "2": "GND", "3": "+3V3", "4": "SPI_CLK", "5": None, "6": "BUTTON",
      "7": "BAT_SENSE", "8": "NTC_SENSE", "9": "SPI_MOSI", "10": "EPD_DC",
      "11": "EPD_RST", "12": "EPD_BUSY", "13": None, "14": "EPD_CS", "15": None,
      "16": None}),
    ("P1", "Connector_Generic:Conn_01x04", "Power pads",
     "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
     (38.1, 50.8, 0), (7.5, 3.4, 90), {"1": "VBUS", "2": "GND", "3": "GND", "4": "+3V3"}),
    ("J2", "Connector_Generic:Conn_01x06", "SPI out",
     "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
     (180.34, 50.8, 0), (3.8, 32.4, 90),
     {"1": "SPI_CLK", "2": "SPI_MOSI", "3": "EPD_DC", "4": "EPD_RST", "5": "EPD_BUSY",
      "6": "EPD_CS"}),
    # Sensors and button
    ("R1", "Device:R", "10k", R0603, (50.8, 104.14, 90), (25.8, 5.6, 0), {"1": "VBUS", "2": "BAT_SENSE"}),
    ("R3", "Device:R", "10k", R0603, (50.8, 114.3, 90), (25.8, 7.6, 0), {"1": "BAT_SENSE", "2": "GND"}),
    ("TH1", "Device:Thermistor_NTC", "NTC 100k", R0603, (50.8, 132.08, 90), (38.4, 17.2, 90),
     {"1": "+3V3", "2": "NTC_SENSE"}),
    ("R4", "Device:R", "100k", R0603, (50.8, 142.24, 90), (25.8, 9.6, 0), {"1": "NTC_SENSE", "2": "GND"}),
    ("R2", "Device:R", "4.7k", R0603, (50.8, 160.02, 90), (29.0, 25.0, 90), {"1": "+3V3", "2": "BUTTON"}),
    ("SW1", "Switch:SW_Push", "Mode", "Button_Switch_THT:SW_PUSH_6mm_H5mm",
     (50.8, 170.18, 0), (32.0, 25.4, 0), {"1": "BUTTON", "2": "GND"}),
    # E-paper booster (standard 24-pin reference circuit)
    ("L1", "Device:L", "10uH", "Inductor_SMD:L_Coilcraft_XAL5030-XXX",
     (241.3, 104.14, 90), (35.2, 6.6, 0), {"1": "+3V3", "2": "SW"}),
    ("Q1", "Transistor_FET:Si1308EDL", "Si1308EDL", "Package_TO_SOT_SMD:SOT-23",
     (243.84, 124.46, 0), (29.4, 7.0, 0), {"1": "GDR", "2": "RESE", "3": "SW"}),
    ("R5", "Device:R", "2.2R", R0603, (241.3, 144.78, 90), (29.4, 10.6, 0), {"1": "RESE", "2": "GND"}),
    ("D1", "Device:D_Schottky", "MBR0530", SOD323, (241.3, 157.48, 0), (32.6, 12.0, 0),
     {"1": "PREVGH", "2": "SW"}),
    ("C1", "Device:C", "4.7uF", C0805, (241.3, 167.64, 90), (32.6, 14.6, 0), {"1": "SW", "2": "NEG"}),
    ("D2", "Device:D_Schottky", "MBR0530", SOD323, (241.3, 177.8, 0), (32.6, 17.2, 0),
     {"1": "GND", "2": "NEG"}),
    ("D3", "Device:D_Schottky", "MBR0530", SOD323, (241.3, 187.96, 0), (32.6, 19.8, 0),
     {"1": "NEG", "2": "PREVGL"}),
    ("C2", "Device:C", "1uF", C0603, (289.56, 104.14, 90), (41.2, 6.2, 90), {"1": "PREVGH", "2": "GND"}),
    ("C3", "Device:C", "1uF", C0603, (289.56, 114.3, 90), (41.2, 9.4, 90), {"1": "PREVGL", "2": "GND"}),
    ("C4", "Device:C", "1uF", C0603, (289.56, 124.46, 90), (41.2, 12.6, 90), {"1": "VSH", "2": "GND"}),
    ("C5", "Device:C", "1uF", C0603, (289.56, 134.62, 90), (41.2, 15.8, 90), {"1": "VSL", "2": "GND"}),
    ("C6", "Device:C", "1uF", C0603, (289.56, 144.78, 90), (41.2, 19.0, 90), {"1": "VCOM", "2": "GND"}),
    ("C7", "Device:C", "1uF", C0603, (289.56, 154.94, 90), (41.2, 22.2, 90), {"1": "VDD", "2": "GND"}),
    ("C8", "Device:C", "1uF", C0603, (289.56, 165.1, 90), (38.4, 22.2, 90), {"1": "+3V3", "2": "GND"}),
    ("C9", "Device:C", "10uF", C0805, (289.56, 175.26, 90), (35.2, 2.3, 0), {"1": "+3V3", "2": "GND"}),
    ("J3", "Connector_Generic:Conn_01x24", "FPC 24p 0.5mm",
     "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal",
     (345.44, 134.62, 0), (47.6, 14.6, 90), FPC),
]

# Power flags (schematic only) so ERC knows these nets are driven.
FLAGS = [("#FLG01", "VBUS", (25.4, 30.48)), ("#FLG02", "GND", (35.56, 30.48))]

BOARD_W, BOARD_H = 53.0, 36.0
BOARD_ORIGIN = (100.0, 100.0)
MOUNT_HOLES = [(50.4, 3.0), (50.4, 33.0)]

# Panel placement (PCB only, 3D model): portrait, FPC tail toward J3.
PANEL_POS = (64.0, 14.6)  # left edge centre, relative to board origin
