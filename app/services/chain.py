from typing import Dict
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from app.services.retriever import DocumentRetriever
from app.config import settings

prompt = ChatPromptTemplate.from_template("""
Answer the question based on the context below only.
If you don't know the answer, say "I don't know".

Context:
{context}

Question: {question}

Answer:
""")

class RAGChain:
    
    def __init__(self):
        self.retriever = DocumentRetriever()
        self.llm = HuggingFaceEndpoint(
            repo_id="meta-llama/Llama-3.1-8B-Instruct",
            task="text-generation",
            huggingfacehub_api_token=settings.HUGGINGFACE_API_KEY
        )
        self.model = ChatHuggingFace(llm=self.llm)
        self.chain = prompt | self.model | StrOutputParser()
    
    async def invoke(self, question: str, top_k: int = 5) -> Dict:
        documents = await self.retriever.retrieve(question, top_k=top_k)
        context = "\n\n".join([doc["content"] for doc in documents])
        
        answer = self.chain.invoke({
            "context": context,
            "question": question
        })
        
        return {
            "answer": answer,
            "sources": list(set([doc["source"] for doc in documents])),
            "confidence": max(d["score"] for d in documents) if documents else 0.0
        }