from typing import List, Dict
from app.db.pinecone import get_vector_store

class DocumentRetriever:
    
    def __init__(self):
        self.vector_store = get_vector_store()
    
    async def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        results = self.vector_store.similarity_search_with_score(query, k=top_k)
        
        documents = []
        seen_sources = set()
        for doc, score in results:
            source = doc.metadata.get("source", "")
            documents.append({
                "content": doc.page_content,
                "source": source,
                "score": float(score)
            })
            seen_sources.add(source)
        
        return documents