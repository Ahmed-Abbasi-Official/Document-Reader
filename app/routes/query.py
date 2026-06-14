"""Query endpoint for document Q&A."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.chain import RAGChain

router = APIRouter()
rag_chain = RAGChain()


class QueryRequest(BaseModel):
    """Query request model."""
    question: str
    top_k: int = 5


class QueryResponse(BaseModel):
    """Query response model."""
    answer: str
    sources: list
    confidence: float


@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query documents for relevant information and get an answer."""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        result = await rag_chain.invoke(
            question=request.question,
            top_k=request.top_k
        )
        
        return QueryResponse(
            answer=result.get("answer", ""),
            sources=result.get("sources", []),
            confidence=result.get("confidence", 0.0)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
