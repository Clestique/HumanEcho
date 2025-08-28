# Clestique Health Assistant API

A sophisticated FastAPI-based backend service for Clestique, an AI-powered health and wellness companion. This service provides intelligent chat capabilities with memory persistence, session management, and vector-based memory retrieval using Qdrant with HNSW indexing.

## 🚀 Features

### Core Functionality
- **Intelligent Chat Interface**: Powered by Google Gemini AI with structured JSON responses
- **Memory System**: Automatic extraction and storage of user preferences and important information
- **Vector Search**: Semantic memory retrieval using OpenAI's text-embedding-3-large and Qdrant HNSW index
- **Session Management**: Persistent chat sessions with automatic summarization
- **Multi-User Support**: Isolated user data and memories

### Advanced Capabilities
- **Memory Extraction**: AI-powered extraction of meaningful user information from conversations
- **Contextual Memory Retrieval**: Vector similarity search to find relevant memories
- **Automatic Summarization**: Periodic conversation summarization to maintain context
- **Structured Responses**: JSON-formatted responses with actions and metadata
- **Token Budget Management**: Intelligent prompt construction within token limits

## 🏗️ Architecture

### Technology Stack
- **Framework**: FastAPI with async support
- **Database**: SQLModel (SQLAlchemy) with PostgreSQL/MySQL support
- **Vector Database**: Qdrant with HNSW index for high-performance semantic search
- **AI/ML**: Google Gemini AI for chat and memory extraction
- **Embeddings**: OpenAI text-embedding-3-large (3072 dimensions) for vector representations
- **Authentication**: User-based session isolation

