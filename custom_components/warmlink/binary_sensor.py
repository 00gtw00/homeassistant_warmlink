from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CF_GROUP_STATE_CODE, DOMAIN
from .coordinator import WarmlinkCoordinator


@dataclass
class WarmlinkBinaryDescription(BinarySensorEntityDescription):
    protocol_code: str | None = None
    active_value: str = "1"


BINARY_SENSORS: list[WarmlinkBinaryDescription] = [
    WarmlinkBinaryDescription(key="fault", name="Fault"),
    WarmlinkBinaryDescription(key="online", name="Online"),
    WarmlinkBinaryDescription(
        key="power_state",
        name="Power state",
        protocol_code="Power",
        device_class=BinarySensorDeviceClass.POWER,
    ),
    WarmlinkBinaryDescription(
        key="defrost",
        name="Defrost",
        protocol_code=CF_GROUP_STATE_CODE,
        active_value="17",
        device_class=BinarySensorDeviceClass.RUNNING,
        icon="mdi:snowflake-melt",
    ),
]


class WarmlinkBinarySensor(CoordinatorEntity[WarmlinkCoordinator], BinarySensorEntity):
    entity_description: WarmlinkBinaryDescription

    def __init__(
        self,
        coordinator: WarmlinkCoordinator,
        device_code: str,
        description: WarmlinkBinaryDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._device_code = device_code
        self._attr_unique_id = f"{device_code}_{description.key}"

    @property
    def name(self) -> str:
        return f"Warmlink {self._device_code} {self.entity_description.name}"

    @property
    def device_info(self) -> dict[str, Any]:
        device = self.coordinator.data.get("devices", {}).get(self._device_code, {}).get("meta", {})
        model = device.get("custModel") if device else None
        return {
            "identifiers": {(DOMAIN, self._device_code)},
            "name": device.get("deviceName") if device else self._device_code,
            "manufacturer": "Warmlink",
            "model": model,
            "configuration_url": "https://github.com/00gtw00/homeassistant_warmlink",
        }

    @property
    def is_on(self) -> bool | None:
        device = self.coordinator.data.get("devices", {}).get(self._device_code, {})
        status = device.get("status", {})
        if self.entity_description.protocol_code:
            if str(status.get("status", "")).upper() == "OFFLINE":
                return None
            value = device.get("values", {}).get(self.entity_description.protocol_code)
            code = str(value).strip()
            if not (code.isascii() and code.isdecimal()):
                return None
            return (code.lstrip("0") or "0") == self.entity_description.active_value
        if self.entity_description.key == "fault":
            val = status.get("isFault")
            if val is None:
                val = status.get("is_fault")
            return str(val).lower() in ("true", "1", "yes")
        if self.entity_description.key == "online":
            val = status.get("status")
            return str(val).upper() == "ONLINE"
        return None

    @property
    def available(self) -> bool:
        return super().available and (
            self.entity_description.protocol_code is None or self.is_on is not None
        )


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator: WarmlinkCoordinator = hass.data[DOMAIN][entry.entry_id]
    devices = coordinator.data.get("devices", {})
    entities = []
    for device_code in devices:
        for desc in BINARY_SENSORS:
            entities.append(WarmlinkBinarySensor(coordinator, device_code, desc))
    async_add_entities(entities)
