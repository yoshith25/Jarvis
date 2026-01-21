# API Examples for Jarvis

## Chat Endpoint

### Request
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is this document about?",
    "session_id": "session_123"
  }'
```

### Response
```json
{
  "response": "This document discusses the implementation of a personal AI assistant using self-hosted LLMs...",
  "session_id": "session_123"
}
```

## Upload Document

### Request
```bash
curl -X POST http://localhost:8000/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
```

### Response
```json
{
  "message": "Successfully processed document.pdf",
  "chunks_count": 12
}
```

## Health Check

### Request
```bash
curl http://localhost:8000/health
```

### Response
```json
{
  "status": "healthy",
  "service": "jarvis-backend"
}
```

## Root Endpoint

### Request
```bash
curl http://localhost:8000/
```

### Response
```json
{
  "message": "Welcome to Jarvis - Your Personal AI Assistant"
}
```