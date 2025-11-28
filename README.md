# Medical Query Assistant 🏥

Advanced medical database search powered by AI - An intelligent agent system that queries medical databases (cancer, diabetes, heart disease) and provides insights using LangChain, LangGraph, and FastAPI.

## 🌟 Features

- **Multi-Database Query System**: Query cancer, diabetes, and heart disease databases using natural language
- **AI-Powered Agent**: LangGraph-based agent that intelligently routes queries to appropriate data sources
- **Web Search Integration**: Fetches general medical knowledge using Tavily API
- **RESTful API**: FastAPI backend with interactive Swagger documentation
- **SQL Agent**: Automatic SQL query generation from natural language questions
- **Tool-Based Architecture**: Modular design with specialized tools for each database

## 🏗️ Architecture

```
┌─────────────────┐
│   User Query    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI Server │
│  (frontend.py)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  LangGraph Agent│
│   (agent.py)    │
└────────┬────────┘
         │
    ┌────┴────┬────────┬──────────┐
    ▼         ▼        ▼          ▼
┌────────┐ ┌─────┐ ┌──────┐ ┌─────────┐
│Cancer  │ │Diab │ │Heart │ │Web      │
│Tool    │ │Tool │ │Tool  │ │Search   │
└────────┘ └─────┘ └──────┘ └─────────┘
    │         │        │          │
    ▼         ▼        ▼          ▼
┌────────┐ ┌─────┐ ┌──────┐ ┌─────────┐
│cancer  │ │diab │ │heart │ │Tavily   │
│.db     │ │.db  │ │.db   │ │API      │
└────────┘ └─────┘ └──────┘ └─────────┘
```

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)
- GitHub Token (for GitHub AI Models)
- Tavily API Key (for web search)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd Agent
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the root directory:

```env
GITHUB_TOKEN=your_github_token_here
TAVILY_API_KEY=your_tavily_api_key_here
```

**⚠️ Important**: Never commit your `.env` file to version control!

### 5. Prepare Data

Ensure your data structure looks like this:

```
Agent/
├── data/
│   ├── csv_xlsx/
│   │   ├── cancer.csv
│   │   ├── diabetes.csv
│   │   └── heart_disease.csv
│   └── sql/
│       ├── cancer.db
│       ├── diabetes.db
│       └── heart_disease.db
```

## 🎯 Usage

### Starting the Server

```bash
# Make sure virtual environment is activated
python frontend.py
```

The server will start at: `http://localhost:8000`

### API Endpoints

#### 1. **Query Endpoint** (Main)
```bash
POST /query
```

**Request:**
```json
{
  "query": "What are the symptoms of diabetes?"
}
```

**Response:**
```json
{
  "query": "What are the symptoms of diabetes?",
  "answer": "The symptoms of diabetes include...",
  "status": "success"
}
```

#### 2. **Health Check**
```bash
GET /health
```

#### 3. **API Information**
```bash
GET /info
```

#### 4. **Interactive Documentation**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Example Queries

```bash
# Using curl
curl -X POST "http://127.0.0.1:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me a food plan for type-2 diabetes patient"}'

curl -X POST "http://127.0.0.1:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "How many cancer patients are in the database?"}'

curl -X POST "http://127.0.0.1:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the correlation between age and heart disease?"}'
```

### Using Python

```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"query": "What are the risk factors for heart disease?"}
)

print(response.json())
```

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern web framework for building APIs
- **LangChain**: Framework for LLM applications
- **LangGraph**: State graph framework for agent workflows
- **SQLAlchemy**: SQL toolkit and ORM
- **Pandas**: Data manipulation and analysis

### AI/ML
- **GitHub AI Models**: LLM provider (GPT-4.1-mini)
- **Tavily API**: Web search functionality
- **LangChain Agents**: SQL query agents

### Databases
- **SQLite**: Lightweight database for medical data storage

## 📁 Project Structure

```
Agent/
├── agent.py                 # Main agent logic with LangGraph
├── frontend.py              # FastAPI server
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (not in repo)
├── .gitignore              # Git ignore file
├── data/
│   ├── csv_xlsx/           # CSV source files
│   └── sql/                # SQLite databases
├── src/
│   └── utils/              # Utility functions
├── venv/                   # Virtual environment (not in repo)
└── README.md               # This file
```

## 🔑 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GITHUB_TOKEN` | GitHub AI Models API token | Yes |
| `TAVILY_API_KEY` | Tavily web search API key | Yes |

## 🧪 Testing

### Test the Agent Directly

```bash
python agent.py
```

### Test the API

```bash
# Start the server
python frontend.py

# In another terminal, test with curl
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test query"}'
```

## 🐛 Troubleshooting

### Common Issues

1. **Import Error on Startup**
   - Make sure virtual environment is activated
   - Run `pip install -r requirements.txt`

2. **Connection Reset Error (Tavily)**
   - Check your internet connection
   - Verify Tavily API key is correct
   - The agent will still work with database queries

3. **Database Not Found**
   - Ensure CSV files are in `data/csv_xlsx/`
   - Check that database files exist in `data/sql/`

4. **Port Already in Use**
   ```bash
   # Windows
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   
   # Linux/Mac
   lsof -ti:8000 | xargs kill -9
   ```

## 🚢 Deployment

### Local Development
```bash
uvicorn frontend:app --reload --host 127.0.0.1 --port 8000
```

### Production
```bash
uvicorn frontend:app --host 127.0.0.1 --port 8000 --workers 4
```

## 📝 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request


## 👥 Authors

- Your Name - Nargees Jahan

## 🙏 Acknowledgments

- LangChain for the agent framework
- FastAPI for the excellent web framework
- Tavily for web search capabilities
- GitHub AI Models for LLM access

## 📞 Support

For issues, questions, or contributions, please open an issue in the GitHub repository.

