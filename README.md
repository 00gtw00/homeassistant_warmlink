# WarmLink for Home Assistant

Control and monitor a WarmLink or Linked‑Go heat pump in Home Assistant through the WarmLink cloud.

**Current version [0.2.1](https://github.com/00gtw00/homeassistant_warmlink/releases/tag/v0.2.1)** · [Install or update](#install-or-update) · [Device telemetry](#device-telemetry) · [Connection recovery](#connection-recovery)

- **Heat pump control** with power on and off and a heating temperature setpoint.
- **Live readings** for water and refrigerant temperatures, flow, pressure, compressor frequency, fan speed and electrical measurements.
- **Operating states** for heater stages, pumps, valves and defrost on compatible controllers.
- **Automatic recovery** after an expired cloud session or three minutes of failed polls.
- **Diagnostics** for checking which readings your controller supplies.

## Install or update

1. Download the [0.2.1 source ZIP](https://github.com/00gtw00/homeassistant_warmlink/archive/refs/tags/v0.2.1.zip).
2. Extract it and copy `custom_components/warmlink` to `custom_components` in your Home Assistant configuration directory. For an update, replace the files in the existing WarmLink folder.
3. Restart Home Assistant.
4. On a new installation, open **Settings → Devices & services → Add integration**, select **WarmLink**, and sign in.

## Account setup

WarmLink allows one active session per account. Use the account that owns the heat pump in Home Assistant, then share its home with a second account for the mobile app.

## Device telemetry

The integration reads the following fields through the same cloud poll that supplies the climate entity. Firmware and controller variants can report different fields. New measurement entities show as unavailable when their field is missing.

| Readings | Protocol fields |
| --- | --- |
| Water inlet and outlet as labelled on the controller | `T01`, `T02` |
| Coil, suction, antifreeze, buffer, hot water and room temperatures | `T03`, `T05`–`T09` |
| Vapor injection, discharge, distributor, inverter and auxiliary temperatures | `T10`–`T12`, `T14`, `T33`, `T38`, `T55`, `T65` |
| Hot water, heating and cooling setpoints | `R01`–`R03` |
| Fan speeds and target | `T27`–`T29` |
| Compressor frequencies and maximum driver frequency | `T30`–`T32` |
| Low refrigerant pressure and expansion valve steps | `T15`, `O15`, `O17` |
| AC input voltage and current, compressor phase current and DC bus voltage | `T34`–`T37` |
| Power state | `Power` |
| Compressor, fans, circulation pumps and reversing valve | `O01`, `O03`–`O07`, `O21`, `O_Zone1`, `O_Zone2` |
| Electric heater stages, crankcase heater and bottom plate heater | `O08`, `O09`, `O12`, `O13` |
| Circuit valve positions, DHW heaters, alarm and boiler signals | `O10`, `O11`, `O22`, `O23`, `O25`–`O28` |
| Defrost on CF Group-compatible controllers | `State_mode` value `17` |

The raw diagnostics include `ModeState`, `State_mode`, heater-related settings, controller flags, fault words, grouped relay outputs and firmware version. Enable individual diagnostic entities in Home Assistant if you want to graph them. **Download diagnostics** on the integration entry exports the most recent protocol readings for checking model compatibility, with account credentials and device identifiers omitted.

The temperature and relay labels were checked on the WarmLink Android 3.5.1 **Runtime parameters** screen and against the [WarmLink field descriptions](https://github.com/srbjessen/ha-warmlink/blob/main/custom_components/warmlink/translations/sensor_en.json). The [CF Group defrost mapping](https://github.com/Afraskai/cfgroup/blob/d597b0dff9c82f08860fb267986e432381fb272a/custom_components/cfgroup_heatpump/api.py#L146-L148) applies to `State_mode`. The two similarly named state fields can differ across controllers. Use the reversing valve, fan, and compressor readings as additional observations while validating defrost on other controllers.

## Connection recovery

When WarmLink rejects an existing cloud session, the integration signs in again and retries the read once. If polling keeps failing for three minutes, Home Assistant reloads the WarmLink config entry once during that outage. Home Assistant handles setup retries while the cloud remains unreachable. A device reported as offline by a responding cloud service is a valid status, as are readings that repeat the previous values.
