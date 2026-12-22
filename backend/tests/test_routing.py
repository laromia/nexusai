import pytest

from app.services.routing import RoutingService
from app.providers.exceptions import ProviderTimeoutError


class FakeProvider:

    def __init__(self, name, should_fail=False):
        self.name = name
        self.should_fail = should_fail

    async def generate(self, messages, **kwargs):

        if self.should_fail:
            raise ProviderTimeoutError("Simulated provider failure.")

        return {
            "provider": self.name,
            "model": "test-model",
            "content": "Hello from " + self.name,
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": 10,
                "total_tokens": 20
            }
        }


class FakeRegistry:

    def __init__(self, providers):
        self.providers = providers

    def get_provider(self, name):
        return self.providers[name]


@pytest.mark.parametrize(
    "strategy,expected",
    [
        ("cost", ["gemini", "openai"]),
        ("speed", ["gemini", "openai"]),
        ("quality", ["openai", "gemini"]),
        ("balanced", ["openai", "gemini"]),
    ]
)
def test_strategy_order(strategy, expected):

    service = RoutingService()

    order = service.get_provider_order(
        requested_provider="auto",
        strategy=strategy,
        fallback=True
    )

    assert order == expected


def test_explicit_provider_order():

    service = RoutingService()

    order = service.get_provider_order(
        requested_provider="openai",
        strategy="balanced",
        fallback=True
    )

    assert order == ["openai", "gemini"]


def test_fallback_disabled():

    service = RoutingService()

    order = service.get_provider_order(
        requested_provider="openai",
        strategy="balanced",
        fallback=False
    )

    assert order == ["openai"]


@pytest.mark.asyncio
async def test_fallback_when_first_provider_fails():

    service = RoutingService()

    service.registry = FakeRegistry({
        "openai": FakeProvider("openai", should_fail=True),
        "gemini": FakeProvider("gemini")
    })

    result = await service.generate(
        requested_provider="openai",
        strategy="balanced",
        fallback=True,
        messages=[
            {"role": "user", "content": "Hello!"}
        ]
    )

    assert result["provider"] == "gemini"
    assert result["fallback_used"] is True
    assert result["fallback_from"] == "openai"


@pytest.mark.asyncio
async def test_no_fallback_when_disabled():

    service = RoutingService()

    service.registry = FakeRegistry({
        "openai": FakeProvider("openai", should_fail=True),
        "gemini": FakeProvider("gemini")
    })

    with pytest.raises(ProviderTimeoutError):

        await service.generate(
            requested_provider="openai",
            strategy="balanced",
            fallback=False,
            messages=[
                {"role": "user", "content": "Hello!"}
            ]
        )
@pytest.mark.asyncio
async def test_invalid_key_does_not_trigger_fallback():
    from app.providers.exceptions import InvalidAPIKeyError

    class InvalidKeyProvider:
        async def generate(self, messages, **kwargs):
            raise InvalidAPIKeyError("Invalid API key.")

    service = RoutingService()

    service.registry = FakeRegistry({
        "openai": InvalidKeyProvider(),
        "gemini": FakeProvider("gemini"),
    })

    with pytest.raises(InvalidAPIKeyError):
        await service.generate(
            requested_provider="openai",
            strategy="balanced",
            fallback=True,
            messages=[
                {"role": "user", "content": "Hello!"}
            ],
        )

def test_chat_endpoint_fallback(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app.services.routing import routing_service

    fake_registry = FakeRegistry({
        "openai": FakeProvider("openai", should_fail=True),
        "gemini": FakeProvider("gemini"),
    })

    monkeypatch.setattr(routing_service, "registry", fake_registry)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/chat/",
            json={
                "provider": "auto",
                "strategy": "balanced",
                "fallback": True,
                "messages": [
                    {"role": "user", "content": "Hello!"}
                ],
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "gemini"
    assert data["fallback_used"] is True
    assert data["fallback_from"] == "openai"
