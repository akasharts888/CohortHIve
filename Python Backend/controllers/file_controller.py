from fastapi import APIRouter,UploadFile,Form,HTTPException
from uuid import uuid4
from core.settings import logger
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.settings import embed_model,pinecone_index
import os

async def upload_controller(file: UploadFile, session_id: str = Form(...)):
        # Generate a unique file ID
        file_id = str(uuid4())
        logger.info(f"Generated file ID: {file_id}")
    
        # Save the uploaded PDF file to a temporary location
        file_location = f"temp_{file_id}.pdf"
        with open(file_location, "wb") as f:
            f.write(await file.read())
        logger.info(f"File saved to {file_location}")
    
        # Step 1: Try to extract digital text using PyPDFLoader
        try:
            loader = PyPDFLoader(file_location)
            docs = loader.load()
            extracted_text = "".join(doc.page_content for doc in docs)
            logger.info(f"Extracted {len(extracted_text)} characters of text using PyPDFLoader")
        except Exception as e:
            logger.error(f"Error extracting text with PyPDFLoader: {str(e)}")
            extracted_text = ""  # Fallback to empty string
            docs = []
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=32)
            final_documents = text_splitter.split_documents(docs)
            
        batch_size = 100
        for i in range(0, len(final_documents), batch_size):
            batch_docs = final_documents[i:i + batch_size]
            try:
                vectors = embed_model.embed_documents([doc.page_content for doc in batch_docs])
            except Exception as embedding_error:
                logger.error(f"Error generating embeddings: {str(embedding_error)}")
                raise HTTPException(status_code=500, detail="Error generating embeddings")
    
            to_upsert = [
                {
                    "id": f"{file_id}-{i+j}",
                    "values": vector,
                    "metadata": {"text": doc.page_content}
                }
                for j, (vector, doc) in enumerate(zip(vectors, batch_docs))
            ]
            logger.info(f"Upserting {len(to_upsert)} vectors into Pinecone, batch {i // batch_size + 1}")
    
            try:
                pinecone_index.upsert(vectors=to_upsert, namespace=session_id)
            except Exception as upsert_error:
                logger.error(f"Error upserting vectors into Pinecone: {str(upsert_error)}")
                raise HTTPException(status_code=500, detail="Error upserting vectors into Pinecone")
            os.remove(file_location)