import pandas as pd
from pyprojroot import here
cancer_df = pd.read_csv(here("data/csv_xlsx/cancer.csv"))
diabetes_df = pd.read_csv(here("data/csv_xlsx/diabetes.csv"))
heart_df = pd.read_csv(here("data/csv_xlsx/heart_disease.csv"))


from pathlib import Path
from sqlalchemy import create_engine
from langchain_community.utilities import SQLDatabase  # optional, remove if unused

# build sqlite file path reliably
cancer_db_file = Path(here("data")) / "sql" / "cancer.db"
cancer_db_file.parent.mkdir(parents=True, exist_ok=True)
cancer_db_url = f"sqlite:///{cancer_db_file.resolve()}"

cancer_engine = create_engine(cancer_db_url)

cancer_db = SQLDatabase(engine=cancer_engine)

diabetes_db_file = Path(here("data")) / "sql" / "diabetes.db"
diabetes_db_file.parent.mkdir(parents=True, exist_ok=True)
diabetes_db_url = f"sqlite:///{diabetes_db_file.resolve()}"

diabetes_engine = create_engine(diabetes_db_url)

diabetes_db = SQLDatabase(engine=diabetes_engine)

heart_db_file = Path(here("data")) / "sql" / "heart_disease.db"
heart_db_file.parent.mkdir(parents=True, exist_ok=True)
heart_db_url = f"sqlite:///{heart_db_file.resolve()}"

heart_engine = create_engine(heart_db_url)

heart_db = SQLDatabase(engine=heart_engine)


import os
from langchain_openai import ChatOpenAI


os.environ['GITHUB_TOKEN'] = "" # Replace with your actual token
token = os.environ.get("GITHUB_TOKEN")
endpoint = "https://models.github.ai/inference"
model_name = "openai/gpt-4.1-mini"

if not token:
    raise ValueError("GITHUB_TOKEN environment variable not set. Please provide a valid token.")

llm = ChatOpenAI(
    model_name=model_name,
    openai_api_key=token,
    openai_api_base=endpoint,
    temperature=0.5,
)

from langchain_community.agent_toolkits import create_sql_agent

cancer_agent = create_sql_agent(
    llm=llm,
    db=cancer_db,
    agent_type="openai-tools",
    verbose=True
)

diabetes_agent = create_sql_agent(
    llm=llm,
    db=diabetes_db,
    agent_type="openai-tools",
    verbose=True
)

heart_agent = create_sql_agent(
    llm=llm,
    db=heart_db,
    agent_type="openai-tools",
    verbose=True
)

from langchain.tools import tool

@tool
def cancer_tool(query: str) -> str:
    """Use the LangChain cancer SQL agent to answer medical data questions."""
    result = cancer_agent.invoke({"input": query})
    return result["output"]

@tool
def diabetes_tool(query: str) -> str:
    """Use the LangChain diabetes SQL agent to answer medical data questions."""
    result = diabetes_agent.invoke({"input": query})
    return result["output"]

@tool
def heart_tool(query: str) -> str:
    """Use the LangChain heart disease SQL agent to answer medical data questions."""
    result = heart_agent.invoke({"input": query})
    return result["output"]

from tavily import TavilyClient

tavily = TavilyClient(api_key="") # Replace with your Tavily API key

@tool("MedicalWebSearchTool")
def medical_web_search_tool(query: str) -> str:
    """
    Use Tavily API to fetch general medical knowledge only.
    """
    try:
        response = tavily.search(query=query, max_results=3)
        return response
    except Exception as e:
        return f"Web search unavailable: {str(e)}"

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, MessagesState, END
from langgraph.prebuilt import ToolNode



tools = [
    cancer_tool,
    diabetes_tool,
    heart_tool,
    medical_web_search_tool
]

# Bind tools to LLM
llm_with_tools = llm.bind_tools(tools)

# Define the agent function
def call_model(state: MessagesState):
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# Define routing logic
def should_continue(state: MessagesState):
    messages = state["messages"]
    last_message = messages[-1]

    # If there are tool calls, continue to tools
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    
    return END

# Create the graph
workflow = StateGraph(MessagesState)

workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

workflow.set_entry_point("agent")

# Add conditional edges
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)

# Add edge from tools back to agent
workflow.add_edge("tools", "agent")


# Compile the graph
agent_executor = workflow.compile()


if __name__ == "__main__":
    
    response = agent_executor.invoke({
        "messages": [HumanMessage(content="What are the symptoms of diabetes?")]
    })
    
    # Get final answer
    print(response["messages"][-1].content)