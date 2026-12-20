import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    DOMAIN,
    CONF_FAN,
    CONF_TEMP_SENSOR,
    CONF_HUMIDITY_SENSOR,
    CONF_AQI_SENSOR,
    CONF_NAME,
    CONF_MIN_TEMP,
    CONF_MAX_TEMP,
    DEFAULT_NAME,
    DEFAULT_MIN_TEMP,
    DEFAULT_MAX_TEMP,
)


def _build_schema(defaults: dict, include_name: bool = True) -> vol.Schema:
    """Construye el formulario reutilizable para configuración inicial y opciones."""
    fields = {}
    if include_name:
        fields[
            vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME))
        ] = str

    fields.update(
        {
            vol.Required(
                CONF_FAN, default=defaults.get(CONF_FAN)
            ): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="fan")
            ),
            vol.Required(
                CONF_TEMP_SENSOR, default=defaults.get(CONF_TEMP_SENSOR)
            ): selector.EntitySelector(
                selector.EntitySelectorConfig(
                    domain="sensor",
                    device_class=SensorDeviceClass.TEMPERATURE,
                )
            ),
            vol.Required(
                CONF_HUMIDITY_SENSOR, default=defaults.get(CONF_HUMIDITY_SENSOR)
            ): selector.EntitySelector(
                selector.EntitySelectorConfig(
                    domain="sensor",
                    device_class=SensorDeviceClass.HUMIDITY,
                )
            ),
            vol.Required(
                CONF_AQI_SENSOR, default=defaults.get(CONF_AQI_SENSOR)
            ): selector.EntitySelector(
                selector.EntitySelectorConfig(
                    domain="sensor",
                    device_class=[
                        SensorDeviceClass.PM25,
                        SensorDeviceClass.AQI,
                    ],
                )
            ),
            vol.Required(
                CONF_MIN_TEMP, default=defaults.get(CONF_MIN_TEMP, DEFAULT_MIN_TEMP)
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(min=5.0, max=25.0, step=0.5, unit_of_measurement="°C", mode=selector.NumberSelectorMode.BOX)
            ),
            vol.Required(
                CONF_MAX_TEMP, default=defaults.get(CONF_MAX_TEMP, DEFAULT_MAX_TEMP)
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(min=20.0, max=45.0, step=0.5, unit_of_measurement="°C", mode=selector.NumberSelectorMode.BOX)
            ),
        }
    )
    return vol.Schema(fields)


class FanThermostatConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_FAN])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=_build_schema({}, include_name=True),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return FanThermostatOptionsFlow(config_entry)


class FanThermostatOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            if user_input[CONF_MIN_TEMP] >= user_input[CONF_MAX_TEMP]:
                errors["base"] = "min_max_error"
            else:
                return self.async_create_entry(title="", data=user_input)

        # Combina los datos iniciales con las opciones modificadas previamente
        current_config = {**self._config_entry.data, **self._config_entry.options}

        return self.async_show_form(
            step_id="init",
            data_schema=_build_schema(current_config, include_name=False),
            errors=errors,
        )
