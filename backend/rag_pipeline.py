import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from backend.config import EMBEDDING_MODEL

embedding = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
vectorstore_path = "vectorstore/faiss_store"

def ingest_text(text: str):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_text(text)
    docs = [Document(page_content=chunk) for chunk in chunks]
    vectorstore = FAISS.from_documents(docs, embedding)
    vectorstore.save_local(vectorstore_path)

def load_vectorstore():
    return FAISS.load_local(vectorstore_path, embedding, allow_dangerous_deserialization=True)

def retrieve_context(query: str, k: int = 3):
    vectorstore = load_vectorstore()
    results = vectorstore.similarity_search(query, k=k)
    return "\n".join([doc.page_content for doc in results])
