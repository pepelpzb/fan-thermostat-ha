from datetime import datetime, timedelta, timezone
from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN, CONF_NAME, TIMER_OPTIONS, TIMER_MAP, SIGNAL_UPDATE


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([FanTimerSelect(hass, entry)])


class FanTimerSelect(SelectEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "timer"
    _attr_options = TIMER_OPTIONS

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_timer"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data[CONF_NAME],
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if (last_state := await self.async_get_last_state()) is not None:
            if last_state.state in TIMER_OPTIONS and last_state.state != "off":
                entry_data = self.hass.data[DOMAIN][self._entry.entry_id]
                entry_data["timer_option"] = last_state.state
                hours = TIMER_MAP.get(last_state.state, 0)
                if hours > 0:
                    entry_data["timer_end"] = datetime.now(timezone.utc) + timedelta(hours=hours)

    @property
    def current_option(self) -> str:
        return self.hass.data[DOMAIN][self._entry.entry_id].get("timer_option", "off")

    async def async_select_option(self, option: str) -> None:
        entry_data = self.hass.data[DOMAIN][self._entry.entry_id]
        entry_data["timer_option"] = option
        hours = TIMER_MAP.get(option, 0)

        if hours > 0:
            entry_data["timer_end"] = datetime.now(timezone.utc) + timedelta(hours=hours)
        else:
            entry_data["timer_end"] = None

        self.async_write_ha_state()
        async_dispatcher_send(self.hass, f"{SIGNAL_UPDATE}_{self._entry.entry_id}")
