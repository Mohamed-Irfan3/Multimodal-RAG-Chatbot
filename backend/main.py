from fastapi import FastAPI
from backend.models import IngestRequest, QueryRequest, QueryResponse
from backend.rag_pipeline import ingest_text, retrieve_context
from backend.file_processor import process_file
from backend.config import GROQ_API_KEY, LLM_MODEL
from groq import Groq

app = FastAPI()
client = Groq(api_key=GROQ_API_KEY)

@app.post("/ingest")
def ingest(data: IngestRequest):
    text = process_file(data.file_path)
    ingest_text(text)
    return {"status": "✅ File processed and ingested successfully"}

@app.post("/query", response_model=QueryResponse)
def query(data: QueryRequest):
    context = retrieve_context(data.question)

    prompt = f"""
You are a helpful and polite AI assistant. Use ONLY the information in the provided context to answer the user's question clearly and concisely.

Context:
{context}

User Question:
{data.question}

Instructions:
- If the context does not have enough relevant information to answer the question, respond politely with:
  "I'm sorry, but I couldn’t find anything related to that in the provided content."
- Never make up facts beyond the given context.
- Keep the tone polite and helpful.
- If the question is unrelated to the uploaded file, politely explain that.

Answer:
"""

    messages = [
        {"role": "system", "content": "You are a polite and helpful AI assistant."},
        {"role": "user", "content": prompt}
    ]

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages
    )

    answer = response.choices[0].message.content.strip()
    return QueryResponse(answer=answer)
