import os
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import AzureOpenAIEmbeddings, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from src.config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    DOCUMENTS_PATH,
    VECTOR_STORE_PATH,
    OPENAI_API_KEY,
    OPENAI_API_BASE,
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME
)

class DocumentProcessor:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
        )

        if OPENAI_API_BASE:
            self.embeddings = AzureOpenAIEmbeddings(
                azure_deployment=AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME,
                openai_api_key=OPENAI_API_KEY,
                azure_endpoint=OPENAI_API_BASE,
            )
        else:
            self.embeddings = OpenAIEmbeddings(
                openai_api_key=OPENAI_API_KEY
            )

        self.vector_store = None

    def load_documents(self) -> List[Document]:
        documents = []

        for filename in os.listdir(DOCUMENTS_PATH):
            if filename.endswith('.txt'):
                file_path = os.path.join(DOCUMENTS_PATH, filename)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    doc = Document(
                        page_content=content,
                        metadata={"source": filename}
                    )
                    documents.append(doc)

        return documents

    def create_vector_store(self):
        documents = self.load_documents()
        chunks = self.text_splitter.split_documents(documents)

        self.vector_store = FAISS.from_documents(chunks, self.embeddings)
        self.vector_store.save_local(VECTOR_STORE_PATH)

        return len(chunks)

    def load_vector_store(self):
        if os.path.exists(VECTOR_STORE_PATH):
            self.vector_store = FAISS.load_local(
                VECTOR_STORE_PATH,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        else:
            self.create_vector_store()

    def search_documents(self, query: str, k: int = 3) -> List[Dict]:
        if self.vector_store is None:
            self.load_vector_store()

        results = self.vector_store.similarity_search_with_score(query, k=k)

        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                "content": doc.page_content,
                "source": doc.metadata.get("source", "unknown"),
                "score": float(score)
            })

        return formatted_results
