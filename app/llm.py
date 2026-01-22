from langchain_community.llms import Ollama

llm = Ollama(
    model="mistral:3b",
    temperature=0.1
)
