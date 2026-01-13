from src.document_processor import DocumentProcessor

if __name__ == "__main__":
    print("Initializing document processor...")
    processor = DocumentProcessor()

    print("Loading and processing documents...")
    num_chunks = processor.create_vector_store()

    print(f"Vector store created successfully with {num_chunks} chunks")
    print("Vector store saved to 'faiss_index' directory")
