# Quick Start Guide

## Local Development

### 1. Setup Environment
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 2. Configure .env
Add your Azure OpenAI credentials to `.env`

### 3. Initialize Vector Store
```bash
python setup_vector_store.py
```

### 4. Run Application
```bash
python main.py
```

### 5. Test API
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the remote work policy?"}'
```

## Docker Deployment

```bash
docker-compose up --build
```

## Azure Deployment

```bash
export OPENAI_API_KEY="your_key"
export OPENAI_API_BASE="your_endpoint"
./deploy_azure.sh
```

## Key Endpoints

- `GET /` - API information
- `GET /health` - Health check
- `POST /ask` - Ask questions

## Sample Documents Included

1. Company Remote Work Policy
2. Employee Leave Policy
3. Product FAQ
4. API Documentation
5. Data Security Guidelines
