import logging
import aiohttp
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_API_KEY, CONF_NAME
from homeassistant.helpers.device_registry import DeviceInfo
import asyncio
import json

_LOGGER = logging.getLogger(__name__)

FLUSH_CACHE_SERVICE = "flush_cache"
FLUSH_CACHE_ALL_SERVICE = "flush_cache_all"

async def async_setup_entry(hass, entry, async_add_entities):
    _LOGGER.info(f"Setting up tdns4ha sensors for {entry.data.get(CONF_NAME, 'unknown')}")
    sensors = [TechnitiumZoneCountSensor(entry)]
    # Fetch dashboard data to determine dataset labels
    url = f"{entry.data['protocol']}://{entry.data[CONF_HOST]}:{entry.data[CONF_PORT]}/api/dashboard/stats/get?token={entry.data[CONF_API_KEY]}"
    headers = {"Content-Type": "application/json"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, ssl=entry.data.get("validate_cert", True)) as resp:
                if resp.status == 200:
                    stats = await resp.json()
                    response = stats.get("response", stats)
                    main_chart = response.get("mainChartData", {})
                    datasets = main_chart.get("datasets", [])
                    for ds in datasets:
                        label = ds.get("label")
                        if label:
                            sensors.append(TechnitiumDashboardDatasetSensor(entry, label))
    except Exception as e:
        _LOGGER.error(f"Error setting up dashboard dataset sensors: {e}")
    if not sensors:
        _LOGGER.error("No sensors were created for tdns4ha entry!")
    async_add_entities(sensors)

class TechnitiumZoneCountSensor(SensorEntity):
    def __init__(self, entry):
        self._entry = entry
        self._attr_name = f"{entry.data[CONF_NAME]} Zone Count"
        self._attr_unique_id = f"{entry.data[CONF_NAME]}_zone_count"
        self._state = None
        self._attr_extra_state_attributes = {}
        self._attr_should_poll = True

    @property
    def device_info(self):
        return DeviceInfo(
            identifiers={("tdns4ha", self._entry.data[CONF_HOST])},
            name=self._entry.data[CONF_NAME],
            manufacturer="Technitium",
            model="Technitium DNS Server",
        )

    @property
    def state(self):
        return self._state

    async def async_update(self):
        _LOGGER.debug(f"Updating zone count for {self._entry.data[CONF_NAME]} ({self._entry.data[CONF_HOST]})")
        url = f"{self._entry.data['protocol']}://{self._entry.data[CONF_HOST]}:{self._entry.data[CONF_PORT]}/api/dashboard/stats/get?token={self._entry.data[CONF_API_KEY]}"
        headers = {"Content-Type": "application/json"}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, ssl=self._entry.data.get("validate_cert", True)) as resp:
                    _LOGGER.debug(f"Zone count API response status for {self._entry.data[CONF_NAME]}: {resp.status}")
                    if resp.status == 200:
                        stats = await resp.json()
                        _LOGGER.debug(f"Zone count API response JSON for {self._entry.data[CONF_NAME]}: {json.dumps(stats)}")
                        response = stats.get("response", stats)
                        zones = response.get("stats", {}).get("zones")
                        self._state = zones
                        self._attr_extra_state_attributes = {"zones": zones}
                    else:
                        _LOGGER.error(f"Zone count API returned status {resp.status} for {self._entry.data[CONF_NAME]} ({self._entry.data[CONF_HOST]})")
                        self._state = None
                        self._attr_extra_state_attributes = {}
        except Exception as e:
            _LOGGER.error(f"Error updating zone count for {self._entry.data[CONF_NAME]} ({self._entry.data[CONF_HOST]}): {e}")
            self._state = None
            self._attr_extra_state_attributes = {}

class TechnitiumDashboardDatasetSensor(SensorEntity):
    def __init__(self, entry, label):
        self._entry = entry
        self._label = label
        self._attr_name = f"{entry.data[CONF_NAME]} {label}"
        self._attr_unique_id = f"{entry.data[CONF_NAME]}_{label.lower().replace(' ', '_')}"
        self._state = None
        self._attr_extra_state_attributes = {}
        self._attr_should_poll = True

    @property
    def device_info(self):
        return DeviceInfo(
            identifiers={("tdns4ha", self._entry.data[CONF_HOST])},
            name=self._entry.data[CONF_NAME],
            manufacturer="Technitium",
            model="Technitium DNS Server",
        )

    @property
    def state(self):
        return self._state

    async def async_update(self):
        _LOGGER.debug(f"Updating dashboard dataset '{self._label}' for {self._entry.data[CONF_NAME]} ({self._entry.data[CONF_HOST]})")
        url = f"{self._entry.data['protocol']}://{self._entry.data[CONF_HOST]}:{self._entry.data[CONF_PORT]}/api/dashboard/stats/get?token={self._entry.data[CONF_API_KEY]}"
        headers = {"Content-Type": "application/json"}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, ssl=self._entry.data.get("validate_cert", True)) as resp:
                    _LOGGER.debug(f"Dashboard dataset API response status for {self._entry.data[CONF_NAME]}: {resp.status}")
                    if resp.status == 200:
                        stats = await resp.json()
                        _LOGGER.debug(f"Dashboard dataset API response JSON for {self._entry.data[CONF_NAME]}: {json.dumps(stats)}")
                        response = stats.get("response", stats)
                        main_chart = response.get("mainChartData", {})
                        datasets = main_chart.get("datasets", [])
                        for ds in datasets:
                            if ds.get("label") == self._label:
                                data = ds.get("data", [])
                                if data:
                                    self._state = data[-1]
                                    self._attr_extra_state_attributes = {"label": self._label, "last_value": data[-1]}
                                else:
                                    self._state = None
                                    self._attr_extra_state_attributes = {"label": self._label}
                                break
                        else:
                            self._state = None
                            self._attr_extra_state_attributes = {"label": self._label}
                    else:
                        _LOGGER.error(f"Dashboard stats API returned status {resp.status} for {self._entry.data[CONF_NAME]} ({self._entry.data[CONF_HOST]})")
                        self._state = None
                        self._attr_extra_state_attributes = {"label": self._label}
        except Exception as e:
            _LOGGER.error(f"Error updating dashboard dataset '{self._label}' for {self._entry.data[CONF_NAME]} ({self._entry.data[CONF_HOST]}): {e}")
            self._state = None
            self._attr_extra_state_attributes = {"label": self._label}

async def flush_cache(config):
    url = f"{config['protocol']}://{config[CONF_HOST]}:{config[CONF_PORT]}/api/dns/flushcache?token={config[CONF_API_KEY]}"
    headers = {"Content-Type": "application/json"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, ssl=config.get("validate_cert", True)) as resp:
                if resp.status == 200:
                    _LOGGER.info(f"Cache flush successful for {config[CONF_NAME]}")
                else:
                    _LOGGER.error(f"Cache flush failed for {config[CONF_NAME]}: {resp.status} {await resp.text()}")
    except Exception as e:
        _LOGGER.error(f"Error flushing cache for {config[CONF_NAME]}: {e}")
