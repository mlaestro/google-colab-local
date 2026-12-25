import logging
import os

import pytest

from google_colab_local.colab_utils.info import get_subscription
from google_colab_local.constants import TOKEN_ENV_VAR

log = logging.getLogger(__name__)

VALID_TIERS = {
    "SUBSCRIPTION_TIER_FREE",
    "SUBSCRIPTION_TIER_PRO",
    "SUBSCRIPTION_TIER_PRO_PLUS",
}


class FakeClient:
    """Stands in for ColabMCPClient so no network call is made."""

    def __init__(self, data):
        self.data = data
        self.calls = []

    def call_tool(self, name, arguments=None, **kwargs):
        self.calls.append((name, arguments))
        return self.data


def test_get_subscription_returns_tier_string():
    client = FakeClient({"name": "subscription", "tier": "SUBSCRIPTION_TIER_PRO"})

    assert get_subscription(client) == "SUBSCRIPTION_TIER_PRO"
    assert client.calls[0][0] == "get_subscription"


def test_get_subscription_missing_tier_raises():
    client = FakeClient({"name": "subscription"})

    with pytest.raises(KeyError):
        get_subscription(client)


@pytest.mark.integration
@pytest.mark.skipif(TOKEN_ENV_VAR not in os.environ, reason=f"{TOKEN_ENV_VAR} not set")
def test_get_subscription_real_mcp():
    subscription = get_subscription()   # client reads the token from the env var

    log.info("Subscription tier: %s", subscription)
    assert subscription in VALID_TIERS