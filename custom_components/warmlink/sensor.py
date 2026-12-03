from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfFrequency,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfVolumeFlowRate,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CF_GROUP_STATE_CODE, DOMAIN, MODE_STATE_CODE
from .coordinator import WarmlinkCoordinator


@dataclass
class WarmlinkSensorDescription(SensorEntityDescription):
    code: str = ""
    requires_value: bool = True


def _temperature(
    key: str, name: str, code: str, *, target: bool = False
) -> WarmlinkSensorDescription:
    return WarmlinkSensorDescription(
        key=key,
        name=name,
        code=code,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=None if target else SensorStateClass.MEASUREMENT,
    )


def _diagnostic(key: str, name: str, code: str) -> WarmlinkSensorDescription:
    return WarmlinkSensorDescription(
        key=key,
        name=name,
        code=code,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
    )


SENSORS: list[WarmlinkSensorDescription] = [
    WarmlinkSensorDescription(key="outside", name="Outside", code="T04", native_unit_of_measurement=UnitOfTemperature.CELSIUS, requires_value=False),
    WarmlinkSensorDescription(key="inlet", name="Inlet", code="T02", native_unit_of_measurement=UnitOfTemperature.CELSIUS, requires_value=False),
    WarmlinkSensorDescription(key="outlet", name="Outlet", code="T01", native_unit_of_measurement=UnitOfTemperature.CELSIUS, requires_value=False),
    WarmlinkSensorDescription(
        key="flow",
        name="Flow",
        code="T39",
        native_unit_of_measurement=UnitOfVolumeFlowRate.CUBIC_METERS_PER_HOUR,
        icon="mdi:water-pump",
        requires_value=False,
    ),
    WarmlinkSensorDescription(key="current", name="Current", code="InputCurrent1", native_unit_of_measurement=UnitOfElectricCurrent.AMPERE, requires_value=False),
    WarmlinkSensorDescription(key="curve_slope", name="Curve slope", code="compensate_slope", requires_value=False),
    WarmlinkSensorDescription(key="curve_offset", name="Curve offset", code="compensate_offset", requires_value=False),
    WarmlinkSensorDescription(key="mode", name="Mode", code="Mode", requires_value=False),
    WarmlinkSensorDescription(key="silent", name="Silent", code="Manual-mute", requires_value=False),
    _temperature("controller_inlet_temperature", "Controller inlet temperature", "T01"),
    _temperature("controller_outlet_temperature", "Controller outlet temperature", "T02"),
    _temperature("coil_temperature", "Coil temperature", "T03"),
    _temperature("suction_temperature", "Suction temperature", "T05"),
    _temperature("antifreeze_temperature", "Antifreeze temperature", "T06"),
    _temperature("buffer_temperature", "Buffer temperature", "T07"),
    _temperature("dhw_temperature", "Hot water temperature", "T08"),
    _temperature("room_temperature", "Room temperature", "T09"),
    _temperature("evi_inlet_temperature", "EVI inlet temperature", "T10"),
    _temperature("evi_outlet_temperature", "EVI outlet temperature", "T11"),
    _temperature("discharge_temperature", "Discharge temperature", "T12"),
    _temperature("distributor_tube_temperature", "Distributor tube temperature", "T14"),
    _temperature("inverter_protection_temperature", "Inverter protection temperature", "T33"),
    _temperature("inverter_temperature", "Inverter temperature", "T38"),
    _temperature("outlet_after_heater", "Outlet after electric heater", "T55"),
    _temperature("external_ambient_temperature", "External ambient sensor temperature", "T65"),
    _temperature("dhw_target", "Hot water target", "R01", target=True),
    _temperature("heating_target", "Heating target", "R02", target=True),
    _temperature("cooling_target", "Cooling target", "R03", target=True),
    WarmlinkSensorDescription(
        key="fan_1_speed",
        name="Fan 1 speed",
        code="T27",
        native_unit_of_measurement="rpm",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan",
    ),
    WarmlinkSensorDescription(
        key="fan_2_speed",
        name="Fan 2 speed",
        code="T28",
        native_unit_of_measurement="rpm",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan",
    ),
    WarmlinkSensorDescription(
        key="fan_target_speed",
        name="Fan target speed",
        code="T29",
        native_unit_of_measurement="rpm",
        icon="mdi:fan",
    ),
    WarmlinkSensorDescription(
        key="compressor_frequency_t30",
        name="Compressor frequency (T30)",
        code="T30",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="compressor_frequency",
        name="Compressor operating frequency",
        code="T31",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="low_pressure",
        name="Low pressure",
        code="T15",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="eev_steps",
        name="Electronic expansion valve position",
        code="O15",
        native_unit_of_measurement="steps",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="evi_eev_steps",
        name="EVI expansion valve position",
        code="O17",
        native_unit_of_measurement="steps",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="max_driver_frequency",
        name="Maximum driver frequency",
        code="T32",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
    ),
    WarmlinkSensorDescription(
        key="ac_input_voltage",
        name="AC input voltage",
        code="T34",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="ac_input_current",
        name="AC input current",
        code="T35",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="compressor_phase_current",
        name="Compressor phase current",
        code="T36",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    WarmlinkSensorDescription(
        key="dc_bus_voltage",
        name="DC bus voltage",
        code="T37",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _diagnostic("mode_state_raw", "ModeState raw", MODE_STATE_CODE),
    _diagnostic("cf_group_state_raw", "State_mode raw", CF_GROUP_STATE_CODE),
    _diagnostic("fault_1_raw", "Fault1 raw", "Fault1"),
    _diagnostic("fault_5_raw", "Fault5 raw", "Fault5"),
    _diagnostic("fault_6_raw", "Fault6 raw", "Fault6"),
    _diagnostic("manual_electric_raw", "Manual electric setting raw", "Manual_Electric"),
    _diagnostic("phe_heater_raw", "PHEHeaterState raw", "PHEHeaterState"),
    _diagnostic("controller_flags_raw", "Controller flags raw", "hanControl"),
    _diagnostic("outputs_14_raw", "Output status 1–14", "O01~014"),
    _diagnostic("outputs_23_raw", "Output status 1–23", "O01~023"),
    _diagnostic("mainboard_version", "Mainboard version", "MainBoard Version"),
    _diagnostic("firmware_code", "Firmware code", "code_version"),
]


class WarmlinkSensor(CoordinatorEntity[WarmlinkCoordinator], SensorEntity):
    entity_description: WarmlinkSensorDescription

    def __init__(
        self,
        coordinator: WarmlinkCoordinator,
        device_code: str,
        description: WarmlinkSensorDescription,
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
    def native_value(self) -> str | float | None:
        values = self.coordinator.data.get("devices", {}).get(self._device_code, {}).get("values", {})
        value = values.get(self.entity_description.code)
        if value is None or value == "":
            return None
        if self.entity_description.native_unit_of_measurement:
            if isinstance(value, bool):
                return None
            try:
                number = float(value)
            except (TypeError, ValueError):
                return None
            return number if isfinite(number) else None
        return str(value)

    @property
    def available(self) -> bool:
        return super().available and (
            not self.entity_description.requires_value or self.native_value is not None
        )


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator: WarmlinkCoordinator = hass.data[DOMAIN][entry.entry_id]
    devices = coordinator.data.get("devices", {})
    entities = []
    for device_code in devices:
        for desc in SENSORS:
            entities.append(WarmlinkSensor(coordinator, device_code, desc))
    async_add_entities(entities)
