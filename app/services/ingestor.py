from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.db.pinecone import get_vector_store
from app.config import settings
import os
import aiofiles
from fastapi import UploadFile
from typing import Dict


def load_document(file_path: str):
    ext = file_path.split(".")[-1].lower()
    if ext == "pdf":
        loader = PyPDFLoader(file_path)
    elif ext == "docx":
        loader = Docx2txtLoader(file_path)
    elif ext == "txt":
        loader = TextLoader(file_path)
    return loader.load()


def chunk_documents(docs) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
    )
    return splitter.split_documents(docs)


def ingest_document(file_path: str, filename: str) -> int:
    docs = load_document(file_path)
    chunks = chunk_documents(docs)
    
    # for i, chunk in enumerate(chunks):
    #     if hasattr(chunk, "page_content"):
    #         print("chunk ", i, chunk.page_content)
    #     else:
    #         print("chunk ", i, chunk)
    #     print()
    
    vector_store = get_vector_store()
    vector_store.add_documents(chunks)
    
    return len(chunks)


class DocumentIngestor:
    """Compatibility wrapper used elsewhere in the codebase.

    Provides an async `ingest(upload_file)` method that saves the
    uploaded file to `settings.UPLOAD_DIR` and calls the existing
    ingestion helpers.
    """

    def __init__(self, upload_dir: str = None):
        self.upload_dir = upload_dir or settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)

    async def ingest(self, upload_file: UploadFile) -> Dict:
        """Save uploaded file, run ingestion, and return summary."""
        filename = upload_file.filename
        file_path = os.path.join(self.upload_dir, filename)

        # Save uploaded file to disk
        async with aiofiles.open(file_path, "wb") as out_file:
            content = await upload_file.read()
            await out_file.write(content)

        # Run ingestion pipeline (sync helper)
        chunks_count = ingest_document(file_path, filename)

        return {"doc_id": filename, "chunks_count": chunks_count, "status": "success"}