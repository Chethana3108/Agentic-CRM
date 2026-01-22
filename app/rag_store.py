from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings

docs = [
    "Hot leads indicate strong interest and higher conversion chances.",
    "Lead lifecycle: New → Contacted → Qualified → Converted",
    "High priority leads require immediate follow-up."
]

db = FAISS.from_texts(
    docs,
    HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
)
