# Keiser M3i Bike for Home Assistant

A custom Home Assistant integration that decodes real-time Bluetooth Low Energy (BLE) broadcasts from **Keiser M3i** indoor bikes directly on your Home Assistant server using a local Bluetooth adapter or an **ESPHome Bluetooth Proxy**.

## Features

- **Zero Custom ESPHome Code Required:** Works out of the box with standard ESPHome Bluetooth Proxies, Shelly Plus/Gen3 proxies, or built-in Home Assistant Bluetooth adapters.
- **Full Live Telemetry:** Exposes real-time sensors for **Power (W)**, **Cadence (RPM)**, **Gear**, **Heart Rate (bpm)**, **Calories (kcal)**, **Distance (mi/km)**, and **Duration (s)**.
- **Automatic Unit Detection:** Automatically switches the Distance sensor between miles and kilometers based on your bike's console setting.
- **Multi-Bike Support:** Filter broadcasts by your bike's **Equipment ID** (`1`–`255`) or leave at `0` to listen to any nearby Keiser M3i.
- **Auto-Sleep Detection:** Sensors automatically become `unavailable` 15 seconds after you stop pedaling and the bike console goes to sleep.

## Supported Bikes

- **Keiser M3i** (all years with built-in Bluetooth broadcast, including pre-2022 consoles and M Connect consoles).

## Installation

### Option 1: HACS (Recommended)

1. Open **HACS** in Home Assistant.
2. Click the **three dots menu** (`⋮`) in the top-right corner and select **Custom repositories**.
3. Enter `https://github.com` as the repository URL and select **Integration** as the category.
4. Click **Add**, then search for **Keiser M3i Bike** and click **Download**.
5. **Restart Home Assistant**.

### Option 2: Manual Installation

1. Copy the `custom_components/keiser_m3i` folder from this repository into your Home Assistant `/config/custom_components/` directory.
2. **Restart Home Assistant**.

## Configuration

1. In Home Assistant, go to **Settings > Devices & services**.
2. Click **+ Add Integration** in the bottom-right corner.
3. Search for **Keiser M3i Bike**.
4. Enter a **Bike Name** and your bike's **Equipment ID** (displayed briefly on the bike's screen when you start pedaling, or leave at `0` to accept any M3i).
5. Click **Submit**.

## Exposed Entities

Once configured, the integration creates a single **Keiser M3i** device with the following entities:

| Entity | Description | Unit |
| :--- | :--- | :--- |
| `sensor.<name>_power` | Instantaneous power output | `W` |
| `sensor.<name>_cadence` | Pedaling cadence | `rpm` |
| `sensor.<name>_gear` | Current resistance gear (1–24) | — |
| `sensor.<name>_heart_rate` | Heart rate (if paired to a chest strap) | `bpm` |
| `sensor.<name>_calories` | Total calories burned in current session | `kcal` |
| `sensor.<name>_distance` | Total distance in current session | `mi` or `km` |
| `sensor.<name>_duration` | Elapsed workout time | `s` |

## Example Automation: Turn On Fan When Riding

```yaml
alias: Turn on workout fan when pedaling Keiser M3i
trigger:
  - platform: numeric_state
    entity_id: sensor.keiser_m3i_power
    above: 10
action:
  - service: fan.turn_on
    target:
      entity_id: fan.workout_fan
mode: single
```

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
