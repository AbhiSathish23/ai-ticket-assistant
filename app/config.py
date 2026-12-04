from google import genai
import chromadb
from dotenv import load_dotenv
import os
from fastapi import FastAPI

load_dotenv()
app = FastAPI()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

chroma_client = chromadb.PersistentClient(path="./chroma.db")
collection = chroma_client.get_or_create_collection(name="tickets")
pdf_collection = chroma_client.get_or_create_collection(name="pdfs")
