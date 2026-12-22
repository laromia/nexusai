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
## NexusAI Dashboard

A React and TypeScript dashboard for the NexusAI orchestration API.

### Features

- Interactive AI chat playground
- OpenAI and Gemini provider selection
- Routing strategy configuration
- Persistent token usage history
- Responsive editorial and retro-inspired interface

### Run locally

Start the backend

```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

Start the frontend in another terminal

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173

### Verification

```bash
cd frontend
npm run build
```

The Vite development server proxies API requests to port 8000.
