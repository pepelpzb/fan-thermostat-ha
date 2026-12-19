from homeassistant.components.number import NumberMode, RestoreNumber
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, CONF_NAME, SIGNAL_UPDATE


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities(
        [
            NightMaxSpeedNumber(hass, entry),
            HysteresisNumber(hass, entry),
        ]
    )


class NightMaxSpeedNumber(RestoreNumber):
    _attr_has_entity_name = True
    _attr_translation_key = "night_max_speed"
    _attr_native_min_value = 1
    _attr_native_max_value = 6
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_night_max_speed"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data[CONF_NAME],
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if (last_data := await self.async_get_last_number_data()) is not None:
            if last_data.native_value is not None:
                self.hass.data[DOMAIN][self._entry.entry_id]["night_max_speed"] = int(
                    last_data.native_value
                )

    @property
    def native_value(self):
        return self.hass.data[DOMAIN][self._entry.entry_id].get("night_max_speed", 2)

    async def async_set_native_value(self, value: float) -> None:
        self.hass.data[DOMAIN][self._entry.entry_id]["night_max_speed"] = int(value)
        self.async_write_ha_state()
        async_dispatcher_send(self.hass, f"{SIGNAL_UPDATE}_{self._entry.entry_id}")


class HysteresisNumber(RestoreNumber):
    _attr_has_entity_name = True
    _attr_translation_key = "hysteresis"
    _attr_native_min_value = 0.1
    _attr_native_max_value = 2.0
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.BOX

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_hysteresis"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data[CONF_NAME],
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if (last_data := await self.async_get_last_number_data()) is not None:
            if last_data.native_value is not None:
                self.hass.data[DOMAIN][self._entry.entry_id]["hysteresis"] = round(
                    float(last_data.native_value), 1
                )

    @property
    def native_value(self):
        return self.hass.data[DOMAIN][self._entry.entry_id].get("hysteresis", 0.3)

    async def async_set_native_value(self, value: float) -> None:
        self.hass.data[DOMAIN][self._entry.entry_id]["hysteresis"] = round(float(value), 1)
        self.async_write_ha_state()
        async_dispatcher_send(self.hass, f"{SIGNAL_UPDATE}_{self._entry.entry_id}")
