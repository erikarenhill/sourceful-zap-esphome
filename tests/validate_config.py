#!/usr/bin/env python3
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "srcful-zap-p1.yaml"


def require(pattern: str, description: str) -> None:
    if not re.search(pattern, TEXT, re.MULTILINE | re.DOTALL):
        failures.append(description)


TEXT = CONFIG.read_text()
failures: list[str] = []

require(r"board:\s*esp32-c3-devkitm-1", "ESP32-C3 DevKitM-1 board is configured")
require(r"variant:\s*esp32c3", "ESP32-C3 variant is configured")
require(r"framework:\s*\n\s+type:\s*arduino", "Arduino framework is configured to match the source firmware")
require(r"logger:\s*\n\s+baud_rate:\s*0", "serial logger is disabled")
require(r"web_server:\s*\n\s+port:\s*80", "web server is enabled on port 80")
require(r"web_server:.*?version:\s*3", "web server uses version 3 UI")
require(r"web_server:.*?ota:\s*false", "web server OTA is disabled on the LAN UI")

require(
    r"uart:\s*\n\s+- id:\s*p1_uart.*?rx_pin:\s*\n\s+number:\s*GPIO20\s*\n\s+inverted:\s*true",
    "P1 UART RX is GPIO20 and inverted",
)
require(r"tx_pin:\s*\n\s+number:\s*GPIO10", "P1 UART TX is GPIO10")
require(r"baud_rate:\s*115200", "P1 UART baud rate is 115200")
require(r"data_bits:\s*8", "P1 UART data bits are 8")
require(r"parity:\s*NONE", "P1 UART parity is NONE")
require(r"stop_bits:\s*1", "P1 UART stop bits are 1")
require(r"rx_buffer_size:\s*2048", "P1 UART receive buffer is 2048 bytes")

require(r"dsmr:\s*\n\s+id:\s*p1_dsmr\s*\n\s+uart_id:\s*p1_uart", "DSMR component uses the P1 UART")
require(r"max_telegram_length:\s*2048", "DSMR max telegram length is 2048 bytes")
require(r"receive_timeout:\s*500ms", "DSMR receive timeout matches the source firmware frame timeout")

require(r"output:\s*\n\s+- platform:\s*gpio\s*\n\s+id:\s*p1_output_dtr\s*\n\s+pin:\s*GPIO1", "output DTR is GPIO1")
require(r"id:\s*p1_activity_led_output\s*\n\s+pin:\s*GPIO0", "P1 activity LED is GPIO0")
require(r"output\.turn_on:\s*p1_output_dtr", "output DTR is driven high on boot")

for key in (
    "energy_delivered_lux",
    "energy_returned_lux",
    "total_imported_energy",
    "total_exported_energy",
    "power_delivered",
    "power_returned",
    "reactive_power_delivered",
    "reactive_power_returned",
    "power_delivered_l1",
    "power_delivered_l2",
    "power_delivered_l3",
    "power_returned_l1",
    "power_returned_l2",
    "power_returned_l3",
    "reactive_power_delivered_l1",
    "reactive_power_delivered_l2",
    "reactive_power_delivered_l3",
    "reactive_power_returned_l1",
    "reactive_power_returned_l2",
    "reactive_power_returned_l3",
    "voltage_l1",
    "voltage_l2",
    "voltage_l3",
    "current_l1",
    "current_l2",
    "current_l3",
):
    require(rf"^\s+{key}:", f"DSMR sensor key {key} is configured")

require(
    r"status_led:\s*\n\s+pin:\s*\n\s+number:\s*GPIO3\s*\n\s+inverted:\s*true",
    "status LED is GPIO3 and inverted",
)
require(
    r"binary_sensor:\s*\n\s+- platform:\s*gpio.*?number:\s*GPIO9.*?pullup:\s*true.*?inverted:\s*true",
    "button is GPIO9 with pull-up and inverted logic",
)

if re.search(r"request_pin:", TEXT):
    failures.append("DSMR request_pin is intentionally not configured for this hardware")

if failures:
    print("Config validation failed:")
    for failure in failures:
        print(f"- {failure}")
    sys.exit(1)

print("Config validation passed.")
