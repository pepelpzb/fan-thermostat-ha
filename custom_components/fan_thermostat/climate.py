import math
import logging
from datetime import datetime, timedelta, timezone

from homeassistant.components.climate import (
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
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
    CONF_MIN_TEMP,
    CONF_MAX_TEMP,
    DEFAULT_MIN_TEMP,
    DEFAULT_MAX_TEMP,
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

        self._min_temp = float(conf.get(CONF_MIN_TEMP, DEFAULT_MIN_TEMP))
        self._max_temp = float(conf.get(CONF_MAX_TEMP, DEFAULT_MAX_TEMP))

        self._hvac_mode = HVACMode.OFF
        self._hvac_action = HVACAction.OFF
        self._preset_mode = PRESET_NONE

        self._target_temp_low = max(self._min_temp, min(21.0, self._max_temp))
        self._target_temp_high = max(self._min_temp, min(25.0, self._max_temp))

        self._current_feels_like = None
        self._is_running = False
        self._current_speed = 0
        self._current_direction = "off"
        self._active_direction = None
        self._last_temp = None
        self._last_hum = None
        self._last_pm25 = None

    @property
    def temperature_unit(self):
        return UnitOfTemperature.CELSIUS

    @property
    def min_temp(self) -> float:
        return self._min_temp

    @property
    def max_temp(self) -> float:
        return self._max_temp

    @property
    def hvac_modes(self):
        return [HVACMode.OFF, HVACMode.AUTO]

    @property
    def hvac_mode(self):
        return self._hvac_mode

    @property
    def hvac_action(self):
        return self._hvac_action

    @property
    def preset_modes(self):
        return [PRESET_NONE, PRESET_SLEEP]

    @property
    def preset_mode(self):
        return self._preset_mode

    @property
    def supported_features(self):
        return (
            ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
            | ClimateEntityFeature.PRESET_MODE
            | ClimateEntityFeature.TURN_OFF
            | ClimateEntityFeature.TURN_ON
        )

    @property
    def current_temperature(self):
        return self._current_feels_like

    @property
    def current_humidity(self):
        return self._last_hum

    @property
    def target_temperature_low(self):
        return self._target_temp_low

    @property
    def target_temperature_high(self):
        return self._target_temp_high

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
            "feels_like_temperature": self._current_feels_like,
            "outdoor_pm25": self._last_pm25,
            "hysteresis": entry_data.get("hysteresis", 0.3),
            "timer_ends_at": timer_end.isoformat() if timer_end else None,
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()

        if (last_state := await self.async_get_last_state()) is not None:
            if last_state.state in (HVACMode.OFF, HVACMode.AUTO):
                self._hvac_mode = HVACMode(last_state.state)
            elif last_state.state in (HVACMode.COOL, HVACMode.HEAT):
                self._hvac_mode = HVACMode.AUTO

            if (low := last_state.attributes.get(ATTR_TARGET_TEMP_LOW)) is not None:
                self._target_temp_low = max(self._min_temp, min(float(low), self._max_temp))
            if (high := last_state.attributes.get(ATTR_TARGET_TEMP_HIGH)) is not None:
                self._target_temp_high = max(self._min_temp, min(float(high), self._max_temp))
            if self._target_temp_low > self._target_temp_high:
                self._target_temp_low = self._target_temp_high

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
            entry_data["timer_option"] = "off"
            await self.async_set_hvac_mode(HVACMode.OFF)

    def _calculate_feels_like(self):
        """Calcula sensación térmica con el algoritmo completo de la NOAA + ajuste suave PM2.5."""
        temp_state = self.hass.states.get(self._temp_id)
        hum_state = self.hass.states.get(self._hum_id)
        pm25_state = self.hass.states.get(self._aqi_id)
        entry_data = self.hass.data[DOMAIN][self._entry.entry_id]

        try:
            t_c = float(temp_state.state)
            rh = max(0.0, min(100.0, float(hum_state.state)))
            self._last_temp = round(t_c, 1)
            self._last_hum = round(rh, 1)
        except (ValueError, TypeError, AttributeError):
            return

        # 1. Conversión a Fahrenheit y fórmula rápida de Steadman (NOAA Paso 1)
        t_f = (t_c * 9.0 / 5.0) + 32.0
        hi_f = 0.5 * (t_f + 61.0 + ((t_f - 68.0) * 1.2) + (rh * 0.094))

        # 2. Si el promedio >= 80 °F (26.7 °C), aplicar regresión de Rothfusz + ajustes (NOAA Paso 2)
        if (hi_f + t_f) / 2.0 >= 80.0:
            hi_f = (
                -42.379
                + (2.04901523 * t_f)
                + (10.14333127 * rh)
                - (0.22475541 * t_f * rh)
                - (0.00683783 * t_f * t_f)
                - (0.05481717 * rh * rh)
                + (0.00122874 * t_f * t_f * rh)
                + (0.00085282 * t_f * rh * rh)
                - (0.00000199 * t_f * t_f * rh * rh)
            )

            # Ajuste NOAA por aire muy seco y calor intenso
            if rh < 13.0 and 80.0 <= t_f <= 112.0:
                hi_f -= ((13.0 - rh) / 4.0) * math.sqrt((17.0 - abs(t_f - 95.0)) / 17.0)
            # Ajuste NOAA por humedad extrema
            elif rh > 85.0 and 80.0 <= t_f <= 87.0:
                hi_f += ((rh - 85.0) / 10.0) * ((87.0 - t_f) / 5.0)

        feels_like = (hi_f - 32.0) * 5.0 / 9.0

        # 3. Impacto suave por calidad del aire exterior (PM2.5 > 15 µg/m³)
        try:
            pm25 = float(pm25_state.state)
            self._last_pm25 = pm25
            if pm25 > 15.0:
                feels_like += (pm25 - 15.0) * 0.04
        except (ValueError, TypeError, AttributeError):
            self._last_pm25 = None

        self._current_feels_like = round(feels_like, 1)

        entry_data["feels_like"] = self._current_feels_like
        entry_data["indoor_temp"] = self._last_temp
        entry_data["indoor_hum"] = self._last_hum
        async_dispatcher_send(self.hass, f"{SIGNAL_UPDATE}_sensor_{self._entry.entry_id}")

    async def async_set_hvac_mode(self, hvac_mode: HVACMode):
        self._hvac_mode = hvac_mode
        self._is_running = False
        self._active_direction = None
        await self._async_control_fan()
        self.async_write_ha_state()

    async def async_set_preset_mode(self, preset_mode: str):
        self._preset_mode = preset_mode
        await self._async_control_fan()
        self.async_write_ha_state()

    async def async_set_temperature(self, **kwargs):
        low = kwargs.get(ATTR_TARGET_TEMP_LOW)
        high = kwargs.get(ATTR_TARGET_TEMP_HIGH)

        if low is not None:
            self._target_temp_low = max(self._min_temp, min(float(low), self._max_temp))
        if high is not None:
            self._target_temp_high = max(self._min_temp, min(float(high), self._max_temp))

        if self._target_temp_low > self._target_temp_high:
            if low is not None:
                self._target_temp_high = self._target_temp_low
            else:
                self._target_temp_low = self._target_temp_high

        await self._async_control_fan()
        self.async_write_ha_state()

    async def _async_stop_fan(self, action: HVACAction):
        self._is_running = False
        self._active_direction = None
        self._current_speed = 0
        self._current_direction = "off"
        self._hvac_action = action
        await self.hass.services.async_call(
            "fan", "turn_off", {"entity_id": self._fan_id}
        )

    async def _async_control_fan(self):
        entry_data = self.hass.data[DOMAIN][self._entry.entry_id]
        hysteresis = entry_data.get("hysteresis", 0.3)

        if self._hvac_mode == HVACMode.OFF or self._current_feels_like is None:
            await self._async_stop_fan(HVACAction.OFF)
            return

        over_high = round(self._current_feels_like - self._target_temp_high, 2)
        under_low = round(self._target_temp_low - self._current_feels_like, 2)

        if not self._is_running:
            if over_high >= hysteresis:
                direction = "forward"
                active_action = HVACAction.COOLING
                diff = over_high
            elif under_low >= hysteresis:
                direction = "reverse"
                active_action = HVACAction.HEATING
                diff = under_low
            else:
                await self._async_stop_fan(HVACAction.IDLE)
                return

            self._is_running = True
            self._active_direction = direction
        else:
            if self._active_direction == "forward":
                if over_high <= 0:
                    await self._async_stop_fan(HVACAction.IDLE)
                    return
                direction = "forward"
                active_action = HVACAction.COOLING
                diff = over_high
            else:
                if under_low <= 0:
                    await self._async_stop_fan(HVACAction.IDLE)
                    return
                direction = "reverse"
                active_action = HVACAction.HEATING
                diff = under_low

        if direction == "reverse":
            speed = min(2, max(1, math.ceil(diff / 0.5)))
        else:
            speed = max(1, min(6, math.ceil(diff / 0.5)))

        if self._preset_mode == PRESET_SLEEP:
            max_night = entry_data.get("night_max_speed", 2)
            speed = min(speed, max_night)

        if self._current_direction not in ("off", direction):
            await self.hass.services.async_call(
                "fan", "turn_off", {"entity_id": self._fan_id}
            )

        self._current_speed = speed
        self._current_direction = direction
        self._hvac_action = active_action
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
