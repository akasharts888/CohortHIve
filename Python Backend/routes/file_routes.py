from fastapi import APIRouter,UploadFile,Form,HTTPException
from core.settings import logger
from controllers.file_controller import upload_controller


router = APIRouter()

@router.post("/upload-file")
async def upload_file(file: UploadFile, session_id: str = Form(...)):
    try:
        await upload_controller(file,session_id)
        return {"message": "File uploaded and vectors stored in the vector database", "session_id": session_id}
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    