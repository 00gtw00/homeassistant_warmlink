"""Export the latest controller readings for protocol diagnostics."""

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DEFAULT_CODES, DOMAIN
from .coordinator import WarmlinkCoordinator


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    coordinator: WarmlinkCoordinator = hass.data[DOMAIN][entry.entry_id]
    return {
        "update_success": coordinator.last_update_success,
        "devices": [
            {
                "status": device.get("status", {}).get("status"),
                "values": {
                    code: value
                    for code, value in device.get("values", {}).items()
                    if code in DEFAULT_CODES and isinstance(value, (str, int, float, bool))
                },
            }
            for device in (coordinator.data or {}).get("devices", {}).values()
        ],
    }
