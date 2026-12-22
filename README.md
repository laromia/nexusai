# NexusAI

Multi-Provider AI Orchestration Platform.

NexusAI aims to provide a unified API for integrating,
managing and orchestrating multiple AI providers.

## Tech Stack

- Python
- FastAPI
- Pydantic
- HTTPX
- React
- TypeScript
- PostgreSQL
- Redis
- Docker

## Current Features

- FastAPI backend
- Modular application architecture
- Provider abstraction
- Health monitoring
- API documentation
- Initial automated tests

## Project Status

Under active development.
## AI Routing and Fallback

NexusAI provides a unified chat API for OpenAI and Gemini.

### Routing strategies

| Strategy | Preferred provider |
|----------|-------------------|
| balanced | OpenAI |
| cost | Gemini |
| speed | Gemini |
| quality | OpenAI |

These are predefined routing preferences. Live cost and
latency benchmarking are planned improvements.

### Fallback

When enabled, fallback switches providers after a timeout
or rate limit.

### Example request

```json
{
  "provider": "auto",
  "strategy": "cost",
  "fallback": true,
  "messages": [
    {
      "role": "user",
      "content": "Hello NexusAI!"
    }
  ]
}
```

### Testing

From the backend directory, with the virtual environment active

```bash
python -m pytest -q
```

Current test result: 17 passed.

### API documentation

Start the backend

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs