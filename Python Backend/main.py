from fastapi import FastAPI
import uvicorn
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

from fastapi.exceptions import RequestValidationError
from routes import chat_routes, note_routes, file_routes, quiz_routes, course_routes


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    print("⚠️ Validation Error:", exc)
    return JSONResponse(
        status_code=422,
        content={"error": "Validation error", "details": exc.errors()},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_routes.router, tags=["Chat"])
app.include_router(note_routes.router, tags=["Notes"])
app.include_router(course_routes.router, tags=["Courses"])
app.include_router(file_routes.router, tags=["Files"])
app.include_router(quiz_routes.router, tags=["Quizes"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5813)


# groq = Groq(api_key=GROQ_API)
# def generate_project_prompt(course, topics: list[str]):
#     topics_list = "\n".join(f"- {topic}" for topic in topics)
#     return f"""
#         You are a curriculum designer for AI education. A student is learning the course: "{course}".

#         They have already covered the following topics:
#         {topics_list}

#         Your task is to design a mini project that:
#         - Reinforces these concepts
#         - Encourages practical application
#         - Is achievable for a learner at this level
#         - Includes a short project description, goals, and suggested steps

#         Return only the project in a clean, student-friendly format.
# """


# @app.post("/project")
# async def porject_generator(chat_request: NewTopic):
#     print(f"Received request - Course: {chat_request.course_name}, Topics: {chat_request.topic_names}")
#     course_name = chat_request.course_name
#     topic_history = chat_request.topic_names
#     user_prompt = generate_project_prompt(course_name,topic_history)
#     try:
#         response = model2.chat.completions.create(
#             model="meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
#             messages=messages_for(user_prompt)
#         )
#         response = response.choices[0].message.content
#         return JSONResponse(content={"response": response}, status_code=200)
#     except Exception as e:
#         print(f"Error: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Failed to generate structured output: {str(e)}")
