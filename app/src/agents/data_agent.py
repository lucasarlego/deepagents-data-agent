import os

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

from app.src.config import config

def create_sql_deep_agent():
    """Create and return a NL2SQL Langchain Deep Agent"""

    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(base_dir, "../../.."))
    db_path = os.path.join(project_root, "app", "db", "chinook.db")
    
    db = SQLDatabase.from_uri(f"sqlite:///{db_path}", sample_rows_in_table_info=3)
    model = config.get_model()

    toolkit = SQLDatabaseToolkit(db=db, llm=model)
    sql_tools = toolkit.get_tools()

    agent = create_deep_agent(
        model=model,
        memory=["app/src/agents/AGENTS.md"], # AGENTS.md Path
        skills=["app/skills/"], # Skills Path
        tools=sql_tools,
        #subagents=[],
        backend=FilesystemBackend(root_dir=base_dir)
    )

    return agent
