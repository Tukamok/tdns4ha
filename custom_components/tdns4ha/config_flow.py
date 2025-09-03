import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_API_KEY, CONF_NAME
import homeassistant.helpers.config_validation as cv

class Tdns4haConfigFlow(config_entries.ConfigFlow, domain="tdns4ha"):
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_NAME): str,
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=5380): int,
                vol.Required(CONF_API_KEY): str,
                vol.Required("protocol", default="http"): vol.In(["http", "https"]),
                vol.Required("validate_cert", default=True): bool,
            }),
            errors=errors,
        )
