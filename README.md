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
| Coil, suction, antifreeze, buffer, hot water and room temperatures | `T03`, `T05`–`T09` |
| Vapor injection, discharge and inverter temperatures | `T10`–`T12`, `T33`, `T38` |
| Hot water, heating and cooling setpoints | `R01`–`R03` |
| Fan speeds and target | `T27`–`T29` |
| Compressor frequency and maximum driver frequency | `T31`, `T32` |
| AC input voltage and current, compressor phase current and DC bus voltage | `T34`–`T37` |
| Power state | `Power` |
| Defrost on CF Group-compatible controllers | `State_mode` value `17` |

The raw diagnostics include `ModeState`, `State_mode`, heater-related settings, controller flags, fault words, relay outputs, pressure and firmware version. Enable individual diagnostic entities in Home Assistant if you want to graph them. **Download diagnostics** on the integration entry exports the most recent protocol readings for checking model compatibility, with account credentials and device identifiers omitted.

The telemetry list was cross-checked against the WarmLink Android 3.5.1 package and the [WarmLink field descriptions](https://github.com/srbjessen/ha-warmlink/blob/main/custom_components/warmlink/translations/sensor_en.json). The [CF Group defrost mapping](https://github.com/Afraskai/cfgroup/blob/d597b0dff9c82f08860fb267986e432381fb272a/custom_components/cfgroup_heatpump/api.py#L146-L148) applies to `State_mode`. The two similarly named state fields can differ across controllers. The electric heater icon on the classic WarmLink screen is still being mapped to the cloud readings for that controller.

## Account requirement (important)

The Warmlink cloud supports a single active login per account. To avoid getting logged out
on the phone when HA logs in:

1) Use the main account (where the heat pump was originally added) for Home Assistant.
2) Use a different email for the mobile app.
3) From the main account, share the "home" with the mobile account and accept the invitation.
