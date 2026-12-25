from fastapi import APIRouter
from controllers.note_controller import (
    generate_summary,
    generate_note_summary,
    ask_query_note,
)
from schemas.note_schemas import Summary, EditNote, ChatWithNote
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post("/generate-summary")
async def generateSummary(summary_request: Summary):
    note_id = summary_request.note_id
    content = summary_request.content
    user_id = summary_request.user_id

    try:
        response = generate_summary(note_id, content, user_id)
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        print("error we get ::", e)
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.post("/edit-note")
async def generateNoteSummary(edit_note: EditNote):
    currentContent = edit_note.currentContent
    query = edit_note.prompt

    try:
        response = generate_note_summary(currentContent, query)
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        print("error we get ::", e)
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.post("/ask-note")
async def askQueryNote(chat_request: ChatWithNote):
    note_id = chat_request.note_id
    query = chat_request.query

    try:
        response = ask_query_note(note_id, query)
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        print("error we get ::", e)
        return JSONResponse(content={"error": f"{str(e)}"}, status_code=500)
