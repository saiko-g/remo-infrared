"""Tests for Remo Infrared."""

import pytest
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.exceptions import HomeAssistantError
from infrared_protocols.commands import Command
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "remo_infrared"
URL = "http://192.0.2.1/messages"
EMITTER = "infrared.bedroom_ir_emitter"


class Raw(Command):
    def __init__(self):
        super().__init__(modulation=38000, repeat_count=0)

    def get_raw_timings(self):
        return [3200, -1600, 400]


async def _add(hass):
    entry = MockConfigEntry(domain=DOMAIN, title="Bedroom", data={CONF_HOST: "192.0.2.1"})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _user(hass):
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    return await hass.config_entries.flow.async_configure(
        flow["flow_id"], {CONF_NAME: "Bedroom", CONF_HOST: " 192.0.2.1 "}
    )


@pytest.mark.parametrize("status", [200, 404])
async def test_setup_only_reads(hass, aioclient_mock, status):
    aioclient_mock.get(URL, status=status, headers={"Server": "Remo-mini/2.0.62"})
    result = await _user(hass)
    assert result["type"] == "create_entry"
    assert result["data"] == {CONF_HOST: "192.0.2.1"}
    await hass.async_block_till_done()
    assert {call[0].upper() for call in aioclient_mock.mock_calls} == {"GET"}
    assert hass.states.get(EMITTER)
    assert (await _user(hass))["reason"] == "already_configured"


@pytest.mark.parametrize("kw", [{"headers": {"Server": "nginx"}}, {"exc": TimeoutError}])
async def test_setup_refuses_others(hass, aioclient_mock, kw):
    aioclient_mock.get(URL, **kw)
    assert (await _user(hass))["errors"] == {"base": "cannot_connect"}


async def test_reconfigure(hass, aioclient_mock):
    entry = await _add(hass)
    aioclient_mock.get("http://192.0.2.2/messages", headers={"Server": "Remo/2.0.7"})
    flow = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(flow["flow_id"], {CONF_HOST: "192.0.2.2"})
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.data[CONF_HOST] == "192.0.2.2"


async def test_send_and_unload(hass, aioclient_mock):
    from homeassistant.components import infrared

    entry = await _add(hass)
    aioclient_mock.post(URL, json={})
    await infrared.async_send_command(hass, EMITTER, Raw())
    method, _, data, headers = aioclient_mock.mock_calls[0]
    assert data == {"format": "us", "freq": 38, "data": [3200, 1600, 400]}
    assert "X-Requested-With" in headers
    assert await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.parametrize("kw", [{"status": 500}, {"exc": TimeoutError}])
async def test_send_failure_is_reported(hass, aioclient_mock, kw):
    from homeassistant.components import infrared

    await _add(hass)
    aioclient_mock.post(URL, **kw)
    with pytest.raises(HomeAssistantError, match="Infrared not sent"):
        await infrared.async_send_command(hass, EMITTER, Raw())
