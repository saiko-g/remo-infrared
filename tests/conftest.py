"""Test fixtures."""

import custom_components.remo_infrared  # noqa: F401  (loads this repo's package first)
import pytest


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    """Let Home Assistant load the integration under test."""
