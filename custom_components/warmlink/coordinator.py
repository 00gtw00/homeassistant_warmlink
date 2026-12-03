from __future__ import annotations

import logging
from datetime import timedelta
from time import monotonic
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import WarmlinkApi
from .const import DEFAULT_CODES, DEFAULT_UPDATE_INTERVAL, DOMAIN, WATCHDOG_RELOAD_AFTER

_LOGGER = logging.getLogger(__name__)


class WarmlinkCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: WarmlinkApi,
        update_interval: int = DEFAULT_UPDATE_INTERVAL,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=update_interval),
        )
        self.api = api
        self._outage_started: float | None = None
        self._reload_scheduled = False

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            had_session = self.api.token is not None
            if not had_session and not await self.api.login():
                raise UpdateFailed("WarmLink cloud login failed")

            devices = await self._async_read_devices()
            if had_session and not self.api.token:
                if not await self.api.login():
                    raise UpdateFailed("WarmLink cloud session renewal failed")
                devices = await self._async_read_devices()

            if not self.api.token or not self._has_readings(devices):
                raise UpdateFailed("WarmLink cloud did not return device readings")
        except UpdateFailed:
            self._check_watchdog()
            raise

        self._outage_started = None
        self._reload_scheduled = False
        return {"devices": devices}

    async def _async_read_devices(self) -> dict[str, Any]:
        devices = {}
        for device in await self.api.device_list():
            code = (
                device.get("deviceCode")
                or device.get("deviceName")
                or device.get("device_code")
                or device.get("device_name")
            )
            if not code:
                continue
            status = await self.api.get_device_status(code)
            values = await self.api.get_data_by_code(code, DEFAULT_CODES)
            devices[code] = {
                "meta": device,
                "status": status,
                "values": values,
            }
        return devices

    @staticmethod
    def _has_readings(devices: dict[str, Any]) -> bool:
        if not devices:
            return False

        # A reported offline state still shows the cloud connection is working.
        return all(
            str(device["status"].get("status")).strip().upper() == "OFFLINE"
            for device in devices.values()
        ) or any(
            isinstance(value, (int, float))
            or (
                isinstance(value, str)
                and value.strip().lower() not in ("", "null", "unknown", "unavailable")
            )
            for device in devices.values()
            for value in device["values"].values()
        )

    def _check_watchdog(self) -> None:
        now = monotonic()
        if self._outage_started is None:
            self._outage_started = now

        entry = self.config_entry
        if (
            entry is not None
            and entry.state is ConfigEntryState.LOADED
            and not self._reload_scheduled
            and now - self._outage_started >= WATCHDOG_RELOAD_AFTER
        ):
            self._reload_scheduled = True
            _LOGGER.warning(
                "Reloading WarmLink after %d seconds without readings",
                WATCHDOG_RELOAD_AFTER,
            )
            self.hass.config_entries.async_schedule_reload(entry.entry_id)
