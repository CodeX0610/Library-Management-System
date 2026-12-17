# Smart Gas Leakage Monitoring System with OLED Display and Blynk IoT Alerts

## Overview
Enhances the ESP32 + MQ-2 gas detector with a local 128×64 I2C SSD1306 OLED status screen (`SAFE` / `ALERT`), live Blynk telemetry on `V0`, and edge-triggered push notifications (`gas_leak_level`) when readings exceed `1800` on the ESP32's 12-bit ADC.

## Hardware Requirements
- ESP32 Development Board
- 1x MQ-2 Gas Sensor Module
- 1x 0.96" I2C SSD1306 OLED Display (128×64, I2C address `0x3C`)
- Breadboard and jumper wires

## Circuit Diagram
```text
  ESP32 DevKit V1                 MQ-2 Gas Sensor
 +---------------+               +---------------+
 |     VIN (5V)  |-------------->| VCC           |
 |       GPIO 34 |<--------------| AOUT          |
 |           GND |---+---------->| GND           |
 |               |   |           +---------------+
 |               |   |            SSD1306 OLED (0x3C)
 |               |   |           +---------------+
 |          3.3V |---|---------->| VCC           |
 |       GPIO 21 |---|---------->| SDA           |
 |       GPIO 22 |---|---------->| SCL           |
 |               |   +---------->| GND           |
 +---------------+               +---------------+
```

## Pin Configuration
| Component | ESP32 GPIO | Protocol / Pin | Notes |
| :--- | :--- | :--- | :--- |
| MQ-2 `AOUT` | `GPIO 34` | Analog (`ADC1_CH6`) | Threshold `gasThreshold = 1800` (`0`–`4095`) |
| SSD1306 `SDA` | `GPIO 21` | I2C Data | `Wire.begin(21, 22)` |
| SSD1306 `SCL` | `GPIO 22` | I2C Clock | I2C address `0x3C` |
| Blynk Telemetry | — | `V0` | Updated every 2000 ms |

## How It Works
1. Initializes the SSD1306 display over I2C (`GPIO 21` SDA, `GPIO 22` SCL) and connects to Blynk Cloud.
2. Every 2000 ms, reads `analogRead(34)`, pushes the value to `V0`, and renders the current value on the OLED.
3. Displays `"ALERT"` and sends a single `Blynk.logEvent("gas_leak_level", ...)` notification when `gasValue > 1800` (using `gasAlertSent` latching to prevent notification spam); resets to `"SAFE"` once levels drop back to normal.

## Libraries Required
- `WiFi` (ESP32 Arduino Core)
- `Blynk` (`BlynkSimpleEsp32.h`)
- `Wire` (ESP32 Arduino Core)
- `Adafruit GFX Library`
- `Adafruit SSD1306`
