# Srcful ZAP ESPHome P1 Reader

This directory contains an ESPHome configuration for using the Srcful ZAP hardware as a Home Assistant P1/DSMR smart meter reader instead of running the original Srcful firmware.

## Hardware Mapping

The pin mapping comes from `srcfl/srcful-zap-firmware`:

| Function | GPIO | ESPHome usage |
| --- | ---: | --- |
| ESP32 board | ESP32-C3 DevKitM-1 | `esp32-c3-devkitm-1` |
| P1 UART RX | GPIO20 | `uart.rx_pin`, inverted |
| P1 UART format | 115200 8N1 | `baud_rate: 115200`, `data_bits: 8`, `parity: NONE`, `stop_bits: 1` |
| Status LED | GPIO3 | ESPHome status LED, inverted |
| Button | GPIO9 | Exposed as a diagnostic button sensor |
| P1 UART TX / bridge TX | GPIO10 | Configured on the P1 UART |
| Output DTR | GPIO1 | Driven high on boot |
| P1 activity LED | GPIO0 | Pulsed when a DSMR telegram is received |

The original firmware does not use an input P1 request/DTR pin (`P1_DEFAULT_DTR_PIN` is `-1`), so the ESPHome DSMR component is also configured without `request_pin`.

## Files

- `srcful-zap-p1.yaml` is the ESPHome node config.
- `secrets.example.yaml` lists the required secrets. Create `secrets.yaml` with your real Wi-Fi values before flashing.
- `tests/validate_config.py` checks the critical hardware settings in the YAML.

## Flashing

1. Create `secrets.yaml` from `secrets.example.yaml`.

   ```sh
   cp secrets.example.yaml secrets.yaml
   ```

   Edit `secrets.yaml` and set your Wi-Fi SSID, Wi-Fi password, and fallback AP password.

2. Validate the static hardware settings:

   ```sh
   python3 tests/validate_config.py
   ```

3. Install ESPHome if you do not already have it:

   ```sh
   python3 -m venv venv
   source venv/bin/activate
   pip install esphome
   esphome version
   ```

4. Validate the ESPHome YAML:

   ```sh
   esphome config srcful-zap-p1.yaml
   ```

5. Plug the ZAP into USB and find the serial port:

   ```sh
   ls /dev/cu.*
   ```

   On macOS it is usually something like `/dev/cu.usbmodem*`, `/dev/cu.usbserial*`, or `/dev/cu.wchusbserial*`.

6. Flash over USB:

   ```sh
   esphome run srcful-zap-p1.yaml --device /dev/cu.usbmodemXXXX
   ```

   Replace `/dev/cu.usbmodemXXXX` with the actual port. If upload does not start, hold the ZAP button while plugging in USB or resetting the device, start the `esphome run` command again, and release the button once ESPHome connects to the bootloader.

7. Future updates can usually be flashed over Wi-Fi:

   ```sh
   esphome run srcful-zap-p1.yaml
   ```

## Home Assistant And Web UI

After flashing, add the device in Home Assistant through **Settings -> Devices & services -> Add integration -> ESPHome** and use the device IP address or `srcful-zap-p1.local`. Do not use **Take Control** unless you want Home Assistant's ESPHome add-on to own and compile the YAML.

The ESPHome web UI is enabled on port 80:

```text
http://srcful-zap-p1.local/
http://<device-ip>/
```

OTA updates through the normal LAN web UI are disabled. ESPHome OTA and captive portal remain configured.

## Flashing With ESPHome Web

ESPHome Web can flash the ZAP from a browser, but it does not compile this YAML by itself. First compile the config with ESPHome, then use the generated firmware file in the web flasher.

1. Compile the firmware:

   ```sh
   esphome compile srcful-zap-p1.yaml
   ```

2. Use the generated binary from:

   ```text
   .esphome/build/srcful-zap-p1/.pioenvs/srcful-zap-p1/firmware.factory.bin
   ```

   If your ESPHome version only produces `firmware.bin`, use that.

3. Open `https://web.esphome.io/` in Chrome or Edge.
4. Connect the ZAP over USB.
5. Click **Connect**, select the ZAP serial port, then choose **Install** or **Install custom firmware** and select the compiled binary.
6. If the browser cannot connect, hold the ZAP button while plugging in USB or resetting the device, then connect again. Release the button after the browser has connected to the bootloader.

## Meter Compatibility

This config uses ESPHome's built-in `dsmr` component, which reads plain DSMR/P1 telegrams over UART. Your current ZAP sample is OBIS data in `p1_uart` format, including total active import/export (`1-0:1.8.0`, `1-0:2.8.0`), reactive import/export (`1-0:3.8.0`, `1-0:4.8.0`), active/reactive instantaneous power, voltage, and current. Those OBIS values are mapped in `srcful-zap-p1.yaml`.

The referenced Srcful firmware also contains custom binary DLMS/HDLC decoding. If your meter only emits binary DLMS frames, this YAML can still verify the hardware UART settings, but ESPHome will need a DLMS-specific setup or custom component to decode the values.
