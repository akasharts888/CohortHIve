from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_pinecone import PineconeVectorStore
from core.settings import (
    summary_index_name,
    embed_model,
    logger,
    pinecone_summary_index,
    llm,
)
from fastapi import HTTPException
import time
from services.note_service import update_summary
from langchain_classic.chains.summarize import load_summarize_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain


def generate_summary(note_id: str, content: str, user_id: str):
    docs = [Document(page_content=content)]
    # 1. Split long content into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    summary_vectorstore = PineconeVectorStore(
        index_name=summary_index_name, namespace=note_id, embedding=embed_model
    )
    # 2. Store chunks in Pinecone under namespace=note_id

    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch_docs = chunks[i : i + batch_size]
        try:
            vectors = embed_model.embed_documents(
                [doc.page_content for doc in batch_docs]
            )
        except Exception as embedding_error:
            logger.error(f"Error generating embeddings: {str(embedding_error)}")
            raise HTTPException(status_code=500, detail="Error generating embeddings")

        to_upsert = [
            {
                "id": f"{note_id}-{i+j}",
                "values": vector,
                "metadata": {"text": doc.page_content},
            }
            for j, (vector, doc) in enumerate(zip(vectors, batch_docs))
        ]
        logger.info(
            f"Upserting {len(to_upsert)} vectors into Pinecone, batch {i // batch_size + 1}"
        )

        try:
            pinecone_summary_index.upsert(vectors=to_upsert, namespace=note_id)
        except Exception as upsert_error:
            logger.error(f"Error upserting vectors into Pinecone: {str(upsert_error)}")
            raise HTTPException(
                status_code=500, detail="Error upserting vectors into Pinecone"
            )

    retriever = summary_vectorstore.as_retriever()
    while True:
        retrieved_docs = retriever.get_relevant_documents("Summarize the content.")
        if not len(retrieved_docs) > 0:
            time.sleep(5)
        else:
            break
    retrieved_docs = retriever.get_relevant_documents("Summarize the content.")
    print("retreived docs are ::", retrieved_docs)
    summarize_chain = load_summarize_chain(llm=llm, chain_type="stuff")
    summary = summarize_chain.run(retrieved_docs)
    print("Generated summary is ::", summary)
    update_count = update_summary(user_id=user_id, note_id=note_id, summary=summary)

    print(update_count)
    if update_count == 0:
        return {"message": "Failed to update summary in MongoDB."}
    else:
        return {
            "note_id": note_id,
            "summary": summary,
            "message": "Summary saved successfully.",
        }


def generate_note_summary(currentContent: str, query: str):
    instruction = """
            You are an intelligent text editor. 
            Your job is to edit the user's provided text according to their editing prompt. 
            Focus on improving grammar, clarity, tone, and flow without changing the original meaning unless specifically requested. 
            Respond with only the fully edited text without any extra comments or explanations.
        """
    prompt = [
        {"role": "system", "content": instruction},
        {
            "role": "user",
            "content": f"Edit the following text: \n\nUser Request: {query}.\n\nNote Content: {currentContent}",
        },
    ]
    response = llm.invoke(prompt)
    final_response = response.content
    print("model response is ::", final_response)
    return {"response": final_response}


def ask_query_note(note_id: str, query: str):
    vectorstore = PineconeVectorStore(
        index_name=summary_index_name, namespace=note_id, embedding=embed_model
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 40})
    prompt = ChatPromptTemplate.from_template("""
            You are a helpful assistant. If the context is not relevant to the query then use your own knowledgebase for the answer otherwise answer the questions based on the provided context only.
            Please provide the most accurate response based on the question
            <context>
            {context}
            </context>
            Question: {input}
    """)
    document_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    response = retrieval_chain.invoke(
        {"input": query}
    )  # Process the query and get the result
    print("Model response is ::", response["answer"])
    return {"response": response["answer"]}
