from qdrant_client import QdrantClient
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding

class PersonalRAG:
    def __init__(self):
        self.llm = Ollama(model="llama3.2", request_timeout=120.0)
        self.embed_model = OllamaEmbedding(model_name="nomic-embed-text")

        self.client = QdrantClient(url="http://localhost:6333")
        self.vector_store = QdrantVectorStore(client=self.client, collection_name="tutor_academico")
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)

        self.documents = SimpleDirectoryReader("./data/raw").load_data()

        self.index = VectorStoreIndex.from_documents(
            self.documents,
            storage_context=self.storage_context,
            embed_model=self.embed_model,
        )

        self.query_engine = self.index.as_query_engine(llm=self.llm)

    def query(self, prompt: str):
        """Método público para realizar consultas desde el backend web (main2.py)"""
        return self.query_engine.query(prompt)

if __name__ == "__main__":
    rag = PersonalRAG()
    response = rag.query("¿De qué tratan los documentos cargados?")
    print(response)