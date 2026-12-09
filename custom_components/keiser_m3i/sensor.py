"""Sensor platform for Keiser M3i."""
from __future__ import annotations

import logging
import struct
import time
from typing import Any

from homeassistant.components import bluetooth
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_NAME,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfPower,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_EQUIPMENT_ID,
    DOMAIN,
    KEISER_COMPANY_ID,
    STALE_TIMEOUT_SECONDS,
    UPDATE_INTERVAL_SECONDS,
)

_LOGGER = logging.getLogger(__name__)

SENSOR_TYPES: dict[str, dict[str, Any]] = {
    "power": {
        "name": "Power",
        "unit": UnitOfPower.WATT,
        "device_class": SensorDeviceClass.POWER,
        "state_class": SensorStateClass.MEASUREMENT,
        "icon": "mdi:flash",
    },
    "cadence": {
        "name": "Cadence",
        "unit": "rpm",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "icon": "mdi:sync",
    },
    "gear": {
        "name": "Gear",
        "unit": None,
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "icon": "mdi:cog",
    },
    "heart_rate": {
        "name": "Heart Rate",
        "unit": "bpm",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "icon": "mdi:heart-pulse",
    },
    "calories": {
        "name": "Calories",
        "unit": UnitOfEnergy.KILO_CALORIE,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "icon": "mdi:fire",
    },
    "distance": {
        "name": "Distance",
        "unit": UnitOfLength.MILES,
        "device_class": SensorDeviceClass.DISTANCE,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "icon": "mdi:map-marker-distance",
    },
    "duration": {
        "name": "Duration",
        "unit": UnitOfTime.SECONDS,
        "device_class": SensorDeviceClass.DURATION,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "icon": "mdi:timer-outline",
    },
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Keiser M3i sensors from a config entry."""
    device_name: str = entry.data[CONF_NAME]
    target_equip_id: int = entry.data.get(CONF_EQUIPMENT_ID, 0)

    sensors = {
        key: KeiserM3iSensor(entry.entry_id, device_name, key, meta)
        for key, meta in SENSOR_TYPES.items()
    }
    async_add_entities(list(sensors.values()))

    last_update = 0.0

    @callback
    def _async_ble_callback(
        service_info: bluetooth.BluetoothServiceInfoBleak,
        change: bluetooth.BluetoothChange,
    ) -> None:
        nonlocal last_update

        raw_data = service_info.manufacturer_data.get(KEISER_COMPANY_ID)
        if not raw_data or len(raw_data) < 17:
            return

        now = time.monotonic()
        if now - last_update < UPDATE_INTERVAL_SECONDS:
            return

        (
            _ver_maj,
            _ver_min,
            data_type,
            equip_id,
            cadence_raw,
            hr_raw,
            power,
            calories,
            dur_min,
            dur_sec,
            dist_raw,
            gear,
        ) = struct.unpack("<BBBBHHHHBBHB", raw_data[:17])

        # Filter by Equipment ID if user set a specific ID (1-255)
        if target_equip_id != 0 and equip_id != target_equip_id:
            return

        # Ignore review-mode summaries
        is_realtime = data_type == 0 or (128 <= data_type <= 227)
        if not is_realtime:
            return

        last_update = now

        is_metric = bool(dist_raw & 0x8000)
        distance_val = round((dist_raw & 0x7FFF) / 10.0, 1)
        sensors["distance"].set_unit(
            UnitOfLength.KILOMETERS if is_metric else UnitOfLength.MILES
        )

        parsed = {
            "power": power,
            "cadence": round(cadence_raw / 10.0, 1),
            "gear": gear,
            "heart_rate": round(hr_raw / 10.0, 1) if hr_raw > 0 else 0,
            "calories": calories,
            "distance": distance_val,
            "duration": (dur_min * 60) + dur_sec,
        }

        for key, value in parsed.items():
            sensors[key].update_from_ble(value, now)

    entry.async_on_unload(
        bluetooth.async_register_callback(
            hass,
            _async_ble_callback,
            {"local_name": "M3"},
            bluetooth.BluetoothScanningMode.PASSIVE,
        )
    )


class KeiserM3iSensor(SensorEntity):
    """Representation of a Keiser M3i telemetry sensor."""

    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(
        self, entry_id: str, device_name: str, key: str, meta: dict[str, Any]
    ) -> None:
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = meta["name"]
        self._attr_native_unit_of_measurement = meta["unit"]
        self._attr_device_class = meta["device_class"]
        self._attr_state_class = meta["state_class"]
        self._attr_icon = meta["icon"]
        self._attr_native_value = None
        self._last_seen = 0.0
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=device_name,
            manufacturer="Keiser",
            model="M3i",
        )

    @property
    def available(self) -> bool:
        """Mark sensor unavailable 15 seconds after bike goes to sleep."""
        return (time.monotonic() - self._last_seen) < STALE_TIMEOUT_SECONDS

    def set_unit(self, unit: str) -> None:
        self._attr_native_unit_of_measurement = unit

    @callback
    def update_from_ble(self, value: Any, timestamp: float) -> None:
        self._attr_native_value = value
        self._last_seen = timestamp
        self.async_write_ha_state()