### Project Structure
```
app/
├── main.py              # FastAPI application entry point
├── config.py            # Configuration management with Pydantic
├── models.py            # SQLModel database models
├── schemas.py           # Pydantic request/response schemas
├── db.py               # Database connection and session management
├── routers/            # API route handlers
│   ├── chat.py         # Chat functionality
│   ├── sessions.py     # Session management
│   └── memories.py     # Memory CRUD operations
└── services/           # Business logic services
    ├── llm.py          # Google Gemini AI client
    ├── embeddings.py   # OpenAI embedding generation
    ├── vectorstore.py  # Qdrant vector database operations
    ├── memory_extractor.py  # Memory extraction logic
    ├── prompt_builder.py    # Dynamic prompt construction
    └── summarizer.py        # Conversation summarization
```

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL or MySQL database
- Google AI Studio API key (for Gemini)
- OpenAI API key (for text-embedding-3-large)
- Qdrant Cloud instance (for vector storage)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ClestiqueServices
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   # Server Configuration
   APP_ENV=local
   APP_DEBUG=true
   APP_HOST=0.0.0.0
   APP_PORT=8000

   # Database
   DATABASE_URL=postgresql://user:password@localhost:5432/clestique

   # Google AI Studio (Gemini)
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL_NAME=gemini-2.5-flash-lite
   GEMINI_EMBED_MODEL=text-embedding-004

   # OpenAI API (for text-embedding-3-large)
   OPENAI_API_KEY=your_openai_api_key_here

   # Vector Search Configuration
   VECTOR_BACKEND=qdrant
   DIM=3072
   TOP_K=5
   MIN_SIMILARITY=0.35
   TOP_P=1.0

   # Prompt Budgets
   REPLY_TOKENS_MAX=250
   RECENT_TURNS_MAX=6
   SUMMARIZE_EVERY_N_TURNS=10
   ```

## 🚀 Running the Application

### Development Mode
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Optional)
```bash
docker build -t clestique-api .
docker run -p 8000:8000 clestique-api
```

## 📚 API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🔌 API Endpoints

### Chat Endpoints
- `POST /v1/chat/send` - Send a message and get AI response
- `GET /v1/chat/history/{session_id}` - Get chat history for a session

### Session Management
- `POST /v1/sessions/` - Create a new chat session
- `GET /v1/sessions/` - List all sessions for a user
- `GET /v1/sessions/{session_id}` - Get specific session details

### Memory Management
- `GET /v1/memories/` - List all memories for a user
- `GET /v1/memories/{memory_id}` - Get specific memory
- `DELETE /v1/memories/{memory_id}` - Delete a memory
- `POST /v1/memories/` - Create a new memory

## 🔧 Configuration Options

### Server Settings
- `APP_ENV`: Environment (local, staging, production)
- `APP_DEBUG`: Enable debug mode
- `APP_HOST`: Server host address
- `APP_PORT`: Server port

### Database Configuration
- `DATABASE_URL`: Primary database connection string

### AI Model Settings
- `GEMINI_API_KEY`: Google AI Studio API key
- `GEMINI_MODEL_NAME`: Gemini model to use
- `OPENAI_API_KEY`: OpenAI API key for embeddings

### Vector Search Parameters
- `DIM`: Embedding dimension (3072 for text-embedding-3-large)
- `TOP_K`: Number of memories to retrieve
- `MIN_SIMILARITY`: Minimum similarity threshold
- `TOP_P`: Nucleus sampling parameter

### Token Budgets
- `REPLY_TOKENS_MAX`: Maximum tokens for AI responses
- `RECENT_TURNS_MAX`: Number of recent turns to include in context
- `SUMMARIZE_EVERY_N_TURNS`: Frequency of conversation summarization

## 🧠 Memory System

### Memory Extraction
The system automatically extracts meaningful information from conversations:
- Personal preferences and likes/dislikes
- Background information (job, location, family)
- Goals and intentions
- Important facts and constraints
- Behavioral patterns

### Memory Storage
- **Vector Embeddings**: Each memory is converted to a 3072-dimensional vector using OpenAI's text-embedding-3-large
- **Semantic Search**: Memories are retrieved based on cosine similarity using Qdrant's HNSW index
- **User Isolation**: All memories are user-specific and isolated
- **High Performance**: HNSW index provides fast approximate nearest neighbor search

### Memory Retrieval
- **Similarity Threshold**: Only memories above the similarity threshold are retrieved
- **Top-K Selection**: Configurable number of most relevant memories
- **Context Integration**: Retrieved memories are integrated into conversation context
- **Fast Search**: HNSW index enables sub-linear search complexity

## 🔄 Conversation Flow

1. **User sends message** → System creates/retrieves session
2. **Memory retrieval** → Vector search finds relevant memories using Qdrant HNSW
3. **Context building** → Recent turns + memories + session summary
4. **Prompt construction** → Dynamic prompt within token budget
5. **AI generation** → Google Gemini generates structured response
6. **Memory extraction** → New memories extracted from conversation
7. **Storage** → Memories stored with text-embedding-3-large embeddings in Qdrant
8. **Summarization** → Periodic conversation summarization

## 🛡️ Security & Best Practices

### Data Privacy
- User data isolation through user_id filtering
- No cross-user data access
- Secure API key management

### Error Handling
- Comprehensive error handling and logging
- Graceful fallbacks for AI service failures
- Input validation with Pydantic schemas

### Performance
- Database connection pooling
- Efficient vector search with HNSW indexing
- Token budget management to control costs

## 🧪 Testing

### Run Tests
```bash
pytest tests/
```

### Test Qdrant Connection
```bash
python test_qdrant.py
```

### API Testing
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST "http://localhost:8000/v1/chat/send" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test_user", "message": "Hello, how are you?"}'
```

## 📊 Monitoring & Logging

### Health Checks
- `GET /health` - Basic health status
- Database connectivity checks
- AI service availability
- Qdrant connection status

### Logging
- Structured logging with different levels
- Request/response logging
- Error tracking and debugging

## 🔄 Deployment

### Environment Variables
Ensure all required environment variables are set in production:
- Database connection strings
- API keys (Google AI Studio and OpenAI)
- Configuration parameters

### Database Setup
1. Create PostgreSQL/MySQL database
2. Set up Qdrant Cloud instance
3. Run database migrations (automatic on startup)

### Scaling Considerations
- Use multiple workers with uvicorn
- Consider Redis for session caching
- Monitor token usage and costs
- Qdrant Cloud provides automatic scaling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the configuration options

## 🔮 Future Enhancements

- **Voice Integration**: Speech-to-text and text-to-speech capabilities
- **Multi-modal Support**: Image and document processing
- **Advanced Analytics**: Conversation insights and user behavior analysis
- **Plugin System**: Extensible functionality through plugins
- **Real-time Features**: WebSocket support for real-time chat
- **Advanced Vector Search**: Hybrid search combining dense and sparse retrievers
