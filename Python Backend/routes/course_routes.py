from fastapi import APIRouter, UploadFile, Form, HTTPException
from core.settings import logger
from controllers.course_controller import Topic_Intro, learn_topic
from schemas.course_schemas import ChatRequest, NewTopic
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post("/course-intro")
async def topic_intro(chat_request: ChatRequest):
    print("Get a call from /course-intro")
    topic = chat_request.user_input
    print(f"Topic is: ", topic)
    try:
        response = Topic_Intro(topic)
        return JSONResponse(content={"response": response}, status_code=200)
    except Exception as e:
        return JSONResponse(
            status_code=500, content={"error": f"Agent failed: {str(e)}"}
        )


@router.post("/learn")
async def learn(chat_request: NewTopic):
    print(
        f"Received request - Course: {chat_request.course_name}, Topics: {chat_request.topic_names}"
    )
    course_name = chat_request.course_name
    topic_history = chat_request.topic_names

    try:
        response = learn_topic(course_name, topic_history)
        return JSONResponse(content=response)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to generate structured output: {str(e)}"
        )
