# AI Agent with RAG System

An intelligent AI agent powered by Azure OpenAI that can answer questions using both its knowledge base and company documents through Retrieval-Augmented Generation (RAG).

## Architecture Overview

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│   FastAPI Backend       │
│   - /ask endpoint       │
│   - Session management  │
└──────────┬──────────────┘
           │
           ▼
┌──────────────────────────┐
│   AI Agent              │
│   - Query routing       │
│   - Tool calling        │
│   - Memory management   │
└──────┬─────────┬─────────┘
       │         │
       ▼         ▼
┌──────────┐   ┌─────────────────┐
│  Azure   │   │  Vector Store   │
│  OpenAI  │   │  (FAISS)        │
│  GPT-4   │   │  + Embeddings   │
└──────────┘   └─────────────────┘
```

## Tech Stack

- **Framework**: FastAPI
- **AI Model**: Azure OpenAI GPT-4
- **Embeddings**: Azure OpenAI text-embedding-ada-002
- **Vector Store**: FAISS
- **Language**: Python 3.11
- **Deployment**: Azure App Service (Docker)
- **Additional Libraries**: LangChain, OpenAI SDK, Pydantic

## Features

1. **AI Agent with Tool Calling**
   - Automatically decides whether to answer directly or search documents
   - Tool-based architecture for extensibility
   - Intelligent query routing

2. **RAG Implementation**
   - 5 sample documents included (company policies, product FAQs, API docs, security guidelines)
   - Document chunking with overlap for better context
   - Semantic search using embeddings
   - Source attribution in responses

3. **Session-Based Memory**
   - Conversation history maintained per session
   - 30-minute session expiry
   - Context-aware responses

4. **Production-Ready API**
   - RESTful POST /ask endpoint
   - Health check endpoint
   - CORS enabled
   - Error handling
   - Request validation

## Project Structure

```
.
├── documents/                          # Sample documents for RAG
│   ├── company_remote_work_policy.txt
│   ├── employee_leave_policy.txt
│   ├── product_faq.txt
│   ├── api_documentation.txt
│   └── data_security_guidelines.txt
├── src/
│   ├── __init__.py
│   ├── config.py                      # Configuration management
│   ├── document_processor.py          # Document loading & embedding
│   ├── memory.py                      # Session memory implementation
│   ├── tools.py                       # Tool definitions for agent
│   ├── agent.py                       # Core AI agent logic
│   └── api.py                         # FastAPI application
├── main.py                            # Application entry point
├── setup_vector_store.py              # Initialize vector store
├── requirements.txt                   # Python dependencies
├── Dockerfile                         # Docker configuration
├── docker-compose.yml                 # Docker Compose setup
├── deploy_azure.sh                    # Azure deployment script
├── azure-deploy.yml                   # GitHub Actions workflow
├── .env.example                       # Environment variables template
└── README.md
```

## Setup Instructions

### Local Setup

1. **Clone the repository**
```bash
cd First500
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
```

Edit `.env` with your Azure OpenAI credentials:
```
OPENAI_API_KEY=your_api_key
OPENAI_API_BASE=https://your-resource.openai.azure.com/
OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME=text-embedding-ada-002
```

5. **Initialize vector store**
```bash
python setup_vector_store.py
```

6. **Run the application**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Docker Setup

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

2. **Or build and run manually**
```bash
docker build -t ai-agent-rag .
docker run -p 8000:8000 --env-file .env ai-agent-rag
```

### Azure Deployment

#### Prerequisites
- Azure CLI installed and configured
- Azure subscription
- Azure OpenAI resource created

#### Deployment Steps

1. **Set environment variables**
```bash
export OPENAI_API_KEY="your_key"
export OPENAI_API_BASE="your_endpoint"
export OPENAI_API_VERSION="2024-02-15-preview"
export AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4"
export AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME="text-embedding-ada-002"
```

2. **Run deployment script**
```bash
chmod +x deploy_azure.sh
./deploy_azure.sh
```

3. **Alternative: Manual deployment**
```bash
az group create --name ai-agent-rg --location eastus

az acr create --resource-group ai-agent-rg --name aiagentregistry --sku Basic

az acr build --registry aiagentregistry --image ai-agent-rag:latest .

az appservice plan create --name ai-agent-plan --resource-group ai-agent-rg --is-linux --sku B1

az webapp create --resource-group ai-agent-rg --plan ai-agent-plan --name ai-agent-rag-app --deployment-container-image-name aiagentregistry.azurecr.io/ai-agent-rag:latest

