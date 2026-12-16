import os
from dotenv import load_dotenv

load_dotenv()

# Database connection (SQLAlchemy-style URL, used by langchain-postgres)
DATABASE_URL = os.environ["DATABASE_URL"]

# Models
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")

# Key that Open WebUI must send to our API
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "")