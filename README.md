# HomeAssistant Warmlink Integration 
Warmlink is a custom Home Assistant integration for Warmlink/LinkedGo heat pumps. It logs in to the cloud, reads status and temperatures (Outlet is current temp), lets you set target temperature, and turn heating on/off. Use the main cloud account in HA; the mobile app should use a separate email with a shared Home to avoid single-login kicks. OK!!


# Warmlink CLI

Minimal CLI for diagnostics of Warmlink/LinkedGo cloud endpoints.

## Home Assistant (custom component)

This repo includes a simple HA custom component in `custom_components/warmlink`.

Install:

1) Copy `custom_components/warmlink` into your HA config `custom_components/`.
2) Restart Home Assistant.
3) Add integration: Settings -> Devices & Services -> Add Integration -> Warmlink.

Notes:

- Use the main account where the heat pump was originally added.
- The mobile app should use a different email and a shared "home" invitation to avoid single-login kicks.
- Climate entity uses Outlet temperature (`T02`) as current temperature and `R02` as target.
- Power ON/OFF and temperature set are supported from the climate entity.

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

## Account requirement (important)

The Warmlink cloud supports a single active login per account. To avoid getting logged out
on the phone when HA logs in:

1) Use the main account (where the heat pump was originally added) for Home Assistant.
2) Use a different email for the mobile app.
3) From the main account, share the "home" with the mobile account and accept the invitation.
