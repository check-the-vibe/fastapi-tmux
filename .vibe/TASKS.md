# FastAPI Tmux - Testing Instructions

## Container Rebuild and Testing

### 1. Rebuild the Container
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### 2. Verify Container Status
```bash
docker-compose ps
docker-compose logs -f fastapi-tmux
```

### 3. Test CORS Configuration
```bash
# Run the CORS test script
python test_cors.py

# Test with specific origins
python test_cors.py http://localhost:8000 https://myapp.com

# Manual CORS preflight test
curl -X OPTIONS http://localhost:8000/session \
  -H "Origin: https://example.com" \
  -H "Access-Control-Request-Method: GET" \
  -H "Access-Control-Request-Headers: Authorization,Content-Type" \
  -v
```

### 4. Test API Endpoints
```bash
# Health check
curl http://localhost:8000/

# Create a session (requires API key from .env)
curl -X POST http://localhost:8000/session \
  -H "Authorization: Bearer test-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"name": "test-session", "command": "echo Hello World"}'

# List sessions
curl http://localhost:8000/session \
  -H "Authorization: Bearer test-api-key-12345"
```

## Development Container Testing

If using VS Code Dev Containers:
1. Reopen the project in container
2. The tmux server should start automatically via postStartCommand
3. FastAPI can be started manually with: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

## Type Issues to Fix
- Fix `SessionListResponse` type mismatch in `main.py:169`
- Fix method assignment issue in `main.py:110`