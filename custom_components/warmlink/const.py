DOMAIN = "warmlink"

DEFAULT_BASE = "https://cloud.linked-go.com:449/crmservice/api/app"
DEFAULT_LANG = "en"
DEFAULT_LOGIN_SOURCE = "ANDROID"
DEFAULT_AREA_CODE = "en"
DEFAULT_APP_ID = "16"
DEFAULT_TYPE = "2"

CONF_BASE = "base"
CONF_LANG = "lang"
CONF_LOGIN_SOURCE = "login_source"
CONF_AREA_CODE = "area_code"
CONF_APP_ID = "app_id"
CONF_TYPE = "type"
CONF_UPDATE_INTERVAL = "update_interval"

API_TIMEOUT = 15
DEFAULT_UPDATE_INTERVAL = 30
WATCHDOG_RELOAD_AFTER = 180

MODE_STATE_CODE = "ModeState"
CF_GROUP_STATE_CODE = "State_mode"

RELAY_OUTPUTS = {
    "O01": ("compressor_running", "Compressor"),
    "O03": ("fan_1_output", "Fan 1 or high speed output"),
    "O04": ("fan_2_output", "Fan 2 or low speed output"),
    "O05": ("main_circulation_pump", "Heat pump main circulation pump"),
    "O06": ("dhw_pump", "Hot water pump"),
    "O07": ("reversing_valve", "Four-way reversing valve"),
    "O08": ("electric_heater_stage_1", "Electric heater stage 1"),
    "O09": ("electric_heater_stage_2", "Electric heater stage 2"),
    "O10": ("dhw_valve", "Hot water three-way valve"),
    "O11": ("alarm_output", "Alarm output"),
    "O12": ("crankcase_heater", "Crankcase heater"),
    "O13": ("bottom_plate_heater", "Bottom plate heater"),
    "O21": ("heating_circulation_pump", "Heat pump heating circulation pump"),
    "O22": ("hydraulic_heating_heater", "Hydraulic module heating heater"),
    "O23": ("hydraulic_dhw_heater", "Hydraulic module hot water heater"),
    "O25": ("dhw_electric_heater", "Hot water electric heater"),
    "O26": ("cooling_valve", "Cooling three-way valve"),
    "O27": ("passive_boiler_output", "Passive boiler signal"),
    "O28": ("refill_valve", "Hydraulic module refill valve"),
    "O_Zone1": ("zone_1_pump", "Controller zone 1 pump"),
    "O_Zone2": ("zone_2_pump", "Controller zone 2 pump"),
}

DEFAULT_CODES = [
    "Power",
    "Mode",
    "Manual-mute",
    "InputCurrent1",
    "R02",
    "T01",
    "T02",
    "T03",
    "T04",
    "T05",
    "T08",
    "T39",
    "compensate_slope",
    "compensate_offset",
    MODE_STATE_CODE,
    CF_GROUP_STATE_CODE,
    "R01",
    "R03",
    "T06",
    "T07",
    "T09",
    "T10",
    "T11",
    "T12",
    "T14",
    "T15",
    "T27",
    "T28",
    "T29",
    "T30",
    "T31",
    "T32",
    "T33",
    "T34",
    "T35",
    "T36",
    "T37",
    "T38",
    "T55",
    "T65",
    "O15",
    "O17",
    *RELAY_OUTPUTS,
    "Fault1",
    "Fault5",
    "Fault6",
    "Manual_Electric",
    "PHEHeaterState",
    "hanControl",
    "O01~014",
    "O01~023",
    "MainBoard Version",
    "code_version",
]
