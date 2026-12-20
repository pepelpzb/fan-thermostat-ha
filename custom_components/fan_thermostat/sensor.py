from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, CONF_NAME, SIGNAL_UPDATE


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities(
        [
            FanThermostatSensor(
                hass=hass,
                entry=entry,
                key="feels_like",
                data_key="feels_like",
                device_class=SensorDeviceClass.TEMPERATURE,
                unit=UnitOfTemperature.CELSIUS,
                icon="mdi:thermometer-lines",
            ),
            FanThermostatSensor(
                hass=hass,
                entry=entry,
                key="indoor_temperature",
                data_key="indoor_temp",
                device_class=SensorDeviceClass.TEMPERATURE,
                unit=UnitOfTemperature.CELSIUS,
                icon="mdi:thermometer",
            ),
            FanThermostatSensor(
                hass=hass,
                entry=entry,
                key="indoor_humidity",
                data_key="indoor_hum",
                device_class=SensorDeviceClass.HUMIDITY,
                unit=PERCENTAGE,
                icon="mdi:water-percent",
            ),
        ]
    )


class FanThermostatSensor(SensorEntity):
    """Sensor vinculado al dispositivo Termostato Ventilador."""

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        key: str,
        data_key: str,
        device_class: SensorDeviceClass,
        unit: str,
        icon: str,
    ) -> None:
        self.hass = hass
        self._entry = entry
        self._data_key = data_key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon

        conf = hass.data[DOMAIN][entry.entry_id]["config"]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=conf[CONF_NAME],
        )

    @property
    def native_value(self):
        return self.hass.data[DOMAIN][self._entry.entry_id].get(self._data_key)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{SIGNAL_UPDATE}_sensor_{self._entry.entry_id}",
                self._async_update_sensor,
            )
        )

    @callback
    def _async_update_sensor(self) -> None:
        self.async_write_ha_state()
