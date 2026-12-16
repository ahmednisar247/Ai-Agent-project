from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector

from config import DATABASE_URL, EMBED_MODEL

# Turns text into a vector (a list of numbers) using the OpenAI embeddings API
embeddings = OpenAIEmbeddings(model=EMBED_MODEL)

# A pgvector-backed store. Chunks and their vectors live in Postgres tables
# that langchain-postgres creates automatically on first use.
vector_store = PGVector(
    embeddings=embeddings,
    collection_name="documents",
    connection=DATABASE_URL,
    use_jsonb=True,
)