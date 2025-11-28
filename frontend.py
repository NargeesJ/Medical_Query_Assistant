from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the agent from agent.py
try:
    from agent import agent_executor
    from langchain_core.messages import HumanMessage
    logger.info("Agent imported successfully")
except Exception as e:
    logger.error(f"Failed to import agent: {str(e)}")
    raise

# Initialize FastAPI app
app = FastAPI(
    title="Medical Data Agent API",
    description="API for querying medical databases and general medical knowledge",
    version="1.0.0"
)

# Add CORS middleware to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class QueryRequest(BaseModel):
    query: str = Field(..., description="The medical query to ask the agent", min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What are the symptoms of diabetes?"
            }
        }

class QueryResponse(BaseModel):
    query: str
    answer: str
    status: str = "success"

class ErrorResponse(BaseModel):
    query: str
    error: str
    status: str = "error"

class HealthResponse(BaseModel):
    status: str
    message: str

# Endpoints

@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Medical Data Agent API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "query": "/query (POST)",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Medical Data Agent API is running"
    }

@app.post("/query")
async def query_agent(request: QueryRequest):
    """
    Main endpoint to query the medical data agent.
    
    The agent can:
    - Query cancer database
    - Query diabetes database
    - Query heart disease database
    - Search general medical knowledge from the web
    """
    try:
        logger.info(f"Processing query: {request.query}")
        
        # Invoke the agent with the user's query
        response = agent_executor.invoke({
            "messages": [HumanMessage(content=request.query)]
        })
        
        # Extract the final answer
        final_answer = response["messages"][-1].content
        
        logger.info(f"Query processed successfully")
        
        return QueryResponse(
            query=request.query,
            answer=final_answer,
            status="success"
        )
    
    except ConnectionError as e:
        logger.error(f"Connection error: {str(e)}")
        return ErrorResponse(
            query=request.query,
            error="Connection error occurred. Please check your internet connection and API keys.",
            status="error"
        )
    
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )

@app.get("/info", response_model=dict)
async def get_info():
    """Get information about available databases and capabilities"""
    return {
        "databases": [
            "cancer",
            "diabetes",
            "heart_disease"
        ],
        "capabilities": [
            "Query structured medical databases",
            "Search general medical knowledge",
            "Answer complex medical data questions",
            "Provide insights from multiple data sources"
        ],
        "example_queries": [
            "What are the symptoms of diabetes?",
            "How many cancer patients are in the database?",
            "What is the correlation between age and heart disease?",
            "Compare diabetes and heart disease risk factors"
        ],
        "notes": [
            "Web search requires stable internet connection",
            "Database queries work offline",
            "API keys must be properly configured"
        ]
    }

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    