from langchain_pinecone import PineconeVectorStore
from core.settings import index_name, embed_model


def retrieve_from_pinecone(session_id: str, query: str):
    vectorstore = PineconeVectorStore(
        index_name=index_name, namespace=session_id, embedding=embed_model
    )
    retriever = vectorstore.as_retriever()
    retrieved_docs = retriever.get_relevant_documents(query)
    return retrieved_docs
