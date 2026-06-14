"""Upload endpoint for document ingestion."""
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from app.services.ingestor import DocumentIngestor

router = APIRouter()
ingestor = DocumentIngestor()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and ingest a document (PDF, DOCX, or TXT)."""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="Invalid file")
        
        # Process the document
        result = await ingestor.ingest(file)
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "Document uploaded successfully",
                "file_name": file.filename,
                "chunks_created": result.get("chunks_count", 0),
                "document_id": result.get("doc_id", "")
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
