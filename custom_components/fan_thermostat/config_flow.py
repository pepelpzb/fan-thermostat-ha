import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    DOMAIN,
    CONF_NAME,
    CONF_FAN,
    CONF_TEMP_SENSOR,
    CONF_HUMIDITY_SENSOR,
    CONF_AQI_SENSOR,
    DEFAULT_NAME,
)


class FanThermostatConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Flujo de configuración inicial en interfaz gráfica."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(
                title=user_input[CONF_NAME],
                data=user_input,
            )

        data_schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_FAN): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="fan")
                ),
                vol.Required(CONF_TEMP_SENSOR): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="temperature")
                ),
                vol.Required(CONF_HUMIDITY_SENSOR): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="humidity")
                ),
                vol.Required(CONF_AQI_SENSOR): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="pm25")
                ),
            }
        )

        return self.async_show_form(step_id="user", data_schema=data_schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return FanThermostatOptionsFlow(config_entry)


class FanThermostatOptionsFlow(config_entries.OptionsFlow):
    """Flujo de opciones para editar entidades sin recrear la integración."""

    def __init__(self, config_entry: config_entries.ConfigEntry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = {**self.config_entry.data, **self.config_entry.options}

        options_schema = vol.Schema(
            {
                vol.Required(CONF_FAN, default=current.get(CONF_FAN)): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="fan")
                ),
                vol.Required(
                    CONF_TEMP_SENSOR, default=current.get(CONF_TEMP_SENSOR)
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="temperature")
                ),
                vol.Required(
                    CONF_HUMIDITY_SENSOR, default=current.get(CONF_HUMIDITY_SENSOR)
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="humidity")
                ),
                vol.Required(
                    CONF_AQI_SENSOR, default=current.get(CONF_AQI_SENSOR)
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="pm25")
                ),
            }
        )

        return self.async_show_form(step_id="init", data_schema=options_schema)
