import math
import logging
from datetime import datetime, timedelta, timezone

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    DOMAIN,
    CONF_FAN,
    CONF_TEMP_SENSOR,
    CONF_HUMIDITY_SENSOR,
    CONF_AQI_SENSOR,
    CONF_NAME,
    PRESET_NONE,
    PRESET_SLEEP,
    SIGNAL_UPDATE,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([FanThermostat(hass, entry)])


class FanThermostat(ClimateEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_name = None
    _attr_translation_key = "fan_thermostat"

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        self.hass = hass
        self._entry = entry
        conf = hass.data[DOMAIN][entry.entry_id]["config"]

        self._attr_unique_id = f"{entry.entry_id}_climate"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=conf[CONF_NAME],
            manufacturer="Custom",
            model="Termostato Ventilador 6V",
        )

        self._fan_id = conf[CONF_FAN]
        self._temp_id = conf[CONF_TEMP_SENSOR]
        self._hum_id = conf[CONF_HUMIDITY_SENSOR]
        self._aqi_id = conf[CONF_AQI_SENSOR]

        self._hvac_mode = HVACMode.OFF
        self._preset_mode = PRESET_NONE
        self._target_temp = 24.0
        self._current_feels_like = None
        self._is_running = False

        self._current_speed = 0
        self._current_direction = "off"
        self._last_temp = None
        self._last_hum = None
        self._last_pm25 = None

    @property
    def temperature_unit(self):
        return UnitOfTemperature.CELSIUS

    @property
    def hvac_modes(self):
        return [HVACMode.OFF, HVACMode.COOL, HVACMode.HEAT]

    @property
    def hvac_mode(self):
        return self._hvac_mode

    @property
    def preset_modes(self):
        return [PRESET_NONE, PRESET_SLEEP]

    @property
    def preset_mode(self):
        return self._preset_mode

    @property
    def supported_features(self):
        return (
            ClimateEntityFeature.TARGET_TEMPERATURE
            | ClimateEntityFeature.PRESET_MODE
            | ClimateEntityFeature.TURN_OFF
            | ClimateEntityFeature.TURN_ON
        )

    @property
    def current_temperature(self):
        return self._current_feels_like

    @property
    def target_temperature(self):
        return self._target_temp

    @property
    def target_temperature_step(self):
        return 0.5

    @property
    def extra_state_attributes(self):
        entry_data = self.hass.data[DOMAIN][self._entry.entry_id]
        timer_end = entry_data.get("timer_end")
        return {
            "fan_speed_step": self._current_speed,
            "fan_direction": self._current_direction,
            "indoor_temperature": self._last_temp,
            "indoor_humidity": self._last_hum,
            "outdoor_pm25": self._last_pm25,
            "hysteresis": entry_data.get("hysteresis", 0.3),
            "timer_ends_at": timer_end.isoformat() if timer_end else None,
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()

        # Restaurar estado previo tras reinicio de Home Assistant
        if (last_state := await self.async_get_last_state()) is not None:
            if last_state.state in (HVACMode.OFF, HVACMode.COOL, HVACMode.HEAT):
                self._hvac_mode = HVACMode(last_state.state)
            if (target := last_state.attributes.get(ATTR_TEMPERATURE)) is not None:
                self._target_temp = float(target)
            if (preset := last_state.attributes.get("preset_mode")) in (PRESET_NONE, PRESET_SLEEP):
                self._preset_mode = preset

        self.async_on_remove(
            async_track_state_change_event(
                self.hass,
                [self._temp_id, self._hum_id, self._aqi_id],
                self._async_sensor_changed,
            )
        )
        self.async_on_remove(
            async_track_time_interval(
                self.hass, self._async_check_timer, timedelta(minutes=1)
            )
        )
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{SIGNAL_UPDATE}_{self._entry.entry_id}",
                self._async_settings_updated,
            )
        )
        self._calculate_feels_like()
        await self._async_control_fan()

    @callback
    def _async_settings_updated(self):
        self.async_write_ha_state()
        self.hass.async_create_task(self._async_control_fan())

    @callback
    def _async_sensor_changed(self, event):
        self._calculate_feels_like()
        self.async_write_ha_state()
        self.hass.async_create_task(self._async_control_fan())

    async def _async_check_timer(self, now):
        entry_data = self.hass.data[DOMAIN][self._entry.entry_id]
        timer_end = entry_data.get("timer_end")
        if timer_end and datetime.now(timezone.utc) >= timer_end:
            entry_data["timer_end"] = None
            entry_data["timer_option"] = "Off"
            await self.async_set_hvac_mode(HVACMode.OFF)

    def _calculate_feels_like(self):
        """Calcula sensación térmica combinando temperatura, humedad y PM2.5 (µg/m³)."""
        temp_state = self.hass.states.get(self._temp_id)
        hum_state = self.hass.states.get(self._hum_id)
        pm25_state = self.hass.states.get(self._aqi_id)

        try:
            t = float(temp_state.state)
            h = float(hum_state.state)
            self._last_temp = t
            self._last_hum = h
        except (ValueError, TypeError, AttributeError):
            return

        dew_point = t - ((100 - h) / 5.0)
        feels_like = t + 0.5555 * (
            6.11 * math.exp(5417.7530 * ((1 / 273.16) - (1 / (273.15 + dew_point)))) - 10
        )

        try:
            pm25 = float(pm25_state.state)
            self._last_pm25 = pm25
            if pm25 > 15.0:
                feels_like += (pm25 - 15.0) * 0.04
        except (ValueError, TypeError, AttributeError):
            self._last_pm25 = None

        self._current_feels_like = round(feels_like, 1)
        self.hass.data[DOMAIN][self._entry.entry_id]["feels_like"] = self._current_feels_like
        async_dispatcher_send(self.hass, f"{SIGNAL_UPDATE}_sensor_{self._entry.entry_id}")

    async def async_set_hvac_mode(self, hvac_mode: HVACMode):
        self._hvac_mode = hvac_mode
        self._is_running = False
        await self._async_control_fan()
        self.async_write_ha_state()

    async def async_set_preset_mode(self, preset_mode: str):
        self._preset_mode = preset_mode
        await self._async_control_fan()
        self.async_write_ha_state()

    async def async_set_temperature(self, **kwargs):
        if (temp := kwargs.get(ATTR_TEMPERATURE)) is not None:
            self._target_temp = temp
            await self._async_control_fan()
            self.async_write_ha_state()

    async def _async_control_fan(self):
        entry_data = self.hass.data[DOMAIN][self._entry.entry_id]
        hysteresis = entry_data.get("hysteresis", 0.3)

        if self._hvac_mode == HVACMode.OFF or self._current_feels_like is None:
            self._is_running = False
            self._current_speed = 0
            self._current_direction = "off"
            await self.hass.services.async_call(
                "fan", "turn_off", {"entity_id": self._fan_id}
            )
            return

        if self._hvac_mode == HVACMode.COOL:
            diff = self._current_feels_like - self._target_temp
            direction = "forward"
        else:
            diff = self._target_temp - self._current_feels_like
            direction = "reverse"

        if not self._is_running:
            if diff < hysteresis:
                self._current_speed = 0
                self._current_direction = "off"
                await self.hass.services.async_call(
                    "fan", "turn_off", {"entity_id": self._fan_id}
                )
                return
            self._is_running = True
        else:
            if diff <= 0:
                self._is_running = False
                self._current_speed = 0
                self._current_direction = "off"
                await self.hass.services.async_call(
                    "fan", "turn_off", {"entity_id": self._fan_id}
                )
                return

        speed = max(1, min(6, math.ceil(diff / 0.5)))

        if self._preset_mode == PRESET_SLEEP:
            max_night = entry_data.get("night_max_speed", 2)
            speed = min(speed, max_night)

        self._current_speed = speed
        self._current_direction = direction
        percentage = round((speed / 6) * 100)

        await self.hass.services.async_call(
            "fan",
            "set_direction",
            {"entity_id": self._fan_id, "direction": direction},
        )
        await self.hass.services.async_call(
            "fan",
            "set_percentage",
            {"entity_id": self._fan_id, "percentage": percentage},
        )
