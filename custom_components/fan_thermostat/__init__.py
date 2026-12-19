from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN

PLATFORMS: list[Platform] = [
    Platform.CLIMATE,
    Platform.SENSOR,
    Platform.NUMBER,
    Platform.SELECT,
]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})

    # Combinar configuración inicial con posibles cambios hechos desde "Configurar"
    merged_config = {**entry.data, **entry.options}

    hass.data[DOMAIN][entry.entry_id] = {
        "config": merged_config,
        "feels_like": None,
        "night_max_speed": 2,
        "hysteresis": 0.3,
        "timer_option": "off",
        "timer_end": None,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Recargar automáticamente la integración si el usuario cambia las opciones
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True

async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
