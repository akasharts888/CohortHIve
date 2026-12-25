from fastapi import APIRouter
from controllers.quiz_controller import generate_quize
from schemas.quiz_schemas import QuizeRequest
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post("/generate-quize")
async def genrateQuize(quize_request: QuizeRequest):
    print("Get a call from /generate-quiz")
    course_name = quize_request.course_name
    topic_name = quize_request.topic_name or " "
    if not quize_request.topic_name:
        topic_name = course_name
    print(f"Generating quiz for: {course_name} ,topic: {topic_name}")

    try:
        quiz_data = generate_quize(course_name, topic_name)
        return JSONResponse(content=quiz_data, status_code=200)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
