from fastapi import APIRouter
from core.settings import logger
from controllers.chat_controller import ask, ask_voice, suggest_query
from schemas.course_schemas import ChatRequest
from schemas.chat_schema import suggestRequest
from fastapi.responses import JSONResponse
from core.settings import logger

router = APIRouter()


@router.post("/ask")
async def agentic_answer(chat_request: ChatRequest):
    logger.info("Received request at /ask endpoint.")
    logger.debug(f"Raw chat_request object: {chat_request}")
    try:
        query = chat_request.user_input
        user_id = chat_request.user_id
        session_id = chat_request.session_id
        if chat_request.file_id is True:
            file_id_present = True
        elif chat_request.file_id is False or chat_request.file_id is None:
            file_id_present = False
        logger.info(
            f"User Query: {query} | user_id: {user_id} | session_id: {session_id}"
        )
        response = ask(query, user_id, session_id, file_id_present)
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        print("error we get ::", e)
        return JSONResponse(content={"error": f"{str(e)}"}, status_code=500)


@router.post("/ask-voice")
async def ask_from_voice(chat_request: ChatRequest):
    logger.info("Received request at /ask endpoint.")
    logger.debug(f"Raw chat_request object: {chat_request}")

    try:
        query = chat_request.user_input
        user_id = chat_request.user_id
        session_id = chat_request.session_id
        logger.info(
            f"User Query: {query} | user_id: {user_id} | session_id: {session_id}"
        )

        response = ask_voice(query, user_id, session_id)
        return JSONResponse(content=response, status_code=200)

    except Exception as e:
        print("Voice Chat Error:", str(e))
        return JSONResponse(status_code=500, content={"error": str(e)})


@router.post("/suggest-query")
async def learn(chat_request: suggestRequest):
    print("Get a call from /suggest-query")
    userMsg = chat_request.userMsg
    botMsg = chat_request.botMsg
    print(f"user query is :: {userMsg,botMsg}")
    try:
        response = suggest_query(userMsg, botMsg)
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        print("error we get ::", e)
        return JSONResponse(content={"error": str(e)}, status_code=500)