az webapp config appsettings set --resource-group ai-agent-rg --name ai-agent-rag-app --settings OPENAI_API_KEY="..." OPENAI_API_BASE="..." WEBSITES_PORT=8000
```

4. **Access your deployed application**
```
https://ai-agent-rag-app.azurewebsites.net
```

## API Usage

### Endpoint: POST /ask

**Request:**
```json
{
  "query": "What is the remote work policy?",
  "session_id": "user123"
}
```

**Response:**
```json
{
  "answer": "According to the company policy, employees may work remotely up to 3 days per week with at least 2 days in office. Core working hours are 10:00 AM to 3:00 PM in your local timezone...",
  "sources": ["company_remote_work_policy.txt"]
}
```

### Example cURL Request

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "How many sick leave days do I get?", "session_id": "user123"}'
```

### Example Python Client

```python
import requests

response = requests.post(
    "http://localhost:8000/ask",
    json={
        "query": "What are the API rate limits?",
        "session_id": "session_001"
    }
)

result = response.json()
print(f"Answer: {result['answer']}")
print(f"Sources: {result['sources']}")
```

## Design Decisions

### 1. Agent Architecture
- **Tool-based design**: Allows easy extension with additional tools
- **Automatic routing**: Agent decides whether to use RAG or answer directly
- **Separation of concerns**: Document processing, memory, and agent logic are decoupled

### 2. RAG Implementation
- **FAISS vector store**: Efficient, lightweight, no external dependencies
- **Chunking strategy**: 1000 characters with 200 overlap for context preservation
- **Top-k retrieval**: Returns 3 most relevant chunks by default

### 3. Memory Management
- **Session-based**: Maintains conversation context per user
- **Time-based expiry**: 30-minute sessions to prevent memory bloat
- **In-memory storage**: Simple and fast for demo purposes

### 4. API Design
- **RESTful**: Standard POST endpoint for consistency
- **Optional session_id**: Supports both stateless and stateful interactions
- **Source attribution**: Returns document sources for transparency

### 5. Deployment Strategy
- **Containerized**: Docker ensures consistency across environments
- **Azure-native**: Leverages Azure OpenAI and App Service
- **Environment-based config**: Secrets managed via environment variables

## Limitations & Future Improvements

### Current Limitations

1. **Memory Storage**: In-memory session storage will reset on restart
2. **Vector Store**: FAISS is local and not distributed
3. **Document Processing**: Only supports .txt files currently
4. **Scalability**: Single instance deployment
5. **Authentication**: No API authentication implemented
6. **Monitoring**: Basic logging only

### Future Improvements

1. **Persistent Memory**
   - Use Redis or Azure Cache for Redis for session storage
   - Implement conversation history database

2. **Enhanced Vector Store**
   - Migrate to Azure AI Search or Pinecone for production scale
   - Support incremental document updates
   - Add metadata filtering

3. **Document Support**
   - Add PDF processing support
   - Support Word documents, HTML, Markdown
   - Implement document versioning

4. **Agent Capabilities**
   - Add more tools (calculator, web search, database queries)
   - Implement multi-agent collaboration
   - Add streaming responses

5. **Security & Auth**
   - Implement API key authentication
   - Add rate limiting per user
   - Role-based access control for documents

6. **Monitoring & Observability**
   - Azure Application Insights integration
   - Structured logging with correlation IDs
   - Usage analytics and dashboards
   - Cost tracking for OpenAI API calls

7. **Performance Optimization**
   - Implement caching for frequent queries
   - Batch embedding generation
   - Async document processing
   - Load balancing for multiple instances

8. **Testing**
   - Unit tests for all components
   - Integration tests for API endpoints
   - Load testing for performance benchmarks

9. **User Experience**
   - Add confidence scores to responses
   - Support follow-up questions
   - Implement query suggestions
   - Add typing indicators for long-running queries

10. **DevOps**
    - CI/CD pipeline with automated testing
    - Blue-green deployment strategy
    - Automated rollback on failure
    - Infrastructure as Code (Terraform/Bicep)

## Testing the Application

1. **Health Check**
```bash
curl http://localhost:8000/health
```

2. **General Knowledge Query**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Python?"}'
```

3. **Document-based Query**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the parental leave policy?"}'
```

4. **Session-based Conversation**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the remote work options?", "session_id": "test123"}'

curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "How many days per week?", "session_id": "test123"}'
```

## License

MIT License

## Contact

For questions or support, please open an issue in the repository.
