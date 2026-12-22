from typing import Any

from app.providers.registry import provider_registry
from app.providers.exceptions import (
    ProviderError,
    ProviderTimeoutError,
    ProviderRateLimitError,
)


class RoutingService:

    # MVP routing rules.
    # These are initial preferences, not benchmark measurements.
    STRATEGY_ORDER = {
        "cost": ["gemini", "openai"],
        "speed": ["gemini", "openai"],
        "quality": ["openai", "gemini"],
        "balanced": ["openai", "gemini"],
    }

    def __init__(self):
        self.registry = provider_registry

    def get_provider_order(
        self,
        requested_provider: str,
        strategy: str,
        fallback: bool
    ) -> list[str]:

        if requested_provider != "auto":
            primary = requested_provider
            secondary = (
                "gemini" if primary == "openai" else "openai"
            )

            order = [primary, secondary]

        else:
            order = self.STRATEGY_ORDER[strategy].copy()

        return order if fallback else order[:1]

    async def generate(
        self,
        requested_provider: str,
        strategy: str,
        fallback: bool,
        messages: list[dict[str, str]],
        model: str | None = None,
        max_output_tokens: int = 512,
    ) -> dict[str, Any]:

        provider_order = self.get_provider_order(
            requested_provider,
            strategy,
            fallback
        )

        first_error = None

        for index, provider_name in enumerate(provider_order):

            try:
                provider = self.registry.get_provider(provider_name)

                result = await provider.generate(
                    messages=messages,
                    model=model if index == 0 else None,
                    max_output_tokens=max_output_tokens
                )

                return {
                    **result,
                    "requested_provider": requested_provider,
                    "strategy": strategy,
                    "fallback_used": index > 0,
                    "fallback_from": (
                        provider_order[0] if index > 0 else None
                    )
                }

            except (ProviderTimeoutError, ProviderRateLimitError) as exc:

                if first_error is None:
                    first_error = exc

        if first_error:
            raise first_error

        raise ProviderError("No AI provider could handle the request.")


routing_service = RoutingService()
