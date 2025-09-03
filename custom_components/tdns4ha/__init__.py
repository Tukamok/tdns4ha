from homeassistant.helpers import device_registry as dr

DOMAIN = "tdns4ha"

async def async_setup(hass, config):
    return True

async def async_setup_entry(hass, entry):
    # Register device
    device_registry = dr.async_get(hass)
    device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.data["host"])},
        manufacturer="Technitium",
        name=entry.data["name"],
        model="Technitium DNS Server",
        sw_version="API"
    )
    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    return True

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_forward_entry_unload(entry, "sensor")
