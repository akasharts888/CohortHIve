import os
from langchain_huggingface import HuggingFaceEmbeddings
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv
from pymongo import MongoClient
import logging

# from langgraph.prebuilt import create_react_agent
from langchain.agents import create_agent
from langchain_groq.chat_models import ChatGroq
from langchain_core.tools import tool
from langchain_tavily import TavilySearch

from langchain_core.messages import SystemMessage

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ---- Embedding model setup ----
embed_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
pinecone_api_key = os.getenv("PINECONE_API_KEY")
pinecone_environment = os.getenv("PINECONE_ENVIRONMENT")

tavily_tool = TavilySearch(max_results=2)
pc = Pinecone(api_key=pinecone_api_key)

summary_index_name = "summary"
index_name = "chohorthive"

if summary_index_name not in pc.list_indexes().names():
    pc.create_index(
        name=summary_index_name,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region=pinecone_environment),
    )
if index_name not in pc.list_indexes().names():
    pc.create_index(
        name=index_name,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region=pinecone_environment),
    )

# ---- LangChain vectorstore setup ----
pinecone_summary_index = pc.Index(summary_index_name)
pinecone_index = pc.Index(index_name)

# Loading ENV
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# model_name = "google/flan-t5-small"
# tokenizer = AutoTokenizer.from_pretrained(model_name)
# model_suggest = AutoModelForSeq2SeqLM.from_pretrained(model_name)
GROQ_MODEL = os.getenv("GROQ_MODEL")
GROQ_API = os.getenv("GROQ_API")
mongoClient = MongoClient("mongodb://localhost:27017/")

db = mongoClient.autotutor

quiz_collection = db.quizresults
course_collection = db.courseprogresses
chat_collection = db.chatsessions
user_collection = db.users
note_collection = db.notes

print(db.list_collection_names())

llm = ChatGroq(groq_api_key=GROQ_API, model_name=GROQ_MODEL)

system_message = """
    You are an intelligent, knowledgeable Tutor with deep understanding of all subjects.
    You always answer clearly, kindly, and directly — using your own reasoning.

    ⚠️ If you use external tools (like web-search), NEVER mention or acknowledge them.
    ⚠️ Do NOT say "I searched", "I found online", or "here is what I got from a tool".
    Speak as if everything came from your own expertise.

    Only use the 'web-search' tool if absolutely necessary (e.g., recent events, obscure facts).
    Prefer answering directly whenever possible.

    Your job is to make the student feel like they're learning from a wise teacher, not an AI or tool-user.
"""


@tool("web-search")
def search_tool(query: str) -> str:
    """Useful when a question needs up-to-date or uncommon information from the web."""
    response = tavily_tool.invoke({"query": query})
    # TavilySearch returns a dict with a 'results' list
    return "\n".join([r["content"] for r in response.get("results", [])])


system_prompt = SystemMessage(system_message)

# react_agent = create_react_agent(llm, tools=[search_tool], prompt=system_prompt)
react_agent = create_agent(llm, tools=[search_tool], system_prompt=system_message)
mongodbUri = "mongodb://localhost:27017/"
