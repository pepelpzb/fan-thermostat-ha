from homeassistant.const import Platform

DOMAIN = "fan_thermostat"
PLATFORMS = [
    Platform.CLIMATE,
    Platform.SENSOR,
    Platform.NUMBER,
    Platform.SELECT,
]

CONF_NAME = "name"
CONF_FAN = "fan_entity_id"
CONF_TEMP_SENSOR = "temp_sensor_entity_id"
CONF_HUMIDITY_SENSOR = "humidity_sensor_entity_id"
CONF_AQI_SENSOR = "aqi_sensor_entity_id"

DEFAULT_NAME = "Termostato Ventilador"

PRESET_NONE = "none"
PRESET_SLEEP = "sleep"

TIMER_OPTIONS = ["off", "1 hora", "2 horas", "4 horas"]
TIMER_MAP = {
    "off": 0,
    "1 hora": 1,
    "2 horas": 2,
    "4 horas": 4,
}

SIGNAL_UPDATE = f"{DOMAIN}_update"

