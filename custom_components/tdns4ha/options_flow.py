import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_API_KEY, CONF_NAME
import homeassistant.helpers.config_validation as cv

class Tdns4haOptionsFlowHandler(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        data = self.config_entry.data
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(CONF_NAME, default=data.get(CONF_NAME, "")): str,
                vol.Required(CONF_HOST, default=data.get(CONF_HOST, "")): str,
                vol.Required(CONF_PORT, default=data.get(CONF_PORT, 5380)): int,
                vol.Required(CONF_API_KEY, default=data.get(CONF_API_KEY, "")): str,
                vol.Required("protocol", default=data.get("protocol", "http")): vol.In(["http", "https"]),
                vol.Required("validate_cert", default=data.get("validate_cert", True)): bool,
            }),
            errors=errors,
        )

async def async_get_options_flow(config_entry):
    return Tdns4haOptionsFlowHandler(config_entry)
