import streamlit as st
import requests
import os

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Multimodal RAG Chatbot", page_icon="🤖", layout="centered")
st.title("🤖 Multimodal RAG Chatbot")
st.write("Upload a PDF, audio, or video file and ask questions about it.")

uploaded_file = st.file_uploader("Upload File", type=["pdf", "mp3", "wav", "mp4"])

if uploaded_file is not None:
    file_path = os.path.join("temp", uploaded_file.name)
    os.makedirs("temp", exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())
    st.success(f"✅ File saved: {uploaded_file.name}")

    if st.button("Ingest File"):
        with st.spinner("Processing file..."):
            response = requests.post(f"{BACKEND_URL}/ingest", json={"file_path": file_path})
            if response.status_code == 200:
                st.success("✅ File ingested successfully!")
            else:
                st.error("❌ Failed to ingest file")

st.divider()
st.subheader("💬 Ask a Question")

question = st.text_input("Enter your question:")
if st.button("Get Answer"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Thinking..."):
            response = requests.post(f"{BACKEND_URL}/query", json={"question": question})
            if response.status_code == 200:
                st.success("✅ Answer:")
                st.write(response.json()["answer"])
            else:
                st.error("❌ Failed to get answer")
