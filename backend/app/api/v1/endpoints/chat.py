from fastapi import APIRouter, HTTPException

from fastapi.concurrency import run_in_threadpool
from app.db.usage import record_usage
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    TokenUsage
)

from app.services.routing import routing_service

from app.providers.exceptions import (
    InvalidAPIKeyError,
    ProviderError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:
        result = await routing_service.generate(
            requested_provider=request.provider,
            strategy=request.strategy,
            fallback=request.fallback,
            messages=[
                message.model_dump()
                for message in request.messages
            ],
            model=request.model,
            max_output_tokens=request.max_output_tokens
        )

        response = ChatResponse(
            provider=result["provider"],
            model=result["model"],
            content=result["content"],
            usage=TokenUsage(**result["usage"]),
            requested_provider=result["requested_provider"],
            strategy=result["strategy"],
            fallback_used=result["fallback_used"],
            fallback_from=result["fallback_from"],
        )

        await run_in_threadpool(record_usage, response)
        return response

    except InvalidAPIKeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc)
        ) from exc

    except ProviderRateLimitError as exc:
        raise HTTPException(
            status_code=429,
            detail=str(exc)
        ) from exc

    except ProviderTimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail=str(exc)
        ) from exc

    except ProviderResponseError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    except ProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc
